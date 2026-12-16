# Technical debt

What we know is not right, why it is still there and roughly what it would
cost. Reviewed at each release; a paid item is removed by the pull request that
fixes it. Cost: **S** one small pull request, **M** several files or a design
choice, **L** several repositories.

| # | Debt | Consequence | Why it is not fixed yet | Cost |
|---|---|---|---|---|
| 1 | No client reconnects when the server restarts ([#200](https://github.com/Lucy-Robotics/huri-core/issues/200)) | the conversation ends and the user must start again | needs a change in the SDK, HuRI-CLI and the Playground | L |
| 2 | RAG reports through `print`, without level, time or session | a failed answer cannot be tied to a session | waited for the `huri.status` work, now merged; `rag.py` still has 37 `print` calls | M |
| 3 | The client SDK waits for the handshake reply with no time limit ([#200](https://github.com/Lucy-Robotics/huri-core/issues/200)) | HuRI-CLI hangs on a server that accepts and never answers | found while listing the failure cases | S |
| 4 | Event fields are not checked against their types ([#200](https://github.com/Lucy-Robotics/huri-core/issues/200)) | a wrong type reaches the module, which fails for that turn | a check on every event has a cost on the audio path, to measure first | M |
| 5 | The emotion model is downloaded without a pinned revision (B615) | a change on Hugging Face changes what HuRI runs | the revision must be chosen and tested | S |
| 6 | Two `except: pass` in RAG memory (B110) | a failed memory update leaves no trace | goes with item 2 | S |
| 7 | 13 type errors in think and lips-sync, only visible with numpy installed | wrong types can pass CI | CI's lint job does not install numpy | S |
| 8 | 4 shellcheck warnings in `install_local.sh` | unused variables, and one exit status hidden by `local` | the script predates the check | S |
| 9 | Two comment policies in the code ([#163](https://github.com/Lucy-Robotics/huri-core/issues/163), [#164](https://github.com/Lucy-Robotics/huri-core/issues/164), [huri-modules#49](https://github.com/Lucy-Robotics/huri-modules/issues/49)) | uneven code, longer reviews | the policy is not decided | L |
| 10 | CI runs twice per push on a pull request from a branch of the repository ([huri-modules#84](https://github.com/Lucy-Robotics/huri-modules/issues/84)) | slower checks | open discussion | S |
| 11 | The first word of an answer can be lost when it directly follows another ([huri-modules#62](https://github.com/Lucy-Robotics/huri-modules/issues/62)) | a clipped sentence | a contributor's fix is in review ([huri-modules#78](https://github.com/Lucy-Robotics/huri-modules/pull/78)) | S |
