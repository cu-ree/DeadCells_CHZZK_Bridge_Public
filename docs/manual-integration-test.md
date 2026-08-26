# Manual Integration Test

This checklist is the release gate for behavior that CI cannot safely exercise. Do not enter credentials, tokens, usernames or personal channel data in this document. Record only versions, status and non-sensitive observations.

## Test Record

| Field | Value |
|---|---|
| Test date | NOT TESTED |
| Tester | NOT TESTED |
| Windows version | NOT TESTED |
| Python version | NOT TESTED |
| Dead Cells version | NOT TESTED |
| Bridge commit/tag | NOT TESTED |
| CHZZK test environment | NOT TESTED |

Status values: `NOT TESTED`, `PASS`, `FAIL`, `BLOCKED`.

## Preconditions

| Check | Status | Non-sensitive notes |
|---|---|---|
| Dependencies install from `requirements.txt` | NOT TESTED | |
| `.env` contains locally issued credentials | NOT TESTED | Do not paste values |
| `cert.pem` and `key.pem` generated locally | NOT TESTED | |
| Certificate installed in Windows trusted root store | NOT TESTED | |
| hosts entry resolves `irc.chat.twitch.tv` to `127.0.0.1` | NOT TESTED | |
| Dead Cells Streamer Mode enabled | NOT TESTED | |
| New voting system disabled | NOT TESTED | |
| Captain Chicken enabled | NOT TESTED | |

## Authentication and Connection

| Test | Expected result | Status | Notes |
|---|---|---|---|
| Start `python bridge/dead_cells_chzzk_bridge.py` | Process starts without configuration or certificate error | NOT TESTED | |
| Complete CHZZK OAuth | Browser authorization completes and bridge continues | NOT TESTED | |
| Restart with saved token | Bridge restores the session or requests login safely | NOT TESTED | |
| Connect CHZZK chat | Console reports a chat connection | NOT TESTED | |
| Start Dead Cells Streamer Mode | Console reports Dead Cells connection and channel join | NOT TESTED | |

## Message and Command Relay

Use a test channel and avoid recording real viewer identities.

| Test input | Expected result | Status | Notes |
|---|---|---|---|
| Ordinary chat message | Message reaches the game through the bridge | NOT TESTED | |
| `pickme` | Captain Chicken participation is recognized | NOT TESTED | |
| `#A` | Choice A is recognized in a supported interaction | NOT TESTED | |
| `#B` | Choice B is recognized in a supported interaction | NOT TESTED | |
| `#C` | Choice C is recognized in a supported interaction | NOT TESTED | |
| L2 vote situation | Vote input is relayed and recognized | NOT TESTED | |
| L3 vote situation | Vote input is relayed and recognized | NOT TESTED | |
| `!say test` | Bridge logs transformation and the game receives the speech-bubble input | NOT TESTED | |
| `!say` without text | Message is discarded without a crash | NOT TESTED | |

## Disconnect and Reconnection

| Test | Expected result | Status | Notes |
|---|---|---|---|
| Close or disconnect Dead Cells | Bridge reports the game connection ended | NOT TESTED | |
| Send chat while game is disconnected | Message is not queued for later delivery | NOT TESTED | |
| Reconnect Dead Cells | A new bridge session is established | NOT TESTED | |
| Check previous-session queue | Messages from the old session do not appear after reconnect | NOT TESTED | |
| Stop bridge with `Ctrl+C` | Concurrent tasks shut down without an unhandled error | NOT TESTED | |

## Cleanup

| Check | Status | Notes |
|---|---|---|
| Run `scripts/remove_cert.ps1` as administrator | NOT TESTED | |
| Remove the hosts entry | NOT TESTED | |
| Confirm normal DNS resolution is restored | NOT TESTED | |

## Release Decision

| Gate | Status |
|---|---|
| All required scenarios pass | NOT TESTED |
| Failures have linked issues or release notes | NOT TESTED |
| No credentials or personal data were recorded | NOT TESTED |
| Approved for v0.1.0 Python public release | NOT TESTED |
