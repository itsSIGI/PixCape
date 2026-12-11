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
    version: String,
    active_theme: Option<String>,
    cursor_size: f64,
    live_fx_enabled: bool,
    native_supported: bool,
}

#[derive(Serialize)]
#[serde(rename_all = "camelCase")]
struct ActionResponse {
    ok: bool,
    message: String,
    active_theme: Option<String>,
    cursor_size: f64,
    live_fx_enabled: bool,
}

fn app_state_dir() -> PathBuf {
    let base = dirs::data_local_dir().unwrap_or_else(|| PathBuf::from("."));
    let dir = base.join("PixCape");
    let _ = fs::create_dir_all(&dir);
    dir
}

fn read_saved_state() -> (Option<String>, f64, bool) {
    let p = app_state_dir().join("state.json");
    if let Ok(txt) = fs::read_to_string(p) {
        if let Ok(v) = serde_json::from_str::<serde_json::Value>(&txt) {
            let theme = v.get("activeTheme").and_then(|x| x.as_str()).map(|s| s.to_string());
            let size = v.get("cursorSize").and_then(|x| x.as_f64()).unwrap_or(40.0);
            let live_fx = v.get("liveFxEnabled").and_then(|x| x.as_bool()).unwrap_or(true);
            return (theme, size, live_fx);
        }
    }
    (None, 40.0, true)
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
// macOS Native CoreGraphics + Live Interactive FX + OTA & Self-Update FFI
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

        fn ap_macos_start_live_fx_daemon(
            sprites_root: *const c_char,
            state_dir: *const c_char,
        );

        fn ap_macos_set_live_fx_enabled(
            enabled: bool,
            state_dir: *const c_char,
        );

        fn ap_macos_get_live_fx_enabled() -> bool;

        fn ap_macos_set_feel_stage_hover(hovering: bool);

        fn ap_macos_preview_role(
            role_id: *const c_char,
            duration_sec: c_double,
        ) -> c_int;

        fn ap_macos_free_str(s: *mut c_char);

        fn ap_macos_load_local_ota_patch_json(
            sprites_root: *const c_char,
            state_dir: *const c_char,
        ) -> *mut c_char;

        fn ap_macos_check_for_updates_json(
            current_version: *const c_char,
            sprites_root: *const c_char,
            state_dir: *const c_char,
        ) -> *mut c_char;

        fn ap_macos_sync_ota_themes_json(
            sprites_root: *const c_char,
            state_dir: *const c_char,
        ) -> *mut c_char;

        fn ap_macos_install_app_update(
            download_url: *const c_char,
            out_msg: *mut c_char,
            out_msg_len: c_int,
        ) -> c_int;
    }

    fn take_c_json(ptr: *mut c_char) -> serde_json::Value {
        if ptr.is_null() {
            return serde_json::json!({ "ok": false });
        }
        let s = unsafe { CStr::from_ptr(ptr) }.to_string_lossy().into_owned();
        unsafe { ap_macos_free_str(ptr) };
        serde_json::from_str(&s).unwrap_or_else(|_| serde_json::json!({ "ok": false }))
    }

    pub fn init_daemon(app: &AppHandle) {
        let sprites = resolve_resource_dir(app, "sprites");
        let state = app_state_dir();
        if let (Ok(c_sprites), Ok(c_state)) = (
            CString::new(sprites.to_string_lossy().as_bytes()),
            CString::new(state.to_string_lossy().as_bytes()),
        ) {
            unsafe {
                ap_macos_start_live_fx_daemon(c_sprites.as_ptr(), c_state.as_ptr());
            }
        }
    }

    pub fn get_live_fx() -> bool {
        unsafe { ap_macos_get_live_fx_enabled() }
    }

    pub fn set_feel_stage_hover(hovering: bool) {
        unsafe { ap_macos_set_feel_stage_hover(hovering) }
    }

    pub fn set_live_fx(enabled: bool) -> Result<String, String> {
        let state = app_state_dir();
        let c_state = CString::new(state.to_string_lossy().as_bytes()).map_err(|e| e.to_string())?;
        unsafe {
            ap_macos_set_live_fx_enabled(enabled, c_state.as_ptr());
        }
        if enabled {
            Ok("已开启全局点击爆点与 4 秒静止打盹特效".into())
        } else {
            Ok("已关闭全局点击与休眠特效".into())
        }
    }

    pub fn preview_role(role_id: &str, duration_sec: f64) -> Result<String, String> {
        let c_role = CString::new(role_id).map_err(|e| e.to_string())?;
        let rc = unsafe { ap_macos_preview_role(c_role.as_ptr(), duration_sec) };
        if rc == 0 {
            Ok(format!("已在真实系统指针上临时激活「{}」动态帧 ({:.1} 秒后自动归位)", role_id, duration_sec))
        } else {
            Err("请先应用一款内置指针主题后再预览系统状态".into())
        }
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

    pub fn get_ota_patch(sprites: PathBuf) -> serde_json::Value {
        let state = app_state_dir();
        let (Ok(cs), Ok(cd)) = (
            CString::new(sprites.to_string_lossy().as_bytes()),
            CString::new(state.to_string_lossy().as_bytes()),
        ) else {
            return serde_json::json!({ "hasPatch": false });
        };
        take_c_json(unsafe { ap_macos_load_local_ota_patch_json(cs.as_ptr(), cd.as_ptr()) })
    }

    pub fn check_updates(cur_ver: &str, sprites: PathBuf) -> serde_json::Value {
        let state = app_state_dir();
        let (Ok(cv), Ok(cs), Ok(cd)) = (
            CString::new(cur_ver),
            CString::new(sprites.to_string_lossy().as_bytes()),
            CString::new(state.to_string_lossy().as_bytes()),
        ) else {
            return serde_json::json!({ "ok": false });
        };
        take_c_json(unsafe { ap_macos_check_for_updates_json(cv.as_ptr(), cs.as_ptr(), cd.as_ptr()) })
    }

    pub fn sync_ota(sprites: PathBuf) -> serde_json::Value {
        let state = app_state_dir();
        let (Ok(cs), Ok(cd)) = (
            CString::new(sprites.to_string_lossy().as_bytes()),
            CString::new(state.to_string_lossy().as_bytes()),
        ) else {
            return serde_json::json!({ "ok": false });
        };
        take_c_json(unsafe { ap_macos_sync_ota_themes_json(cs.as_ptr(), cd.as_ptr()) })
    }

    pub fn install_update(download_url: &str) -> serde_json::Value {
        let Ok(curl) = CString::new(download_url) else {
            return serde_json::json!({ "ok": false, "message": "无效更新链接" });
        };
        let mut buf = vec![0u8; 512];
        let rc = unsafe {
            ap_macos_install_app_update(curl.as_ptr(), buf.as_mut_ptr() as *mut c_char, buf.len() as c_int)
        };
        let msg = unsafe { CStr::from_ptr(buf.as_ptr() as *const c_char) }
            .to_string_lossy()
            .into_owned();
        serde_json::json!({ "ok": rc == 0, "message": msg })
    }
}

// ---------------------------------------------------------------------------
// Shared Non-macOS (Windows / Linux) OTA & Self-Update Helper
// ---------------------------------------------------------------------------
#[cfg(not(target_os = "macos"))]
mod net_updater {
    use super::*;
    use std::io::Read;
    use std::time::Duration;

    const OTA_PRIMARY: &str = "https://itssigi.github.io/PixCape";
    const OTA_FALLBACK: &str = "https://raw.githubusercontent.com/itsSIGI/PixCape/main";
    const GH_LATEST: &str = "https://api.github.com/repos/itsSIGI/PixCape/releases/latest";

    fn compare_semver(a: &str, b: &str) -> i32 {
        let pa: Vec<i32> = a.trim_start_matches(['v', 'V']).split('.').map(|s| s.parse().unwrap_or(0)).collect();
        let pb: Vec<i32> = b.trim_start_matches(['v', 'V']).split('.').map(|s| s.parse().unwrap_or(0)).collect();
        for i in 0..3 {
            let va = *pa.get(i).unwrap_or(&0);
            let vb = *pb.get(i).unwrap_or(&0);
            if va != vb {
                return if va > vb { 1 } else { -1 };
            }
        }
        0
    }

    fn http_get_bytes(url: &str, timeout_s: u64) -> Option<Vec<u8>> {
        let resp = ureq::get(url)
            .set("User-Agent", "PixCape-Desktop/0.2.0")
            .timeout(Duration::from_secs(timeout_s))
            .call()
            .ok()?;
        let mut buf = Vec::new();
        resp.into_reader().read_to_end(&mut buf).ok()?;
        Some(buf)
    }

    fn load_local_manifest(sprites: &PathBuf) -> Option<serde_json::Value> {
        let ota_m = app_state_dir().join("ota-sprites").join("manifest.json");
        if let Ok(txt) = fs::read_to_string(&ota_m) {
            if let Ok(v) = serde_json::from_str(&txt) {
                return Some(v);
            }
        }
        let txt = fs::read_to_string(sprites.join("manifest.json")).ok()?;
        serde_json::from_str(&txt).ok()
    }

    fn fetch_remote_manifest() -> Option<(String, serde_json::Value)> {
        for base in [OTA_PRIMARY, OTA_FALLBACK] {
            let url = format!("{}/sprites/manifest.json", base);
            if let Some(bytes) = http_get_bytes(&url, 8) {
                if let Ok(v) = serde_json::from_slice::<serde_json::Value>(&bytes) {
                    if v.get("mascots").and_then(|m| m.as_array()).is_some() {
                        return Some((base.to_string(), v));
                    }
                }
            }
        }
        None
    }

    fn diff_mascots(local: &Option<serde_json::Value>, remote: &serde_json::Value) -> Vec<String> {
        let mut lmap = std::collections::HashMap::new();
        if let Some(lm) = local {
            if let Some(arr) = lm.get("mascots").and_then(|x| x.as_array()) {
                for m in arr {
                    if let Some(id) = m.get("id").and_then(|x| x.as_str()) {
                        let sha = m.get("sha256").and_then(|x| x.as_str()).unwrap_or("legacy");
                        lmap.insert(id.to_string(), sha.to_string());
                    }
                }
            }
        }
        let mut out = Vec::new();
        if let Some(arr) = remote.get("mascots").and_then(|x| x.as_array()) {
            for rm in arr {
                if let Some(id) = rm.get("id").and_then(|x| x.as_str()) {
                    let rsha = rm.get("sha256").and_then(|x| x.as_str()).unwrap_or("");
                    match lmap.get(id) {
                        None => out.push(id.to_string()),
                        Some(lsha) if !rsha.is_empty() && lsha != rsha => out.push(id.to_string()),
                        _ => {}
                    }
                }
            }
        }
        out
    }

    pub fn check_updates(cur_ver: &str, sprites: PathBuf) -> serde_json::Value {
        let local_m = load_local_manifest(&sprites);
        let remote_pair = fetch_remote_manifest();
        let ota_changed = remote_pair
            .as_ref()
            .map(|(_, rm)| diff_mascots(&local_m, rm).len())
            .unwrap_or(0);
        let remote_total = remote_pair
            .as_ref()
            .and_then(|(_, rm)| rm.get("mascots").and_then(|x| x.as_array()).map(|a| a.len()))
            .unwrap_or(0);

        let mut latest_ver = cur_ver.to_string();
        let mut app_update = false;
        let mut dl_url = String::new();

        if let Some(bytes) = http_get_bytes(GH_LATEST, 8) {
            if let Ok(rel) = serde_json::from_slice::<serde_json::Value>(&bytes) {
                if let Some(tag) = rel.get("tag_name").and_then(|x| x.as_str()) {
                    latest_ver = tag.trim_start_matches(['v', 'V']).to_string();
                    if compare_semver(&latest_ver, cur_ver) > 0 {
                        if let Some(assets) = rel.get("assets").and_then(|x| x.as_array()) {
                            for a in assets {
                                let name = a.get("name").and_then(|x| x.as_str()).unwrap_or("");
                                let burl = a.get("browser_download_url").and_then(|x| x.as_str()).unwrap_or("");
                                if cfg!(target_os = "windows") && name.ends_with("-setup.exe") {
                                    dl_url = burl.to_string();
                                    app_update = true;
                                    break;
                                } else if cfg!(target_os = "linux") && name.ends_with(".AppImage") {
                                    dl_url = burl.to_string();
                                    app_update = true;
                                    break;
                                }
                            }
                        }
                    }
                }
            }
        }

        serde_json::json!({
            "ok": true,
            "currentVersion": cur_ver,
            "latestVersion": latest_ver,
            "appUpdateAvailable": app_update,
            "appDownloadUrl": dl_url,
            "otaUpdateAvailable": ota_changed > 0,
            "otaChangedCount": ota_changed,
            "remoteThemeCount": remote_total,
        })
    }

    pub fn sync_ota_windows_or_linux(sprites: PathBuf) -> serde_json::Value {
        let Some((base, remote_m)) = fetch_remote_manifest() else {
            return serde_json::json!({ "ok": false, "message": "连接云端主题源失败" });
        };
        let local_m = load_local_manifest(&sprites);
        let changed = diff_mascots(&local_m, &remote_m);
        if changed.is_empty() {
            return serde_json::json!({ "ok": true, "updatedCount": 0, "message": "当前云端主题库已是最新" });
        }
        let ota_dir = app_state_dir().join("ota-sprites");
        let _ = fs::create_dir_all(&ota_dir);
        if cfg!(target_os = "windows") {
            let win_ota = app_state_dir().join("ota-windows");
            for mid in &changed {
                let dst = win_ota.join(format!("PixCape-{}", mid));
                let _ = fs::create_dir_all(&dst);
                for fname in [
                    "normal.ani", "help.ani", "working.ani", "busy.ani", "precision.ani",
                    "text.ani", "handwriting.ani", "unavailable.ani", "vert.ani", "horz.ani",
                    "dgn1.ani", "dgn2.ani", "move.ani", "alternate.ani", "link.ani",
                ] {
                    let url = format!("{}/dist/windows/PixCape-{}/{}", base, mid, fname);
                    if let Some(b) = http_get_bytes(&url, 10) {
                        let _ = fs::write(dst.join(fname), b);
                    }
                }
            }
        }
        let _ = fs::write(ota_dir.join("manifest.json"), serde_json::to_string_pretty(&remote_m).unwrap_or_default());
        serde_json::json!({
            "ok": true,
            "updatedCount": changed.len(),
            "message": format!("已同步 {} 款云端主题，重新点击应用即可生效", changed.len()),
        })
    }

    pub fn install_update(download_url: &str) -> serde_json::Value {
        if !(download_url.starts_with("https://github.com/itsSIGI/PixCape/")
            || download_url.starts_with("https://objects.githubusercontent.com/"))
        {
            return serde_json::json!({ "ok": false, "message": "已拒绝非官方更新源地址" });
        }
        let Some(bytes) = http_get_bytes(download_url, 120) else {
            return serde_json::json!({ "ok": false, "message": "下载更新安装包失败" });
        };

        #[cfg(target_os = "windows")]
        {
            let tmp = std::env::temp_dir().join("PixCape-update-setup.exe");
            if fs::write(&tmp, bytes).is_ok() {
                let _ = std::process::Command::new(&tmp).arg("/S").spawn();
                std::process::exit(0);
            }
        }

        #[cfg(target_os = "linux")]
        {
            if let Ok(appimage_path) = std::env::var("APPIMAGE") {
                let tmp = format!("{}.new", appimage_path);
                if fs::write(&tmp, bytes).is_ok() {
                    let _ = std::process::Command::new("chmod").args(["+x", &tmp]).status();
                    let _ = fs::rename(&tmp, &appimage_path);
                    let _ = std::process::Command::new(&appimage_path).spawn();
                    std::process::exit(0);
                }
            }
        }

        serde_json::json!({ "ok": false, "message": "请前往 GitHub Releases 完成覆盖安装" })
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

    pub fn init_daemon(_app: &AppHandle) {}
    pub fn get_live_fx() -> bool { false }
    pub fn set_feel_stage_hover(_hovering: bool) {}
    pub fn set_live_fx(_enabled: bool) -> Result<String, String> {
        Err("Windows 实时点击粒子叠加层将在后续版本提供，当前 15 类动态 .ani 系统槽位已全局生效".into())
    }
    pub fn preview_role(_role_id: &str, _duration_sec: f64) -> Result<String, String> {
        Err("Windows 系统状态由前台窗口直接按需调用 .ani 动画槽位".into())
    }
    pub fn get_ota_patch(_sprites: PathBuf) -> serde_json::Value { serde_json::json!({ "hasPatch": false }) }
    pub fn check_updates(cur_ver: &str, sprites: PathBuf) -> serde_json::Value { net_updater::check_updates(cur_ver, sprites) }
    pub fn sync_ota(sprites: PathBuf) -> serde_json::Value { net_updater::sync_ota_windows_or_linux(sprites) }
    pub fn install_update(download_url: &str) -> serde_json::Value { net_updater::install_update(download_url) }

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
        let state_dir = app_state_dir();
        let ota_win = state_dir.join("ota-windows").join(format!("PixCape-{}", theme_id));
        let win_dist = if ota_win.join("normal.ani").exists() {
            ota_win
        } else {
            resolve_resource_dir(app, "dist/windows").join(format!("PixCape-{}", theme_id))
        };
        if !win_dist.exists() {
            return Err(format!("未找到 Windows 主题目录: {}", win_dist.display()));
        }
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

    pub fn init_daemon(_app: &AppHandle) {}
    pub fn get_live_fx() -> bool { false }
    pub fn set_feel_stage_hover(_hovering: bool) {}
    pub fn set_live_fx(_enabled: bool) -> Result<String, String> {
        Err("Linux X11/Wayland 由桌面混成器直接驱动 Xcursor 多帧动画槽位".into())
    }
    pub fn preview_role(_role_id: &str, _duration_sec: f64) -> Result<String, String> {
        Err("Linux Xcursor 状态由窗口混成器直接按需调用".into())
    }
    pub fn get_ota_patch(_sprites: PathBuf) -> serde_json::Value { serde_json::json!({ "hasPatch": false }) }
    pub fn check_updates(cur_ver: &str, sprites: PathBuf) -> serde_json::Value { net_updater::check_updates(cur_ver, sprites) }
    pub fn sync_ota(sprites: PathBuf) -> serde_json::Value { net_updater::sync_ota_windows_or_linux(sprites) }
    pub fn install_update(download_url: &str) -> serde_json::Value { net_updater::install_update(download_url) }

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
    let (active_theme, cursor_size, saved_fx) = read_saved_state();
    let live_fx_enabled = if cfg!(target_os = "macos") {
        platform::get_live_fx()
    } else {
        saved_fx
    };
    AppStatus {
        platform: std::env::consts::OS.to_string(),
        version: env!("CARGO_PKG_VERSION").to_string(),
        active_theme,
        cursor_size,
        live_fx_enabled,
        native_supported: true,
    }
}

#[tauri::command]
async fn get_ota_patch(app: AppHandle) -> serde_json::Value {
    let sprites = resolve_resource_dir(&app, "sprites");
    tauri::async_runtime::spawn_blocking(move || platform::get_ota_patch(sprites))
        .await
        .unwrap_or_else(|_| serde_json::json!({ "hasPatch": false }))
}

#[tauri::command]
async fn check_for_updates(app: AppHandle) -> serde_json::Value {
    let sprites = resolve_resource_dir(&app, "sprites");
    let ver = env!("CARGO_PKG_VERSION").to_string();
    tauri::async_runtime::spawn_blocking(move || platform::check_updates(&ver, sprites))
        .await
        .unwrap_or_else(|_| serde_json::json!({ "ok": false }))
}

#[tauri::command]
async fn sync_ota_themes(app: AppHandle) -> serde_json::Value {
    let sprites = resolve_resource_dir(&app, "sprites");
    tauri::async_runtime::spawn_blocking(move || platform::sync_ota(sprites))
        .await
        .unwrap_or_else(|_| serde_json::json!({ "ok": false }))
}

#[tauri::command]
async fn install_app_update(download_url: String) -> serde_json::Value {
    tauri::async_runtime::spawn_blocking(move || platform::install_update(&download_url))
        .await
        .unwrap_or_else(|_| serde_json::json!({ "ok": false }))
}

#[tauri::command]
fn apply_cursor_theme(app: AppHandle, theme_id: String, cursor_size: f64) -> ActionResponse {
    match platform::apply_theme(&app, &theme_id, cursor_size) {
        Ok(message) => ActionResponse {
            ok: true,
            message,
            active_theme: Some(theme_id),
            cursor_size,
            live_fx_enabled: platform::get_live_fx(),
        },
        Err(message) => ActionResponse {
            ok: false,
            message,
            active_theme: read_saved_state().0,
            cursor_size,
            live_fx_enabled: platform::get_live_fx(),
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
            live_fx_enabled: platform::get_live_fx(),
        },
        Err(message) => ActionResponse {
            ok: false,
            message,
            active_theme: read_saved_state().0,
            cursor_size,
            live_fx_enabled: platform::get_live_fx(),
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
            live_fx_enabled: platform::get_live_fx(),
        },
        Err(message) => ActionResponse {
            ok: false,
            message,
            active_theme: read_saved_state().0,
            cursor_size: 32.0,
            live_fx_enabled: platform::get_live_fx(),
        },
    }
}

#[tauri::command]
fn set_live_fx_enabled(enabled: bool) -> ActionResponse {
    let (active_theme, cursor_size, _) = read_saved_state();
    match platform::set_live_fx(enabled) {
        Ok(message) => ActionResponse {
            ok: true,
            message,
            active_theme,
            cursor_size,
            live_fx_enabled: platform::get_live_fx(),
        },
        Err(message) => ActionResponse {
            ok: false,
            message,
            active_theme,
            cursor_size,
            live_fx_enabled: platform::get_live_fx(),
        },
    }
}

#[tauri::command]
fn set_feel_stage_hover(hovering: bool) {
    platform::set_feel_stage_hover(hovering);
}

#[tauri::command]
fn preview_cursor_role(role_id: String, duration_sec: f64) -> ActionResponse {
    let (active_theme, cursor_size, _) = read_saved_state();
    match platform::preview_role(&role_id, duration_sec) {
        Ok(message) => ActionResponse {
            ok: true,
            message,
            active_theme,
            cursor_size,
            live_fx_enabled: platform::get_live_fx(),
        },
        Err(message) => ActionResponse {
            ok: false,
            message,
            active_theme,
            cursor_size,
            live_fx_enabled: platform::get_live_fx(),
        },
    }
}

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            platform::init_daemon(app.handle());

            let open_i = MenuItem::with_id(app, "open", "打开 PixCape 主界面", true, None::<&str>)?;
            let fx_i = MenuItem::with_id(app, "toggle_fx", "切换：全局点击爆点与 4 秒休眠特效", true, None::<&str>)?;
            let restore_i = MenuItem::with_id(app, "restore", "恢复系统原厂默认指针", true, None::<&str>)?;
            let sep1 = PredefinedMenuItem::separator(app)?;
            let clawd_i = MenuItem::with_id(app, "theme:clawd", "秒切：Clawd (Claude Code)", true, None::<&str>)?;
            let chiikawa_i = MenuItem::with_id(app, "theme:chiikawa", "秒切：吉伊 Chiikawa", true, None::<&str>)?;
            let loopy_i = MenuItem::with_id(app, "theme:loopy", "秒切：Loopy 赞萌露比", true, None::<&str>)?;
            let bearisbug_i = MenuItem::with_id(app, "theme:bearisbug", "秒切：小熊虫 BearisBug", true, None::<&str>)?;
            let qwen_i = MenuItem::with_id(app, "theme:qwen_capy", "秒切：千问卡皮巴拉", true, None::<&str>)?;
            let gemini_i = MenuItem::with_id(app, "theme:gemini", "秒切：Gemini 四原色星芒", true, None::<&str>)?;
            let sep2 = PredefinedMenuItem::separator(app)?;
            let quit_i = MenuItem::with_id(app, "quit", "退出 PixCape", true, None::<&str>)?;

            let menu = Menu::with_items(
                app,
                &[
                    &open_i,
                    &fx_i,
                    &restore_i,
                    &sep1,
                    &clawd_i,
                    &chiikawa_i,
                    &loopy_i,
                    &bearisbug_i,
                    &qwen_i,
                    &gemini_i,
                    &sep2,
                    &quit_i,
                ],
            )?;

            let mut tray_builder = TrayIconBuilder::new()
                .menu(&menu)
                .on_menu_event(|app, event| {
                    let id = event.id.as_ref();
                    if id == "open" {
                        if let Some(w) = app.get_webview_window("main") {
                            let _ = w.unminimize();
                            let _ = w.show();
                            let _ = w.set_focus();
                        }
                    } else if id == "toggle_fx" {
                        let next = !platform::get_live_fx();
                        let _ = platform::set_live_fx(next);
                    } else if id == "restore" {
                        let _ = platform::restore();
                    } else if let Some(tid) = id.strip_prefix("theme:") {
                        let (_, sz, _) = read_saved_state();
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
        .on_window_event(|window, event| {
            #[cfg(target_os = "macos")]
            if let tauri::WindowEvent::CloseRequested { api, .. } = event {
                platform::set_feel_hover(false);
                api.prevent_close();
                let _ = window.hide();
            }
            #[cfg(not(target_os = "macos"))]
            let _ = (window, event);
        })
        .invoke_handler(tauri::generate_handler![
            get_system_status,
            get_ota_patch,
            check_for_updates,
            sync_ota_themes,
            install_app_update,
            apply_cursor_theme,
            apply_custom_cursor,
            restore_default_cursors,
            set_live_fx_enabled,
            set_feel_stage_hover,
            preview_cursor_role
        ])
        .build(tauri::generate_context!())
        .expect("error while building PixCape Tauri application")
        .run(|app_handle, event| {
            #[cfg(target_os = "macos")]
            if let tauri::RunEvent::Reopen { .. } = event {
                // Unconditionally restore & focus `main` window on Dock click even when
                // `has_visible_windows` is true due to the transient click-spark overlay window!
                if let Some(w) = app_handle.get_webview_window("main") {
                    let _ = w.unminimize();
                    let _ = w.show();
                    let _ = w.set_focus();
                }
            }
            #[cfg(not(target_os = "macos"))]
            let _ = (app_handle, event);
        });
}
