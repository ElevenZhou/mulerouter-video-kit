---
name: wan3-mulerouter
description: 通过 Mulerouter 平台调用第三方 Wan 3.0（及 Pro/Prime/VSR）系列模型生成视频。当用户提到 Wan 3.0、Mulerouter、w3.0-video、把分镜/提示词转成视频、图生视频、参考全身图出片、视频超分（FlashVSR）、或要"出支视频/做成短片"且已有参考图或提示词时使用。覆盖建任务、轮询、下载、抽帧校验全流程，内置 Cloudflare 403、videos[] vs output.url、大负载 BrokenPipe 等已知坑的解决办法。
---

# Wan 3.0 (Mulerouter) 视频生成

通过第三方网关 **Mulerouter** 调用 **Wan 3.0** 系列异步视频模型。核心是：参考图 + 提示词建任务 → 轮询到 completed → 下载 mp4 → 抽帧确认质量。

## 何时用哪个端点
- 常规出片：`w3.0-video`（标准版）。要高清精修换 `w3.0-video-pro`（1080p/2k/4k）或 `w3.0-video-prime`。
- 已有成片想提升清晰度：`flashvsr`（视频超分，vendor 是 `mulerouter` 非 `carrothub`，输入视频 URL，输出 `output.url`）。
- 完整端点、参数、分辨率与错误码见 `references/endpoints.md`（读它，不要背）。

## 最省事的入口： bundled 脚本
`scripts/muler_video.py` 已封装「建任务→轮询→下载→校验」并处理了所有已知坑，**优先用它**，不要手撸 urllib。

```bash
# 图生视频：参考图（可多张）+ 提示词文件
python3 scripts/muler_video.py \
  --prompt-file 提示词.md \
  --img 全身图1.png --img 全身图2.png \
  --ratio 9:16 --duration 6 --resolution 480p \
  --audio True --prompt-extend False --seed 0 \
  --out output.mp4

# 首/尾帧关键帧模式（与 reference_images 互斥）
python3 scripts/muler_video.py --prompt "..." --first-frame a.png --last-frame b.png --out out.mp4

# FlashVSR 超分：input 给已有视频 URL
python3 scripts/muler_video.py --model flashvsr --video-url <url> --target-resolution 1080p --out up.mp4

# 切换高清模型（把 w3.0-video 换成 w3.0-video-pro / -prime）
# --model w3.0-video-pro --resolution 1080p
```

脚本默认 key 取自 `references/endpoints.md` 里列的那个（项目根 `Muler模型api和key.txt` 同源）；换 key 用 `--key`。`--prompt` 与 `--prompt-file` 二选一。`--resolution` 默认 480p、`--duration` 默认 6s、`--prompt-extend` 默认 False（贴近字面 prompt，避免上游扩写把内容改跑偏）。

## 标准流程
1. **定档位与画幅**：与现有成片规格对齐（省钱：同规格不盲目上高分辨率）。确认用哪组参考图（全身图最能锁角色）。
2. **准备提示词**：一段话描述——场景、人物、体位/动作、6 秒内一个完整「插入→抽回→再插入」循环、运镜、对白、音效、风格、不要项。见下方《提示词结构》。
3. **建任务**：跑脚本，打印 `task <id> status=pending`。
4. **轮询**：脚本自动每 `--poll` 秒查状态，`completed` 或 `failed` 才停（超时 `--timeout` 退出码 2）。
5. **下载**：完成即下 mp4 到 `--out`。
6. **抽帧校验**：`ffmpeg -ss 1 -i out.mp4 -frames:v 1 f1.png` 等，看开场/中段/收尾三帧，确认角色一致、体位对、循环感，再决定是否出下一支或精修。

## 提示词结构（一段式，给模型当 prompt）
```
总述：X秒单镜，场景，动作/体位，风格、档级，一镜到底。
出场人物：姓名/身份，年龄身高，发型发色服装（以全身图为准的细节）。
一镜到底：姿态与动作细节，X秒内一个完整动作循环（首尾一致、循环感强）。
运镜：开场—推近特写—循环收尾的连续运镜。
对白：角色（情绪）说道："..."。
音效：环境声、动作声、呼吸；无背景音乐（除非要）。
风格：画风与光线、背景。
不要：字幕、水印、多余人物、肢体畸形、换脸、逆光底光、广角畸变、面部模糊。
```
把整段作为 `prompt`（或写进 `--prompt-file`）。提示词最长 20000 字符，超长会被上游截断。

## 已知坑（脚本已处理，手撸时记得）
- **Cloudflare 403**：urllib 直接发大 JSON 会被挡，必须加浏览器 `User-Agent`。
- **返回字段**：成片地址在 `videos[]` 数组，不是 `output.url`（FlashVSR 才是 `output.url`）——两个都读。
- **大负载 BrokenPipe**：POST 大 body 偶发断连，重试一次。
- **状态容错**：个别任务已完成但首次轮询仍报 pending，循环内持续刷新 `status`。
- **内容拦截**：451=输入侧拦截（人物/题材），3005 含 "Green net check failed"=输出被绿网，"InternalError.Algo"=上游波动可重试。`prompt_extend=true` 扩写异常会把内容改跑偏——不确定就设 `false`。
- **并发**：标准版上限 10，超了 429，退避重试。

## 参考图怎么用
- `--img` 可传多张（≤10），URL / data URI / base64 混用；prompt 里用 `Image 1/2...` 引用。
- 锁角色用**全身图**最稳；`reference_images` 与首尾帧模式互斥。
- 图要 JPEG/PNG(无alpha)/BMP/WEBP ≤20MB、边 240~8000px、宽高比 ≤8:1。

## 成本与质量取舍
- 先出 480p 看效果，满意再对要保留的支用 `w3.0-video-pro` 或 `flashvsr` 精修到 720p/1080p/2k——逐支精修别 wholesale 上高分辨率。
- 一次只出一支、确认质量再出下一支，避免浪费。
- 失败重试优先 `prompt_extend=false` 与换 seed；绿网拦截（3005/Green net）换 seed 或精简提示词重试。

## 快速自检清单
- [ ] 端点/模型选对（出片用 w3.0-video，精修用 -pro / flashvsr）
- [ ] 画幅/时长/分辨率与现有成片一致（省钱）
- [ ] 参考图是全身图、prompt 引用一致
- [ ] prompt_extend=false（防止扩写改跑偏）
- [ ] 抽三帧确认角色/体位/循环感后再进下一支
