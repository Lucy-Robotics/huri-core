# Static analysis report, 2026-12-15

The second run of the analysers of the
[October baseline](static-analysis-baseline-2026-10-31.md), with the same
commands, on `dev`. huri-playground joined the project since and is listed
apart, so the totals compare the same four repositories.

| Repository | `dev` analysed |
|---|---|
| huri-core | [4b1c9ff](https://github.com/Lucy-Robotics/huri-core/commit/4b1c9ff) |
| huri-modules | [6747932](https://github.com/Lucy-Robotics/huri-modules/commit/6747932) |
| HuRI-CLI | [64f0a9d](https://github.com/Lucy-Robotics/HuRI-CLI/commit/64f0a9d) |
| huri-plugin-template | [80a4ac9](https://github.com/Lucy-Robotics/huri-plugin-template/commit/80a4ac9) |
| huri-playground | [688045e](https://github.com/Lucy-Robotics/huri-playground/commit/688045e) |

## Results

Bandit counts are high / medium / low; shellcheck counts are warning / info.

| Repository | black, isort, flake8 | mypy | bandit: October | bandit: now | shellcheck: October | shellcheck: now |
|---|---|---|---|---|---|---|
| huri-core | 0 | 0 | 0 / 1 / 2 | 0 / 3 / 5 | no scripts | 0 / 3 |
| huri-modules | 0 | 0 (was 1) | 1 / 3 / 15 | 0 / 5 / 19 | 6 / 2 | 4 / 7 |
| HuRI-CLI | 0 | 0 | 0 / 0 / 2 | 0 / 1 / 5 | no scripts | no scripts |
| huri-plugin-template | 0 | 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 | 0 / 0 |
| **Total** | **0** | **0 (was 1)** | **1 / 4 / 19** | **0 / 9 / 29** | **6 / 2** | **4 / 10** |
| huri-playground (new) | 0 | 0 | | 0 / 0 / 4 | | 0 / 0 |

## Fixed since October

- **High, B501:** the ingestion tool's embedder now checks TLS certificates
  and honours `--no-verify-ssl`.
- **mypy:** the last error is gone, and huri-modules' CI now blocks on all of
  `packages/`, not only on a list of clean files.
- **shellcheck:** the latent bug in `scripts/test_install.sh` (SC2318) and one
  unused variable are gone.

## What is left

| Finding | Count | Where | Decision |
|---|---|---|---|
| B310 `urlopen` | 7 medium | `release_plan.py` (huri-core, HuRI-CLI, twice in huri-modules), huri-core `check_links.py` and `client.py`, `huri_hub/web.py` | false positives: the URLs are fixed `https://` ones, or their scheme is checked first |
| B615 model without a pinned revision | 2 medium | `huri_emo/module.py:34-35` | to fix: [technical debt](technical-debt.md) |
| B603, B607, B404 `subprocess` | 18 low | the release scripts, `check_registry.py`, `huri_hub/cli.py` | expected: argument lists, no shell |
| B101 `assert` | 8 low | same kind of uses as in October | kept |
| B110 `except: pass` | 3 low | `huri_rag/rag.py:365,628`, HuRI-CLI `audio.py:96` | the two in RAG: [technical debt](technical-debt.md) |
| shellcheck warnings | 4 | `scripts/install_local.sh:81,137,1929,2197` | [technical debt](technical-debt.md) |
| shellcheck info | 10 | huri-core `bench_compare.sh` (3); huri-modules `bench_compare.sh`, `install_local.sh`, `test_install.sh` (7) | kept: style |

The medium and low counts rose mostly because three repositories gained a
`release_plan.py`, which calls `git` and reads PyPI. huri-playground's 4 low
findings are 2 asserts in scripts and 2 `except: pass` around a socket that the
browser may already have closed.

## Differences with the October run

- The template was analysed with the same black, isort, flake8 and mypy as the
  other repositories, not with its own newer ones.
- The template's package is now `example`, not `huri_example`.
- mypy ran in each repository's own lint environment. With numpy 1.26.4
  installed as well (think and lips-sync pin `numpy<2`), it reports 13 errors
  in those two packages that CI does not see: [technical debt](technical-debt.md).
  With numpy 2, mypy stops on numpy's own stubs instead.
