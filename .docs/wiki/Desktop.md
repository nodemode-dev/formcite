# Desktop

The desktop app is a Tauri 2 shell around the same window, with the engine frozen by PyInstaller and started by the shell. formcompiler builds and releases it for macOS (arm64 and x64), Windows (x64, setup exe and MSI) and Linux (x64 AppImage, deb, rpm).

## Layout

| Path | What lives there |
|---|---|
| `src-tauri/src/main.rs` | Entry: engine start, key read, main window, commands |
| `src-tauri/src/engine_start.rs`, `src-tauri/src/packaged.rs` | Starting the frozen engine with a launch code, its start failures and log path; finding a packaged engine folder |
| `src-tauri/src/reveal.rs`, `src-tauri/src/window_state.rs` | Splash timing and showing the window; saving and restoring its place |
| `src-tauri/src/titlebar.rs` | FormCite's own titlebar on Windows and Linux, and the desktop's titlebar setting on Linux |
| `src-tauri/src/traffic_lights.rs`, `src-tauri/src/text_edit.rs` | macOS window buttons and edit actions |
| `src-tauri/src/ui_scale.rs` | Interface size, applied before the window first shows |
| `src-tauri/src/desktop_entry.rs` | The Linux AppImage's applications menu entry |
| `src-tauri/src/system_wayland.rs` | The AppImage on Wayland uses the system's libraries |
| `src-tauri/src/win_job.rs` | On Windows, a job object ends the engine with the app |
| `src-tauri/tauri.conf.json`, `src-tauri/tauri.macos.conf.json` | App config; on macOS the engine ships as a folder resource |
| `setup/freeze_backend`, `setup/desktop_build`, `setup/desktop_dev`, `setup/install_desktop` | Freezing and building |

## Building

```bash
./formcite install-desktop   # once
./formcite desktop dev       # the shell over a dev engine
./formcite freeze            # the frozen engine
./formcite desktop build     # the bundle
./build_app                  # everything, start to finish, on macOS or Linux; log in build_app.log
```

On Windows run `build_app.bat`. The freeze step also builds the style wheel (see `packaging/README.md`).

## Menus and the titlebar

On macOS the menus are only in the system menu bar (the Menus in Window option is gone since v0.19.0). On Windows and Linux FormCite draws its own titlebar with the menus, minimize, maximize and close, and resize edges on every side. On Linux, **View, Use the Desktop's Titlebar** (also Preferences, Titlebar) gives the window the desktop's titlebar with the menus in a row under it. The titlebar is in testing.

## Opening files

Stored PDFs open in FormPDF when it is installed (`FORMCITE_FORMPDF_APP`, or FormPDF.app in Applications on macOS), else in the system viewer; see `docs/WINDOW.md`, Opening attachments.

Related: [[Architecture]] · [[Releasing]] · [[Troubleshooting]]
