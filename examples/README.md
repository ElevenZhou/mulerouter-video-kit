# 示例

真实用过、跑通的提示词与成片，供对照怎么写、怎么调。

## example-prompt.md

奇幻组「魔法师生」的出片提示词——L5 一档、6 秒单镜、直接进入主题、图生视频。可直接喂给 `generate.py`：

```bash
python3 scripts/generate.py \
  --prompt-file examples/example-prompt.md \
  --img 维恩全身图.png --img 艾莉亚全身图.png \
  --ratio 9:16 --duration 6 --resolution 480p \
  --prompt-extend False --out magic.mp4
```

## 成片样例

- `01-魔法师生.mp4` —— 奇幻塔楼，正坐被控，480p 成片（L5）。
- `09-都市同居.mp4` —— 写实风，男男正坐插入，裤子脱光的版本（L5）。

（这两个是我们实际生成的 480p 成片；精修到 1080p 的用 `upscale.py`。）

## 怎么写你自己的

参考 `references/experience.md` 的「提示词结构」一节：总述 + 人物 + 一镜到底的动作循环 + 运镜 + 对白 + 音效 + 风格 + 不要项。核心是 **6 秒一个首尾一致的循环** + **prompt_extend=false**。
