# huri-core

[![CI](https://github.com/Lucy-Robotics/huri-core/actions/workflows/ci.yml/badge.svg)](https://github.com/Lucy-Robotics/huri-core/actions/workflows/ci.yml)

The framework of **HuRI**, a realtime, modular conversational pipeline for
robots and avatars: speech in, an answer out as text, a voice and gestures. A
multi-client server runs, per client session, a pipeline of modules (voice
activity detection, speech-to-text, emotion, retrieval-augmented answers,
text-to-speech, gesture generation) exchanging typed events.

huri-core is **only the abstract framework**: the base classes modules and
events derive from, the event bus and the sessions, the Ray Serve server, the
plugin discovery and its safety checks, the client SDK, a module test harness
and the `huri` command, which runs the subcommands installed packages provide.
It ships no module, no concrete event and no command, and it is built and
tested with none installed. This repository is also HuRI's front door: the
ecosystem below, [how the pieces fit](docs/ARCHITECTURE.md) and
[where to contribute](CONTRIBUTING.md). (It was called `Lucy-Robotics/HuRI`
before the split; GitHub redirects the old URL here.)

## What HuRI does

- **Talks with people through a body.** It listens (voice activity
  detection, speech-to-text, the emotion in the voice), answers with an LLM
  that retrieves from documents and from past conversations, and replies as
  streamed text, speech and co-speech gestures.
- **Serves many clients at once.** One server runs a session per client (a
  robot, an avatar, a website, a terminal), each with its own pipeline of
  modules. Each user has their own memory and documents.
- **Is assembled from plugins.** Each module is a Python package found through
  entry points. The server enables only the modules its operator lists,
  checks their manifests and version ranges at startup, and refuses a session
  that asks for anything else.
- **Runs where you have it.** On a CPU alone, the pipeline keeps voice in and
  voice out. A GPU speeds up speech recognition, and on NVIDIA the installer
  also plans CosyVoice and gestures. It installs on one machine with the
  installer, and comes with Docker images and a Helm chart for Kubernetes.
- **Comes with what you need to build on it**: a client SDK, a reference
  command-line client, a module template, and a harness that tests a module
  without Ray or a GPU.

## What HuRI does not do

- **It does not drive motors.** Gestures are motion data (SMPL-X
  parameters). Turning them into joint commands is the job of the robot's
  client or of an actuation module, as in
  [HuRI-Lucy](https://github.com/Lucy-Robotics/HuRI-Lucy). A module that moves
  hardware runs only if the operator also lists it in
  `HURI_ACTUATION_MODULES`.
- **It does not train models.** It runs existing ones (faster-whisper, Piper,
  CosyVoice, HuBERT, EMAGE, and an LLM served by Ollama, llama.cpp or another
  OpenAI-compatible API), and the quality of each answer, voice and gesture is
  theirs.
- **It is not a hosted service.** You run the server yourself. Once the models
  are downloaded it runs with no network at all, and a conversation goes out
  only if you point HuRI at a remote LLM or a remote Qdrant. With a network,
  the libraries it uses still contact outside services when the server starts:
  Hugging Face, Ray's usage statistics and a Microsoft telemetry endpoint.
- **Its server has no screen of its own.** The framework and the curated modules
  draw nothing. The graphical interface is a separate client,
  [huri-playground](https://github.com/Lucy-Robotics/huri-playground): a web
  page to pick the modules, talk with HuRI and see Mouse-Man gesture when his 3D
  model is present. See [Built with HuRI](#built-with-huri).
- **It is not certified for safety.** HuRI is a research project. Hardware
  that moves near people needs its own safety measures.
- **Its server is tested on Linux only**: the installer, the Docker images
  and CI are Linux. The shipped configuration speaks English.

## Demo

![The HuRI-Playground page connected to a running HuRI: the modules HuRI runs for the visitor, grouped as hear you, read your emotion, understand and answer, speak and move, and a button to start the conversation](docs/images/playground.png)

[huri-playground](https://github.com/Lucy-Robotics/huri-playground) connected
to a HuRI running nine curated modules, on a machine with no GPU: a clean Ubuntu
24.04 container, 16 CPU cores, `qwen2.5:1.5b` as the LLM, gestures forced on
(2026-11-05). In that run:

```text
typed   What is the capital of France? Answer in one short sentence.
text    The capital of France is Paris.        first word after 0.4 s
speech  1.8 s of audio                         starts after 0.8 s
motion  SMPL-X frames, 30 per second           start after 2.1 s

spoken  What is the capital of Japan?          heard by VAD and speech-to-text
text    The capital of Japan is Tokyo.
```

![The output of ./install.sh --plan-only on a machine with no GPU: faster-whisper, Ollama, Piper and HuBERT on the CPU, gestures off, and the verdict "voice pipeline: voice in, voice out, no gesture"](docs/images/install-plan-cpu.svg)

Without `--force-gesture`, the installer plans the largest pipeline that runs
at realtime on the machine: here speech in and out and answers from a local
LLM, without gestures. The [minimal end to end example](#a-minimal-end-to-end-example)
shows a module, a server and a client in about 60 lines.

## HuRI ecosystem

### Start here

| You want to… | Go to | You need |
|---|---|---|
| **Try it**: a working pipeline, fast | [huri-modules](https://github.com/Lucy-Robotics/huri-modules), `install.sh` on this machine; it also installs [HuRI-CLI](https://github.com/Lucy-Robotics/HuRI-CLI) to talk to it (`--no-cli` to skip) | that repository only |
| **Deploy**: run a chosen set of modules somewhere | [huri-modules](https://github.com/Lucy-Robotics/huri-modules): `install.sh` (bare metal), [deploy/](https://github.com/Lucy-Robotics/huri-modules/tree/main/deploy) (Docker) or [helm/](https://github.com/Lucy-Robotics/huri-modules/tree/main/helm) (Kubernetes) | that repository only |
| **Build a module**: write or change one module, alone | [huri-plugin-template](https://github.com/Lucy-Robotics/huri-plugin-template) ("Use this template") | `huri-core` + `huri-events`; no GPU, no running pipeline |
| **Write a client**: a website, a robot, a CLI | the [client SDK](#client-sdk) and [huri-events](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-events); [HuRI-CLI](https://github.com/Lucy-Robotics/HuRI-CLI) is the reference example to start from | `huri-core[client]` + `huri-events`; your client is its own repository, with its own versions |
| **Understand or change the framework**: bus, server, plugins, checks | this README, [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [CONTRIBUTING.md](CONTRIBUTING.md), [docs/GOVERNANCE.md](docs/GOVERNANCE.md) (who decides what) | nothing |
| **See what comes next** | the [public roadmap](https://github.com/orgs/Lucy-Robotics/projects/7) | nothing |

### The repositories

| Repository | What it is |
|---|---|
| [huri-core](https://github.com/Lucy-Robotics/huri-core) | this one: the framework (module and event base classes, bus, server, plugin loader, compatibility checks, client SDK, `huri_core.testing`, the `huri` command), with no concrete module or event |
| [huri-modules](https://github.com/Lucy-Robotics/huri-modules) | the curated set, released and tested together: [huri-events](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-events) (one event class per `huri.*` topic), the modules ([vad](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-module-vad), [stt](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-module-stt), [tag](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-module-tag), [emo](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-module-emo), [rag](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-module-rag), [tts](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-module-tts), [mov](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-module-mov)), the registry of verified modules and [huri-hub](https://github.com/Lucy-Robotics/huri-modules/tree/main/packages/huri-hub) (`huri hub`), install and deploy (`install.sh`, Docker, Helm) |
| [huri-plugin-template](https://github.com/Lucy-Robotics/huri-plugin-template) | the starter for a new module (a GitHub template repository) |
| [HuRI-CLI](https://github.com/Lucy-Robotics/HuRI-CLI) | the reference command-line client, a use case of the client SDK (`pip install huri-cli`) |
| [HuRI-Lucy](https://github.com/Lucy-Robotics/HuRI-Lucy) | HuRI driving an InMoov robot: an actuation module, its events and the robot-side client |

### Built with HuRI

Clients and modules built on HuRI, each in its own repository, with its own
versions, not part of HuRI itself. A use case depends on `huri-core[client]`,
on an event package unless it only relays events, and on its own module package
when it brings one. A module depends on `huri-core[server]` and the events it
uses.

| Use case | What it is | State |
|---|---|---|
| [HuRI-CLI](https://github.com/Lucy-Robotics/HuRI-CLI) | the reference client: microphone and prompt in, text, voice and a gesture view out | released |
| [huri-playground](https://github.com/Lucy-Robotics/huri-playground) | a web page to talk with HuRI, then rate it (Godspeed and RoSAS questionnaires): visitors pick the modules, type or speak, hear the voice and see Mouse-Man gesture when the model is present | `0.1.0.dev0` |
| [HuRI_ATP_testsite](https://github.com/Lucy-Robotics/HuRI_ATP_testsite) | the former acceptance test site: a browser console that launched HuRI and drove a session, to exercise the features of the [beta test plan](docs/archive/btp.md) | deprecated: the acceptance tests now use huri-playground |
| [HuRI-Lucy](https://github.com/Lucy-Robotics/HuRI-Lucy) | an InMoov robot that listens, answers and gestures while it speaks: SMPL-X gestures to servo angles, and a robot-side client with its own safety limits | scaffold: the ranges are not calibrated and the fingers do not move yet |
| HuRI_website_demo (private) | a demo website: a 3D talking character | private |

| Module | What it does | State |
|---|---|---|
| [huri-module-think](https://github.com/Lucy-Robotics/huri-module-think) | the robot thinks visibly while the answer is being prepared: generated SMPL-X thinking poses and spoken hesitations in the TTS's voice, on a CPU | `0.1.0`, not in the verified registry |
| [huri-module-lips-sync](https://github.com/Lucy-Robotics/huri-module-lips-sync) | lip sync for an avatar or a robot face: 52 ARKit blend shape weights at 30 frames a second, in step with the voice, from LAM Audio2Expression on a GPU or a CPU | in review: its code is on branch `mvr/lips-sync` |

## Install

[docs/INSTALL.md](docs/INSTALL.md) covers the whole install of HuRI: the
prerequisites, the steps for the pipeline, a module or a client, the
configuration files, every environment variable and how to check that it
works. This section is about huri-core alone.

huri-core is released on [PyPI](https://pypi.org/project/huri-core/) and as
git tags (`X.Y.Z`), both from the same commit. Python 3.10 to 3.12.

```sh
# A server: Ray Serve + FastAPI and the pins that keep them working.
pip install "huri-core[server]"

# A client (robot, app): the client SDK, without Ray or FastAPI.
pip install "huri-core[client]"

# The development branch, or any other ref, from git.
pip install "huri-core[server] @ git+https://github.com/Lucy-Robotics/huri-core.git@dev"

# Working on huri-core: every extra plus the lint/test toolchain.
git clone https://github.com/Lucy-Robotics/huri-core.git && cd huri-core
pip install -c constraints.txt -e ".[server,client,dev]"
```

The base install (no extra) has no dependency at all: the base classes and
`huri_core.testing` are enough to write and unit-test a module or an event
package.

A **module author** depends on a huri-core range in the package's
`pyproject.toml`, e.g. `"huri-core[server]>=0.5,<0.6"` (see
[Versioning](#versioning-and-compatibility)). Modules that use the
curated `huri.*` topics also depend on `huri-events`, which lives in
huri-modules:

```sh
pip install "huri-events @ git+https://github.com/Lucy-Robotics/huri-modules.git@<ref>#subdirectory=packages/huri-events"
```

[huri-plugin-template](https://github.com/Lucy-Robotics/huri-plugin-template)
has all of this set up.

`constraints.txt` repeats the server's pins (protobuf, FastAPI, setuptools; its
header says what breaks without each). Pass it with `-c` to whatever you
install into a server environment after huri-core, so a module's dependencies
cannot move them.

## Concepts

### Modules

A module is a processing node: it consumes the events of one topic and emits
events on (at most) one other.

```python
from huri_core.core.module import Module


class Shout(Module):
    input_type = "echo.text"     # the topic it consumes
    output_type = "echo.loud"    # the topic it produces; None for a terminal module
    input_event = Text           # optional: the event classes it expects, checked
    output_event = Text          # at startup against what is installed

    async def process(self, data: Text):
        return Text(data.text.upper())   # or None to emit nothing
```

`process()` is either a coroutine returning one event (or `None`), or an async
generator yielding any number of them (streaming: tokens, audio chunks...).
A module is built once per session, with the `args:` of the client's config as
keyword arguments; an optional `async def finalize(self)` runs when the
session ends (to persist per-user state, for instance), after the work still
running for that session has been cancelled (waited on up to 5 s).

Two mixins cover what the server injects:

- `ModuleWithHandle`: the module calls a model served as its own Ray Serve
  deployment. It sets `_handle_cls` to that deployment; the server binds it
  once (only for enabled modules) and passes the handle as `self._handle`,
  shared by every session.
- `ModuleWithId`: the module receives the client's identity as
  `self._user_id`, to keep per-user state (memory, preferences).

`actuation = True` marks a module that can drive physical hardware (see
[Safety](#safety-default-deny-and-actuation)).

### Events and the wire

An event is a dataclass deriving from `EventData`, which owns its wire format:
`to_wire()` and the `from_wire()` classmethod. Two bases cover nearly
everything:

- `JsonEvent`: the dataclass fields as a JSON object (`asdict` /
  `cls(**data)`); override both methods for nested or typed fields;
- `BytesEvent`: a `bytes` payload (`.data`), for audio and other binary
  streams; subclass it to give the bytes a layout.

On the websocket, an event whose `to_wire()` gives a mapping travels as a JSON
text frame, anything else as a binary frame:

```text
JSON:    {"topic": "echo.loud", "data": {...}}
binary:  [u16 big-endian topic length][topic, UTF-8][payload]
```

`summarize()` is what the server logs for an event; override it for large
payloads.

### Topics and namespaces

Topics are namespaced, `<namespace>.<name>` in lowercase. `huri.` is reserved
for the curated events of `huri-events`; every other distribution registers its
topics under one namespace of its own (`acme.servo_angles`), which no other
distribution may use. So a third-party replacement for a curated event
(`acme.motion`) lives next to it instead of overriding it, and two packages
cannot silently fight over a topic: the server refuses to start instead.

### Sessions, the bus and the Sender

A client opens a websocket on `/session` and sends a handshake: the modules of
its pipeline, the topics it will `send`, the topics it `subscribe`s to, and
optionally the `log` levels of its traffic.

```json
{
  "user_id": "...",
  "modules": {"shout": {"name": "shout", "args": {}}},
  "send": ["echo.text"],
  "subscribe": ["echo.loud"],
  "log": {"modules": {"shout": "DEBUG"}, "topics": {"echo.text": "WARNING"}}
}
```

`user_id` is a non-empty text or an integer. A field of the wrong type is
refused by name; [external inputs](docs/quality/external-inputs.md) lists what
is checked, here and on every other input.

The server builds the pipeline (one instance of each module for this session),
checks its wiring, and answers `{"type": "session_init", "user_id": ...}`, or
`{"type": "session_error", "error": ..., "server_modules": [...]}` and closes
the socket (code 1008). A session has its own event bus (`EventGraph`): each
event published on a topic runs every module subscribed to it, concurrently,
and what they emit is published in turn. For each subscribed topic a `Sender`
forwards the events to the client, framed as above. An incoming frame on a
topic none of the server's enabled modules uses is dropped and logged; the
session goes on. A malformed JSON or binary frame, or event data that does
not fit its topic, is also dropped with a warning naming the client; later
frames are still processed.

**Statuses.** `huri.status` (`STATUS_TOPIC`) is the one topic the server
publishes itself, so a client can tell its user what went wrong. When a
module raises, the session goes on, the error is logged, and a status is
published: `{"level": "error", "code": "module_failed", "module": <its label>,
"text": ...}`. A module may also yield a status among its events (a warning
that it degrades, for instance); the bus sends that one to `huri.status`, not
to the module's output topic. Like every topic, its class comes from an event
package (huri-events' `Status`); without one registered, nothing is published
and subscribing to `huri.status` is a `session_error`.

`log` sets the session's traffic log levels, per module id (a key of
`modules`) and per topic, as `DEBUG`, `INFO`, `WARNING`, `ERROR` or `CRITICAL`
(any case); an unknown level or a module id the session does not have is a
`session_error`. A line about an event on a topic, by a module, is logged only
when its level reaches both the topic's and the module's level (no level: no
filter), so `WARNING` on a chatty topic silences its traffic lines. A
topic's `publish` line, the same for every event, is logged at most once a
second, with how many publishes the previous line left out
(`HURI_PUBLISH_LOG_WINDOW_S` on the server: `0` logs every one). Warnings
and errors are never filtered, nor is the `huri.audit` trail of actuation
modules, and `log` cannot raise the server's own `ray.serve` level, which the
operator sets: a session's `DEBUG` shows nothing more than the server already
logs.

### Plugins: entry points

The server finds modules and events through Python entry points, so any
installed distribution can provide them:

```toml
[project.entry-points."huri.modules"]
servo = "servo.module:Servo"          # a client asks for it as `name: servo`

[project.entry-points."huri.events"]
"acme.servo_angles" = "servo_events:ServoAngles"
```

Installing the package is all it takes for the server to *know* it; enabling
it is a separate, explicit decision (below). Only enabled modules are
imported, so a host never imports a module it does not run, nor its heavy
dependencies. Two distributions registering the same name for different
targets is an error naming both.

### Safety: default-deny and actuation

`HURI_MODULES` is the server's allow-list and it is **default-deny**: unset or
empty, the server enables no module and rejects every session, because any
installed package can register one. List each module by name, or by import
path for a module that is not packaged at all:

```sh
HURI_MODULES=shout,my_pkg.servo:Servo
```

A client refers to the latter with `module: my_pkg.servo:Servo` instead of
`name:`; it can never make the server import a path the server did not list.
A client asking for an installed but not enabled module is told so.

A module that can **move hardware** declares it (`actuation = True` on the
class, or `requires.actuation = true` in its manifest), and the server refuses
to start with it enabled unless its operator also lists it in
`HURI_ACTUATION_MODULES`: a second, explicit consent, independent of
`HURI_MODULES` and of any verified mark. Active actuation modules are logged as
a warning at startup. Every event an opted-in actuation module receives,
emits, or is cancelled in is logged on the `huri.audit` logger, which goes to
the server log by default and can be routed separately.

### Interruptions: the event policy

The bus starts every subscriber of an event at once, and nothing stops work
already running. An **event policy** decides what else happens when an event
is published. The default policy, `interrupt`, adds interrupt rules: an event
on topic `T` first cancels every running module task that produces one of the
listed topics, and everything those tasks already started (even after the
producer finished); then `T`'s subscribers start. The task that publishes `T`
is never cancelled. With no rules, nothing changes.

A client sets rules per session, in its config (or
`HuRIClient(..., event_policy={...})`):

```yaml
event_policy:
  interrupts:
    acme.stop: [huri.token, huri.audio.out]
    huri.question: [huri.token]
```

A rule naming a topic the session does not have, or an unknown key, refuses
the session (`session_error` naming the culprit). A 0.4 server silently ignores
`event_policy`.

The operator picks the policy class with `HURI_EVENT_POLICY`: `interrupt`
(default), `concurrent` (the plain `EventPolicy` base: no rules accepted), an
entry point name from the `huri.event_policies` group, or an import path. An
unknown name stops the server at startup, with an error naming it and listing
the installed policies. To write one, subclass
`huri_core.core.policy.EventPolicy`: `async publish(graph, topic, data)` calls
`graph.dispatch(topic, data)` by default and `check(topics)` validates the
rules against the session's topics: the module input and output topics plus the
client's send and subscribe topics, so interrupt rules may only name those. A
client's `event_policy:` keys reach the policy class as constructor keyword
arguments, so a custom policy's `__init__` signature is its handshake schema;
a policy that takes no arguments (like `concurrent`) refuses any non-empty
`event_policy`.

What this is not:

- Cancelling on the bus is **not a hardware safety stop**. Use the actuator's
  own stop.
- Do not trigger a rule from a stream topic (`huri.audio.in`, `huri.voice`): it
  would cut the listed topics on every frame and starve them.
- Remote model work (Ray Serve replicas) may keep running until the module
  cancels its handle call. The cancelled tasks publish nothing more.
- Audio already sent to the client keeps playing unless the use case flushes it.

Design: [issue #139](https://github.com/Lucy-Robotics/huri-core/issues/139).

### Latest-only topics

By default each published value starts its own run of every subscriber, so a
slow subscriber piles up runs on stale values. For a fast, stale-able stream (a
gaze position, say), declare the topic **latest-only**: each subscriber of it
then has at most one run in flight plus one waiting slot, and each newer value
overwrites the waiting one, so a busy subscriber gets only the newest value.
Declare it per session, in the config (or `HuRIClient(..., latest_only=[...])`),
whatever the event policy:

```yaml
latest_only: [acme.gaze]
```

"Busy" means the subscriber's `process()` call for that topic has not
finished: a streaming module is busy for its whole stream. It applies to what
is sent to the client too. An interrupt rule that would cancel a subscriber's
run also drops the value waiting for it. A topic the session does not have
refuses the session (`session_error` naming it); an older server ignores the
key and delivers every value.

Never declare `huri.audio.in` or any stateful stream: VAD and STT keep state
across frames, and dropped frames corrupt it.

### Manifests and the startup and session checks

A module package ships a `huri_module.toml` per module, next to its code, so
tooling can reason about the module without importing it:

```toml
name = "servo"                     # its huri.modules entry point name
summary = "Gesture to servo angle arrays"
input = { topic = "huri.motion", event = "huri_events.motion:Motion" }
output = { topic = "acme.servo_angles", event = "servo_events:ServoAngles" }  # omit for a terminal module
events = ["huri-events>=0.1,<0.2"]               # optional
requires = { gpu = false, actuation = false }    # optional
huri_core = ">=0.5,<0.6"
```

(An unpackaged module's manifest sits next to its file, named after its class
lowercased.) The server checks, and reports every problem at once instead of
starting a pipeline that silently drops events:

- **at startup** (`check_modules`, `check_manifests`, `check_actuation`):
  every topic an enabled module consumes or produces is registered by an
  installed event package, with the class the module expects; a manifest
  agrees with its class; the installed huri-core and event packages are in
  the manifest's ranges; actuation is opted in;
- **per session** (`check_session`): every module input is produced by another
  module or sent by the client, and every subscribed topic is emitted by the
  pipeline.

### Running a server

```sh
HURI_MODULES=shout python -m huri_core.launch_huri   # starts Ray and serves the app
```

`huri_core.app:app` is the Serve application (`build_app()`, which runs the
startup checks): a [Serve config file](https://docs.ray.io/en/latest/serve/production-guide/config.html)
uses it as its `import_path` and sets `HURI_MODULES` (and
`HURI_ACTUATION_MODULES`) in its `runtime_env.env_vars`, for `serve deploy`.
The session endpoint is `ws://<host>:8000/session`.

### Server HTTP API

Next to the websocket, on the same origin, the server answers
`GET /modules` (read-only, no auth, like `/session`): the modules it enabled,
so a client can build its handshake, or check it, before connecting.

```json
{
  "modules": ["shout"],
  "details": {
    "shout": {
      "input": "echo.text",
      "output": "echo.loud",
      "actuation": false,
      "distribution": "huri-module-echo",
      "version": "0.1.0"
    }
  },
  "huri_core": "0.5.0"
}
```

`modules` is the sorted `HURI_MODULES` allow-list after filtering, the same
list a rejected session gets as `server_modules`; an installed but disabled
module is not in it. `details` gives each module's input and output topics
(`output` is `null` for a module that emits nothing) and whether it may drive
hardware (`actuation`, as the startup checks found it, from the class or its
manifest). `distribution` and `version` name the installed package providing
the module (both `null` for a module enabled by import path). `huri_core` is
the server's huri-core version, as a PEP 440 string: a dev build reports a
pre-release such as `0.4.0.dev0`, so compare it with `packaging.version`, not
as an exact string. The answer is fixed at
startup: the route loads and instantiates nothing.

`actuation` is informational. The only safety gate is the operator's opt-in
(`HURI_ACTUATION_MODULES`, checked at startup): a client must never decide
something is safe because a module reports `actuation: false`.

Like `/session`, `/modules` has no auth, and it tells any caller the exact
huri-core version and which enabled modules drive hardware. A public
deployment (an InMoov or any robot reachable from the internet) should put
both routes behind the website backend or a reverse proxy that authenticates,
and not expose the HuRI server port directly.

### Client SDK

`huri_core.core.client.HuRIClient` (`huri-core[client]`) owns the websocket,
the handshake and the framing, and calls your handlers:

```python
client = HuRIClient(url, modules={"shout": {"name": "shout"}}, sends=["echo.text"])
client.on("echo.loud", Text, handler)   # before connecting
async with client:
    await client.send("echo.text", Text("hello"))
    await client.wait_closed()
```

Handlers of one topic run one at a time, in arrival order (audio playback
needs that); different topics run concurrently; a failing handler is logged
and does not stop the others. `client.on(..., concurrent=True)` opts a
handler out of waiting: it starts on each event without waiting for its own
earlier calls or for the topic's ordered handlers, and `close()` cancels the
calls still running. On a topic that also has ordered handlers it sees each
event when the ordered ones have finished the previous one. Use it for
order-free work like logging or metrics.

A refused session raises `HuRISessionError` (with `server_modules`).
Malformed incoming frames are skipped with a warning containing only their
kind, byte size and error type. Later frames and connection-close notifications
still arrive.
`client.on_connection(handler)`, at any time, gets a `ConnectionMessage` when
the session is `connected`, `refused` (`detail`, `server_modules`), fails with
an `error` (`detail` names the exception, which `connect` still raises) or is
`closed` (once, with the websocket `code` and the reason in `detail`; a dropped
connection gives 1006). `HuRIClient(..., log={"modules": {"shout": "DEBUG"}})`
sends the `log` levels in the handshake, and the client logs each event it
sends and receives at `DEBUG` on the `huri.client` logger, filtered by the
`topics` levels. The same session can be written as a YAML file (`huri_url`,
`modules`, `send`, `subscribe`, `log`), loaded with
`load_client_config(path)` and turned into a client with
`HuRIClient.from_config(...)`; `load_client_config` also gives the session
this machine's `user_id`, created once and kept in the user config directory.
`await read_server_modules(huri_url)` reads a server's enabled modules (its
`GET /modules`) before any session, from the same session URL, with only
`huri-core[client]`: `modules`, `details[name].input/output` (`output` is
`None` for a module that emits nothing) and `huri_core`, as the server sends
them. `ssl=` takes a TLS context (private CA), `timeout=` defaults to 5 s, and
a failure raises `HuRIModulesError`, whose message names the URL. Like any
`urllib` request, it goes through the `HTTP_PROXY`/`HTTPS_PROXY` of the
environment (`NO_PROXY` to bypass it).
huri-modules ships a commented
[client_template.yaml](https://github.com/Lucy-Robotics/huri-modules/blob/main/config/client_template.yaml).
[HuRI-CLI](https://github.com/Lucy-Robotics/HuRI-CLI), a separate repository,
is a complete client built on this SDK (microphone, prompt, playback, gesture
view): the reference use case to start your own from.

### Testing a module: `huri_core.testing`

`ModuleHarness` runs one module in-process, with no Ray and no server (only
the base install): it builds the module like the server does, checks the
events in and out against `input_event` / `output_event`, and returns what it
emitted. `LocalHandle` stands in for the Serve deployment of a
`ModuleWithHandle`, on top of a plain fake object, and records its calls.

```python
from huri_core.testing import LocalHandle, ModuleHarness


class FakeModel:  # the deployment methods the module calls
    async def generate(self, prompt):
        return "hi"


harness = ModuleHarness(Chat, handle=LocalHandle(FakeModel()), user_id="u1")
assert harness.run(Text("hello")) == [Text("hi")]
```

### Finding modules: `huri hub`

`huri hub` (search GitHub for modules, list those supporting the installed
huri-core, install a verified one) is not part of huri-core: it comes from the
`huri-hub` package of
[huri-modules](https://github.com/Lucy-Robotics/huri-modules), next to the
registry it reads, and is documented there.

```sh
pip install "huri-hub @ git+https://github.com/Lucy-Robotics/huri-modules.git@<ref>#subdirectory=packages/huri-hub"
huri hub list
```

### `huri` commands are plugins

`huri <name> [args...]` runs the `huri.commands` entry point called `<name>`,
so a package adds a subcommand the way it adds a module:

```toml
[project.entry-points."huri.commands"]
hub = "huri_hub.cli:main"
```

The target is called with the remaining arguments as a list and returns the
exit code: `def main(argv: list[str]) -> int` (`None` counts as `0`). The first
line of its docstring is what `huri --help` shows next to its name. Only the
command run is imported; one that fails to import is reported with the
distribution it comes from, and two distributions registering the same name
for different targets is an error naming both.

## A minimal end to end example

A package providing one module and its events, a server running it, and a
client talking to it. Nothing else is installed.

```text
my-echo/
├── pyproject.toml
└── my_echo/__init__.py
```

```toml
# my-echo/pyproject.toml
[project]
name = "my-echo"
version = "0.1.0"
dependencies = ["huri-core>=0.5,<0.6"]

[project.entry-points."huri.modules"]
shout = "my_echo:Shout"

[project.entry-points."huri.events"]   # the `echo` namespace is this package's
"echo.text" = "my_echo:Text"
"echo.loud" = "my_echo:Text"
```

```python
# my-echo/my_echo/__init__.py
from dataclasses import dataclass

from huri_core.core.events import JsonEvent
from huri_core.core.module import Module


@dataclass
class Text(JsonEvent):
    text: str


class Shout(Module):
    input_type, output_type = "echo.text", "echo.loud"
    input_event, output_event = Text, Text

    async def process(self, data: Text):
        return Text(data.text.upper() + "!")
```

```sh
pip install "huri-core[server,client] @ git+https://github.com/Lucy-Robotics/huri-core.git@<ref>"
pip install -e ./my-echo
HURI_MODULES=shout python -m huri_core.launch_huri
```

```python
# client.py, in another terminal
import asyncio

from huri_core.core.client import HuRIClient
from my_echo import Text


async def main() -> None:
    client = HuRIClient(
        "ws://localhost:8000/session",
        modules={"shout": {"name": "shout"}},
        sends=["echo.text"],
    )
    done = asyncio.Event()

    async def show(event: Text) -> None:
        print(event.text)  # HELLO!
        done.set()

    client.on("echo.loud", Text, show)
    async with client:
        await client.send("echo.text", Text("hello"))
        await asyncio.wait_for(done.wait(), 10)


asyncio.run(main())
```

From here:

- **a real pipeline** (voice in, speech and gestures out; installer, Docker
  images, Helm chart, reference CLI):
  [huri-modules](https://github.com/Lucy-Robotics/huri-modules);
- **your own module**, with its manifest, events package, tests and CI:
  [huri-plugin-template](https://github.com/Lucy-Robotics/huri-plugin-template);
- **the big picture**: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), and
  [CONTRIBUTING.md](CONTRIBUTING.md) for where to open what.

## Versioning and compatibility

huri-core follows semver with tags `X.Y.Z` (no `v` prefix); `dev` is the
development branch, `main` the latest release. While huri-core is `0.x`, a
**minor** release (`0.5` → `0.6`) may break the public surface and a patch
release never does, so modules and event packages pin a minor range:
`huri-core>=0.5,<0.6`. A `dev` build (`0.6.0.dev0`, ...) is a pre-release:
`>=0.6` excludes it until `0.6.0` is tagged. The public surface (base classes, client SDK and
session schema, wire protocol, entry point groups, manifest) is listed in
[RELEASING.md](RELEASING.md).

[huri-modules](https://github.com/Lucy-Robotics/huri-modules) has its own
versions; each of its releases is a tested set built against one huri-core
release:

| huri-modules | huri-core | huri-cli (installed by huri-modules' installer) |
| ------------ | --------- | ----------------------------------------------- |
| 0.1.x        | 0.4.x     | 0.1.x                                           |
| 0.2.x        | 0.4.x     | 0.1.x, from 0.1.1                               |
| 0.3.x        | 0.5.x     | 0.2.x                                           |

huri-modules' CI also runs against huri-core's `dev`, so a breaking change here
is seen there before it is released.
Clients built on the SDK, such as
[HuRI-CLI](https://github.com/Lucy-Robotics/HuRI-CLI), pin the same minor range
of `huri-core[client]` and release on their own.

## Developing

```sh
make lint     # black, isort, flake8 (rewrite in place) + mypy + link check
make test     # pytest
make check    # both
make bench    # benchmarks of the hot paths (not part of `make test`)
make bench-compare  # the same against origin/dev (BASE=...); fails on a mean more than 25% slower; RELEASE=<tag> adds a report-only comparison
```

CI (`.github/workflows/ci.yml`) runs the lint and the link check, the tests
on Python 3.10 to 3.12, the tests with only `huri-core[client]` installed (no
Ray, no FastAPI), and a wheel build. What the static analysers reported on the
four core repositories when the quality work started is in the
[static analysis baseline](docs/quality/static-analysis-baseline-2026-10-31.md);
[the latest report](docs/quality/static-analysis-2026-12-15.md) compares with it.
Next to them are the [regressions the tests caught](docs/quality/regressions.md),
how HuRI behaves when a dependency fails
([failure cases](docs/quality/failure-cases.md)), the
[lint rules](docs/quality/lint-rules.md), the
[technical debt](docs/quality/technical-debt.md) and the
[changes CI blocked](docs/quality/ci-blocked-changes.md).

Layout:

- `huri_core/core/` — `module` and `events` (the base classes), `bus` (the
  event graph), `session`, `sender`, `huri` (the Serve ingress and the
  per-session router), `factory` (builds a session's modules), `plugins`
  (entry point discovery, namespaces), `manifest`, `compat` (startup and
  session checks), `client` (the client SDK), `dataclasses/config` (the
  session schema), `user_config`
- `huri_core/app.py`, `huri_core/launch_huri.py` — the server entry points
- `huri_core/testing.py` — `ModuleHarness`, `LocalHandle`
- `huri_core/cli.py` — the `huri` command, a dispatcher over the
  `huri.commands` entry points
- `tests/core/` — everything above, with toy modules and events only
- `docs/` — [ARCHITECTURE.md](docs/ARCHITECTURE.md) (how the HuRI repositories
  fit), `quality/` (the static analysis reports) and `archive/` (finished
  deliverables, such as the beta test plan)
- `scripts/check_links.py` — the link checker of README.md, CONTRIBUTING.md,
  RELEASING.md and docs/ (`--siblings DIR` also resolves deep links into
  checkouts of the other repositories, `--external` fetches web links);
  tested by `tests/test_check_links.py`

## Contributors

HuRI is built by the Lucy Robotics team and by people from outside it: nine of
them have had changes merged so far. [CONTRIBUTORS.md](CONTRIBUTORS.md) lists
everyone and what they changed. Thank you all!
