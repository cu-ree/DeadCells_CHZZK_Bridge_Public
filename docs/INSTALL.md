# 설치 및 실행 가이드

현재 저장소에서 지원하는 설치 방식은 Python 소스 실행입니다. 배포 EXE와 EXE 빌드 스크립트는 포함되어 있지 않습니다.

## 요구 사항

- Windows 10/11
- Python 3.10 이상
- Dead Cells
- CHZZK 개발자 애플리케이션과 사용자 계정
- 인증서 저장소와 hosts 파일을 변경할 관리자 권한

## 1. CHZZK 애플리케이션 생성

1. [CHZZK 개발자 센터](https://chzzk.naver.com/developers)에서 애플리케이션을 생성합니다.
2. 사용자 조회 및 채팅 메시지 조회에 필요한 권한을 설정합니다.
3. Redirect URI를 `http://localhost:8080`으로 등록합니다.
4. Client ID와 Client Secret을 발급받습니다.

## 2. Python 환경 구성

```powershell
python -m venv .venv
\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env`에 발급받은 값을 입력합니다.

```dotenv
CLIENT_ID=your_client_id
CLIENT_SECRET=your_client_secret
REDIRECT_URI=http://localhost:8080
```

`.env`와 실행 중 생성되는 `token.json`을 공유하거나 커밋하지 마세요.

## 3. TLS 인증서 생성 및 설치

```powershell
python scripts/make_cert.py
Set-ExecutionPolicy Bypass -Scope Process -Force
.\scripts\install_cert.ps1
```

생성되는 `cert.pem`과 `key.pem`은 Git에서 제외됩니다. 특히 `key.pem`은 공개하면 안 됩니다.

## 4. hosts 라우팅 설정

관리자 권한으로 `C:\Windows\System32\drivers\etc\hosts`를 열고 다음 줄을 추가합니다.

```text
127.0.0.1  irc.chat.twitch.tv
```

이 설정은 Dead Cells가 Twitch IRC 대신 이 컴퓨터의 브릿지에 연결하도록 만듭니다.

## 5. Dead Cells 설정

- Streamer Mode: ON
- 신규 투표 시스템: OFF
- Captain Chicken: ON

## 6. 브릿지 실행

```powershell
python bridge/dead_cells_chzzk_bridge.py
```

최초 실행 시 브라우저에서 CHZZK 로그인과 권한 승인을 완료합니다. 이후 토큰은 `token.json`에 저장됩니다.

## 7. 수동 검증

현재 자동 통합 테스트는 없습니다.

1. 콘솔에서 CHZZK 채팅 연결을 확인합니다.
2. Dead Cells 실행 후 로컬 브릿지 연결 완료를 확인합니다.
3. 일반 메시지와 `pickme`를 입력해 게임 반영을 확인합니다.
4. 투표 상황에서 `#A`, `#B`, `#C`를 확인합니다.
5. `!say 테스트`의 말풍선 입력 변환을 확인합니다.

프로젝트 소유자가 실제 CHZZK와 Dead Cells 환경에서 이 체크리스트를 완료했습니다. 정확한 당시 버전 정보는 기록되지 않았으므로, 플랫폼·게임·의존성 변경 후에는 [수동 통합 테스트](manual-integration-test.md)를 다시 수행하세요.

## 문제 해결

| 증상 | 확인 사항 |
|---|---|
| 인증서를 찾을 수 없음 | `cert.pem`, `key.pem` 생성 위치 |
| 443 포트 바인딩 실패 | 관리자 권한, 다른 프로세스의 포트 사용 여부 |
| Dead Cells가 연결되지 않음 | hosts 항목, 인증서 설치, 브릿지 실행 순서 |
| OAuth 로그인 실패 | `.env` 값과 Redirect URI 일치 여부 |
| 저장 토큰 복원 실패 | `token.json` 삭제 후 재인증 |

## 제거

```powershell
.\scripts\remove_cert.ps1
```

그 뒤 hosts 파일에서 `127.0.0.1  irc.chat.twitch.tv` 줄을 직접 삭제합니다. 필요하면 `.env`, `token.json`, `cert.pem`, `key.pem`도 로컬에서 삭제합니다.
