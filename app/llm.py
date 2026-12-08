"""One chat() helper over any OpenAI-compatible API. Every call is logged to logs/llm_calls.jsonl."""
import json, os, time
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
MODEL = os.environ["MODEL"]
_client = OpenAI(api_key=os.environ["API_KEY"], base_url=os.environ.get("BASE_URL") or None)
LOG = ROOT / "logs" / "llm_calls.jsonl"


def chat(messages, tools=None, tag=""):
    """Returns the assistant message (with .content and .tool_calls)."""
    kw = {"tools": tools} if tools else {}
    msg = _client.chat.completions.create(model=MODEL, messages=messages, temperature=0, **kw).choices[0].message
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({
            "ts": time.strftime("%Y-%m-%d %H:%M:%S"), "tag": tag, "model": MODEL,
            "prompt": [m if isinstance(m, dict) else m.model_dump() for m in messages],
            "tool_calls": [{"name": t.function.name, "args": t.function.arguments} for t in msg.tool_calls or []],
            "answer": msg.content,
        }, ensure_ascii=False) + "\n")
    return msg
