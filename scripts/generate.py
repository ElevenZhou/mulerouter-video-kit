#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Mulerouter W3.0 系列异步视频生成：建任务 -> 轮询 -> 下载 -> 校验。

支持 W3.0 / W3.0-Pro / W3.0-Prime / W3.0-VSR-Prime 四个视频端点，以及 FlashVSR 超分。
调用契约完全一致，仅 slug 与可选分辨率档位不同。

实测坑（已内置处理）：
  1. urllib 直接发大 JSON 经 Cloudflare 会 403（错误码 1010）-> 加浏览器 UA。
  2. 完成返回里视频地址在 videos[] 数组（不是 output.url）-> 两者都兼容读取。
  3. POST 大负载偶发 BrokenPipe -> 重试一次。
  4. 个别任务已完成但首次轮询仍报 pending -> 循环内持续刷新 status。

用法示例：
  # 图生视频（参考全身图 + 提示词），480p 9:16 6s
  python3 muler_video.py \\
    --prompt-file prompt.md \\
    --img ref1.png --img ref2.png \\
    --ratio 9:16 --duration 6 --resolution 480p --audio True \\
    --prompt-extend False --seed 0 \\
    --out result.mp4

  # 首尾帧关键帧模式（first_frame 与 reference_images 互斥）
  python3 muler_video.py --prompt "..." --first-frame a.png --last-frame b.png --out out.mp4

  # FlashVSR 超分（input 给已有视频 URL）
  python3 muler_video.py --model flashvsr --video-url URL --target-resolution 1080p --out up.mp4

退出码：0 成功 / 2 超时 / 3 任务失败 / 4 取不到视频地址 / 5 下载失败
"""
import argparse, base64, json, os, sys, time, urllib.request, urllib.error

DEFAULT_KEY = "sk-mr-3de9d8e76cb6a09ba3e721327cd46e87ac0d7221a2485a8fd4094303cb3526fd"
BASE_URL = "https://api.mulerouter.ai"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/605.1.15")

# model slug -> (vendor, 可用分辨率)
MODELS = {
    "w3.0-video":       ("carrothub", ["480p", "720p", "1080p"]),
    "w3.0-video-pro":   ("carrothub", ["1080p", "2k", "4k"]),
    "w3.0-video-prime": ("carrothub", ["480p", "720p", "1080p"]),
    "w3.0-video-prime-pro": ("carrothub", ["1080p", "2k", "4k"]),
    "flashvsr":        ("mulerouter", ["720p", "1080p", "2k", "4k"]),
}
# 首帧/尾帧类模型（W3.0 关键帧模式）slug 前缀
KEYFRAME_MODELS = ("w3.0-video", "w3.0-video-pro", "w3.0-video-prime", "w3.0-video-prime-pro")


def _request(url, method="GET", data=None, timeout=60, headers=None, key=""):
    """带 UA 与一次性重试的 HTTP 请求。大 body 经 Cloudflare 需 UA，否则 403；带 Bearer 认证。"""
    h = {"User-Agent": UA}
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
            # 429 限流 / 451 内容安全拦截 -> 打印错误码并退出
            if code in (429, 451) or attempt == 1:
                sys.stderr.write(f"\nHTTP {e.code} detail={detail[:400]}\n")
                sys.exit(6)
            time.sleep(2 * (attempt + 1))
    sys.exit(6)


def get(base, tid, field, key=""):
    return _request(f"{base}/generation/{tid}", key=key)["task_info"][field]


def b64_img(path):
    ext = os.path.splitext(path)[1].lstrip(".").lower() or "png"
    with open(path, "rb") as f:
        b = base64.b64encode(f.read()).decode()
    return f"data:image/{ext};base64,{b}"


def dl(url, path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as f:
        f.write(r.read())


def main():
    ap = argparse.ArgumentParser(description="Mulerouter W3.0 系列异步视频生成")
    ap.add_argument("--prompt")
    ap.add_argument("--prompt-file")
    ap.add_argument("--negative")
    ap.add_argument("--img", action="append", default=[], help="参考图 reference_images，可多个")
    ap.add_argument("--first-frame")
    ap.add_argument("--last-frame")
    ap.add_argument("--video-url", help="FlashVSR 输入视频 URL")
    ap.add_argument("--target-resolution", help="FlashVSR 目标分辨率")
    ap.add_argument("--model", default="w3.0-video", choices=list(MODELS))
    ap.add_argument("--ratio", default="9:16")
    ap.add_argument("--duration", type=int, default=6)
    ap.add_argument("--resolution", default="480p")
    ap.add_argument("--audio", type=lambda s: s.lower() in ("1", "true", "yes"), default=True)
    ap.add_argument("--prompt-extend", dest="pe", type=lambda s: s.lower() not in ("0", "false", "no"), default=False)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", "--output", required=True)
    ap.add_argument("--poll", type=float, default=5.0)
    ap.add_argument("--timeout", type=float, default=600)
    ap.add_argument("--key", default=DEFAULT_KEY)
    a = ap.parse_args()

    vendor, _res = MODELS[a.model]
    base = f"{BASE_URL}/vendors/{vendor}/v1/{a.model}"

    prompt = (a.prompt_file and open(a.prompt_file, encoding="utf-8").read().strip()) or (a.prompt or "")
    if not prompt and not a.img and not a.first_frame and not a.video_url:
        print("提示：prompt / --img / --first-frame / --video-url 至少提供其一"); sys.exit(1)

    data = {"prompt": prompt}
    if a.model == "flashvsr":
        if not a.video_url or not a.target_resolution:
            print("FlashVSR 需 --video-url 与 --target-resolution"); sys.exit(1)
        data["video"] = a.video_url
        data["target_resolution"] = a.target_resolution
    else:
        data.update({
            "ratio": a.ratio, "duration": a.duration, "resolution": a.resolution,
            "audio": a.audio, "prompt_extend": a.pe, "seed": a.seed,
        })
        if a.negative:
            data["negative_prompt"] = a.negative
        if a.first_frame or a.last_frame:  # 关键帧模式
            if a.first_frame: data["first_frame"] = b64_img(a.first_frame)
            if a.last_frame:  data["last_frame"] = b64_img(a.last_frame)
        elif a.img:  # 参考图模式
            data["reference_images"] = [b64_img(p) for p in a.img]

    t = _request(base + "/generation", method="POST", data=data, timeout=60, key=a.key)
    tid = t.get("task_info", {}).get("id")
    status = t.get("task_info", {}).get("status", "pending")
    print(f"task {tid} status={status} (model={a.model})", flush=True)

    t0 = time.time()
    while status not in ("completed", "failed"):
        if time.time() - t0 > a.timeout:
            print("超时"); sys.exit(2)
        time.sleep(a.poll)
        status = get(base, tid, "status", a.key)
        print(f"  [{int(time.time()-t0)}s] {status}", flush=True)
    if status != "completed":
        print(json.dumps(get(base, tid, "", a.key) if False else t, ensure_ascii=False)); sys.exit(3)

    # 完成后重新拉一次完整任务体：首次轮询的旧 t 可能 status/videos 都还缺失
    t = _request(base + "/generation/" + tid, key=a.key)

    # 视频地址兼容 videos[] 与 output.url 两种返回
    if a.model == "flashvsr":
        url = (t.get("output") or {}).get("url")
    else:
        vid = t.get("videos") or ((t.get("output") or {}).get("url") and [t["output"]["url"]]) or []
        url = vid[0] if isinstance(vid, list) and vid else vid if isinstance(vid, str) else ""
    if not url:
        print("无视频地址:", json.dumps(t, ensure_ascii=False)[:400]); sys.exit(4)

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    dl(url, a.out)
    size = os.path.getsize(a.out)
    print(f"OK -> {a.out}  ({size} bytes)")


if __name__ == "__main__":
    main()
