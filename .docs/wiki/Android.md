# Android

FormCite for Android (since v0.19.0) runs the same engine and window inside a Kotlin shell, built the way FormPDF's is. Chaquopy (Python 3.13) runs `backend/` unchanged on `127.0.0.1` at a free port, and an Android WebView shows the window. It targets tablets, Samsung DeX, Chromebooks and phones, and needs Android 14 (API 34) or newer on `arm64-v8a`. It is **in testing**: v0.19.1 only fixed the build, and no run on a device is recorded for the release. `android/README.md` is the fuller description; read `android/HASHOUT_LOG.md` before changing anything here.

## Layout

| Path | What lives there |
|---|---|
| `android/app/src/main/java/ai/nodemode/formcite/MainActivity.kt` | The WebView, opening and sharing citation files, saving exports |
| `android/app/src/main/java/ai/nodemode/formcite/Engine.kt`, `FormciteApp.kt` | Starts Python once per process and owns the engine |
| `android/app/src/main/java/ai/nodemode/formcite/Files.kt` | File intake, and `Secrets`, the Android Keystore key that seals provider keys |
| `android/app/src/main/java/ai/nodemode/formcite/Termux.kt`, `EngineProvider.kt` | The family's shared Termux bridge and engine provider |
| `backend/formcite_android.py`, `backend/requirements_android.txt` | The engine's Android entry and packages |
| `setup/build_android`, `setup/android_wheels.py`, `setup/notices_android.py` | The build, the Android wheels (the style module `formcite_style` and pydantic-core for `aarch64-linux-android`), the APK's notices |
| `frontend/src/ui/android.ts`, `frontend/src/ui/termux.ts` | The window's form factor and the Termux Agents tab |

## How the APK is built

`setup/build_android [VERSION]` writes release-dist/formcite-VERSION-android-arm64.apk. It needs Java 17 or newer, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` target; it installs NDK 28.2 unless `NDK_HOME` names one. Since v0.19.1 the Chaquopy runtime is fetched from Maven Central or Google's mirror of it and checked against its pinned SHA-256. The APK is signed with the family's release key when the `FORMAI_ANDROID_*` variables are set, else with the debug key. The build is heavy, so on a shared build machine run it under that machine's lock with `flock`. For releases, formcompiler's experimental android extra builds the APK.

## What works and what does not

| On Android | Stays on the desktop |
|---|---|
| The library, Home, Items, Duplicates, Trash, Connections, Preferences, citation formatting | Terminal tabs inside FormCite |
| BibTeX (.bib), RIS (.ris) and CSL JSON (.json) files, and shared text, imported as they arrive | Installing agent programs |
| Providers and the Assistant | Cursor and Antigravity |
| Agents through Termux: Claude Code, Codex, OpenCode, Grok Build | The stdio MCP server for outside agents |

The engine's data lives in the app's private storage (files/FormCite), with the same folders as `~/FormCite` on a computer.

## Saving

Every export goes through `ACTION_CREATE_DOCUMENT`: Android's save sheet asks where to put the file (the device, an SD card or a cloud provider).

## Termux

The Termux Agents tab checks that Termux is installed, asks for Termux's Run commands permission with an Allow button, asks Termux which of `claude`, `codex`, `opencode` and `grok` it has, lists only those, and starts each in a new Termux session. Without `allow-external-apps=true` in Termux's properties it shows the setup steps. Ollama is reached by its address as a provider.

## Gotchas

- The window key goes only to pages from the engine's own address; an Android System WebView too old to run start-of-document scripts gets a message asking to update it.
- Other Form apps find the engine only when signed with the same key (`EngineProvider`).

## Related

[[Manual-Android]] · [[Architecture]] · [[Releasing]]
