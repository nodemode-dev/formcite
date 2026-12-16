# android HASHOUT_LOG

Living log for the Android shell, _v0.19.0. The Kotlin carries no comments; the reasons live here, anchored by file and symbol.

## Org navi map

```
settings.gradle.kts, build.gradle.kts   one app module; AGP 8.13.2, Kotlin 2.2.21, Chaquopy 17.2.0
app/build.gradle.kts                    version from src-tauri/tauri.conf.json or -PformciteVersion, arm64-v8a, minSdk 34, signing, chaquopy block
app/src/main/AndroidManifest.xml        one activity, citation-file VIEW and SEND filters, EngineProvider, loopback-only cleartext
app/src/main/java/ai/nodemode/formcite/ FormciteApp (owns Engine), Engine, MainActivity (WebView, bridge), Files and Secrets, Termux, EngineProvider
staged/                                 written by setup/build_android, never committed: python sources, wheels, venv, site
```

## 1. FormPDF's frame, FormCite's names · _v0.19.0, logged 2026-12-15 (the whole folder)

kind: feat · logged: v0.19.0 · 2026-12-15

Contract C5 group A: the Kotlin activity, Chaquopy and the WebView are FormPDF's, with FormCite's package, engine entry and file types. FormCite has no print and no PDF of its own to open, so the print adapter and the FileProvider are left out; exports reach the save sheet through `saveText`, which writes the text to `files/FormCite/Exports` and copies it to the place the person picks, then deletes the copy. FormCite runs no separate program, so `jniLibs` stays empty and `useLegacyPackaging` stays false.

## 2. The window is staged as a package · _v0.19.0 (setup/build_android step 3; backend/formcite_android.py _environment)

Chaquopy extracts the data files of a package when it is imported, and Starlette's StaticFiles needs a real folder. The built window goes into `formcite_res/frontend_dist` with an empty `__init__.py`, `extractPackages("app", "formcite_res")` keeps both on disk, and the entry imports `formcite_res` to find the folder. The notices, LICENSE and NOTICE.md sit beside it.

## 3. The style engine is built here, not fetched · _v0.19.0 (setup/android_wheels.py LOCAL, build)

`formcite_style` is FormCite's own pyo3 module, so no index has it. The wheel script builds it from `native/formcite-style` with the same maturin and NDK clang as pydantic-core, as an abi3 module (its Cargo.toml asks for `abi3-py310`, so the pyo3 config file says `abi3=true` and the `.abi3.so` name stays, which Python 3.13 on Android loads). Its version must equal the pin in `backend/requirements_android.txt`, or the script stops. When the module cannot load, the engine's existing `available()` answer says citation formatting is off, as on a computer without it.

## 4. Engine: once per process, and the provider is cleared when it is not serving · _v0.19.0 (Engine.whenReady, watch, stop)

`Python.start` and the engine's imports take seconds, so they run on one worker thread. The address and window key are published through `EngineProvider` only after the engine serves; `EngineProvider.clear()` runs when the start fails, when the watch thread sees the server thread end, and on `stop()` (the activity finishing for good), as the shared CHANGES.md asks.

## 5. Provider keys are sealed with a Keystore key · _v0.19.0 (Files.kt Secrets; providers.use_secrets_key)

Android has no keychain FormCite can use from Python. A 32-byte data key is made once, wrapped with an AES-GCM key held in the Android Keystore (`formcite-provider-keys`), and kept wrapped in `files/FormCite/provider-keys.wrapped`. The app unwraps it at each start and hands it to the engine, which seals the provider keys with it into `provider-keys.sealed` (mode 0600). The keys survive restarts and are never kept only in memory. A new data key is made only when no wrapped file exists; if the file exists and the Keystore key is gone or cannot open it, `Secrets.key` throws, the engine start fails with that plain message, and nothing is overwritten.

## 6. Shared files are imported as they arrive · _v0.19.0 (MainActivity.take; Files.bringIn, bringText; frontend ui/android.ts)

A file shared or opened from another app is copied into `files/FormCite/Inbox` with its own name (a missing ending is taken from its MIME type, else `.txt`, which the engine sniffs), and shared text becomes `Shared.txt`. The paths go to `window.__formciteOpen`, which imports each through `POST /api/library/import` with the path, so the engine picks the format by ending or by its first bytes. Only `content:` URIs are taken (the VIEW filter lists no `file:` scheme, and `bringIn` checks again), and the copy stops at 20 MB, so a larger file is refused without being read whole.

## 8. The Window menu on Android · _v0.19.0 (frontend ui/menus.ts MENUS Window; MainActivity.Bridge.immersive)

Minimize, Zoom and Close are Tauri's and mean nothing in an Android activity, so the Window menu there holds Enter Full Screen (the system bars hidden, shown again by a swipe) and Agent Dock, and the menu itself always shows.

## 7. Termux and EngineProvider are the family's files · _v0.19.0 (Termux.kt, EngineProvider.kt)

Both are copied from `/home/claude/sprint/shared/` unchanged except the package line, in their reviewed versions: no custom permission in the manifest, the provider answers only callers signed with the same key, and `Termux.probe` always calls back on the main thread.

## 9. The Chaquopy runtime has a second source and a pinned hash · _v0.19.1 (setup/android_wheels.py TARGET_URLS, target, runtime)

In the first suite release run, 37 Android builds fetched the same Chaquopy runtime zip from Maven Central at once, and Maven Central answered 429 Too Many Requests, so FormCite's APK was not built. `target()` now tries Maven Central and then Google's mirror of it, which serves the identical file, and refuses either copy unless its SHA-256 matches the one pinned for Chaquopy's Python 3.13.16-0.
