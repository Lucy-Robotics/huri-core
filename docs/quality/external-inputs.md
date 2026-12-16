# External inputs

Everything HuRI receives from outside, how it is checked and what happens when
it is wrong. The rule: wrong data is refused or dropped with a message that
names the problem, and it never ends another client's session.

| Input | Checks | When it is wrong | Tested by |
|---|---|---|---|
| Session handshake, client to server | a JSON object; `user_id`, `modules`, `subscribe`, `send`, `log`, `event_policy` and `latest_only` have the right type, and so do each module entry and its `name`, `module` and `args`; the modules are enabled; the topics fit together | `session_error` naming the field, then close code 1008 | `tests/core/test_server_session.py` |
| Text frame, client to server | valid JSON with `topic` and `data`, a known topic, the event's fields, not nested beyond what Python can parse | the frame is dropped with a WARNING, the session goes on | `test_a_malformed_frame_is_dropped_not_fatal` |
| Binary frame, client to server | a complete header, a UTF-8 topic, a known topic, an event that is carried as bytes | same | same |
| Interrupt rules of a session | known topics, well-formed rules | the session is refused | `tests/core/test_event_policy.py` |
| Frame, server to client | none before decoding | the client stops receiving | gap: [#146](https://github.com/Lucy-Robotics/huri-core/issues/146), fix in review in [#187](https://github.com/Lucy-Robotics/huri-core/pull/187) |
| Browser to the Playground | first message within a time limit and of type `start`; text not empty and not too long; binary frames well formed | an error or a `rejected` message to the page | huri-playground `tests/test_gateway.py` |
| Files given to the RAG ingestion tool | the file exists, is a PDF where one is expected, contains text | the file is skipped with a message | gap: upper-case `.PDF` in a folder, [huri-modules#57](https://github.com/Lucy-Robotics/huri-modules/issues/57) |
| HuRI-CLI configuration file | parsed and checked before connecting | an error message | gap: an unsupported topic prints a traceback, [HuRI-CLI#31](https://github.com/Lucy-Robotics/HuRI-CLI/issues/31) |
| Server environment (`HURI_*`) | unknown modules, unknown policy, bad number | the server does not start, and the error names the variable | gap: a wrong `llm_provider` is only found at the first question |

## Not checked

The server checks that an event has the right fields, not that each value has
the declared type: `{"text": 12}` is accepted where a text is expected. The
module then fails for that turn, the error is logged, and the session goes on.
