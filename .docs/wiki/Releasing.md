# Releasing

formcompiler (the nodemode-dev/formcompiler repository, its formai-build workflow) builds and publishes FormCite; this repository never uploads a release itself. `packaging/README.md` holds FormCite's registry entry for formcompiler, carried over by hand.

## The version sites

Versions are `vX.Y.Z` with dots. The last release commit, `chore(release): 0.19.1 (0.19.1)` (`git show --stat 12512e3`), touched exactly these, each by its own edit:

- `CHANGELOG.md` (the new section) and `README.md` (the version badge and the Live status badge)
- `backend/app/__init__.py`
- `backend/requirements_android.txt` (the pinned `formcite_style` wheel version)
- `frontend/package.json` and `frontend/package-lock.json` (two fields)
- `frontend/src/version.ts`
- `native/formcite-style/Cargo.toml`, `native/formcite-style/Cargo.lock` and `native/formcite-style/pyproject.toml`
- `src-tauri/Cargo.toml`, `src-tauri/Cargo.lock` and `src-tauri/tauri.conf.json`
- the "Current build version" line of `backend/HASHOUT_LOG.md`, `setup/HASHOUT_LOG.md` and `src-tauri/HASHOUT_LOG.md`

`frontend/HASHOUT_LOG.md` still reads v0.15.0 and `android/HASHOUT_LOG.md` names v0.19.0; neither was part of the last release commits.

## Steps

1. Do the version's work on a branch (`feat/...` or `fix/...`), with a CHANGELOG section written for the person using FormCite.
2. End with `chore(release): X.Y.Z`, bumping every site above.
3. Open a pull request into main and merge it with a merge commit, never squashed (the owner's fpush flow). CI must be green.
4. Cut `compile_vX.Y.Z` from the release commit and push it; formcompiler builds macOS, Windows and Linux bundles from it, and its experimental android extra builds the APK with `setup/build_android`.
5. Publish the release. Tags read `vX.Y.Z` with dots (the latest is `v0.19.1`).

## What a release carries

The installers listed on [[Getting-Started]], SHA256SUMS.txt, form-app.json (the card FormPortal reads) and formcite-skills-vX.Y.Z.zip (the optional skill pack).

Related: [[Development-Workflow]] · `.docs/BRANCHING.md`
