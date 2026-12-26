# mulerouter-video-kit

把 **提示词 + 全身图** 真正生成视频的能力包：调用 [Mulerouter](https://www.mulerouter.ai) 平台的 **Wan 3.0** 系列模型（`w3.0-video` 出片，`flashvsr` 超分），跑通「建任务 → 轮询 → 下载 → 抽帧校验 → 超分」整条链路。

和 [gx10-drama-kit](https://github.com/ElevenZhou/gx10-drama-kit) 互补：
- **gx10-drama-kit** —— *写*：GX10 本地模型写剧本、分镜、提示词。
- **mulerouter-video-kit** —— *出*：把提示词 + 全身图生成视频。

> 私有仓库里不放令牌。本仓库自己的 key 填在 `config.json`（`.gitignore` 排除），模板见 `config.example.json`，用自己的 Mulerouter Bearer Token。

## 快速开始

```bash
# 1. 填 key（不进仓库）
cp config.example.json config.json
#   编辑 config.json，填你的 Mulerouter api_key

# 2. 出一支 480p 视频看效果
python3 scripts/generate.py \
  --prompt-file examples/example-prompt.md \
  --img 全身图.png \
  --ratio 9:16 --duration 6 --resolution 480p \
  --prompt-extend False --out out.mp4

# 3. 抽 3 帧校验（开场 / 中段 / 收尾）
ffmpeg -y -ss 1 -i out.mp4 -frames:v 1 f1.png
ffmpeg -y -ss 3 -i out.mp4 -frames:v 1 f2.png
ffmpeg -y -ss 5 -i out.mp4 -frames:v 1 f3.png

# 4. 满意了再超分到 1080p（只修定稿的支）
python3 scripts/upscale.py --video-url <下载后的公开URL> --target-resolution 1080p --out out-1080p.mp4
```

`generate.py` / `upscale.py` 也支持直接传 `--key`，或从 `config.json` 读。

## 目录

| 路径 | 内容 |
| --- | --- |
| `scripts/generate.py` | 生成脚本：建任务 → 轮询 → 下载。支持多模型、首尾帧、负向词、错误码退出 |
| `scripts/upscale.py` | FlashVSR 超分脚本：把成片提到 720p/1080p/2k/4k |
| `references/endpoints.md` | Mulerouter 端点、参数、分辨率、错误码参考 |
| `references/experience.md` | **经验沉淀**：完整流程、锁定参数、坑、校验法、成本取舍 |
| `examples/` | 真实提示词样例 + 成片说明 |
| `skill/` | 可直接安装的 `wan3-mulerouter` 技能（SKILL.md + scripts + references） |

## 支持的能力

- **多模型切换**：`--model` 选 `w3.0-video` / `w3.0-video-pro` / `w3.0-video-prime` / `w3.0-video-prime-pro`，契约一致仅分辨率/速度/定价不同。
- **图生视频**：`--img` 传多张全身图（≤10，URL / data URI / base64 混用）。
- **首尾帧关键帧模式**：`--first-frame` / `--last-frame`（与参考图互斥）。
- **负向词**：`--negative`。
- **超分**：`upscale.py` 走 FlashVSR。

## 已知坑（详见 experience.md）

`prompt_extend=false`（防扩写跑偏）、urllib 加 UA（防 Cloudflare 403）、读 `videos[]` 而非 `output.url`、大负载重试、状态容错、裤子/全裸要写死提示词等。

## 许可

MIT —— 见 [LICENSE](LICENSE)。
