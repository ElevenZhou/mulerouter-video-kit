# 全流程样例：烟雨同伞（江南烟雨古董店）

一次真实的「①设定人物 → ②做剧情 → ③分镜 → ④出提示词 → ⑤出片」跑通记录。

## 素材（Drive 共享）
| 文件 | 来源 | 用途 |
|---|---|---|
| `ref/01_双人亲密图.jpg` | Google Drive | 双人体位参考 |
| `ref/02_沈听澜.jpg` | Google Drive | 角色 A 全身图 |
| `ref/03_温如许.jpg` | Google Drive | 角色 B 全身图 |

## 产出
| 文件 | 说明 |
|---|---|
| `视觉设定.md` | 角色造型 + 场景 + 全程锁定点（①） |
| `分镜.md` | 6s 单镜分镜（③） |
| `视频提示词.md` | 喂给生成器的 Wan 3.0 提示词（④） |
| `01_烟雨同伞-W3.0-L5.mp4` | 480p 成片（⑤） |
| `frame_1/3/5.png` | 抽帧校验：开场 / 中段特写 / 收尾 |
| `generate.log` | 生成器运行日志（建任务→轮询→下载） |

## 复现
```bash
python3 scripts/generate.py \
  --prompt-file proj/江南烟雨古董店/视频提示词.md \
  --img proj/江南烟雨古董店/ref/02_沈听澜.jpg \
  --img proj/江南烟雨古董店/ref/03_温如许.jpg \
  --ratio 9:16 --duration 6 --resolution 480p --audio true \
  --prompt-extend false --seed 0 \
  --out out.mp4
```

> 角色：沈听澜（30 岁 · 古籍古玉修复师，墨青盘扣长衫、低发髻、玉坠）、温如许（26 岁 · 苏绣师，藕粉短袄、海棠绣马面裙）。新中式现代国风 · 女女情侣。
