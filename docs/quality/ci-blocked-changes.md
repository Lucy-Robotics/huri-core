# Changes that CI blocked

Cases where the required checks stopped a broken change before it was merged.

## huri-modules #21: two new modules that could not be installed with the others

| | |
|---|---|
| Pull request | [huri-modules#21](https://github.com/Lucy-Robotics/huri-modules/pull/21), opened on 2026-11-10 at 18:20 UTC |
| Red run | [42877249404](https://github.com/Lucy-Robotics/huri-modules/actions/runs/42877249404), 2026-11-10 18:38 UTC, at `3b24f9cc4` |
| Failing jobs | `pytest (huri-core pinned)` and `sdist + wheel of every package` |
| What was broken | lips-sync pinned `transformers==4.46.3` while the other modules pin 4.51.3: `ConflictError: these modules cannot be installed together` |
| Without CI | `./install.sh` would have failed for anyone choosing lips-sync with RAG |
| Fix | `62d4d3b79`, the same evening. The next [run](https://github.com/Lucy-Robotics/huri-modules/actions/runs/42881129683) was still red, for a topic outside `huri.*`, fixed in `5c41db58e` |
| Green | 2026-11-12, at `a6a94ce80` |
| Merged | 2026-11-13 13:23 UTC, after the checks of its last commit had passed |

## huri-modules #83: a smaller case

An outside contributor's
[pull request](https://github.com/Lucy-Robotics/huri-modules/pull/83) failed
the lint job on 2026-11-22
([run 45007353736](https://github.com/Lucy-Robotics/huri-modules/actions/runs/45007353736)):
black would have reformatted a test file. The contributor pushed the formatting
12 minutes after the first commit, and it was merged the same day.
