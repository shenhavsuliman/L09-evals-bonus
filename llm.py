"""llm.py - one clean `claude -p` call per step ("born and dies"), with tokens and cost."""
import json
import re
import shutil
import subprocess
import time
from pathlib import Path


def _find_claude() -> str:
    """On Windows npm installs a claude.CMD shim; cmd.exe drops empty arguments and
    mangles UTF-8, so call the real claude.exe behind it when it exists."""
    found = shutil.which("claude") or "claude"
    if found.lower().endswith(".cmd"):
        exe = Path(found).parent / "node_modules/@anthropic-ai/claude-code/bin/claude.exe"
        if exe.exists():
            return str(exe)
    return found


CLAUDE = _find_claude()
BASE_FLAGS = [
    "--output-format", "json",
    "--tools", "",                 # translators and judge need no tools
    "--strict-mcp-config",         # no MCP servers
    "--disable-slash-commands",    # no skills
    "--no-session-persistence",
]


class LLMError(RuntimeError):
    pass


def call(model: str, system_prompt: str, text: str, retries: int = 3) -> dict:
    """Run one fresh agent. Returns {text, input_tokens, output_tokens, cost_usd, seconds}."""
    cmd = [CLAUDE, "-p", "--model", model, "--system-prompt", system_prompt, *BASE_FLAGS]
    last = ""
    for attempt in range(retries):
        start = time.time()
        proc = subprocess.run(cmd, input=text, capture_output=True,
                              encoding="utf-8", errors="replace")
        try:
            out = json.loads(proc.stdout)
        except json.JSONDecodeError:
            last = (proc.stdout + proc.stderr).strip()[:300]
            time.sleep(5 * (attempt + 1))
            continue
        if out.get("is_error"):
            last = str(out.get("result"))[:300]
            time.sleep(5 * (attempt + 1))
            continue
        usage = out.get("usage", {})
        tokens_in = (usage.get("input_tokens", 0)
                     + usage.get("cache_creation_input_tokens", 0)
                     + usage.get("cache_read_input_tokens", 0))
        return {
            "text": (out.get("result") or "").strip(),
            "input_tokens": tokens_in,
            "output_tokens": usage.get("output_tokens", 0),
            "cost_usd": float(out.get("total_cost_usd") or 0),
            "seconds": round(time.time() - start, 1),
        }
    raise LLMError(f"claude failed after {retries} tries: {last}")


def first_json(text: str) -> dict:
    """The judge must answer JSON only; if it adds text anyway, take the first {...}."""
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        raise LLMError(f"no JSON in judge answer: {text[:200]}")
    return json.loads(m.group(0))
