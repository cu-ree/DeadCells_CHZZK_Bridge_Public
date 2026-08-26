# Technical Decisions

## Adapt CHZZK events at the game boundary

**Problem** → Dead Cells Streamer Mode expects Twitch IRC, while the audience is chatting on CHZZK.
**Constraint** → The game integration and CHZZK protocol should remain untouched.
**Decision** → Receive CHZZK events with `chzzkpy` and emit the Twitch-like IRC messages the game already consumes.
**Trade-off** → This is a focused compatibility server, not a complete IRC implementation, and game protocol changes may require maintenance.
**Result** → The two incompatible services are connected without modifying Dead Cells.

## Localhost routing and TLS

**Problem** → The game initiates a TLS connection to `irc.chat.twitch.tv`, not to a configurable bridge address.
**Constraint** → The target host is controlled by the game.
**Decision** → Map that hostname to `127.0.0.1`, listen locally on port 443, and use a locally generated certificate whose common name is `irc.chat.twitch.tv`.
**Trade-off** → Installation requires administrator access and changes system-wide trust and name resolution. Users must reverse both changes when uninstalling.
**Result** → Dead Cells connects to the local compatibility service through its existing Streamer Mode path.

## OAuth token reuse

**Problem** → Requiring browser authorization on every launch creates unnecessary friction.
**Constraint** → Client credentials and user tokens must not be embedded in code or published.
**Decision** → Load client configuration from `.env`, save access and refresh tokens in `token.json`, and retry browser login if restoration fails.
**Trade-off** → Tokens remain sensitive local files and the restore path imports classes from `chzzkpy` submodules, increasing dependency-version risk.
**Result** → Normal launches can reuse authorization while invalid tokens fall back to explicit login.

## Minimal IRC emulation

**Problem** → Dead Cells requires enough Twitch IRC behavior to authenticate, join a channel and receive messages.
**Constraint** → Building a full IRC/Twitch server would add scope without improving the target workflow.
**Decision** → Implement responses for `NICK`, `CAP REQ`, `JOIN`, `PING`, room state and IRCv3 `PRIVMSG`; ignore the supplied `PASS` value locally.
**Trade-off** → Compatibility is tied to the game's observed command sequence.
**Result** → The bridge remains small and purpose-specific.

## Event handoff and reconnect safety

**Problem** → CHZZK events and game socket writes occur independently, and a disconnected game must not receive stale messages after reconnecting.
**Constraint** → A slow or absent game client must not allow unbounded memory growth.
**Decision** → Use an `asyncio.Queue(maxsize=100)`, a per-connection session ID and queue draining at disconnect.
**Trade-off** → Messages are deliberately dropped when the queue is full or when a session ends.
**Result** → Backpressure is bounded and old-session messages do not leak into a new game session.

## Preserve game commands by default

**Problem** → Dead Cells interprets commands such as `pickme` and vote selections itself.
**Constraint** → Reimplementing those semantics would duplicate game logic and risk incompatibility.
**Decision** → Pass ordinary content through unchanged; only `!say` receives explicit channel-mention translation.
**Trade-off** → Validation of individual game commands remains an end-to-end manual responsibility.
**Result** → Existing command behavior stays owned by Dead Cells.

## Windows-first operations

**Problem** → Trust-store and hosts setup differs by operating system.
**Constraint** → The present implementation and scripts target the environment where the integration was built.
**Decision** → Provide PowerShell install/remove scripts and document Windows as the supported platform.
**Trade-off** → macOS and Linux are not currently supported.
**Result** → The supported setup is explicit and reproducible without claiming portability that is not implemented.

## Verification boundary

**Problem** → CI cannot safely perform OAuth, change hosts, install a root certificate, or launch Dead Cells.
**Constraint** → CI must use no real secrets and create no external side effects.
**Decision** → Limit CI to dependency installation, Python compilation and import validation; retain a manual integration checklist.
**Trade-off** → Protocol and game compatibility regressions are not caught automatically.
**Result** → Automation proves installability and basic code integrity while stating what remains unverified.
