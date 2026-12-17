# Getting Started

## Download the app

formcompiler builds every FormCite release (since v0.15.0) and publishes it on FormCite's releases page.

| Your computer | File |
|---|---|
| Mac (Apple silicon or Intel) | `formcite-X.Y.Z-macos-arm64.dmg` or `formcite-X.Y.Z-macos-x64.dmg` |
| Windows PC (64-bit) | `formcite-X.Y.Z-windows-x64-setup.exe`, or the `.msi` for IT teams |
| Linux PC (64-bit) | `formcite-X.Y.Z-linux-x64.AppImage`, `.deb` or `.rpm` |
| Android (since v0.19.0) | `formcite-X.Y.Z-android-arm64.apk`, when the release carries one: Android 14 or later, arm64. In testing; see [[Android]] and [[Manual-Android]] |

The desktop builds need macOS 10.13 or newer, Windows 10 or newer, or a Linux with glibc 2.35 or newer.

## Requirements for running from source

Python 3.12 or later and Node 22. Rust is needed only when no prebuilt citation style module is found for your platform; the desktop shell also needs Rust and the Tauri 2 system packages.

## Install and run

| System | Install | Run |
|---|---|---|
| macOS, Linux | `./formcite install` (or `./formcite_oc_install`) | `./formcite` |
| Windows | `formcite.bat install` | `formcite.bat` |

`./formcite` starts the engine on 127.0.0.1:8330 and the window on http://localhost:5330, and prints the window's address with a one-time launch code; open that address. Other verbs:

```bash
./formcite serve            # the engine alone (also ./formcite backend)
./formcite frontend         # the window's Vite server alone
./formcite build            # build the window into frontend/dist
./formcite cli --help       # the library from the command line, no engine needed
./formcite mcp              # the MCP server on stdio (read-only unless --allow-write)
./formcite agents install --dry-run
./formcite clean
```

The install puts in a prebuilt citation style module when it finds one (in the dist folder that a build of `native/formcite-style` writes, a wheels folder, or the folder `FORMCITE_STYLE_WHEELS` names); otherwise it builds it from source with Rust (`setup/build_style`). With neither, everything works except formatting a citation, which is refused with a message until you run `setup/build_style --from-source`. See [[Citation-Styles]].

## Desktop app from source

```bash
./formcite install-desktop  # once: the desktop build tools
./formcite desktop dev      # the desktop window over a dev engine
./build_app                 # the whole build on macOS or Linux; build_app.bat on Windows
```

[[Desktop]] covers the shell and the frozen engine.

## Android from source

`setup/build_android [VERSION]` on Linux or macOS; see [[Android]].

## Tests

`cd backend && python -m pytest -q tests -p no:cacheprovider` runs the MCP standard checks, as CI does. The style regression set runs with `python -m app.style.regression.run` from `backend/` once the style module is installed.

Next: [[Architecture]], or [[User-Manual]] to learn the window.
