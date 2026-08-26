# Technical Decisions

These decisions were reached through human-led runtime investigation and iterative validation. The recurring sequence was **Observation → Investigation → Constraint → Decision → Validation**, with AI coding agents supporting implementation and hypothesis review rather than owning the final judgment.

## Adapt CHZZK events at the game boundary

**Observation** → Dead Cells Streamer Mode expected Twitch-compatible chat communication while the audience was using CHZZK.

**Investigation** → The connection path was followed in the running environment until the compatibility boundary between the game's expected flow and CHZZK input was isolated.

**Constraint** → The game and CHZZK protocols could not be changed directly.

**Decision** → Receive CHZZK events with `chzzkpy` and emit the Twitch-like IRC messages the game already consumes.

**Validation** → Chat, commands, votes, and the supported message transformations were checked with actual CHZZK and Dead Cells sessions.

**Trade-off** → This remains a focused compatibility service rather than a complete IRC implementation.

## Localhost routing and TLS

**Observation** → The game initiated a TLS connection to `irc.chat.twitch.tv`, not to a configurable CHZZK bridge address.

**Investigation** → Runtime connection-path tracing showed that the bridge had to be introduced at the local destination and TLS boundary.

**Constraint** → The target host was controlled by the game, and the game itself was not modified.

**Decision** → Map the hostname to `127.0.0.1`, listen locally on port 443, and use a locally generated certificate for `irc.chat.twitch.tv`.

**Validation** → The developer verified the routed TLS connection in the actual Dead Cells environment and documented installation and cleanup steps.

**Trade-off** → Installation requires administrator access and system-wide trust and name-resolution changes that must be reversed on cleanup.

## OAuth token reuse

**Observation** → CHZZK chat access required user authorization, while repeated browser authorization added friction.

**Investigation** → Authentication and runtime restoration were tested separately from the game connection boundary.

**Constraint** → Client credentials and user tokens could not be embedded in code or published.

**Decision** → Load client configuration from `.env`, save access and refresh tokens in ignored `token.json`, and return to browser login if restoration fails.

**Validation** → OAuth and CHZZK chat connection were manually verified; CI checks imports without using credentials.

**Trade-off** → Tokens remain sensitive local files, and restoration uses `chzzkpy` submodule classes that may change between dependency versions.

## Minimal IRC emulation

**Observation** → The game needed a specific subset of Twitch-style IRC behavior before it would consume chat messages.

**Investigation** → The command sequence and response boundary were narrowed through repeated runtime attempts rather than implementing an entire IRC service upfront.

**Constraint** → Full IRC compatibility would add scope unrelated to the target game flow.

**Decision** → Handle `NICK`, `CAP REQ`, `JOIN`, `PING`, room state, and IRCv3 `PRIVMSG`; ignore the supplied `PASS` value locally.

**Validation** → The resulting handshake and message delivery were verified with Dead Cells Streamer Mode.

**Trade-off** → Compatibility remains tied to the behavior expected by the game.

## Event handoff and reconnect safety

**Observation** → CHZZK events and game socket writes occur independently, including while the game disconnects and reconnects.

**Investigation** → Disconnect and reconnect behavior was exercised to distinguish current-session messages from stale queued work.

**Constraint** → A slow or absent game client must not cause unbounded memory growth or old-message delivery.

**Decision** → Use `asyncio.Queue(maxsize=100)`, a per-connection session ID, and queue draining at disconnect.

**Validation** → Reconnection and previous-session queue clearing were included in the completed manual integration test.

**Trade-off** → Messages are deliberately dropped when the queue is full or a session ends.

## Preserve game commands by default

**Observation** → Dead Cells already interprets commands such as `pickme` and vote selections.

**Investigation** → Command behavior was tested through the bridge to determine which content could remain unchanged and which supported input needed translation.

**Constraint** → Duplicating game command semantics would create unnecessary compatibility risk.

**Decision** → Pass ordinary content through unchanged; apply only the implemented `!say` channel-mention transformation.

**Validation** → Normal chat, `pickme`, choices, votes, and `!say` were checked in the actual integration environment.

**Trade-off** → Platform or game updates require the manual command checklist to be repeated.

## Windows-first operations

**Observation** → Trust-store and hosts setup differs by operating system.

**Investigation** → The working integration and its cleanup path were validated in the target Windows environment.

**Constraint** → The current certificate and hosts tooling is Windows-specific.

**Decision** → Provide PowerShell installation and removal scripts and document Windows as the supported platform.

**Validation** → Scripts are parsed automatically; system-level behavior is covered by manual setup and cleanup checks.

**Trade-off** → macOS and Linux are not currently supported.

## Verification boundary

**Observation** → Syntax and import checks can run safely in CI, but the actual integration requires credentials, administrator changes, and the running game.

**Investigation** → Automated and manual checks were separated according to required access and side effects.

**Constraint** → CI must use no real secrets, alter no host system settings, and contact no live user account.

**Decision** → Limit CI to dependency installation, compilation, and canonical import validation; keep live behavior in a manual integration checklist.

**Validation** → CI passed, and the developer separately completed the real CHZZK and Dead Cells integration test.

**Trade-off** → Live compatibility is verified at release time rather than on every CI run.
