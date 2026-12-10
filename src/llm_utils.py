"""Single wrapper for all LLM calls. Counts EVERY call (retries and failures included), tags each with the
tier it was made in, enforces the cap at CALL TIME (config is re-read, so editing config.py takes effect
without a kernel restart), and caches successful answers so reruns never re-pay for finished rows."""
import os, json, time, pathlib, re, importlib, requests
from urllib.parse import urlparse, urlunparse
import config

ROOT = pathlib.Path(__file__).resolve().parent.parent
COUNT_FILE = ROOT / "results" / "call_count.json"
CACHE_FILE = ROOT / "results" / "llm_cache.jsonl"

def _cfg():
    importlib.reload(config)          # always the current caps
    return config

def _load():
    return json.loads(COUNT_FILE.read_text(encoding="utf-8")) if COUNT_FILE.exists() else {"total": 0, "log": []}

def calls_used():
    return _load()["total"]

def calls_by_phase():
    out = {}
    for e in _load()["log"]:
        k = e.get("phase", "untagged"); out[k] = out.get(k, 0) + 1
    return out

def remaining():
    return _cfg().HARD_CAP - calls_used()

def preflight(n_calls):
    """Call BEFORE a loop: stops you starting work you cannot finish within the cap."""
    if n_calls > remaining():
        raise RuntimeError(f"Need {n_calls} calls but only {remaining()} left under cap {_cfg().HARD_CAP}. Not starting.")
    print(f"OK: {n_calls} calls planned, {remaining()} left under cap {_cfg().HARD_CAP}.")

def _bump(provider, model, ok):
    c = _cfg(); d = _load(); d["total"] += 1
    d["log"].append({"t": time.strftime("%H:%M:%S"), "provider": provider, "model": model, "ok": ok,
                     "phase": getattr(c, "ACTIVE_TIER", "?")})
    COUNT_FILE.parent.mkdir(exist_ok=True); COUNT_FILE.write_text(json.dumps(d, indent=1), encoding="utf-8")
    if d["total"] > c.CALL_BUDGET: print(f"WARNING: {d['total']} calls used, budget {c.CALL_BUDGET}")

def _redact_url_key(url):
    if not url: return url
    p = urlparse(url)
    return urlunparse(p._replace(query=re.sub(r"([?&]|^)(key=)[^&]+", r"\1\2REDACTED", p.query))) if p.query else url

def _raise_clean_http_error(resp):
    try: resp.raise_for_status()
    except requests.HTTPError as exc:
        msg = re.sub(r"([?&]key=)[^&\s\"']+", r"\1REDACTED", str(exc))
        if resp.url: msg = msg.replace(resp.url, _redact_url_key(resp.url))
        raise requests.HTTPError(msg, response=resp) from None

def llm_call(prompt, system=None, provider=None, temperature=0.0, max_tokens=300, pause=2.0):
    """Returns the model's text. Raises on any failure (that call is still counted). No auto-retry."""
    c = _cfg(); provider = provider or c.PROVIDER; model = c.MODELS[provider]
    if calls_used() >= c.HARD_CAP:
        raise RuntimeError(f"Hard cap {c.HARD_CAP} reached (tier {getattr(c,'ACTIVE_TIER','?')}). Stop, or get approval for more.")
    time.sleep(pause); ok = False
    try:
        if provider == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            body = {"contents": [{"parts": [{"text": prompt}]}],
                    "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens}}
            if system: body["systemInstruction"] = {"parts": [{"text": system}]}
            r = requests.post(url, headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, json=body, timeout=60)
            _raise_clean_http_error(r); j = r.json()
            cand = j.get("candidates") or []
            parts = ((cand[0].get("content") or {}).get("parts") if cand else None) or []
            out = "".join(p.get("text", "") for p in parts)
            if not out: raise RuntimeError("Empty model response: " + str(j.get("promptFeedback") or cand[:1]))
        else:
            base, env = {"groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY"),
                         "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY")}[provider]
            msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
            r = requests.post(f"{base}/chat/completions", headers={"Authorization": f"Bearer {os.environ[env]}"},
                              json={"model": model, "messages": msgs, "temperature": temperature, "max_tokens": max_tokens}, timeout=60)
            r.raise_for_status(); out = r.json()["choices"][0]["message"]["content"]
        ok = True; return out
    finally:
        _bump(provider, model, ok)

def llm_call_cached(key, prompt, **kw):
    """Same as llm_call but a key already answered is read from results/llm_cache.jsonl (0 calls).
    Use a unique key per task+item, e.g. f"B3|{complaint_id}". Failed calls are not cached."""
    if CACHE_FILE.exists():
        for line in CACHE_FILE.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            if d["key"] == key: return d["out"]
    out = llm_call(prompt, **kw)
    with CACHE_FILE.open("a", encoding="utf-8") as f: f.write(json.dumps({"key": key, "out": out}) + "\n")
    return out

def map_to_desk(answer, desks):
    """Exact match after trim/case-fold/quote-strip, else None (unparseable: counted, never ignored)."""
    a = (answer or "").strip().strip('."\'*`').lower()
    for d in desks:
        if a == d.lower(): return d
    return None
