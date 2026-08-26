# v0.1.0 Python Public Release — Draft

This draft describes the behavior visible in the current source. It does not publish a GitHub Release.

**Release approval:** Verified for v0.1.0 public release

## Included

- CHZZK OAuth login with local access/refresh token reuse.
- Realtime CHZZK chat event reception.
- Local TLS IRC bridge for Dead Cells Streamer Mode.
- Twitch-style IRC handshake, room state, PING/PONG and `PRIVMSG` output.
- General chat and game-command pass-through, including `pickme` and vote choices.
- `!say` message transformation in `bridge/dead_cells_chzzk_bridge.py`.
- Bounded message queue and game reconnection handling.
- Windows scripts for local certificate installation and removal.

## Requirements and operational impact

- Windows, Python 3.10+, Dead Cells and a CHZZK developer application.
- Administrator access to install a local root certificate and edit the hosts file.
- Local configuration of `.env`; credentials and generated tokens are not included.

## Known limitations

- Source execution only in this repository snapshot; no release EXE is included.
- Windows-only setup documentation.
- Live integration was manually verified; it is not executed in CI and must be repeated after relevant platform or game changes.
- Compatibility may change with CHZZK, `chzzkpy` or Dead Cells updates.
- `bridge/dead_cells_chzzk_bridge.py` is canonical; the root entry point is a compatibility wrapper.

## Release checklist

- [x] Complete live CHZZK OAuth and chat test.
- [x] Complete Dead Cells connection and command test.
- [ ] Verify install and uninstall on a clean Windows environment.
- [x] Add demo media and its link to README.
- [ ] Review the staged commit for secrets and generated files.
- [ ] Tag and publish the release manually.
