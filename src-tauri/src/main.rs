#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use serde::{Deserialize, Serialize};
use std::fs;
use std::path::PathBuf;
use tauri::{
    menu::{Menu, MenuItem, PredefinedMenuItem},
    tray::TrayIconBuilder,
    AppHandle, Manager,
};

#[derive(Serialize, Deserialize, Clone)]
#[serde(rename_all = "camelCase")]
struct AppStatus {
    platform: String,
    active_theme: Option<String>,
    cursor_size: f64,
    native_supported: bool,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct ActionResponse {
    ok: bool,
    message: String,
    active_theme: Option<String>,
    cursor_size: f64,
}

fn app_state_dir() -> PathBuf {
    let base = dirs::data_local_dir().unwrap_or_else(|| PathBuf::from("."));
    let dir = base.join("PixCape");
    let _ = fs::create_dir_all(&dir);
    dir
}

fn read_saved_state() -> (Option<String>, f64) {
    let p = app_state_dir().join("state.json");
    if let Ok(txt) = fs::read_to_string(p) {
        if let Ok(v) = serde_json::from_str::<serde_json::Value>(&txt) {
            let theme = v.get("activeTheme").and_then(|x| x.as_str()).map(|s| s.to_string());
            let size = v.get("cursorSize").and_then(|x| x.as_f64()).unwrap_or(32.0);
            return (theme, size);
        }
    }
    (None, 32.0)
}

fn resolve_resource_dir(app: &AppHandle, folder: &str) -> PathBuf {
    if let Ok(res) = app.path().resource_dir() {
        for candidate in [
            res.join("_up_").join(folder),
            res.join(folder),
            res.join("..").join(folder),
        ] {
            if candidate.exists() {
                return candidate;
            }
        }
    }
    PathBuf::from("..").join(folder)
}

// ---------------------------------------------------------------------------
// macOS Native CoreGraphics FFI Implementation
// ---------------------------------------------------------------------------
#[cfg(target_os = "macos")]
mod platform {
    use super::*;
    use std::ffi::{CStr, CString};
    use std::os::raw::{c_char, c_double, c_int};

    extern "C" {
        fn ap_macos_apply_theme(
            sprites_root: *const c_char,
            theme_id: *const c_char,
            target_pt_size: c_double,
            state_dir: *const c_char,
            out_msg: *mut c_char,
            out_msg_len: c_int,
        ) -> c_int;

        fn ap_macos_apply_custom_png_data_url(
            theme_name: *const c_char,
            png_base64: *const c_char,
            hot_x_32: c_double,
            hot_y_32: c_double,
            target_pt_size: c_double,
            state_dir: *const c_char,
            out_msg: *mut c_char,
            out_msg_len: c_int,
        ) -> c_int;

        fn ap_macos_restore_defaults(
            state_dir: *const c_char,
            out_msg: *mut c_char,
            out_msg_len: c_int,
        ) -> c_int;
    }

    pub fn apply_theme(app: &AppHandle, theme_id: &str, size: f64) -> Result<String, String> {
        let sprites = resolve_resource_dir(app, "sprites");
        let state = app_state_dir();
        let c_sprites = CString::new(sprites.to_string_lossy().as_bytes()).map_err(|e| e.to_string())?;
        let c_theme = CString::new(theme_id).map_err(|e| e.to_string())?;
        let c_state = CString::new(state.to_string_lossy().as_bytes()).map_err(|e| e.to_string())?;
        let mut buf = vec![0u8; 512];

        let rc = unsafe {
            ap_macos_apply_theme(
                c_sprites.as_ptr(),
                c_theme.as_ptr(),
                size,
                c_state.as_ptr(),
                buf.as_mut_ptr() as *mut c_char,
                buf.len() as c_int,
            )
        };
        let msg = unsafe { CStr::from_ptr(buf.as_ptr() as *const c_char) }
            .to_string_lossy()
            .into_owned();
        if rc == 0 { Ok(msg) } else { Err(msg) }
    }

    pub fn apply_custom(name: &str, data_url: &str, hx: f64, hy: f64, size: f64) -> Result<String, String> {
        let state = app_state_dir();
        let c_name = CString::new(name).map_err(|e| e.to_string())?;
        let c_b64 = CString::new(data_url).map_err(|e| e.to_string())?;
        let c_state = CString::new(state.to_string_lossy().as_bytes()).map_err(|e| e.to_string())?;
        let mut buf = vec![0u8; 512];

        let rc = unsafe {
            ap_macos_apply_custom_png_data_url(
                c_name.as_ptr(),
                c_b64.as_ptr(),
                hx,
                hy,
                size,
                c_state.as_ptr(),
                buf.as_mut_ptr() as *mut c_char,
                buf.len() as c_int,
            )
        };
        let msg = unsafe { CStr::from_ptr(buf.as_ptr() as *const c_char) }
            .to_string_lossy()
            .into_owned();
        if rc == 0 { Ok(msg) } else { Err(msg) }
    }

    pub fn restore() -> Result<String, String> {
        let state = app_state_dir();
        let c_state = CString::new(state.to_string_lossy().as_bytes()).map_err(|e| e.to_string())?;
        let mut buf = vec![0u8; 512];
        let rc = unsafe {
            ap_macos_restore_defaults(
                c_state.as_ptr(),
                buf.as_mut_ptr() as *mut c_char,
                buf.len() as c_int,
            )
        };
        let msg = unsafe { CStr::from_ptr(buf.as_ptr() as *const c_char) }
            .to_string_lossy()
            .into_owned();
        if rc == 0 { Ok(msg) } else { Err(msg) }
    }
}

// ---------------------------------------------------------------------------
// Windows 10/11 Native Registry + SPI_SETCURSORS Live Implementation
// ---------------------------------------------------------------------------
#[cfg(target_os = "windows")]
mod platform {
    use super::*;
    use std::collections::HashMap;
    use std::ptr::null_mut;
    use windows_sys::Win32::UI::WindowsAndMessaging::{
        SystemParametersInfoW, SPIF_SENDCHANGE, SPIF_UPDATEINIFILE, SPI_SETCURSORS,
    };
    use winreg::enums::*;
    use winreg::RegKey;

    const SLOTS: &[(&str, &str)] = &[
        ("Arrow", "normal.ani"),
        ("Help", "help.ani"),
        ("AppStarting", "working.ani"),
        ("Wait", "busy.ani"),
        ("Crosshair", "precision.ani"),
        ("IBeam", "text.ani"),
        ("NWPen", "handwriting.ani"),
        ("No", "unavailable.ani"),
        ("SizeNS", "vert.ani"),
        ("SizeWE", "horz.ani"),
        ("SizeNWSE", "dgn1.ani"),
        ("SizeNESW", "dgn2.ani"),
        ("SizeAll", "move.ani"),
        ("UpArrow", "alternate.ani"),
        ("Hand", "link.ani"),
    ];

    fn backup_once(cursors_key: &RegKey, state_dir: &PathBuf) {
        let bpath = state_dir.join("windows_factory_backup.json");
        if bpath.exists() {
            return;
        }
        let mut map = HashMap::new();
        for (slot, _) in SLOTS {
            let val: String = cursors_key.get_value(slot).unwrap_or_default();
            map.insert(slot.to_string(), val);
        }
        if let Ok(js) = serde_json::to_string_pretty(&map) {
            let _ = fs::write(bpath, js);
        }
    }

    pub fn apply_theme(app: &AppHandle, theme_id: &str, size: f64) -> Result<String, String> {
        let win_dist = resolve_resource_dir(app, "dist/windows").join(format!("PixCape-{}", theme_id));
        if !win_dist.exists() {
            return Err(format!("未找到 Windows 主题目录: {}", win_dist.display()));
        }
        let state_dir = app_state_dir();
        let dest_dir = state_dir.join("InstalledCursors").join(theme_id);
        fs::create_dir_all(&dest_dir).map_err(|e| e.to_string())?;

        let hkcu = RegKey::predef(HKEY_CURRENT_USER);
        let (cursors_key, _) = hkcu.create_subkey("Control Panel\\Cursors").map_err(|e| e.to_string())?;
        backup_once(&cursors_key, &state_dir);

        for (slot, filename) in SLOTS {
            let src = win_dist.join(filename);
            let dst = dest_dir.join(filename);
            fs::copy(&src, &dst).map_err(|e| e.to_string())?;
            cursors_key.set_value(slot, &dst.to_string_lossy().to_string()).map_err(|e| e.to_string())?;
        }
        cursors_key
            .set_value("CursorBaseSize", &(size.round() as u32))
            .ok();

        unsafe {
            SystemParametersInfoW(SPI_SETCURSORS, 0, null_mut(), SPIF_UPDATEINIFILE | SPIF_SENDCHANGE);
        }
        let st = serde_json::json!({ "activeTheme": theme_id, "cursorSize": size });
        let _ = fs::write(state_dir.join("state.json"), st.to_string());
        Ok(format!("已在 Windows 全局应用主题 {} (即时热刷新)", theme_id))
    }

    pub fn apply_custom(_name: &str, _data_url: &str, _hx: f64, _hy: f64, _size: f64) -> Result<String, String> {
        Err("Windows 自定义单图请先导出 PNG 后通过 scripts/build_os_packages.py 编译为 .ani 应用".into())
    }

    pub fn restore() -> Result<String, String> {
        let state_dir = app_state_dir();
        let bpath = state_dir.join("windows_factory_backup.json");
        let hkcu = RegKey::predef(HKEY_CURRENT_USER);
        let (cursors_key, _) = hkcu.create_subkey("Control Panel\\Cursors").map_err(|e| e.to_string())?;

        if let Ok(js) = fs::read_to_string(&bpath) {
            if let Ok(map) = serde_json::from_str::<HashMap<String, String>>(&js) {
                for (slot, val) in map {
                    let _ = cursors_key.set_value(slot, &val);
                }
            }
        } else {
            for (slot, _) in SLOTS {
                let _ = cursors_key.set_value(slot, &"");
            }
        }
        unsafe {
            SystemParametersInfoW(SPI_SETCURSORS, 0, null_mut(), SPIF_UPDATEINIFILE | SPIF_SENDCHANGE);
        }
        let st = serde_json::json!({ "activeTheme": null, "cursorSize": 32.0 });
        let _ = fs::write(state_dir.join("state.json"), st.to_string());
        Ok("已恢复 Windows 原厂默认鼠标指针".into())
    }
}

// ---------------------------------------------------------------------------
// Linux X11 / Wayland Native Xcursor Theme Implementation
// ---------------------------------------------------------------------------
#[cfg(target_os = "linux")]
mod platform {
    use super::*;
    use std::process::Command;

    pub fn apply_theme(app: &AppHandle, theme_id: &str, size: f64) -> Result<String, String> {
        let theme_folder = format!("PixCape-{}", theme_id);
        let src = resolve_resource_dir(app, "dist/linux").join(&theme_folder);
        if !src.exists() {
            return Err(format!("未找到 Linux Xcursor 主题: {}", src.display()));
        }
        let icons_dir = dirs::data_dir()
            .unwrap_or_else(|| PathBuf::from(std::env::var("HOME").unwrap_or_default()).join(".local/share"))
            .join("icons");
        let dst = icons_dir.join(&theme_folder);
        let _ = fs::remove_dir_all(&dst);
        let status = Command::new("cp")
            .args(["-rf", &src.to_string_lossy(), &dst.to_string_lossy()])
            .status()
            .map_err(|e| e.to_string())?;
        if !status.success() {
            return Err("复制 Xcursor 主题目录失败".into());
        }

        let sz_str = (size.round() as u32).to_string();
        let _ = Command::new("gsettings")
            .args(["set", "org.gnome.desktop.interface", "cursor-theme", &theme_folder])
            .status();
        let _ = Command::new("gsettings")
            .args(["set", "org.gnome.desktop.interface", "cursor-size", &sz_str])
            .status();
        let _ = Command::new("plasma-apply-cursortheme").arg(&theme_folder).status();
        let _ = Command::new("hyprctl").args(["setcursor", &theme_folder, &sz_str]).status();

        let state_dir = app_state_dir();
        let st = serde_json::json!({ "activeTheme": theme_id, "cursorSize": size });
        let _ = fs::write(state_dir.join("state.json"), st.to_string());
        Ok(format!("已在 Linux 激活 Xcursor 主题 {}", theme_folder))
    }

    pub fn apply_custom(_name: &str, _data_url: &str, _hx: f64, _hy: f64, _size: f64) -> Result<String, String> {
        Err("Linux 自定义主题请通过 scripts/build_os_packages.py 生成 Xcur 后一键应用".into())
    }

    pub fn restore() -> Result<String, String> {
        let _ = Command::new("gsettings")
            .args(["set", "org.gnome.desktop.interface", "cursor-theme", "Adwaita"])
            .status();
        let _ = Command::new("plasma-apply-cursortheme").arg("breeze_cursors").status();
        let state_dir = app_state_dir();
        let st = serde_json::json!({ "activeTheme": null, "cursorSize": 32.0 });
        let _ = fs::write(state_dir.join("state.json"), st.to_string());
        Ok("已恢复 Linux 系统默认光标主题".into())
    }
}

#[tauri::command]
fn get_system_status() -> AppStatus {
    let (active_theme, cursor_size) = read_saved_state();
    AppStatus {
        platform: std::env::consts::OS.to_string(),
        active_theme,
        cursor_size,
        native_supported: true,
    }
}

#[tauri::command]
fn apply_cursor_theme(app: AppHandle, theme_id: String, cursor_size: f64) -> ActionResponse {
    match platform::apply_theme(&app, &theme_id, cursor_size) {
        Ok(message) => ActionResponse {
            ok: true,
            message,
            active_theme: Some(theme_id),
            cursor_size,
        },
        Err(message) => ActionResponse {
            ok: false,
            message,
            active_theme: read_saved_state().0,
            cursor_size,
        },
    }
}

#[tauri::command]
fn apply_custom_cursor(
    name: String,
    png_data_url: String,
    hot_x: f64,
    hot_y: f64,
    cursor_size: f64,
) -> ActionResponse {
    match platform::apply_custom(&name, &png_data_url, hot_x, hot_y, cursor_size) {
        Ok(message) => ActionResponse {
            ok: true,
            message,
            active_theme: Some(format!("custom:{}", name)),
            cursor_size,
        },
        Err(message) => ActionResponse {
            ok: false,
            message,
            active_theme: read_saved_state().0,
            cursor_size,
        },
    }
}

#[tauri::command]
fn restore_default_cursors() -> ActionResponse {
    match platform::restore() {
        Ok(message) => ActionResponse {
            ok: true,
            message,
            active_theme: None,
            cursor_size: 32.0,
        },
        Err(message) => ActionResponse {
            ok: false,
            message,
            active_theme: read_saved_state().0,
            cursor_size: 32.0,
        },
    }
}

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            let open_i = MenuItem::with_id(app, "open", "打开 PixCape 主界面", true, None::<&str>)?;
            let restore_i = MenuItem::with_id(app, "restore", "恢复系统原厂默认指针", true, None::<&str>)?;
            let sep1 = PredefinedMenuItem::separator(app)?;
            let clawd_i = MenuItem::with_id(app, "theme:clawd", "秒切：Clawd (Claude Code)", true, None::<&str>)?;
            let codex_i = MenuItem::with_id(app, "theme:codex", "秒切：Codex Bot (OpenAI)", true, None::<&str>)?;
            let qwen_i = MenuItem::with_id(app, "theme:qwen_capy", "秒切：千问卡皮巴拉", true, None::<&str>)?;
            let gemini_i = MenuItem::with_id(app, "theme:gemini", "秒切：Gemini 四原色星芒", true, None::<&str>)?;
            let sep2 = PredefinedMenuItem::separator(app)?;
            let quit_i = MenuItem::with_id(app, "quit", "退出 PixCape", true, None::<&str>)?;

            let menu = Menu::with_items(
                app,
                &[&open_i, &restore_i, &sep1, &clawd_i, &codex_i, &qwen_i, &gemini_i, &sep2, &quit_i],
            )?;

            let mut tray_builder = TrayIconBuilder::new()
                .menu(&menu)
                .on_menu_event(|app, event| {
                    let id = event.id.as_ref();
                    if id == "open" {
                        if let Some(w) = app.get_webview_window("main") {
                            let _ = w.show();
                            let _ = w.set_focus();
                        }
                    } else if id == "restore" {
                        let _ = platform::restore();
                    } else if let Some(tid) = id.strip_prefix("theme:") {
                        let (_, sz) = read_saved_state();
                        let _ = platform::apply_theme(app, tid, sz);
                    } else if id == "quit" {
                        app.exit(0);
                    }
                });
            if let Some(icon) = app.default_window_icon() {
                tray_builder = tray_builder.icon(icon.clone());
            }
            let _tray = tray_builder.build(app)?;

            Ok(())
        })
        .invoke_handler(tauri::generate_handler![
            get_system_status,
            apply_cursor_theme,
            apply_custom_cursor,
            restore_default_cursors
        ])
        .run(tauri::generate_context!())
        .expect("error while running PixCape Tauri application");
}
