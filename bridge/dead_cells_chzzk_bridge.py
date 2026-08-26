"""
Dead Cells CHZZK Bridge

=== 실행 전 체크리스트 ===
1. hosts 파일에 등록 확인:
       127.0.0.1  irc.chat.twitch.tv
2. 연결 인증서 신뢰 등록 완료 확인 (scripts/install_cert.ps1)
3. cert.pem, key.pem 존재 확인 (--make-cert 로 생성)
4. Dead Cells 설정:
       스트리머 모드 ON
       신규 투표 시스템 OFF
       캡틴 치킨 ON

=== 실행 순서 ===
1. 패키지 설치:
       pip install -r requirements.txt
2. .env 파일 확인 (CLIENT_ID, CLIENT_SECRET, REDIRECT_URI)
3. python bridge/dead_cells_chzzk_bridge.py
4. 최초 실행 시: 브라우저에서 치지직 계정 로그인 → 앱 권한 허용
5. Dead Cells 실행 후 스트리머 모드 활성화
6. 치지직 채팅에서 pickme 입력 → Dead Cells 추첨 확인

=== 로그 예시 ===
    [치지직] 닉네임: 메시지
    [연동]   닉네임님의 메시지를 게임으로 전달했습니다
    [시참]   pickme 감지!
"""

import asyncio
import hashlib
import json
import os
import re
import ssl
import sys
import time
import uuid
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv

# PyInstaller exe 실행 시 exe 위치를 프로젝트 루트로, 스크립트 실행 시 bridge/의 2단계 상위를 루트로 사용
if getattr(sys, "frozen", False):
    ROOT = Path(sys.executable).parent
else:
    ROOT = Path(__file__).resolve().parent.parent

load_dotenv(ROOT / ".env")

# ── 설정 ────────────────────────────────────────────────────────────────────────

CLIENT_ID = os.getenv("CLIENT_ID", "").strip()
CLIENT_SECRET = os.getenv("CLIENT_SECRET", "").strip()
REDIRECT_URI = os.getenv("REDIRECT_URI", "http://localhost:8080").strip()

CERT_FILE = str(ROOT / "cert.pem")
KEY_FILE  = str(ROOT / "key.pem")
IRC_PORT = 443
MSG_MAX_LEN = 300
TOKEN_FILE = ROOT / "token.json"


# ── 환경 검증 ────────────────────────────────────────────────────────────────────

def validate_env() -> None:
    missing = [n for n, v in [
        ("CLIENT_ID", CLIENT_ID),
        ("CLIENT_SECRET", CLIENT_SECRET),
        ("REDIRECT_URI", REDIRECT_URI),
    ] if not v]
    if missing:
        print(f"[오류] .env 파일에 다음 항목이 없습니다: {', '.join(missing)}")
        sys.exit(1)
    for fname in (CERT_FILE, KEY_FILE):
        if not Path(fname).exists():
            print(f"[오류] 연동 인증서를 찾을 수 없습니다: {fname}")
            print("       먼저 --make-cert 옵션으로 인증서를 생성해 주세요.")
            sys.exit(1)


# ── 닉네임 변환 ──────────────────────────────────────────────────────────────────

def sanitize_nick(nickname: str) -> str:
    """치지직 닉네임 → Twitch IRC 호환 ASCII ID 변환.

    Twitch nick 규칙: 소문자, 숫자, 언더스코어, 최대 25자.
    ASCII 변환 후 빈 문자열이면 MD5 해시 prefix를 사용.
    """
    safe = re.sub(r"[^a-z0-9_]", "", nickname.lower())
    if not safe:
        h = hashlib.md5(nickname.encode("utf-8")).hexdigest()[:8]
        safe = f"viewer_{h}"
    return safe[:25]


def escape_tag(value: str) -> str:
    """IRCv3 태그 값에서 ;, 공백, \\ 를 _ 로 치환."""
    return re.sub(r"[;\s\\]", "_", value)


def transform_chzzk_message_for_dead_cells(content: str, channel: str | None) -> str | None:
    """치지직 채팅 메시지를 Dead Cells에 전달할 메시지로 변환."""
    command, sep, rest = content.partition(" ")
    if command.lower() != "!say":
        return content

    message = rest.strip() if sep else ""
    if not message:
        return None

    mention_target = (channel or "").lstrip("#")
    transformed = f"@{mention_target} {message}"[:MSG_MAX_LEN]
    print(f"[시참] 말풍선 메시지 변환: {content} → {transformed}")
    return transformed


# ── IRC 프로토콜 헬퍼 ────────────────────────────────────────────────────────────

def irc_send(writer: asyncio.StreamWriter, line: str) -> None:
    writer.write((line + "\r\n").encode("utf-8"))


def send_welcome(writer: asyncio.StreamWriter, nick: str) -> None:
    irc_send(writer, f":tmi.twitch.tv 001 {nick} :Welcome, GLHF!")
    irc_send(writer, f":tmi.twitch.tv 002 {nick} :Your host is tmi.twitch.tv")
    irc_send(writer, f":tmi.twitch.tv 003 {nick} :This server is rather new")
    irc_send(writer, f":tmi.twitch.tv 004 {nick} :-")
    irc_send(writer, f":tmi.twitch.tv 375 {nick} :-")
    irc_send(writer, f":tmi.twitch.tv 372 {nick} :You are in a maze of twisty passages.")
    irc_send(writer, f":tmi.twitch.tv 376 {nick} :>")
    irc_send(
        writer,
        f"@badge-info=;badges=;color=;display-name={nick};emote-sets=0;"
        f"user-id=12345678;user-type= :tmi.twitch.tv GLOBALUSERSTATE",
    )


def send_join_state(writer: asyncio.StreamWriter, nick: str, channel: str) -> None:
    irc_send(writer, f":{nick}!{nick}@{nick}.tmi.twitch.tv JOIN {channel}")
    irc_send(writer, f":{nick}.tmi.twitch.tv 353 {nick} = {channel} :{nick}")
    irc_send(writer, f":{nick}.tmi.twitch.tv 366 {nick} {channel} :End of /NAMES list")
    irc_send(
        writer,
        f"@badge-info=;badges=broadcaster/1;color=;display-name={nick};"
        f"emote-sets=0;mod=0;subscriber=0;user-type= :tmi.twitch.tv USERSTATE {channel}",
    )
    irc_send(
        writer,
        f"@emote-only=0;followers-only=-1;r9k=0;room-id=12345678;slow=0;subs-only=0 "
        f":tmi.twitch.tv ROOMSTATE {channel}",
    )


def send_privmsg(
    writer: asyncio.StreamWriter,
    channel: str,
    safe_nick: str,
    display_name: str,
    message: str,
) -> None:
    msg_id = str(uuid.uuid4())
    ts = int(time.time() * 1000)
    # 동일 닉네임이면 동일 user-id를 유지하도록 해시 기반 생성
    user_id = int(hashlib.md5(safe_nick.encode()).hexdigest()[:7], 16) % 90_000_000 + 10_000_000
    display_tag = escape_tag(display_name)
    irc_send(
        writer,
        f"@badge-info=;badges=;color=;display-name={display_tag};emotes=;"
        f"first-msg=0;flags=;id={msg_id};"
        f"mod=0;returning-chatter=0;room-id=12345678;subscriber=0;"
        f"tmi-sent-ts={ts};turbo=0;user-id={user_id};user-type= "
        f":{safe_nick}!{safe_nick}@{safe_nick}.tmi.twitch.tv PRIVMSG {channel} :{message}",
    )


# ── IRC 서버 ─────────────────────────────────────────────────────────────────────

def _writer_is_alive(writer: asyncio.StreamWriter) -> bool:
    """writer가 아직 쓰기 가능한 상태인지 확인."""
    if writer.is_closing():
        return False
    transport = writer.transport
    if transport is None:
        return False
    if transport.is_closing():
        return False
    return True


async def _irc_read_loop(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
) -> None:
    """Dead Cells → 브릿지 방향: PING/PONG 처리, PRIVMSG 로그."""
    buf = ""
    while True:
        data = await reader.read(4096)
        if not data:
            break
        buf += data.decode("utf-8", errors="replace")
        while "\n" in buf:
            line, buf = buf.split("\n", 1)
            line = line.strip()
            if not line:
                continue
            if line.startswith("PING"):
                payload = line.split(" ", 1)[1] if " " in line else ":tmi.twitch.tv"
                irc_send(writer, f"PONG {payload}")
                await writer.drain()
            elif line.startswith("PRIVMSG"):
                print(f"[게임] {line}")


async def _irc_write_loop(
    writer: asyncio.StreamWriter,
    channel: str,
    queue: asyncio.Queue,
    state: dict,
    session_id: int,
) -> None:
    """큐 → Dead Cells 방향: 치지직 채팅 메시지를 PRIVMSG로 전송."""
    while True:
        nick_orig, content = await queue.get()

        # 세션 ID가 바뀌면 이 루프는 구 연결 소속 — 즉시 종료
        if state["session_id"] != session_id:
            break

        # writer가 이미 닫혔으면 전송 불가
        if not _writer_is_alive(writer):
            state["connected"] = False
            print("[연동] 게임 연결이 끊겼습니다. Dead Cells 재연결을 기다립니다.")
            break

        safe_nick = sanitize_nick(nick_orig)
        try:
            send_privmsg(writer, channel, safe_nick, nick_orig, content)
            await writer.drain()
            print(f"[연동] {nick_orig}: {content}")
        except Exception:
            state["connected"] = False
            print("[연동] 게임 연결이 끊겼습니다. Dead Cells 재연결을 기다립니다.")
            break


async def handle_irc_client(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
    queue: asyncio.Queue,
    state: dict,
) -> None:
    addr = writer.get_extra_info("peername")
    print(f"\n[연결] Dead Cells 연결됨: {addr}")

    # 연결마다 세션 ID를 갱신 — 이전 write_loop가 새 연결에 간섭하지 않게 한다
    session_id = state["session_id"] = state["session_id"] + 1

    nick: str | None = None
    channel: str | None = None
    buf = ""

    try:
        # ── 핸드셰이크: 각 명령 수신 즉시 응답 (v4 검증 플로우와 동일) ────────
        # Dead Cells는 NICK 이후 서버 welcome을 기다린 뒤 CAP REQ / JOIN을 보낸다.
        # JOIN 수신 전까지 welcome을 미루면 Dead Cells가 응답을 기다리다 타임아웃.
        while channel is None:
            data = await asyncio.wait_for(reader.read(4096), timeout=120.0)
            if not data:
                print("[연결] Dead Cells 연결이 도중에 끊겼습니다")
                return

            buf += data.decode("utf-8", errors="replace")
            while "\n" in buf:
                line, buf = buf.split("\n", 1)
                line = line.strip()
                if not line:
                    continue

                if line.startswith("PASS"):
                    pass  # OAuth 토큰 무시 (로컬 서버)

                elif line.startswith("NICK"):
                    nick = line.split(" ", 1)[1].strip()
                    print(f"[연결] Dead Cells 세션 확인: {nick}")
                    # NICK 수신 즉시 welcome 전송 — Dead Cells가 이후 명령을 보낸다
                    send_welcome(writer, nick)
                    await writer.drain()

                elif line.startswith("CAP REQ"):
                    cap = line.replace("CAP REQ", "").strip()
                    irc_send(writer, f":tmi.twitch.tv CAP * ACK :{cap}")
                    await writer.drain()

                elif line.startswith("JOIN"):
                    channel = line.split(" ", 1)[1].strip()
                    print(f"[연결] Dead Cells 채널 입장: {channel}")
                    send_join_state(writer, nick, channel)
                    await writer.drain()

        state["connected"] = True
        state["channel"] = channel
        print(f"[연동] Dead Cells 연결 완료!  채널: {channel}")
        print("[연동] 치지직 채팅을 게임으로 전달합니다.\n")

        # ── 3단계: 수신(PING처리) / 송신(PRIVMSG) 병렬 실행 ─────────────────
        read_task = asyncio.create_task(_irc_read_loop(reader, writer))
        write_task = asyncio.create_task(_irc_write_loop(writer, channel, queue, state, session_id))

        # read_task가 끝나면 Dead Cells가 끊긴 것 → write_task 취소
        await read_task
        write_task.cancel()
        await asyncio.gather(write_task, return_exceptions=True)

    except asyncio.TimeoutError:
        print("[연동] Dead Cells 연결 대기 시간이 초과됐습니다")
    except asyncio.CancelledError:
        raise
    except Exception as e:
        print(f"[오류] Dead Cells 연결 중 문제가 발생했습니다: {e}")
    finally:
        state["connected"] = False
        state["channel"] = None
        # 재접속 시 이전 세션의 오래된 메시지가 전달되지 않도록 큐 비우기
        drained = 0
        while not queue.empty():
            try:
                queue.get_nowait()
                drained += 1
            except asyncio.QueueEmpty:
                break
        if drained:
            print(f"[연동] 이전 채팅 {drained}개를 초기화했습니다")
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass
        print("[연동] Dead Cells 연결이 종료됐습니다. 재연결 대기 중...\n")


async def run_irc_server(queue: asyncio.Queue, state: dict) -> None:
    ssl_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ssl_ctx.load_cert_chain(certfile=CERT_FILE, keyfile=KEY_FILE)

    server = await asyncio.start_server(
        lambda r, w: handle_irc_client(r, w, queue, state),
        host="0.0.0.0",
        port=IRC_PORT,
        ssl=ssl_ctx,
    )
    print(f"[연동] 게임 연결 대기 중 (포트 {IRC_PORT})")
    print("[연동] Dead Cells 실행 후 스트리머 모드를 활성화하세요.\n")

    async with server:
        await server.serve_forever()


# ── 치지직 인증 ──────────────────────────────────────────────────────────────────

def load_token() -> dict | None:
    if not TOKEN_FILE.exists():
        return None
    try:
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if data.get("access_token") and data.get("refresh_token") else None
    except (json.JSONDecodeError, IOError):
        return None


def save_token(access_token_obj) -> None:
    data = {
        "access_token": access_token_obj.access_token,
        "refresh_token": access_token_obj.refresh_token,
        "token_type": getattr(access_token_obj, "token_type", "Bearer"),
        "expires_in": getattr(access_token_obj, "expires_in", 86400),
    }
    try:
        with open(TOKEN_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        print("[계정] 로그인 정보를 저장했습니다")
    except IOError as e:
        print(f"[경고] 로그인 정보 저장 실패: {e}")


async def restore_user_client(client, token_data: dict):
    """저장된 token.json으로 UserClient 복원 (chzzkpy 내부 API 사용)."""
    try:
        from chzzkpy.authorization import AccessToken
        from chzzkpy.http import ChzzkOpenAPISession

        if client.http is None:
            client.http = ChzzkOpenAPISession(client.client_id, client.client_secret)

        access_token = AccessToken(
            access_token=token_data["access_token"],
            refresh_token=token_data["refresh_token"],
            token_type=token_data.get("token_type", "Bearer"),
            expires_in=token_data.get("expires_in", 86400),
        )
        return await client.get_user_client(access_token)
    except Exception:
        print("[계정] 저장된 로그인 정보가 만료됐습니다. 다시 로그인합니다.")
        TOKEN_FILE.unlink(missing_ok=True)
        return None


async def do_login(client) -> object:
    parsed = urlparse(REDIRECT_URI)
    host = parsed.hostname or "localhost"
    port = parsed.port or 8080

    print("\n[계정] 브라우저가 열립니다. 치지직 계정으로 로그인 후 앱 권한을 허용하세요.")
    print("[계정] 로그인 완료 후 브릿지가 자동으로 연결됩니다.\n")

    try:
        user_client = await client.login(
            redirect_url=REDIRECT_URI,
            remote_host=host,
            remote_port=port,
        )
    except Exception as e:
        print(f"[오류] 로그인에 실패했습니다: {e}")
        print("[안내] .env의 REDIRECT_URI와 치지직 개발자 앱의 리다이렉트 URI가 일치하는지 확인하세요.")
        sys.exit(1)

    save_token(user_client.access_token)
    return user_client


# ── 치지직 채팅 수신 ──────────────────────────────────────────────────────────────

async def run_chzzk_chat(client, user_client, queue: asyncio.Queue, state: dict) -> None:
    from chzzkpy import Message, UserPermission

    @client.event
    async def on_chat(message: Message):
        try:
            nick = message.profile.nickname if message.profile else "viewer"
        except AttributeError:
            nick = "viewer"

        content = (message.content or "").strip()
        if not content:
            return

        content = content[:MSG_MAX_LEN]
        print(f"[치지직] {nick}: {content}")

        if content.lower() == "pickme":
            print("[시참] pickme 감지!")

        if state["connected"]:
            dead_cells_content = transform_chzzk_message_for_dead_cells(
                content,
                state.get("channel"),
            )
            if dead_cells_content is None:
                return

            try:
                queue.put_nowait((nick, dead_cells_content))
            except asyncio.QueueFull:
                print(f"[경고] 처리 중인 메시지가 너무 많아 건너뜁니다: {content[:40]!r}")

    @client.event
    async def on_error(error: Exception):
        print(f"[오류] 채팅 연결 오류: {error}")

    channel = (
        getattr(user_client, "channel_name", None)
        or getattr(user_client, "channel_id", "")
        or "알 수 없음"
    )
    print(f"[치지직] 채팅 연결됨 (채널: {channel})")
    print("[치지직] Dead Cells 실행 전까지 채팅은 콘솔에만 표시됩니다.\n")

    try:
        await user_client.connect(UserPermission(chat=True))
    except asyncio.CancelledError:
        # aiohttp ClientSession 정리 (Unclosed client session 경고 억제)
        try:
            gw = getattr(user_client, "_gateway", None)
            if gw:
                session = getattr(gw, "session", None)
                if session and not getattr(session, "closed", True):
                    await session.close()
        except Exception:
            pass
        raise
    except Exception as e:
        print(f"[오류] 치지직 채팅 연결 오류: {e}")
        raise


# ── 메인 ─────────────────────────────────────────────────────────────────────────

async def main() -> None:
    validate_env()

    try:
        from chzzkpy import Client
    except ImportError:
        print("[오류] 필수 패키지가 없습니다. pip install -r requirements.txt 를 실행하세요.")
        sys.exit(1)

    queue: asyncio.Queue = asyncio.Queue(maxsize=100)
    state: dict = {"connected": False, "channel": None, "session_id": 0}

    # ── 치지직 OAuth 인증 ────────────────────────────────────────────────────
    chzzk_client = Client(CLIENT_ID, CLIENT_SECRET)

    user_client = None
    token_data = load_token()
    if token_data:
        print("[계정] 저장된 로그인 정보를 사용합니다")
        user_client = await restore_user_client(chzzk_client, token_data)

    if user_client is None:
        user_client = await do_login(chzzk_client)

    # ── IRC 서버 + 치지직 채팅 병렬 실행 ────────────────────────────────────
    irc_task = asyncio.create_task(
        run_irc_server(queue, state),
        name="irc-server",
    )
    chzzk_task = asyncio.create_task(
        run_chzzk_chat(chzzk_client, user_client, queue, state),
        name="chzzk-chat",
    )

    print("=" * 55)
    print(" 브릿지 가동 중  |  종료: Ctrl+C")
    print("=" * 55 + "\n")

    try:
        await asyncio.gather(irc_task, chzzk_task)
    finally:
        # Ctrl+C 또는 예외 시 모든 태스크 정리
        for task in (irc_task, chzzk_task):
            if not task.done():
                task.cancel()
        await asyncio.gather(irc_task, chzzk_task, return_exceptions=True)
        print("[안내] 브릿지가 종료됐습니다")


# ── --make-cert 서브커맨드 ───────────────────────────────────────────────────────

def cmd_make_cert() -> None:
    """cert.pem / key.pem 자체 서명 인증서를 생성합니다."""
    print("=" * 55)
    print(" 연결 인증서 생성 (cert.pem / key.pem)")
    print("=" * 55)

    cert_out = ROOT / "cert.pem"
    key_out  = ROOT / "key.pem"

    if cert_out.exists() or key_out.exists():
        ans = input("기존 인증서가 있습니다. 덮어쓰시겠습니까? (y/N): ").strip().lower()
        if ans != "y":
            print("[안내] 취소했습니다.")
            return

    try:
        from OpenSSL import crypto
    except ImportError:
        print("[오류] pyopenssl이 필요합니다: pip install pyopenssl")
        sys.exit(1)

    print("[안내] 인증서 생성 중...")
    key = crypto.PKey()
    key.generate_key(crypto.TYPE_RSA, 2048)

    cert = crypto.X509()
    cert.get_subject().CN = "irc.chat.twitch.tv"
    cert.set_serial_number(1000)
    cert.gmtime_adj_notBefore(0)
    cert.gmtime_adj_notAfter(365 * 24 * 60 * 60)
    cert.set_issuer(cert.get_subject())
    cert.set_pubkey(key)
    cert.sign(key, "sha256")

    cert_out.write_bytes(crypto.dump_certificate(crypto.FILETYPE_PEM, cert))
    key_out.write_bytes(crypto.dump_privatekey(crypto.FILETYPE_PEM, key))

    print(f"[완료] cert.pem → {cert_out}")
    print(f"[완료] key.pem  → {key_out}")
    print()
    print("[다음] 관리자 PowerShell에서 scripts/install_cert.ps1 실행")
    print("[다음] hosts 파일에 '127.0.0.1  irc.chat.twitch.tv' 추가")


if __name__ == "__main__":
    if "--make-cert" in sys.argv:
        cmd_make_cert()
        sys.exit(0)

    print("=" * 55)
    print(" 치지직 → Dead Cells 브릿지 v1")
    print("=" * 55 + "\n")

    # aiohttp는 Windows의 ProactorEventLoop와 호환성 문제가 있으므로
    # SelectorEventLoop를 명시적으로 사용한다.
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[안내] 종료합니다.")
