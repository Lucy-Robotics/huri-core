# Changes that CI blocked

Cases where the required checks stopped a broken change before it was merged.

The failures caught by the tests are in
[regressions caught by tests](regressions.md); this page keeps the ones caught
by the other checks, packaging and lint.

## huri-modules #21: a package that could not be published

| | |
|---|---|
| Pull request | [huri-modules#21](https://github.com/Lucy-Robotics/huri-modules/pull/21), opened on 2026-11-10 at 18:20 UTC |
| Red run | [42877249404](https://github.com/Lucy-Robotics/huri-modules/actions/runs/42877249404), 2026-11-10 18:38 UTC, at `3b24f9cc4` |
| Failing job | `sdist + wheel of every package` |
| What was broken | the new `huri-events-lips` package had no README, so no `long_description`, and `twine check` refused its sdist and wheel |
| Fix | `0e908d1eb`, which adds the README |
| Merged | 2026-11-13 13:23 UTC, after the checks of its last commit had passed |

The pytest job of the same run failed too, for other reasons: see regressions
[1](regressions.md#1-two-curated-modules-could-no-longer-be-installed-together)
and [2](regressions.md#2-a-curated-module-published-outside-the-huri-namespace).

## huri-modules #83: a smaller case

An outside contributor's
[pull request](https://github.com/Lucy-Robotics/huri-modules/pull/83) failed
the lint job on 2026-11-22
([run 45007353736](https://github.com/Lucy-Robotics/huri-modules/actions/runs/45007353736)):
black would have reformatted a test file. The contributor pushed the formatting
12 minutes after the first commit, and it was merged the same day.
