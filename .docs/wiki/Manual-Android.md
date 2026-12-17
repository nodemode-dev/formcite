# Manual: FormCite on Android

FormCite for Android runs the same window and engine as the desktop app on tablets, Samsung DeX, Chromebooks and phones. It needs Android 14 or later on a 64-bit Arm device. **It is in testing**: it has not yet been checked on a real device for a release, so tell the maintainers what does and does not work.

## Install

1. Download `formcite-X.Y.Z-android-arm64.apk` from the FormCite release, when the release carries one.
2. Open it on the device and allow the install when Android asks.
3. Open FormCite.

## The layout follows the device

| Device | Layout |
|---|---|
| A wide window (at least 1024dp) with a mouse or touchpad | The desktop layout |
| A tablet (at least 600dp) | Touch-sized controls |
| A phone | One column |

The whole menu row (FormCite, File, Edit, View, Library, Window, Help) stays on every size and scrolls sideways when narrow. The Window menu has **Enter Full Screen** and **Agent Dock**.

## Bring references in

- Open a citation file from Files, Drive, a mail attachment or any app: FormCite is offered for BibTeX (.bib), RIS (.ris) and CSL JSON (.json).
- **Share** such a file, or plain text holding BibTeX, RIS or CSL JSON, to FormCite.
- Each one is imported into the library as it arrives.
- **Add by identifier** works as on a computer, when the network is allowed.

## Saving files

**Export** goes through Android's save sheet (`ACTION_CREATE_DOCUMENT`): you pick where the file goes, on the device, an SD card or a cloud provider.

## Agents and the Assistant

The agent dock has two tabs on Android:

- **Assistant**: the language model provider you chose in Preferences, Providers runs FormCite's own commands.
- **Termux Agents**: Claude Code, Codex, OpenCode and Grok Build run inside Termux.
  1. Install Termux.
  2. Choose **Allow** when FormCite asks for Termux's Run commands permission.
  3. Set `allow-external-apps=true` in Termux's properties file.
  4. **Check Again**; the tab lists only the agents Termux has, each starting in a new Termux session.

Ollama is reached by its address as a provider.

## What stays on the computer

Terminal tabs inside FormCite, installing agent programs, Cursor, Antigravity and the stdio MCP server for outside agents.

Related: [[User-Manual]] · [[Android]]
