# Branching Model

How branches, pull requests and releases work in FormCite. One owner and a co-owner, so the process is light: main is the release branch, and every change reaches it through a pull request.

## The branches

```
main ────●──────────●──────────●──────── the release branch, tagged vX.Y.Z
          \        /  \        /  \
           fix/...     feat/...    compile_vX.Y.Z   (cut once per release, never moved)
```

| Branch | Role | Rules |
|---|---|---|
| `main` | Released work; every commit builds | Receives pull requests only. CI (`ci.yml`) must pass. |
| `feat/<area>-<slug>` | New capability | Branch from main, pull request back to main. |
| `fix/<area>-<slug>` | A fix (`fix/android-build-0.19.1`) | Branch from main, pull request back to main. |
| `docs/<slug>` | README, docs or wiki only | Branch from main, pull request back to main. |
| `compile_vX.Y.Z` | The release cut formcompiler builds | Cut from the release commit, pushed once, never moved. |

## Workflow

1. `git switch main && git pull`, then `git switch -c fix/<area>-<slug>`.
2. Commit in small steps: `type(area): summary`, no trailers, no emoji. nodemode-ai's own work has one author and committer, `nodemode-ai <mackin@nodemode.ai>`. A contributor, and any chat or agent working for one, commits under the contributor's own name and GitHub email; nobody re-authors, re-signs, squashes or rebases another person's commits.
3. Push and open a pull request into main.
4. Merge with a **merge commit**. Do not squash or rebase.
5. Delete the branch.

## Releasing and tags

A version ends with `chore(release): X.Y.Z`, which bumps every version site and adds the CHANGELOG section (see [[Releasing]] in the wiki). Then `compile_vX.Y.Z` is cut from that commit and pushed, and formcompiler builds the release. Tags read `vX.Y.Z`, always with dots (`v0.19.1`), on main only.

## Keeping branches healthy

- Merge main into your branch when it drifts; resolve conflicts on the branch.
- Branches live days, not weeks.
- History on main and on `compile_v*` is never rewritten once pushed.
