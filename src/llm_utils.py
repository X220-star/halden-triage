"""Single wrapper for all LLM calls. Counts EVERY call (retries included) and persists the count."""
import os, json, time, pathlib, requests
from config import PROVIDER, MODELS, CALL_BUDGET, HARD_CAP

COUNT_FILE = pathlib.Path(__file__).resolve().parent.parent / "results" / "call_count.json"

def _load():
    return json.loads(COUNT_FILE.read_text()) if COUNT_FILE.exists() else {"total": 0, "log": []}

def calls_used():
    return _load()["total"]

def _bump(provider, model, ok):
    d = _load(); d["total"] += 1
    d["log"].append({"t": time.strftime("%H:%M:%S"), "provider": provider, "model": model, "ok": ok})
    COUNT_FILE.parent.mkdir(exist_ok=True); COUNT_FILE.write_text(json.dumps(d, indent=1))
    if d["total"] > CALL_BUDGET: print(f"WARNING: {d['total']} calls used, budget {CALL_BUDGET}")

import re
from urllib.parse import urlparse, urlunparse

def _redact_url_key(url: str) -> str:
    if not url:
        return url
    parsed = urlparse(url)
    if not parsed.query:
        return url
    clean_query = re.sub(r"([?&]|^)(key=)[^&]+", r"\1\2REDACTED", parsed.query)
    return urlunparse(parsed._replace(query=clean_query))

def _raise_clean_http_error(resp: requests.Response) -> None:
    try:
        resp.raise_for_status()
    except requests.HTTPError as exc:
        clean_url = _redact_url_key(resp.url or "")
        msg = re.sub(r"([?&]key=)[^&\s\"']+", r"\1REDACTED", str(exc))
        if resp.url and clean_url != resp.url:
            msg = msg.replace(resp.url, clean_url)
        raise requests.HTTPError(msg, response=resp) from None

def llm_call(prompt, system=None, provider=None, temperature=0.0, max_tokens=300, pause=2.0):
    """Returns the model's text. Raises on HTTP error (that call is still counted). No auto-retry:
    retry by hand so you see and count each one."""
    provider = provider or PROVIDER; model = MODELS[provider]
    if calls_used() >= HARD_CAP: raise RuntimeError(f"Hard cap {HARD_CAP} reached. Stop, or switch provider/tier.")
    time.sleep(pause)  # pace calls to stay under per-minute limits
    ok = False
    try:
        if provider == "gemini":
            key = os.environ["GEMINI_API_KEY"]
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            body = {"contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens}}
            if system: body["systemInstruction"] = {"parts": [{"text": system}]}
            r = requests.post(url, headers={"x-goog-api-key": key}, json=body, timeout=60); _raise_clean_http_error(r)
            out = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        else:
            base, env = {"groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY"),
                         "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY")}[provider]
            msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
            r = requests.post(f"{base}/chat/completions", headers={"Authorization": f"Bearer {os.environ[env]}"},
                              json={"model": model, "messages": msgs, "temperature": temperature,
                                    "max_tokens": max_tokens}, timeout=60)
            r.raise_for_status(); out = r.json()["choices"][0]["message"]["content"]
        ok = True; return out
    finally:
        _bump(provider, model, ok)

def map_to_desk(answer, desks):
    """STARTER mapping rule (C3 requires YOU to document yours): exact match after trim/case-fold,
    else None (= unparseable, must be COUNTED, never silently right or ignored).
    TODO: decide and document whether you accept partial matches, quotes, punctuation, multiple desks."""
    a = (answer or "").strip().strip('."\'*`').lower()
    for d in desks:
        if a == d.lower(): return d
    return None
