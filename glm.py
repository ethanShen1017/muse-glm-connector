#!/usr/bin/env python3
"""Minimal Zhipu GLM API client.

Usage:
  export ZAI_API_KEY="your-key"
  python3 glm.py models
  python3 glm.py ask [--model MODEL] [PROMPT...]   # prompt from stdin if omitted
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

HOST = "open.bigmodel.cn"
BASE = f"https://{HOST}/api/paas/v4"
DEFAULT_MODEL = "glm-5.4"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(path, payload=None):
    api_key = os.environ.get("ZAI_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("ZAI_API_KEY environment variable is not set")
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(
        BASE + path,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST" if payload is not None else "GET",
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=180) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:2000]
        raise SystemExit(f"GLM API error {e.code}: {body}")


def main():
    parser = argparse.ArgumentParser(description="Call the Zhipu GLM API")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("models", help="List models the key can reach")
    ask = sub.add_parser("ask", help="Send a text prompt")
    ask.add_argument("--model", default=DEFAULT_MODEL)
    ask.add_argument("prompt", nargs="*")
    args = parser.parse_args()

    if args.cmd == "models":
        result = call("/models")
        print(json.dumps(result, ensure_ascii=False, indent=2)[:8000])
        return

    prompt = " ".join(args.prompt).strip() or sys.stdin.read().strip()
    if not prompt:
        raise SystemExit("empty prompt")
    result = call(
        "/chat/completions",
        {"model": args.model, "messages": [{"role": "user", "content": prompt}]},
    )
    choices = result.get("choices", [])
    if choices:
        print(choices[0].get("message", {}).get("content", ""))
    else:
        print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
