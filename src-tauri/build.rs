fn main() {
    #[cfg(target_os = "macos")]
    {
        println!("cargo:rerun-if-changed=macos/cgs_cursor_bridge.h");
        println!("cargo:rerun-if-changed=macos/cgs_cursor_bridge.m");
        cc::Build::new()
            .file("macos/cgs_cursor_bridge.m")
            .flag("-fobjc-arc")
            .compile("cgs_cursor_bridge");
        println!("cargo:rustc-link-lib=framework=AppKit");
        println!("cargo:rustc-link-lib=framework=Cocoa");
        println!("cargo:rustc-link-lib=framework=Foundation");
        println!("cargo:rustc-link-lib=framework=CoreGraphics");
        println!("cargo:rustc-link-lib=framework=ImageIO");
    }

    tauri_build::build()
}
