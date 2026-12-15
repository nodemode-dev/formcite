# FormCite for Android

FormCite on Android tablets, Samsung DeX, Chromebooks and other large-screen Android devices, and on phones. It is the same window and the same engine as the desktop app, so the library, import and export, duplicates, citation formatting in any CSL style and lookups by identifier work the same way.

## How it works

| Part | What it is |
| --- | --- |
| Engine | `backend/` unchanged, run inside the app by Chaquopy (Python 3.13). `backend/formcite_android.py` starts it on `127.0.0.1` at a free port, in a thread of the app's own process. |
| Style engine | FormCite's own Rust module `formcite_style` (Hayagriva), built for `aarch64-linux-android` by `setup/android_wheels.py`, with pydantic-core. |
| Window | `frontend/dist`, staged as the package `formcite_res` and served by the engine, shown in an Android WebView. |
| Window key | The engine hands its key to the app, which gives it only to pages from the engine's own address (a document-start script limited to that origin). Other apps on the device cannot use the engine without it. |
| Shell | `app/src/main/java/ai/nodemode/formcite/`: `MainActivity` (the WebView, opening and sharing citation files, saving exports), `Engine` (starts Python once per process), `Files` (with `Secrets`, the Android Keystore key that seals provider keys), `Termux` and `EngineProvider` (the family's shared files). |

The engine's data lives in the app's private storage (`files/FormCite`), with the same folders as `~/FormCite` on a computer.

## What Android adds

- Open a citation file from Files, Drive, a mail attachment or any app: FormCite is offered for BibTeX (`.bib`), RIS (`.ris`) and CSL JSON (`.json`), and Share to FormCite works for those files and for shared text, which the engine reads as BibTeX, RIS or CSL JSON. Each one is imported into the library as it arrives.
- Export goes through Android's own save sheet, so a file can go to the device, an SD card or any cloud provider the device has.
- The window knows its form factor: before its first script runs, the app sets `window.__FORM_PLATFORM__ = {os: "android", form}`, where form is `desktop` (at least 1024 dp wide with a mouse or touchpad), `tablet` (at least 600 dp) or `phone`, and fires `form-platform` when that changes. Tablet gets touch-sized controls and phone gets one column; every form factor keeps the whole menu row, scrolling sideways when narrow.
- The agent dock has two tabs: Assistant (a language model provider of your choice runs FormCite's own commands) and Termux Agents.
- Other Form apps signed with the same key find the engine through `EngineProvider` (`content://ai.nodemode.formcite.engine/engine`).

## Agents through Termux

Claude Code, Codex, OpenCode and Grok Build run on the device inside [Termux](https://termux.dev). The Termux Agents tab checks that Termux is installed, asks for Termux's Run commands permission with an Allow button, asks Termux which of `claude`, `codex`, `opencode` and `grok` it has and lists only those, each starting in a new Termux session, and when Termux does not answer shows the line that turns on `allow-external-apps=true` in `~/.termux/termux.properties`. Ollama is reached by its address as a provider, on another computer or in Termux. Cursor and Antigravity have no Android build and never appear.

## What stays on the desktop

Terminal tabs inside FormCite, installing agent programs, Cursor, Antigravity and the stdio MCP server for outside agents need programs Android does not have.

## Build

```bash
setup/build_android 0.19.0
```

It needs Java 17 or newer, the Android SDK (`ANDROID_SDK_ROOT`), Node 22, Python 3.13 as `python3.13` and Rust with the `aarch64-linux-android` target; it installs NDK 28.2 unless `NDK_HOME` names one. The result is `release-dist/formcite-<version>-android-arm64.apk`, signed with the family's release key when `FORMAI_ANDROID_KEYSTORE` (a path), `FORMAI_ANDROID_KEYSTORE_PASSWORD`, `FORMAI_ANDROID_KEY_ALIAS` and `FORMAI_ANDROID_KEY_PASSWORD` are set, and with Android's debug key otherwise. `FORMCITE_ANDROID_*` and `FORMPDF_ANDROID_*` names work as fallbacks.

## Requirements

- Android 14 (API 34) or newer, 64-bit Arm (`arm64-v8a`).
- Android System WebView recent enough to run start-of-document scripts. An older one gets a message asking to update it.
