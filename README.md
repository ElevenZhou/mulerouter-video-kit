# mulerouter-video-kit

**提示词 + 全身图 → 真正生成视频** 的能力包：调用 [Mulerouter](https://www.mulerouter.ai) 平台的 **Wan 3.0** 系列模型（`w3.0-video` 出片，`flashvsr` 超分），跑通「建任务 → 轮询 → 下载 → 抽帧校验 → 超分」。

并且把整条创作链路收进来、**每环独立可调**：`①设定人物 → ②做剧情 → ③分镜 → ④出提示词 → ⑤出片`，见 [PIPELINE.md](PIPELINE.md)。

和 [gx10-drama-kit](https://github.com/ElevenZhou/gx10-drama-kit) 互补：
- **gx10-drama-kit** —— *写*：GX10 本地模型写剧本、分镜、提示词。
- **mulerouter-video-kit** —— *全流程*：从设定人物到出片，每环可单独调用，最后落地成视频。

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

## 全流程：人物 → 剧情 → 分镜 → 提示词 → 出片

从设定人物到出片共五环，**每环独立可调**——给你任一环的输入就能单独跑，产出下一环的输入文件：

```
① 设定人物 → ② 做剧情 → ③ 分镜 → ④ 出提示词 → ⑤ 出片
   视觉设定.md   剧本.md    分镜.md   视频提示词.md   mp4
```

| 环 | 目录 | 能力 | 输出 |
|---|---|---|---|
| ① 设定人物 | `stages/01-character/` | 拆角色/造型、视觉设定 | 视觉设定.md + 全身图 |
| ② 做剧情 | `stages/02-plot/` | 写剧本、成人尺度叠加 | 剧本.md |
| ③ 分镜 | `stages/03-storyboard/` | 竖屏分镜 + 转场 | 分镜.md |
| ④ 出提示词 | `stages/04-prompt/` | 写成 Wan 3.0 提示词 | 提示词.md |
| ⑤ 出片 | `stages/05-generate/` | 生成视频 + 超分 | mp4 |

各环是 Cherry/OpenCode 格式的技能（`⑤` 是脚本）。调用：直接说「用 `stages/03-storyboard/` 拆镜」，或跑 `python3 stages/05-generate/generate.py …`。细节见 [PIPELINE.md](PIPELINE.md)。

## 目录

| 路径 | 内容 |
| --- | --- |
| `scripts/generate.py` | 生成脚本：建任务 → 轮询 → 下载。支持多模型、首尾帧、负向词、错误码退出 |
| `scripts/upscale.py` | FlashVSR 超分脚本：把成片提到 720p/1080p/2k/4k |
| `references/endpoints.md` | Mulerouter 端点、参数、分辨率、错误码参考 |
| `references/experience.md` | **经验沉淀**：完整流程、锁定参数、坑、校验法、成本取舍 |
| `examples/` | 真实提示词样例 + 成片说明 |
| `stages/` | **全流程五环**：①设定人物 ②做剧情 ③分镜 ④出提示词 ⑤出片，每环独立可调，见 [PIPELINE.md](PIPELINE.md) |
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
