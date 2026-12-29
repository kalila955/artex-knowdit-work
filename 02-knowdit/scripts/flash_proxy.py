#!/usr/bin/env python3
"""Local OpenAI-compatible proxy: makes Knowdit's llmy believe it talks to a
registry-known model (deepseek-v4-flash, 655k window) while the request is
actually served by Alibaba's deepseek-v4.1-flash-1214.

Listens on 127.0.0.1:8787. Rewrites:
  - body["model"] -> ALIBABA_MODEL (default deepseek-v4.1-flash-1214)
  - max_tokens / max_completion_tokens clamped to MAX_OUT (default 32768)
Forwards Authorization with our Alibaba key.
"""
import asyncio
import json
import os
import time

import requests
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

AUTH = os.path.expanduser("~/.hermes/auth.json")
with open(AUTH) as f:
    _a = json.load(f)
_x = _a["credential_pool"]["alibaba-token-plan"][2] if len(_a["credential_pool"]["alibaba-token-plan"]) < 3 else _a["credential_pool"]["alibaba-token-plan"][2]
UPSTREAM = _x["base_url"].rstrip("/")
KEY = os.environ.get("ALIBABA_KEY") or _x["access_token"]
MODEL = os.environ.get("ALIBABA_MODEL", "deepseek-v4.1-flash-1214")
MAX_OUT = int(os.environ.get("PROXY_MAX_OUT", "32768"))
LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flash_proxy.log")

app = FastAPI()


def logline(msg):
    with open(LOG, "a") as f:
        f.write(time.strftime("%H:%M:%S ") + msg + "\n")


@app.get("/v1/models")
def models():
    return {"object": "list", "data": [{"id": "deepseek-v4-flash", "object": "model"}]}


@app.post("/v1/chat/completions")
async def chat(request: Request):
    body = await request.json()
    orig_model = body.get("model")
    body["model"] = MODEL
    for k in ("max_tokens", "max_completion_tokens"):
        if isinstance(body.get(k), int) and body[k] > MAX_OUT:
            body[k] = MAX_OUT
    stream = bool(body.get("stream"))
    headers = {"Authorization": "Bearer " + KEY, "Content-Type": "application/json"}
    url = UPSTREAM + "/chat/completions"
    logline(f"req model={orig_model} -> {MODEL} stream={stream} max_tokens={body.get('max_tokens')}")
    if not stream:
        r = await asyncio.to_thread(requests.post, url, json=body, headers=headers, timeout=1800)
        try:
            j = r.json()
        except Exception:
            logline(f"non-json resp {r.status_code} {r.text[:200]}")
            return JSONResponse({"error": r.text[:500]}, status_code=r.status_code or 500)
        if isinstance(j, dict) and "model" in j:
            j["model"] = orig_model
        u = j.get("usage") or {}
        logline(f"OK {r.status_code} in={u.get('prompt_tokens')} out={u.get('completion_tokens')}")
        return JSONResponse(j, status_code=r.status_code)

    def gen():
        with requests.post(url, json=body, headers=headers, timeout=1800, stream=True) as r:
            for chunk in r.iter_lines(chunk_size=1024):
                if chunk:
                    yield chunk + b"\n"

    return StreamingResponse(gen(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("PORT", "8787")), log_level="warning")
