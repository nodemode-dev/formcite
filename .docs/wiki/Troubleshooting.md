# Troubleshooting

Real failure modes, from the CHANGELOG, `docs/` and the HASHOUT logs, each with its fix.

| Symptom | Cause | Fix |
|---|---|---|
| Copy Citation or a format command says "The citation style engine is not installed" | No `formcite_style` wheel was found and Rust was not available at install | `./formcite install` again with a prebuilt wheel in reach, or `setup/build_style --from-source` with Rust installed; see [[Citation-Styles]] |
| A lookup says the network or the service is off | The master switch or that service's switch is off, or `FORMCITE_OFFLINE=1` | Preferences, Network, Allow network lookups, and the service's own switch |
| The window says the engine is not reachable | The engine is not running, or another engine holds the data folder's lock | Start `./formcite`; one engine per data folder |
| The window will not load from a plain address | The window needs its one-time launch code to get its key | Open the address `./formcite` printed, with the code on the end |
| An app or agent gets no answer from the cite service or `/mcp` | No approved token | Approve its request under Connections (or `./formcite cli service requests`) |
| An agent cannot add items | `./formcite mcp` without `--allow-write` lists only read-only tools | Register with `./formcite agents install --allow-write`; every change is still asked about in the window |
| A dropped PDF is not added | No identifier was found in it, or the lookup was refused | Add by identifier instead; see `docs/IDENTIFY_PDF.md` |
| Imported entries vanish from Items | They have no title and wait in Needs a title | Open Needs a title under Trash and give each a title |
| A stored PDF opens in the system viewer, not FormPDF | FormPDF is not found, the file is linked rather than stored, or FormPDF's launch failed | Install FormPDF or set `FORMCITE_FORMPDF_APP`; the open answer says why |
| The style module fails to load on macOS with "mis-aligned LINKEDIT string pool" | A stripped release build | Fixed since v0.15.0: the release build is not stripped |
| The Windows installer stopped with a file-in-use error (before v0.18.0) | A running engine held its files | Update; the installer now stops the engine first |
| The Linux AppImage stopped at start on Wayland (before v0.18.0) | Its own libwayland was older than the system's Mesa needs | Update; `FORMCITE_BUNDLED_WAYLAND=1` keeps the bundled libraries |
| The Android build stopped fetching Chaquopy's runtime (v0.19.0) | The first source was busy | Fixed in v0.19.1: Google's mirror is tried, checked against a pinned SHA-256 |

## Related

[[Getting-Started]] · [[Development-Workflow]] · [[Android]]
