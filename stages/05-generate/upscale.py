#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mulerouter FlashVSR 视频超分：把 480p 成片提升到 720p/1080p/2k/4k。

FlashVSR 的 vendor 是 mulerouter（非 carrothub），端点 slug flashvsr，
只接受一个输入视频 URL（HTTPS）+ 目标分辨率，返回 output.url。

用法：
  python3 upscale.py --video-url <mp4-url> --target-resolution 1080p --out up.mp4
  # 也可读 config.json 里的 key
  python3 upscale.py --video-url <url> --target-resolution 1080p --out up.mp4 --key YOUR_KEY

退出码：0 成功 / 1 参数错 / 2 超时 / 3 任务失败 / 4 取不到地址 / 5 下载失败 / 6 HTTP 错
"""
import argparse, json, os, sys, time, urllib.request, urllib.error


def _request(url, method="GET", data=None, timeout=60, headers=None, key=""):
    h = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                        "AppleWebKit/605.1.15 (KHTML, like Gecko) Chrome/124.0 Safari/605.1.15"}
    if key:
        h["Authorization"] = f"Bearer {key}"
    if headers:
        h.update(headers)
    body = json.dumps(data).encode() if data is not None else None
    if body is not None:
        h.setdefault("Content-Type", "application/json")
    req = urllib.request.Request(url, data=body, method=method, headers=h)
    for attempt in range(2):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            detail = e.read().decode(errors="replace")
            code = None
            try:
                code = json.loads(detail).get("code")
            except Exception:
                pass
            if code in (429, 451) or attempt == 1:
                sys.stderr.write(f"\nHTTP {e.code} detail={detail[:400]}\n")
                sys.exit(6)
            time.sleep(2 * (attempt + 1))
    sys.exit(6)


def dl(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
        f.write(r.read())


def main():
    ap = argparse.ArgumentParser(description="Mulerouter FlashVSR 视频超分")
    ap.add_argument("--video-url", required=True, help="输入视频 HTTPS URL")
    ap.add_argument("--target-resolution", required=True, choices=["720p", "1080p", "2k", "4k"])
    ap.add_argument("--out", "--output", required=True)
    ap.add_argument("--key", default="", help="留空则读 config.json 的 api_key")
    ap.add_argument("--poll", type=float, default=8.0)
    ap.add_argument("--timeout", type=float, default=900)
    a = ap.parse_args()

    key = a.key or ""
    if not key and os.path.exists("config.json"):
        with open("config.json", encoding="utf-8") as f:
            key = json.load(f).get("api_key", "")
    if not key:
        print("需要 --key 或 config.json（见 config.example.json）"); sys.exit(1)

    base = "https://api.mulerouter.ai/vendors/mulerouter/v1/flashvsr"
    t = _request(base + "/generation", method="POST",
                 data={"video": a.video_url, "target_resolution": a.target_resolution},
                 key=key, timeout=60)
    tid = t.get("task_info", {}).get("id")
    status = t.get("task_info", {}).get("status", "pending")
    print(f"task {tid} status={status}", flush=True)

    t0 = time.time()
    while status not in ("completed", "failed"):
        if time.time() - t0 > a.timeout:
            print("超时"); sys.exit(2)
        time.sleep(a.poll)
        status = _request(f"{base}/generation/{tid}", key=key, timeout=30).get("task_info", {}).get("status")
        print(f"  [{int(time.time()-t0)}s] {status}", flush=True)
    if status != "completed":
        print(json.dumps(t, ensure_ascii=False)); sys.exit(3)

    url = (t.get("output") or {}).get("url")
    if not url:
        print("无输出地址:", json.dumps(t, ensure_ascii=False)[:400]); sys.exit(4)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    dl(url, a.out)
    print(f"OK -> {a.out}  ({os.path.getsize(a.out)} bytes)")


if __name__ == "__main__":
    main()
