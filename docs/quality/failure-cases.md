# Failure cases

What HuRI does today when something goes wrong: what the system does, what the
user sees and what gets written to the logs. Read from the code on 2026-12-03:
huri-core `dev` at `54d2782`, huri-modules `dev` at `67b0c09`, HuRI-CLI `dev`
at `7a0eb49`, huri-playground `main` at `eb577ad`. "Gap" marks the cases where
the behaviour is not good enough yet.

File references: `core/` is `huri_core/core/` in huri-core, `rag.py` is
`packages/huri-module-rag/huri_rag/rag.py` in huri-modules,
`install_local.sh` is `scripts/install_local.sh` in huri-modules.

## During a conversation

| # | Case | What the system does | What the user sees | Logs | Gap |
|---|---|---|---|---|---|
| 1 | The LLM is down or refuses the request | RAG tries 3 times, waiting 1 s then 2 s, but only before the first token and only for connection errors and timeouts (`rag.py:900-924`). Then the error ends RAG's handler. The bus catches it and the session goes on (`core/bus.py:284-289`). | No answer and no message. The Playground stays on "HuRI is answering…" because the end of the answer is never sent (`rag.py:1098`). The CLI prints nothing more. | `ray.serve` ERROR `[GRAPH] session=<id> async generator failed in rag (…)` with the traceback. In the RAG replica, a `print` with no level and no session. | yes |
| 2 | The LLM is slow | Each request may take up to 120 s (`rag.py:162`). A timeout before the first token is retried, so up to about 6 minutes in total. | Silence, then case 1. | as case 1 | yes |
| 3 | Qdrant (memory and documents) is down | The error is caught and the answer is given without memory or documents (`rag.py:270,344,719-731`). Saving the memory at the end of the session fails (`rag.py:1157`). | A normal answer that has forgotten the user. Nothing says the memory is off. | `print` only. At startup, "Connected to Qdrant" is printed even when it is not (`rag.py:158`). | yes |
| 4 | A module raises while handling an event | Each module runs in its own task. The error is logged, and the session and the other modules go on (`core/bus.py:284-320`). Other clients have their own pipeline (`core/huri.py:303`). | The output of that module is missing for that turn, with no message: the protocol has no error frame. | `ray.serve` ERROR with the session id, the module and its version | yes, as case 1 |
| 5 | The GPU runs out of memory during a turn | No special handling: it is case 4 | as case 4 | as case 4 | |
| 6 | A module's Ray replica crashes | The call fails (case 4), and Ray Serve starts a new replica. | That turn is missing. | Ray's own logs | |
| 7 | The client disconnects in the middle of an answer | The session's tasks are cancelled, with 5 s for them to stop (`core/bus.py:197-229`). The LLM and TTS streams are cancelled, and the memory is saved (`core/huri.py:378-387`). | — | INFO `Client <user> disconnected`. A WARNING if a task ignores the cancel. | |
| 8 | The server stops or restarts while a client is connected | Every session ends, and no client reconnects. If the server's entry replica crashes, the memory of the open sessions is not saved. | CLI: "the server closed the session", exit code 0. Playground: "HuRI ended the conversation." | INFO on the client | yes: exit code 0 |
| 9 | A client sends a malformed frame | The frame is dropped and the session goes on (`core/huri.py:342-358`, huri-core#172) | — | WARNING `client <user>: dropping malformed frame: <error>` | |
| 10 | The server sends a frame a client cannot decode | The client's receive task dies (`core/client.py:448-461`) | The client stops receiving, with no message, and `wait_closed()` never returns. | none | yes: huri-core#146 |

## When a session starts

| # | Case | What the system does | What the user sees | Logs | Gap |
|---|---|---|---|---|---|
| 11 | The client asks for a module the server does not run | The session is refused with the list of modules the server runs, and closed with code 1008 (`core/huri.py:281-292`) | CLI: "HuRI rejected this client config" and both lists. Playground: "could not start these modules", then one retry without interrupt rules. | WARNING `[HuRI] rejected session for <user>: …` | |
| 12 | The server is not reachable | — | CLI: "cannot reach HuRI" and exit 1. Playground: an error after 60 s at most. | client side | |
| 13 | The server accepts the connection but never answers the handshake | The client SDK waits with no time limit (`core/client.py:349`). The Playground stops after 60 s. | The CLI hangs. | none | yes |

## When the server starts

| # | Case | What the system does | What the operator sees | Logs | Gap |
|---|---|---|---|---|---|
| 14 | A module's version range or manifest does not match | Refused before anything is deployed (`core/compat.py:116-175`) | The server does not start, and the error names the module and the version | traceback from the app import | |
| 15 | A model file is missing (Piper voice, Whisper on an offline host, EMAGE) | The replica fails to start. `start.sh` waits up to 300 s, then says the start FAILED and where the tracebacks are (`install_local.sh:2668-2690`). Piper's error says how to download the voice. | FAILED banner, exit code 1 | the replica's traceback in Ray's serve logs | |
| 16 | The config asks for a GPU the machine does not have | The installer refuses such a plan. With a hand-written config, Ray cannot place the replica: case 15. MOV and STT fall back to the CPU, and CosyVoice falls back to fp32 with a warning. | FAILED after 300 s | Ray scheduling warnings | |
| 17 | The LLM server is not running | Nothing checks it. `start.sh` tries to start Ollama and waits 30 s. | Nothing, until the first question: then case 1 | none | yes |
| 18 | A wrong value in the configuration or the environment (`HURI_MODULES`, `HURI_*`) | Unknown module: error at startup (`core/plugins.py:203`). Empty `HURI_MODULES`: a WARNING, then every session is refused. A wrong `llm_provider`: only found when the first question comes (case 1). | the error at startup | | yes: `llm_provider` |
| 19 | The port is already taken | No check | Clients: "cannot reach HuRI" | Ray proxy log | |

## Install and client machine

| # | Case | What the system does | What the user sees | Logs | Gap |
|---|---|---|---|---|---|
| 20 | No network while models download | The installer stops at the failing step (`install_local.sh:42,577-586`). Running it again skips the models already there. | "failed: <command> (install_local.sh:N, see install.log)", exit 1 | `install.log` | |
| 21 | The client machine has no microphone | The CLI's audio sender fails | `sender failed: PortAudioError(…)`, exit 1 | the same line | yes: no hint |

## Timeouts and retries in place

| Dependency | Time limit | Retries |
|---|---|---|
| LLM | 120 s per request | 3, waiting 1 s then 2 s, before the first token only |
| Embeddings | 30 s | 3 |
| Qdrant | the library's default | none |
| Hugging Face downloads | the library's default | none in the server; the installer can be run again |
| HuRI server, from a client | connect: the `websockets` default; module list: 5 s; handshake: none (Playground: 60 s) | none |
| Session cancel | 5 s | — |
