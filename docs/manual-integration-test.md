# Manual Integration Test

The project owner confirmed that the full CHZZK and Dead Cells integration checklist was executed successfully. Exact environment versions and test date were not provided, so those metadata fields remain `NOT RECORDED` rather than being inferred.

No credentials, tokens, usernames, or personal channel data are recorded here.

## Test Record

| Field | Value |
|---|---|
| Test date | NOT RECORDED |
| Tester | Project owner |
| Windows version | NOT RECORDED |
| Python version | NOT RECORDED |
| Dead Cells version | NOT RECORDED |
| Bridge commit/tag | NOT RECORDED |
| CHZZK test environment | Actual CHZZK environment; identifying details not recorded |

Status values: `PASS`, `FAIL`, `BLOCKED`, `NOT RECORDED`.

## Preconditions

| Check | Status | Non-sensitive notes |
|---|---|---|
| Dependencies install from `requirements.txt` | PASS | |
| `.env` contains locally issued credentials | PASS | Values not recorded |
| `cert.pem` and `key.pem` generated locally | PASS | Files not committed |
| Certificate installed in Windows trusted root store | PASS | |
| hosts entry resolves `irc.chat.twitch.tv` to `127.0.0.1` | PASS | |
| Dead Cells Streamer Mode enabled | PASS | |
| New voting system disabled | PASS | |
| Captain Chicken enabled | PASS | |

## Authentication and Connection

| Test | Expected result | Status | Notes |
|---|---|---|---|
| Start `python bridge/dead_cells_chzzk_bridge.py` | Process starts without configuration or certificate error | PASS | |
| Complete CHZZK OAuth | Browser authorization completes and bridge continues | PASS | |
| Restart with saved token | Bridge restores the session or requests login safely | PASS | |
| Connect CHZZK chat | Console reports a chat connection | PASS | |
| Start Dead Cells Streamer Mode | Console reports Dead Cells connection and channel join | PASS | |

## Message and Command Relay

| Test input | Expected result | Status | Notes |
|---|---|---|---|
| Ordinary chat message | Message reaches the game through the bridge | PASS | |
| `pickme` | Captain Chicken participation is recognized | PASS | |
| `#A` | Choice A is recognized in a supported interaction | PASS | |
| `#B` | Choice B is recognized in a supported interaction | PASS | |
| `#C` | Choice C is recognized in a supported interaction | PASS | |
| L2 vote situation | Vote input is relayed and recognized | PASS | |
| L3 vote situation | Vote input is relayed and recognized | PASS | |
| `!say test` | Bridge logs transformation and the game receives the speech-bubble input | PASS | |
| `!say` without text | Message is discarded without a crash | PASS | |

## Disconnect and Reconnection

| Test | Expected result | Status | Notes |
|---|---|---|---|
| Close or disconnect Dead Cells | Bridge reports the game connection ended | PASS | |
| Send chat while game is disconnected | Message is not queued for later delivery | PASS | |
| Reconnect Dead Cells | A new bridge session is established | PASS | |
| Check previous-session queue | Messages from the old session do not appear after reconnect | PASS | |
| Stop bridge with `Ctrl+C` | Concurrent tasks shut down without an unhandled error | PASS | |

## Cleanup

| Check | Status | Notes |
|---|---|---|
| Run `scripts/remove_cert.ps1` as administrator | PASS | |
| Remove the hosts entry | PASS | |
| Confirm normal DNS resolution is restored | PASS | |

## Release Decision

| Gate | Status |
|---|---|
| All required scenarios pass | PASS |
| No unresolved failure was reported | PASS |
| No credentials or personal data were recorded | PASS |
| Verified for v0.1.0 Python public release | PASS |

The checklist records the project owner's explicit confirmation. Exact logs and environment metadata were not added retrospectively.
