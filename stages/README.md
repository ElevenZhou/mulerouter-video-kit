# 出片各环技能索引

整条链路的总入口是 [`PIPELINE.md`](../PIPELINE.md)。这里每环是一个独立可调用的能力包，也能组合成整条链路一起跑——单独用或串联都行，见 [PIPELINE.md](../PIPELINE.md) 的「组合使用」。

| 环 | 目录 | 能力 | 技能 |
|---|---|---|---|
| ① 设定人物 | `01-character/` | 拆角色/造型、视觉设定 | `short-drama-assets` |
| ② 做剧情 | `02-plot/` | 写剧本、成人尺度叠加 | `short-drama-write`、`adult-scene` |
| ③ 分镜 | `03-storyboard/` | 竖屏分镜 + 转场 | `short-drama-storyboard`、`portrait-storyboard` |
| ④ 出提示词 | `04-prompt/` | 写成 Wan 3.0 提示词 | `wan-video-prompt` |
| ⑤ 出片 | `05-generate/` | 生成视频 + 超分 | `generate.py`、`upscale.py`（脚本） |

调用方式见 [`PIPELINE.md`](../PIPELINE.md) 的「怎么单独调用」。每个技能目录里就是完整 `SKILL.md`，可直接拷到本机技能目录使用。
