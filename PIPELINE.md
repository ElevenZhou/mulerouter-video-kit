# 全流程：人物 → 剧情 → 分镜 → 提示词 → 出片

把「设定人物、做剧情、分镜、出提示词、出片」整条链路收进 `mulerouter-video-kit`，**每一环都是独立可调用的能力**——给你任一环的输入，它就能单独跑完并产出下一环的输入文件。

> 注意：本仓库名 `mulerouter-video-kit`（`millerouter` 是笔误，以实际目录为准）。

## 链路总览

```
① 设定人物  →  ② 做剧情  →  ③ 分镜  →  ④ 出提示词  →  ⑤ 出片
   视觉设定.md    剧本.md     分镜.md    视频提示词.md    mp4
   +全身图
```

| 环 | 目录 | 能力 | 技能来源 | 输入 | 输出 |
|---|---|---|---|---|---|
| ① 设定人物 | `stages/01-character/` | 拆角色/造型、视觉设定 | `short-drama-assets` | 剧本或角色描述 | `视觉设定.md` + 全身图 |
| ② 做剧情 | `stages/02-plot/` | 写剧本、成人尺度叠加 | `short-drama-write` + `adult-scene` | 题材/大纲 | `剧本.md` |
| ③ 分镜 | `stages/03-storyboard/` | 竖屏分镜 + 转场 | `short-drama-storyboard` + `portrait-storyboard` | `剧本.md` + `视觉设定.md` | `分镜.md`（带首帧要求） |
| ④ 出提示词 | `stages/04-prompt/` | 写成 Wan 3.0 提示词 | `wan-video-prompt` | `分镜.md` | `视频提示词.md` |
| ⑤ 出片 | `stages/05-generate/` | 生成视频 + 超分 | `generate.py` + `upscale.py` | `视频提示词.md` + 全身图 | `mp4` |

> ①~④ 是「技能」——由 LLM（Cherry Studio / OpenCode）读 `SKILL.md` 干活；⑤ 是脚本，可直接 `python3` 跑。

## 怎么单独调用

每个目录就是一个能力包。用法二选一：

**a) 直接说**（在 Cherry Studio / OpenCode 里）：
```
用 stages/01-character/short-drama-assets 拆角色。
用 stages/04-prompt/wan-video-prompt 把分镜写成 Wan 提示词。
```
它会读当前目录下的对应输入文件，产出输出文件。

**b) 跑脚本**（⑤ 出片环，无需 LLM）：
```bash
# 提示词 + 全身图 → 480p 成片
python3 stages/05-generate/generate.py \
  --prompt-file 视频提示词.md --img 全身图.png \
  --ratio 9:16 --duration 6 --resolution 480p \
  --prompt-extend False --out out.mp4
# 满意了再超分
python3 stages/05-generate/upscale.py --video-url <url> --target-resolution 1080p --out up.mp4
```

## 组合使用

单环独立和整条串联都可以——**同一个文件结构，两不冲突**。

- **组合跑**：从 ① 一路到 ⑤，环环靠文件衔接，一个项目跑完整条链路。推荐做法：先建 `proj/<剧名>/`，各环产出按文件约定放里面。
- **按需串**：比如只有剧本，就 ③→④→⑤；只有人物，就 ②→③→④→⑤。
- **只跑一环**：从「怎么单独调用」的方式，给输入即可。

串联时，每环自动读上一环的输出文件作为输入（见「文件约定」表）。LLM 干活用技能、出片用脚本，混着串也顺畅。

## 从任意一环开工

- 已有剧本没人物设定 → 从 ① 开始，但输入填现有 `剧本.md`。
- 已有人物只想写戏 → 从 ② 开始，输入带 `视觉设定.md`。
- 剧本好了要拍 → 从 ③ 开始。
- 分镜好了要出片 → 从 ④ 开始。
- 提示词 + 全身图到手 → 直接 ⑤。

## 文件约定（让环与环自动衔接）

统一用相对文件名，技能之间靠文件传递，不用改接口：

| 阶段 | 输入文件名 | 输出文件名 |
|---|---|---|
| ① | `剧本.md`（可选）、角色描述 | `视觉设定.md`、`<角色>-全身图.png` |
| ② | 题材/大纲、`视觉设定.md` | `剧本.md` |
| ③ | `剧本.md`、`视觉设定.md` | `分镜.md` |
| ④ | `分镜.md` | `视频提示词.md` |
| ⑤ | `视频提示词.md`、全身图 | `*.mp4` |

> 每个项目建议单独一个目录：`proj/<剧名>/`，各环产出放里面，互不干扰。

## 和出片经验的关系

每环内部的写法细节（成人尺度档位、竖屏运镜、Wan 提示词结构、抽帧校验）见各自技能；
整体出片经验（锁定参数、实测坑、成本取舍）见 [`references/experience.md`](references/experience.md)。

## 安装到项目

这些技能就是 Cherry Studio / OpenCode 格式。想在本机用，把对应技能目录拷到技能目录即可：
```bash
cp -R stages/01-character/short-drama-assets ~/.agents/skills/   # 或 opencode 技能目录
```
每个技能自带 `SKILL.md` 和 `metadata.works-with`，互相已知彼此，可独立也可串联。
