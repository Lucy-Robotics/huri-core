# Regressions caught by tests

Each entry is a change that broke something HuRI already guaranteed, stopped by
a test before it reached `dev`. Only test failures count here: a lint, type
check or packaging failure does not, and neither does a test that was itself
wrong.

## How an entry gets here

When a pytest job goes red on a pull request, or a reviewer's local test run
fails on it, because the code broke, not the test, the reviewer adds an entry
in the same week: the date, the pull request, the run, the test, what broke
and the fix. A red run fixed by changing the test is not an entry.

## 1. Two curated modules could no longer be installed together

| | |
|---|---|
| When | 2026-11-10 18:38 UTC, fixed 23 minutes later |
| Pull request | huri-modules [#21](https://github.com/Lucy-Robotics/huri-modules/pull/21) (`mvr/add-think-lips`), adding the lips-sync and think modules |
| Caught by | `tests/test_module_requirements.py::test_every_curated_module_installs_together_on_each_variant[cpu]`, `[nvidia]`, `[amd]` (moved to `tests/tooling/test_module_requirements.py`) |
| Run | [42877249404](https://github.com/Lucy-Robotics/huri-modules/actions/runs/42877249404), `ConflictError: these modules cannot be installed together` |
| What broke | lips-sync pinned `transformers==4.46.3` on CPU, while the emotion (emo), motion (mov) and CosyVoice TTS modules pin 4.51.3 there. The guarantee that every curated module installs in one environment, on each hardware variant, was broken: `./install.sh` with lips-sync and any of those three on CPU would have failed to resolve. |
| Fix | commit `62d4d3b79` "fix: lips-sync's pins match the other modules', and the new modules are in the metapackage": lips-sync's requirement files (`transformers` 4.46.3 → 4.51.3), plus the new modules added to the metapackage |

## 2. A curated module published outside the `huri.*` namespace

| | |
|---|---|
| When | 2026-11-10 19:01 UTC, fixed 2026-11-12 |
| Pull request | huri-modules [#21](https://github.com/Lucy-Robotics/huri-modules/pull/21) |
| Caught by | `tests/test_curated_plugins.py::test_curated_module_topics_are_namespaced` (`AssertionError: lips`) and `::test_curated_event_topics_are_namespaced` (moved to `tests/contract/test_curated_plugins.py`) |
| Run | [42881129683](https://github.com/Lucy-Robotics/huri-modules/actions/runs/42881129683) |
| What broke | the lips module sent `lips.face`, an event from a separate package. huri-core reserves `huri.*` for the events of huri-events, and every curated topic must live there, so that a client can rely on one package for the wire formats. |
| Fix | commit `5c41db58e`: the topic became `huri.lips.face` and the event moved into `huri_events.face`. Green at `a6a94ce80` on 2026-11-12, merged on 2026-11-13. |

## 3. A version bump broke the metapackage pins

| | |
|---|---|
| When | 2026-11-13 13:45 UTC, fixed 9 minutes later |
| Pull request | huri-modules [#53](https://github.com/Lucy-Robotics/huri-modules/pull/53), from an outside contributor |
| Caught by | `tests/test_metapackage.py` (moved to `tests/tooling/test_metapackage.py`), run by the reviewer on a merge with `dev`: CI had not run yet, because a first-time contributor's fork waits for approval |
| Run | local; the failure is quoted in the [review](https://github.com/Lucy-Robotics/huri-modules/pull/53#pullrequestreview-5892055803) |
| What broke | the pull request bumped `huri-module-rag` to 0.2.2, while `meta/pyproject.toml` pins `huri-module-rag==0.2.1`. The metapackage would have pinned a version the repository no longer builds. |
| Fix | commit "fix(rag): keep unreleased package version": the bump reverted, as 0.2.1 was not released yet. [CI green](https://github.com/Lucy-Robotics/huri-modules/actions/runs/43437837562), merged the same day. |

Cases 1 and 2 come from adding a module, not from changing an existing one:
the tests that caught them guard rules that hold for every module, and the new
module broke them.
