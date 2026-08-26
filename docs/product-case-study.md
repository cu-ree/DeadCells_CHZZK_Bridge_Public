# Product Case Study

## Why this project was needed

Dead Cells already offers audience participation through Streamer Mode, but its integration expects Twitch IRC. A streamer using CHZZK has a live audience and chat events in a different service, leaving the game's native participation path unavailable.

## Who uses it

The primary user is a Windows-based Dead Cells streamer who broadcasts on CHZZK and wants viewers to participate through the game's existing Streamer Mode interactions.

## The compatibility gap

CHZZK provides authenticated realtime chat events through its own API and client model. Dead Cells initiates a TLS IRC connection to Twitch, performs an IRC-style handshake, and consumes channel messages. The useful product boundary is therefore not another chat UI; it is a translation layer between two existing interfaces.

## Minimum viable scope

The first useful flow is:

1. Authenticate the streamer with CHZZK.
2. Receive the channel's chat events.
3. Accept the connection initiated by Dead Cells.
4. translate chat identity and content to IRC messages.
5. Preserve game-recognized chat commands.

Without all five, the audience cannot complete a meaningful interaction loop.

## Implemented and intentionally excluded

Implemented in the current code:

- OAuth login and local token reuse.
- Realtime CHZZK chat event handling.
- A local TLS server implementing the IRC subset used by the game.
- Nickname and IRCv3 message formatting.
- Pass-through of ordinary chat and game commands.
- Special `!say` transformation in the documented `bridge/` entry point.
- Bounded event queue and game reconnection session handling.
- Windows certificate install/remove helpers.

Not part of this product scope:

- A new UI, database, hosted backend or cloud deployment.
- Modification of Dead Cells files or memory.
- Full Twitch IRC compatibility.
- Cross-platform installation.
- Automated EXE release publishing.

## Verification

The code can be checked automatically for dependency installation, syntax and import integrity. Actual product acceptance requires a CHZZK account, OAuth credentials, Windows system configuration and a running copy of Dead Cells. The repository includes a manual checklist, but it does not contain evidence sufficient to claim that this environment completed those live checks.

**TODO: 사용자 확인 필요** — 마지막 실제 CHZZK/Dead Cells 통합 테스트의 날짜, 환경, tested commands and result.

## Product and technical trade-offs

Using the game's existing Streamer Mode minimizes product scope and preserves familiar viewer commands. The cost is a Windows-specific installation involving hosts and trusted certificates. Keeping credentials local avoids operating a backend, but makes setup and secret hygiene part of the user experience. Passing most commands through avoids duplicating game rules, but makes end-to-end game testing essential.

## Current limitations

- System-level setup is more complex than a normal desktop application.
- Platform or game updates can invalidate connection assumptions.
- The canonical implementation is under `bridge/`; the root file is retained only as a compatibility launcher.
- There is no automated live integration test or published executable in this repository snapshot.
- Live reconnect behavior and every supported game command need release-time manual validation.

## Meaningful next steps

1. Run and record the manual acceptance checklist on the supported Windows environment.
2. Capture a short demo showing CHZZK input, bridge logs and the resulting game interaction.
3. Publish a signed or checksum-documented package only after reproducing the integration test.

These steps improve trust and usability without expanding the project into an unrelated product.
