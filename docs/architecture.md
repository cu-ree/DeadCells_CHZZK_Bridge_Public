# Architecture

## Components

| Component | Responsibility |
|---|---|
| `bridge/dead_cells_chzzk_bridge.py` | Runtime entry point, OAuth, chat events, message translation, local IRC server |
| `chzzkpy` | CHZZK OAuth client and realtime chat connection |
| Async queue | Separates incoming CHZZK events from the current Dead Cells connection; capacity 100 |
| Local TLS IRC server | Listens on `0.0.0.0:443` and emulates the Twitch IRC subset used by Dead Cells |
| `scripts/make_cert.py` | Creates a one-year self-signed certificate for `irc.chat.twitch.tv` |
| PowerShell scripts | Install or remove the certificate from the Windows machine root store |
| hosts entry | Resolves `irc.chat.twitch.tv` to `127.0.0.1` for the game |

The canonical implementation is `bridge/dead_cells_chzzk_bridge.py`. The root-level file is a compatibility wrapper that forwards historical root launch commands to the canonical implementation, so bridge behavior is maintained in one place.

## Data Flow

```mermaid
flowchart LR
    CH[CHZZK chat event] --> EH[on_chat handler]
    EH --> CL[Trim to 300 characters]
    CL --> TR[Transform !say or pass through]
    TR --> Q[asyncio.Queue max 100]
    Q --> PM[Build IRCv3 PRIVMSG]
    PM --> DC[Dead Cells Streamer Mode]
```

`sanitize_nick` converts a CHZZK nickname to lowercase ASCII characters accepted by Twitch-style IRC. If none remain, it creates a stable `viewer_` prefix from an MD5 digest. Display names are retained in an escaped IRCv3 tag. Messages are delivered only while a Dead Cells client is connected. A full queue drops the newest incoming message with a warning.

## Runtime Flow

```mermaid
sequenceDiagram
    participant U as User
    participant B as Bridge
    participant C as CHZZK
    participant D as Dead Cells
    U->>B: Start Python entry point
    B->>B: Validate env and certificate files
    B->>C: Restore saved token or start OAuth login
    B->>B: Start TLS IRC server on port 443
    B->>C: Connect to realtime chat
    D->>B: TLS connect via hosts routing
    D->>B: PASS / NICK / CAP REQ / JOIN
    B-->>D: Welcome, capability and room state replies
    C-->>B: Chat event
    B-->>D: IRCv3 PRIVMSG
```

The IRC server and CHZZK connection run as concurrent `asyncio` tasks. The server replies to the handshake commands needed by the game and answers IRC `PING` with `PONG`. A session counter invalidates the previous writer loop after reconnection, and queued messages are drained when a game session ends.

## Authentication Flow

Configuration is loaded from the root `.env`: `CLIENT_ID`, `CLIENT_SECRET`, and `REDIRECT_URI`. If `token.json` contains both access and refresh tokens, the bridge attempts to reconstruct a CHZZK user client. Failed restoration deletes the invalid token and falls back to browser OAuth through `client.login`. Successful credentials are stored locally in `token.json`.

The code does not expose credentials to the local IRC client. `.env` and `token.json` are excluded by `.gitignore`.

## Message Translation

- Empty messages are ignored.
- Content is capped at 300 characters.
- Most content, including `pickme` and vote choices such as `#A`, passes through unchanged.
- `!say <text>` becomes `@<Dead Cells channel> <text>`; an empty `!say` is discarded.
- The resulting content is encoded as a Twitch-like IRCv3 `PRIVMSG` with generated message ID, timestamp, user ID and display-name metadata.

## Role of the Local Bridge

Dead Cells expects to initiate a TLS connection to Twitch IRC. The bridge cannot provide its messages through CHZZK's native format, so it presents the small IRC surface the game expects while sourcing events from CHZZK. The hosts entry changes only name resolution on the local machine; the TLS certificate lets the game trust that local endpoint.

## Why This Structure

The design adapts the external boundary instead of modifying the game. Async tasks keep chat intake independent from the game's connection lifecycle, while a queue gives the two streams a controlled handoff point. It is a deliberately narrow compatibility layer rather than a general IRC server.

## Current Limitations

- Windows-only operational instructions and certificate tooling.
- Requires administrator changes to the machine certificate store and hosts file.
- Binding port 443 may require elevation and conflicts with another listener.
- Self-signed certificate expires after one year.
- Depends on undocumented assumptions about the IRC subset expected by the game and on `chzzkpy` internals for token restoration.
- No exponential reconnect loop is implemented for a failed CHZZK connection.
- No automated end-to-end test can exercise CHZZK OAuth and Dead Cells in CI.
- Live behavior was verified with the manual integration checklist; the checklist must be repeated after relevant platform or game changes.
