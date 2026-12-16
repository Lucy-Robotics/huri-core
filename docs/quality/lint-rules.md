# Lint rules: adopted and disabled

What the static analysers enforce in HuRI's repositories, what is switched off
and why. The settings are in each repository's `pyproject.toml` and CI
workflow.

## Adopted: CI blocks the pull request

| Tool | Rule | Where |
|---|---|---|
| black | formatting, 88 columns | every repository |
| isort | import order, black profile | every repository |
| flake8 | the default rules (pycodestyle and pyflakes), 88 columns | every repository |
| mypy | `--check-untyped-defs`: functions without annotations are checked too | every repository |
| mypy | `warn_unused_ignores`, `warn_return_any` | huri-core, huri-modules, huri-plugin-template |
| shellcheck | errors | huri-modules |
| link check | every link inside the documentation resolves | huri-core, huri-modules |

## Disabled or relaxed on purpose

| Rule | Where | Reason |
|---|---|---|
| flake8 E203, space before `:` | every repository | black writes slices that way, so the two tools would contradict each other |
| mypy missing imports (`ignore_missing_imports`) | every repository | the lint job runs without Ray, torch or the model libraries, several GB that bring no types HuRI needs |
| mypy on `tests/` | every repository but the template, which lists what it checks | fakes and deliberately wrong values would need many casts; running the tests already checks them |
| shellcheck warnings | huri-modules | shown, not blocking: `install_local.sh` predates the check. 4 left |
| bandit | not in CI | most findings are false positives for this code (see the [latest report](static-analysis-2026-12-15.md)); run by hand for each report |

## Exceptions written in the code

| Marker | Where it is used | Reason |
|---|---|---|
| `noqa: BLE001`, broad `except` | audio devices, model warm-up, closing sockets, logging | one optional step must never end a session. The flake8 plugin behind BLE001 is not installed: the marker documents the intent |
| `noqa: E402`, late import | huri-core benchmarks | the import needs the setup above it |
| `noqa: F401, F811` | huri-playground `test_avatars.py` | a pytest fixture imported from another test file |
| `type: ignore[no-redef]` | RAG command-line tools | the same name is imported two ways, as a package or as a script |
| `type: ignore[attr-defined]` | huri-core `app.py` | Ray Serve adds `bind` at run time |
| `shellcheck disable=SC1091` | `install_local.sh` | the sourced file only exists once HuRI is installed |
| `shellcheck disable=SC2016` | `install_local.sh` | `${db:...}` is `dpkg-query`'s own format, not a shell variable |

## Changing a rule

A pull request that disables a rule adds it here with its reason. An exception
for one line carries the rule's code (`noqa: E402`). Two bare `noqa` remain, in
the lips-sync tests.
