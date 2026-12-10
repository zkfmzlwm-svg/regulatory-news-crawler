"""내 PC 에 설치된 Claude Code(CLI)를 실행해 요약을 받는다.

API 키 없이, Claude Code 에 로그인한 본인 Claude 구독(Pro/Max 등) 사용량으로 동작한다.
(구독 로그인 토큰을 꺼내 쓰지 않고, Anthropic 이 배포한 claude 프로그램을 그대로 실행하는 방식)
"""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import List, Optional

TIMEOUT_SECONDS = 300

INSTALL_HINT = (
    "이 PC 에서 Claude Code(claude 명령)를 찾지 못했습니다.\n\n"
    "설치 방법 (Windows PowerShell):\n"
    "  irm https://claude.ai/install.ps1 | iex\n\n"
    "설치 후 명령 프롬프트에서 claude 를 한 번 실행해 본인 Claude 계정으로 로그인하고,\n"
    "이 프로그램을 다시 실행하세요."
)
LOGIN_HINT = (
    "Claude Code 에 로그인되어 있지 않습니다.\n\n"
    "명령 프롬프트에서 claude 를 실행해 본인 Claude 계정(구독)으로 로그인한 뒤 다시 시도하세요."
)

# Windows 의 claude.cmd(npm 설치본)는 인자에 줄바꿈이 있으면 잘리므로, 시스템 프롬프트는 한 줄 영문으로 두고
# 요약 지시문·본문은 모두 표준입력(stdin)으로 보낸다
SYSTEM_PROMPT = (
    "You summarize pharmaceutical regulatory news for a Korean regulatory affairs team. "
    "Follow the instructions in the user message exactly and output only the requested Korean bullet list."
)

# 구독 로그인 대신 API 키로 과금되지 않도록, 자식 프로세스에서는 API 키 환경변수를 지운다
_API_KEY_VARS = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN")


class ClaudeCLIError(RuntimeError):
    """요약 한 건이 실패한 경우."""


class ClaudeUnavailableError(ClaudeCLIError):
    """설치·로그인 문제처럼 다른 기사도 모두 실패할 오류. 이때는 요약 전체를 멈춘다."""


def _candidates() -> List[Path]:
    """바탕화면 바로가기 등으로 실행하면 PATH 가 갱신되지 않았을 수 있어, 기본 설치 위치도 찾아본다."""
    home = Path.home()
    paths = [home / ".local" / "bin" / "claude.exe", home / ".local" / "bin" / "claude"]
    appdata = os.environ.get("APPDATA")
    if appdata:
        paths.append(Path(appdata) / "npm" / "claude.cmd")
    return paths


def find_claude() -> Optional[str]:
    found = shutil.which("claude")
    if found:
        return found
    for p in _candidates():
        if p.is_file():
            return str(p)
    return None


def _looks_like_login_error(text: str) -> bool:
    low = text.lower()
    return any(k in low for k in ("not logged in", "/login", "please run claude login", "invalid api key", "oauth token"))


def run_claude(prompt: str, model: str = "") -> str:
    """claude -p 로 prompt 를 보내고 답변 텍스트를 돌려준다."""
    exe = find_claude()
    if not exe:
        raise ClaudeUnavailableError(INSTALL_HINT)

    cmd = [
        exe, "-p",
        "--output-format", "text",
        "--system-prompt", SYSTEM_PROMPT,
        "--tools", "",  # 파일 읽기·웹 검색 등 도구 없이 주어진 본문만 보고 요약
        "--strict-mcp-config",  # 사용자가 설정한 MCP 서버를 띄우지 않아 빠르게 시작
        "--disable-slash-commands",
        "--no-session-persistence",  # 요약 호출이 Claude Code 대화 기록에 쌓이지 않게
    ]
    if model:
        cmd += ["--model", model]

    env = {k: v for k, v in os.environ.items() if k not in _API_KEY_VARS}
    try:
        proc = subprocess.run(
            cmd,
            input=prompt,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=TIMEOUT_SECONDS,
            env=env,
            cwd=tempfile.gettempdir(),  # 프로그램 폴더의 파일을 프로젝트 설정으로 읽지 않도록
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),  # Windows 에서 검은 창이 뜨지 않게
        )
    except FileNotFoundError:
        raise ClaudeUnavailableError(INSTALL_HINT)
    except subprocess.TimeoutExpired:
        raise ClaudeCLIError(f"{TIMEOUT_SECONDS}초 안에 응답이 없습니다")

    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    if proc.returncode != 0 or not out:
        detail = err or out or f"종료 코드 {proc.returncode}"
        if _looks_like_login_error(detail):
            raise ClaudeUnavailableError(LOGIN_HINT)
        raise ClaudeCLIError(detail.splitlines()[-1][:300] if detail else "빈 응답")
    return out
