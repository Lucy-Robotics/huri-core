# External contributions: two complete records

Each contribution below went the full way: an issue, a contributor from
outside the team who claims it, a pull request, a review that asks for a
change, the change, the approval and the merge. The links are the record; the
dates are UTC. Every other merged pull request from outside the team is listed
in [CONTRIBUTORS.md](../../CONTRIBUTORS.md).

## 1. huri-core #172: a malformed frame no longer ends the session

| Step | When | Who | Record |
|---|---|---|---|
| Issue opened, labelled `bug`, `good first issue` | 2026-11-13 15:38 | Popochounet | [huri-core#171](https://github.com/Lucy-Robotics/huri-core/issues/171) |
| Claimed, with the planned fix | 2026-11-15 13:29 | kushaldave002 | [comment](https://github.com/Lucy-Robotics/huri-core/issues/171) |
| Pull request opened from a fork | 2026-11-15 13:49 | kushaldave002 | [huri-core#172](https://github.com/Lucy-Robotics/huri-core/pull/172) |
| Review: changes requested (log `%r` so the error type shows) | 2026-11-19 10:54 | Popochounet | [review](https://github.com/Lucy-Robotics/huri-core/pull/172) |
| Change pushed, with a test that fails on the old log format | 2026-11-19 16:53 | kushaldave002 | commit "fix(server): include malformed frame exception type" |
| Approved | 2026-11-21 14:41 | Popochounet | [review](https://github.com/Lucy-Robotics/huri-core/pull/172) |
| Merged into `dev`, issue closed | 2026-11-21 14:41 | Popochounet | [huri-core#172](https://github.com/Lucy-Robotics/huri-core/pull/172) |
| Released | 2026-11-21 | | [huri-core 0.5.0](https://github.com/Lucy-Robotics/huri-core/releases/tag/0.5.0) |

**What it changed:** the server caught only a disconnect around each frame,
so a client sending a frame without `topic`, with bad JSON or a bad binary
header lost its whole session. The server now drops that frame, logs one
warning naming the error and the client, and goes on. A test checks that an
error in `publish` still ends the session, so the catch is not too wide.

**Handling:** first review 4 days after the pull request (within the 7 days
of CONTRIBUTING.md), merged 6 days after.

## 2. huri-modules #53: RAG imports the Qdrant client lazily

| Step | When | Who | Record |
|---|---|---|---|
| Issue opened, labelled `refactor`, `good first issue` | 2026-11-12 14:49 | Popochounet | [huri-modules#40](https://github.com/Lucy-Robotics/huri-modules/issues/40) |
| Pull request opened from a fork | 2026-11-13 11:29 | Rohitsakhalkar | [huri-modules#53](https://github.com/Lucy-Robotics/huri-modules/pull/53) |
| Review: changes requested (revert the version bump, which broke `tests/test_metapackage.py`) | 2026-11-13 13:45 | Popochounet | [review](https://github.com/Lucy-Robotics/huri-modules/pull/53) |
| Change pushed | 2026-11-13 13:54 | Rohitsakhalkar | commit "fix(rag): keep unreleased package version" |
| Approved | 2026-11-13 14:05 | Popochounet | [review](https://github.com/Lucy-Robotics/huri-modules/pull/53) |
| CI green, merged into `dev`, issue closed | 2026-11-13 14:58 | Popochounet | [CI run](https://github.com/Lucy-Robotics/huri-modules/actions/runs/43437837562) |

**What it changed:** `huri_rag.rag` imported `qdrant_client` at the top, so
the Ray head node needed the Qdrant client just to load the module class.
It is now imported when the module starts.

**Handling:** first review 2 h 16 min after the pull request, merged the same
day.
