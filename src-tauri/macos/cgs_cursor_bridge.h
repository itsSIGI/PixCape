#ifndef CGS_CURSOR_BRIDGE_H
#define CGS_CURSOR_BRIDGE_H

#ifdef __cplusplus
extern "C" {
#endif

// Captures pristine Apple factory cursors once into backup_dir (no-op if already backed up).
// Returns 0 on success, non-zero on error.
int ap_macos_backup_factory_cursors(const char *backup_dir);

// Applies one of the built-in or custom themes from sprites_root/<theme_id>/ globally across macOS.
// target_pt_size: e.g. 32.0 (1x), 40.0 (1.25x), 48.0 (1.5x).
// Writes human-readable status or error message into out_msg (cap out_msg_len).
int ap_macos_apply_theme(
    const char *sprites_root,
    const char *theme_id,
    double target_pt_size,
    const char *state_dir,
    char *out_msg,
    int out_msg_len
);

// Applies a single custom PNG cursor strip (4 horizontal frames of 64x64) to a given state or Arrow+Pointer.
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

#ifdef __cplusplus
}
#endif

#endif
