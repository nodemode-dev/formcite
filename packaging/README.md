# packaging

Proposals for formcompiler, the family's release builder. Nothing in this repository reads these files: they are here for the owner to carry over to `nodemode-dev/formcompiler` by hand.

| File | Goes to | What it is |
| --- | --- | --- |
| `formcompiler/apps/formcite.json` | `apps/formcite.json` in formcompiler | FormCite's registry entry, in the shape `docs/REGISTRY.md` in formcompiler describes, checked with its `scripts/registry.py check`. |

formcompiler needs no change of its own for FormCite's native style module. In contract mode it runs `./formcite install`, `./formcite install-desktop` and `./formcite desktop build`, and the freeze step inside the last one builds the style wheel with `maturin build --release --locked`, runs the style regression set against it and stops the build unless all twelve cases pass. See `docs/STYLE_ENGINE_BUILD.md`.
