# Dead Cells CHZZK Bridge

CHZZK 실시간 채팅을 Dead Cells Streamer Mode가 이해하는 Twitch IRC 형태로 변환하는 Windows용 로컬 실시간 브릿지입니다.

> 비공식 커뮤니티 프로젝트입니다. Motion Twin, Evil Empire, Twitch, NAVER CHZZK와 관련이 없으며 공식 지원 도구가 아닙니다.

## Demo / YouTube

▶️ [Watch the Dead Cells × CHZZK bridge demo on YouTube](https://www.youtube.com/watch?v=OAD_tFJE5Mo&t=1578s)

전체 영상 중 실제 브릿지 동작을 확인할 수 있는 구간으로 연결됩니다.

## Why / Problem

Dead Cells Streamer Mode는 Twitch IRC 서버의 채팅 입력을 기대하지만 CHZZK 채팅과 직접 호환되지 않습니다. 이 프로젝트는 CHZZK 인증과 실시간 채팅 수신을 담당하고, 게임이 접속하려는 Twitch IRC 주소를 로컬 TLS 서버로 라우팅해 메시지를 전달합니다.

## Investigation & Debugging Approach

This project did not start with code generation. I first investigated the runtime behavior and connection path used by Dead Cells Streamer Mode, reproduced the integration failures, and narrowed down where the Twitch-compatible flow and CHZZK stopped matching.

The development cycle was iterative:

```text
Observe failure
→ trace the connection path
→ isolate the failing boundary
→ form a hypothesis
→ change one part of the bridge
→ verify it with the real Dead Cells and CHZZK environment
→ repeat
```

AI coding agents accelerated implementation, code investigation, error interpretation, and hypothesis review. The network investigation, problem framing, runtime experiments, validation, and final technical decisions remained human-led.

## What it does

1. CHZZK OAuth로 사용자를 인증하고 토큰을 로컬에 저장합니다.
2. CHZZK 채팅 이벤트를 실시간으로 수신합니다.
3. 닉네임과 메시지를 Twitch IRC 호환 형식으로 변환합니다.
4. 로컬 TLS IRC 서버가 Dead Cells의 연결과 PING/PONG을 처리합니다.
5. 일반 채팅, `pickme`, `#A`/`#B`/`#C`와 같은 게임 명령을 전달합니다.
6. `!say 메시지`는 게임 채널 멘션이 포함된 말풍선 입력으로 변환합니다.

## Architecture

```mermaid
flowchart LR
    A[CHZZK OAuth / Chat] --> B[Event handler]
    B --> C[Message translation]
    C --> D[Bounded async queue]
    D --> E[Local TLS IRC bridge :443]
    E --> F[Dead Cells Streamer Mode]
    G[hosts: irc.chat.twitch.tv to 127.0.0.1] --> E
```

인증·런타임·메시지 흐름은 [Architecture](docs/architecture.md)에 자세히 설명합니다.

## Key Features

- CHZZK OAuth 인증 및 로컬 토큰 재사용
- CHZZK 실시간 채팅 이벤트 수신
- Twitch IRC handshake, channel join, PING/PONG 처리
- CHZZK 닉네임의 IRC 호환 ID 변환
- 일반 채팅과 게임용 명령 전달
- 최대 100개 메시지의 bounded queue와 재연결 시 이전 메시지 폐기
- 로컬 자체 서명 인증서 생성·설치·제거 지원
- Windows 실행 환경 지원

## Technical Challenges & Decisions

- 게임 자체를 수정하지 않고 `hosts`와 로컬 TLS 서버로 기존 Streamer Mode 접속을 수용합니다.
- CHZZK 이벤트를 게임이 기대하는 IRCv3 `PRIVMSG`로 변환합니다.
- 재연결 세션 ID와 bounded queue로 끊어진 연결에 오래된 메시지가 전달되는 것을 방지합니다.
- OAuth 비밀정보, 토큰, 인증서 개인키는 로컬 파일로만 관리하고 Git에서 제외합니다.

결정의 제약과 trade-off는 [Technical Decisions](docs/technical-decisions.md)를 참고하세요.

## Tech Stack

- Python 3.10+
- `chzzkpy`: CHZZK OAuth 및 채팅 연결
- `asyncio`: CHZZK 수신과 로컬 IRC 서버의 동시 실행
- `python-dotenv`: 로컬 자격 증명 구성
- `pyOpenSSL`: 로컬 TLS 인증서 생성
- PowerShell: Windows 인증서 저장소 설치 및 제거

## Installation / Usage

### 현재 제공 상태

| 방식 | 상태 |
|---|---|
| Python 소스 실행 | 현재 사용 가능 |
| 실행 파일(EXE) | 저장소에 미배포 / 빌드 절차 미제공 |

공식 진입점은 `bridge/dead_cells_chzzk_bridge.py`입니다. 루트의 동명 파일은 이전 실행 경로를 유지하기 위한 compatibility wrapper입니다.

### 빠른 시작

1. CHZZK 개발자 센터에서 애플리케이션을 만들고 Redirect URI를 `http://localhost:8080`으로 등록합니다.
2. 환경을 구성합니다.

```powershell
Copy-Item .env.example .env
# .env에 CLIENT_ID와 CLIENT_SECRET 입력
python -m venv .venv
\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

3. 로컬 인증서를 생성하고 관리자 PowerShell에서 설치합니다.

```powershell
python scripts/make_cert.py
.\scripts\install_cert.ps1
```

4. 관리자 권한으로 `C:\Windows\System32\drivers\etc\hosts`에 다음 줄을 추가합니다.

```text
127.0.0.1  irc.chat.twitch.tv
```

5. Dead Cells에서 Streamer Mode와 Captain Chicken을 켜고 신규 투표 시스템을 끈 뒤 브릿지를 실행합니다.

```powershell
python bridge/dead_cells_chzzk_bridge.py
```

전체 설치·검증·제거 절차는 [Installation Guide](docs/INSTALL.md)를 따르세요.

## Project Status

- 소스 코드 기반 Windows 로컬 브릿지 구현: 완료
- Python 정적 컴파일 검증: 자동화
- 실제 CHZZK 및 Dead Cells 통합: 사용자 환경에서 수동 검증 완료
- 배포 EXE 및 GitHub Release: 현재 저장소에는 없음
- 자동 통합 테스트: 외부 인증, 게임 실행, 관리자 권한이 필요해 CI 범위에서 제외

## Documentation

- [Architecture](docs/architecture.md)
- [Technical Decisions](docs/technical-decisions.md)
- [AI-assisted Development](docs/ai-assisted-development.md)
- [Debugging Case Study — network investigation, failure isolation, and iterative validation](docs/debugging-case-study.md)
- [Product Case Study](docs/product-case-study.md)
- [Installation Guide](docs/INSTALL.md)
- [Manual Integration Test](docs/manual-integration-test.md)
- [FAQ](docs/FAQ.md)
- [v0.1.0 Release Notes Draft](docs/release-notes-v0.1.0.md)

## Disclaimer

이 도구는 `irc.chat.twitch.tv`를 로컬 컴퓨터로 라우팅하고 자체 서명 인증서를 Windows 신뢰 루트에 설치해야 합니다. 사용 후 [제거 절차](docs/INSTALL.md#제거)를 수행할 수 있습니다. 플랫폼이나 게임 업데이트로 동작이 바뀔 수 있으며, 자격 증명과 토큰은 사용자 책임으로 관리해야 합니다.

## License

[MIT License](LICENSE)
