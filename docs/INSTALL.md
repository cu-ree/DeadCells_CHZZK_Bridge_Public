# 설치 가이드

---

### A-1. 치지직 개발자 앱 생성

1. [치지직 개발자 센터](https://developers.chzzk.naver.com) 접속
2. 새 애플리케이션 생성
3. **권한 설정**: `유저 조회`, `채팅 메시지 조회` 체크
4. **리다이렉트 URI**: `http://localhost:8080` 등록
5. `Client ID`와 `Client Secret` 복사

### A-2. .env 파일 설정

`.env.example` 파일을 복사해서 `.env` 파일을 만듭니다.

```
CLIENT_ID=발급받은_클라이언트ID
CLIENT_SECRET=발급받은_클라이언트_시크릿
REDIRECT_URI=http://localhost:8080
```

### A-3. TLS 인증서 생성

콘솔(cmd 또는 PowerShell)에서 exe가 있는 폴더로 이동 후 실행:

```
DeadCells_CHZZK_Bridge.exe --make-cert
```

같은 폴더에 `cert.pem`과 `key.pem`이 생성됩니다.

### A-4. 인증서 신뢰 루트 등록

관리자 PowerShell을 열고 실행:

```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force
.\scripts\install_cert.ps1
```

### A-5. hosts 파일 수정 (수동)

메모장을 **관리자로 실행**하여 다음 파일을 엽니다:

```
C:\Windows\System32\drivers\etc\hosts
```

파일 맨 아래에 추가:

```
127.0.0.1  irc.chat.twitch.tv
```

### A-6. Dead Cells 설정

Dead Cells 내 스트리머 모드 설정:

- **스트리머 모드**: ON
- **신규 투표 시스템**: **OFF**
- **캡틴 치킨**: ON

### A-7. 브릿지 실행

최초 실행 시 브라우저가 열립니다. 치지직 계정으로 로그인 후 앱 권한을 허용하면 채팅 수신이 시작됩니다.

> **Windows Defender 경고**: "추가 정보" → "실행" 으로 통과하세요.  
> 서명되지 않은 exe라서 발생하는 정상 경고입니다.

### A-8. 연결 확인

1. Dead Cells 실행 → 스트리머 모드 활성화
2. 콘솔에 `[연동] Dead Cells 연결 완료!` 확인
3. 치지직 채팅에서 `pickme` 입력
4. 콘솔에 `[시참] pickme 감지!` 및 `[연동]` 로그 확인
5. Dead Cells 화면에서 Captain Chicken 추첨 참여 확인

---

## 방법 B — Python 직접 실행 (개발자용)

### B-1. Python 3.10 이상 설치

[python.org](https://www.python.org/downloads/) 에서 설치합니다.

### B-2. 패키지 설치

```powershell
pip install -r requirements.txt
```

### B-3. 이후 단계

A-1 ~ A-7과 동일하게 진행합니다.  
단, A-4 대신 다음 명령을 사용합니다:

```powershell
python scripts/make_cert.py
```

### B-4. 브릿지 실행

```powershell
python bridge/dead_cells_chzzk_bridge.py
```


---

## 제거 방법

```powershell
# 관리자 PowerShell
.\scripts\remove_cert.ps1
```

이후 hosts 파일에서 `irc.chat.twitch.tv` 줄을 직접 삭제하세요.

---

## 문제 해결

| 증상 | 확인 사항 |
|------|----------|
| `[ERROR] 인증서 파일 없음` | `--make-cert` 또는 `make_cert.py` 실행 여부 |
| Dead Cells 연결 안 됨 | hosts 수정 여부, 인증서 설치 여부 |
| OAuth 로그인 실패 | `.env`의 REDIRECT_URI와 개발자 앱 설정 일치 여부 |
| `pickme` Dead Cells 미인식 | 신규 투표 시스템 OFF 여부 |
| token.json 오류 | `token.json` 삭제 후 재실행 (재인증) |
| exe 실행 즉시 종료 | `.env` 파일이 exe와 같은 폴더에 있는지 확인 |

자세한 내용은 [FAQ.md](FAQ.md) 를 참고하거나 GitHub Issues로 문의하세요.
