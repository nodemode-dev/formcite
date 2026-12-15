//! The main window's frame, read from window-look.json before the window is built (see src-tauri/HASHOUT_LOG.md).

pub fn desktop() -> bool {
    if !cfg!(target_os = "linux") {
        return false;
    }
    let Some(folder) = crate::engine_start::data_folder(&|name: &str| std::env::var(name).ok(), std::env::home_dir().as_deref()) else {
        return false;
    };
    std::fs::read_to_string(folder.join("window-look.json"))
        .ok()
        .and_then(|text| serde_json::from_str::<serde_json::Value>(&text).ok())
        .and_then(|value| value.get("titlebar").and_then(|word| word.as_str()).map(|word| word == "desktop"))
        .unwrap_or(false)
}

pub fn decorated() -> bool {
    cfg!(target_os = "macos") || desktop()
}
