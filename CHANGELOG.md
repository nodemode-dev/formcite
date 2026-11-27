# Changelog

## 0.2.0

The first scaffold. The engine and the window start and talk to each other; there is no library yet.

### New
- `./formcite_oc_install` installs the engine and the window, and `./formcite` starts both.
- `./formcite serve` starts the engine alone, with no window.
- The window opens on an empty library with three panes and a line that says whether the engine answers.
- The engine listens on this computer only, at `127.0.0.1:8330`, and answers a health check at `/api/health`.
- Only the app's own window can change anything: `./formcite` gives it a one-time launch code, which it trades for its key.

### Known issues
- The desktop app in `src-tauri/` has not been compiled and cannot be bundled until the app has its icon set.
- The desktop app's start-up is not connected to the engine yet.

## 0.1.0

- The repository's first commit: the licence, the notice and a short README.
