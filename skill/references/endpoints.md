# Mulerouter W3.0 视频生成 · 端点与参数参考

整理自官方文档（W3.0 版 · 2026-09-28），key 取自项目根 `Muler模型api和key.txt`。

## 认证
- 基础域名：`https://api.mulerouter.ai`
- 路径格式：`https://api.mulerouter.ai/vendors/{vendor}/v1/{model}/{endpoint}`
- 头：`Authorization: Bearer <API_KEY>`、`Content-Type: application/json`

## 异步任务通用流程
1. `POST /generation` → 返回 `task_id`
2. `GET /generation/{task_id}` → 轮询直到 `status = completed`
3. 从 `videos[]`（或 `output.url`）下载结果
4. `DELETE /generation/{task_id}` → 按需删除

状态流转：`pending → processing → completed / failed`

## 四个 W3.0 视频端点（请求契约一致）
| 模型 | slug | vendor | 可选分辨率 |
|---|---|---|---|
| W3.0（标准慢速） | `w3.0-video` | carrothub | 480p / 720p / 1080p |
| W3.0-Pro | `w3.0-video-pro` | carrothub | 1080p / 2k / 4k |
| W3.0-Prime | `w3.0-video-prime` | carrothub | 480p / 720p / 1080p |
| W3.0-VSR-Prime | `w3.0-video-prime-pro` | carrothub | 1080p / 2k / 4k |

> 差别仅：分辨率档位、生成速度、定价。出片脚本里用 `--model` 切换即可，其余参数相同。

## 通用请求参数（W3.0 系列）
| 参数 | 类型 | 说明 |
|---|---|---|
| `prompt` | string | 条件必填，最长 20000 字符；超长上游截断 |
| `first_frame` / `last_frame` | string | 首/尾帧图 1 张，URL / data URI / Base64；**关键帧模式** |
| `reference_images` | string[] | 参考图 ≤10 张，URL/dataURI/base64 混用；prompt 内用 `Image 1/2...` 引用 |
| `reference_videos` | string[] | ≤5 个、总时长 ≤15s，仅 URL（.mp4/.mov） |
| `audio` | boolean | 是否出音轨，默认 true；不影响计费 |
| `duration` | int | 2~30 或 -1（智能时长）；带参考视频时输入+输出合计 ≤30s |
| `resolution` | string | 标准版 480p/720p/1080p，Pro 版 1080p/2k/4k，默认 1080p（大小写不敏感） |
| `ratio` | string | adaptive/16:9/4:3/1:1/3:4/9:16，默认 adaptive |
| `prompt_extend` | boolean | 上游扩写 prompt，默认 true；false 贴近字面 |
| `seed` | int | 0~2147483647，null 自动 |

**模式互斥**：关键帧模式（first/last_frame）与参考图/视频/音频模式不可混用；`file` 与 `link` 互斥。

**媒体硬约束**：图片 JPEG/PNG(无alpha)/BMP/WEBP ≤20MB、边 240~8000px、宽高比 ≤8:1。

## FlashVSR 视频超分（slug `flashvsr`，vendor `mulerouter`）
| 参数 | 类型 | 说明 |
|---|---|---|
| `video` | string | 输入视频 HTTPS URL（必填） |
| `target_resolution` | string | 720p / 1080p / 2k / 4k（必填） |
返回 `output.url`，无 `videos[]`。

## 常见错误码
| 码 | 含义 | 处理 |
|---|---|---|
| 429 | 限流 | W3.0 标准版并发上限 10；退避重试 |
| 451 | 输入侧内容安全拦截 | 儿童/政治/商业人物等，红线不放宽 |
| 3005 | 执行失败 | 含 "Green net check failed" → 输出被绿网拦截；"InternalError.Algo" → 上游波动重试 |
| 4002 | 代理下载超时 | 用可直连的 URL |
| Invalid API-key | 鉴权失败 | 检查 key |
输出侧标记：`FaceDetectionSuspect`（真人大头易触发）、`IPInfringementSuspect`。

## 计费 / 波动
- 生成失败（输入侧 451/3002）不计费。
- 高峰期波动大，轮询取不到结果可改 Webhook 回调。
- URL 过长会被截断，可凭 task_id 请平台查原始错误。
- prompt 扩写异常导致内容被替换时，设 `prompt_extend=false` 后重试。
