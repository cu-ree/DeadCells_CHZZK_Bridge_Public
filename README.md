# 치지직 × Dead Cells 브릿지

**치지직(CHZZK) 채팅을 Dead Cells Streamer Mode에 실시간으로 연결하는 비공식 커뮤니티 도구입니다.**

> 해외에서는 Twitch 기반 시참(시청자 참여) 기능이 활발하지만,  
> 치지직에서는 Dead Cells가 공식 지원되지 않아 아쉬웠습니다.  
> "실시간 채팅을 로컬에서 받아서 게임이 읽게 하면 되지 않을까?"  
> 라는 단순한 생각에서 시작해 실제로 동작하게 됐습니다.

---

## 실제 동작 영상

> https://www.youtube.com/watch?v=OAD_tFJE5Mo

---

## 지원 기능

| 기능 | 상태 |
|------|------|
| `pickme` — Captain Chicken 추첨 참여 | ✅ 동작 확인 |
| `#A` / `#B` / `#C` — L1 투표 | ✅ 동작 확인 |
| L2 / L3 투표 | ✅ 동작 확인 |
| 일반 채팅 메시지 전달 | ✅ 동작 확인 |

---

## 설치 (일반 사용자 — exe 버전)

> exe 버전은 추후 공개. python 버전으로 즐겨주세요.

### 1단계 — 치지직 개발자 앱 생성

1. [치지직 개발자 센터](https://developers.chzzk.naver.com) 접속
2. 새 애플리케이션 생성
3. **권한**: `유저 조회`, `채팅 메시지 조회`
4. **리다이렉트 URI**: `http://localhost:8080`
5. `Client ID`와 `Client Secret` 복사

### 2단계 — 릴리스 ZIP 다운로드 및 압축 해제

> exe 버전은 추후 공개 예정입니다. 현재는 Python 버전으로 진행해 주세요.

### 3단계 — .env 파일 설정

`.env.example`을 `.env`로 복사하고 값을 입력합니다.

```
CLIENT_ID=발급받은_클라이언트ID
CLIENT_SECRET=발급받은_클라이언트_시크릿
REDIRECT_URI=http://localhost:8080
```

### 4단계 — TLS 인증서 생성

콘솔(cmd 또는 PowerShell)에서:

```
DeadCells_CHZZK_Bridge.exe --make-cert
```

### 5단계 — 인증서 신뢰 루트 등록

관리자 PowerShell을 열고:

```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force
.\scripts\install_cert.ps1
```

### 6단계 — hosts 파일 수정 (수동)

메모장을 **관리자로 실행** → `C:\Windows\System32\drivers\etc\hosts` 열기 → 추가:

```
127.0.0.1  irc.chat.twitch.tv
```

### 7단계 — Dead Cells 설정

- 스트리머 모드: **ON**
- 신규 투표 시스템: **OFF**
- 캡틴 치킨: **ON**

### 8단계 — 브릿지 실행

```
DeadCells_CHZZK_Bridge.exe
```

최초 실행 시 브라우저가 열립니다. 치지직 계정으로 로그인 후 앱 권한을 허용하면 채팅 수신이 시작됩니다.

> **Windows Defender 경고가 뜰 경우**: "추가 정보" → "실행" 을 선택하세요.  
> 서명되지 않은 exe이기 때문에 발생하는 정상적인 경고입니다.

---

## 제거 방법

```powershell
# 관리자 PowerShell
.\scripts\remove_cert.ps1
```

이후 hosts 파일에서 `irc.chat.twitch.tv` 줄을 직접 삭제하세요.

---

## 개발자용 Python 직접 실행

Python 환경에서 직접 실행하거나 빌드하려면 [docs/INSTALL.md](docs/INSTALL.md) 를 참고하세요.

---

## 자주 묻는 질문

[docs/FAQ.md](docs/FAQ.md) 를 참고하세요.

---

## 면책 조항

> 본 프로젝트는 비공식 커뮤니티 기반 실험 프로젝트입니다.  
> Motion Twin, Evil Empire, Twitch, NAVER CHZZK와 관련이 없으며 공식 지원 도구가 아닙니다.
>
> 개발 과정에서 확인한 범위 내에서는 게임 파일 수정, 메모리 변조, 멀티플레이 치트 등은 사용하지 않았습니다.
>
> 다만 플랫폼 정책이나 게임사의 운영 방향에 따라 문제가 발생할 가능성을 완전히 배제할 수는 없으며,  
> 관련 요청이나 정책 변경이 있을 경우 프로젝트 공개 및 배포는 언제든 중단될 수 있습니다.

---

## 라이선스

[MIT License](LICENSE)
