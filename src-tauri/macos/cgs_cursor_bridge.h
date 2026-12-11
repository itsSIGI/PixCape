#ifndef CGS_CURSOR_BRIDGE_H
#define CGS_CURSOR_BRIDGE_H

#include <stdbool.h>

#ifdef __cplusplus
extern "C" {
#endif

// Captures pristine Apple factory cursors once into backup_dir (incrementally backs up any new IDs).
int ap_macos_backup_factory_cursors(const char *backup_dir);

// Applies one of the built-in or OTA-updated themes globally across macOS
// and refreshes the in-memory Live FX cache (click impulse, pixel sparks, 4s AFK sleep).
int ap_macos_apply_theme(
    const char *sprites_root,
    const char *theme_id,
    double target_pt_size,
    const char *state_dir,
    char *out_msg,
    int out_msg_len
);

// Applies a custom PNG cursor strip to Arrow + PointingHand.
int ap_macos_apply_custom_png_data_url(
    const char *theme_name,
    const char *png_base64,
    double hot_x_32,
    double hot_y_32,
    double target_pt_size,
    const char *state_dir,
    char *out_msg,
    int out_msg_len
);

// Restores pristine Apple factory cursors from state_dir/factory-backup immediately (<30ms).
int ap_macos_restore_defaults(
    const char *state_dir,
    char *out_msg,
    int out_msg_len
);

// Starts the zero-permission AppKit Live Interactive FX daemon.
void ap_macos_start_live_fx_daemon(
    const char *sprites_root,
    const char *state_dir
);

// Enables or disables global click sparks / click deformation / 4s idle sleep.
void ap_macos_set_live_fx_enabled(
    bool enabled,
    const char *state_dir
);

bool ap_macos_get_live_fx_enabled(void);

// Suppresses OS hardware cursor & global click/sleep Live FX while the user is inside the
// simulated `#feelStage` preview trackpad so the applied OS cursor never overlaps the preview sprite.
void ap_macos_set_feel_stage_hover(bool hovering);

// Temporarily previews any role on the real OS cursor for `duration_sec` seconds.
int ap_macos_preview_role(
    const char *role_id,
    double duration_sec
);

// Frees a heap-allocated UTF-8 string returned by the `*_json` functions below.
void ap_macos_free_str(char *s);

// Loads any previously downloaded local OTA theme pack overlay (<state_dir>/ota-sprites/)
// as a JSON string `{ hasPatch, manifest, frames2x }` for WebView startup hydration.
char *ap_macos_load_local_ota_patch_json(
    const char *sprites_root,
    const char *state_dir
);

// Checks both GitHub Pages OTA theme manifest and GitHub Releases latest client version.
// Returns a malloc'd UTF-8 JSON string.
char *ap_macos_check_for_updates_json(
    const char *current_version,
    const char *sprites_root,
    const char *state_dir
);

// Incrementally downloads new or redrawn cursor theme sprites from GitHub Pages into
// <state_dir>/ota-sprites/ without restarting or reinstalling the app. Returns malloc'd JSON.
char *ap_macos_sync_ota_themes_json(
    const char *sprites_root,
    const char *state_dir
);

// Downloads the latest macOS release (.app.tar.gz or .dmg), strips Gatekeeper quarantine,
// atomically replaces the current PixCape.app bundle, and relaunches automatically.
int ap_macos_install_app_update(
    const char *download_url,
    char *out_msg,
    int out_msg_len
);

#ifdef __cplusplus
}
#endif

#endif
