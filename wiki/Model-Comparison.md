# 模型实测横评

现役工作流的同条件实测对比（同 seed、同场景，SFW + NSFW），用于按用途选模型。已移除的 miao / kira / nova、fuse1.0、rdbt、Aura 系列不再列入选型。

## 测试方法

- 同 seed、同提示词、同画幅；仅质量前缀按各模型规范写法
- 覆盖多人复杂场景、单角色还原、指定画师风格、常规 NSFW、高难度非常规构图 NSFW
- 测试脚本在 `examples/` 下，历史报告在 `examples/results/*/report.md`

## 结论速查

| 工作流 | 单图耗时 | 成图质量 | 指令遵循 | 定位建议 |
|---|---|---|---|---|
| `anima29`（30 步 cfg4） | 66–114s | 细节和复杂构图突出 | 好 | 最终成稿 |
| `anima29_turbo`（8 步 LoRA@0.8） | 8–16s | 细节保留良好 | 中上 | 快速迭代、聊天实时出图 |
| `fuse`（10 步融合 UNET v1.5） | ~15s | 快速档综合表现好，质量词有效 | 中上 | 快速出图、画师风格场景 |
| `silvermoon`（24 步 v2329B） | 26–49s | 角色还原和画师风格突出 | **最好** | 指令遵循、角色还原优先 |
| `silvermoon_turbo`（10 步） | ~15s | Silvermoon 画风的快速档 | 中上 | 明亮清透画风、快速出图 |
| MOSS v2.1（独立 `/moss` 接口，8 步 euler） | 15–55s | 默认 2.1 通用画风（`moss_variant` 可选 2.1m 厚涂 / 2.1s 平涂），Layout 框位与画面内文字渲染 | 中上 | 二次元插画、Galgame 立绘、漫画分格、聊天实时配图 |
| `cyberreal`（10 步 v7.0 Turbo） | ~15s | 写实 leaning，肤质和面部细节强 | 中上 | 半写实角色、写实场景 |
| `turbo_v1.2`（10 步） | 20–26s | 经典日系画风 | 中 | 快速草稿、怀旧风格 |
| `aesthetic_v1.1`（35 步+） | 57–99s | 高 | 复杂指令稳定 | 指定画师风格的慢工成品 |
| `base`（35 步） | 慢 | 中 | 中 | 完整字段、兼容性兜底 |
| `ultrareal`（28 步） | 慢 | 写实照片风 | 中 | 写实照片风专用 |

耗时来自历史实测，仅用于同硬件横向参考，不代表其他硬件或当前负载下的速度。

## MOSS 四步参考图对照

> 下表为 v1.3 + `res_multistep` 时期的历史实测；现行 v2.0m / v2.0s 默认采样均为 `euler + simple`（8 步），此处仅作 chinoll / vision 参考图模式的横向参考。

在 16 GB 显存 XPU 上用 MOSS Anime Turbo AIO v1.3 BF16，固定 1024×1024、4 步、CFG 1、`res_multistep` 和 `simple`。每组用相同的种子和指令测试外套换色、添加围巾、茶壶改色、湖景换季、人物换场景和双图合成。

| 方案 | 六张有效输出的平均耗时 | 观察 |
|---|---:|---|
| 默认 `chinoll` | 25.3 秒 | 局部改色保留了五官和背景。大幅换姿势时容易沿用原构图 |
| 原视觉参考 `vision` | 23.2 秒 | 人物换姿势更灵活。局部编辑可能重画人物或忽略颜色要求 |
| HQ armV5 对照 | 42.2 秒 | 茶壶花纹保留较多，托盘也被染色。双图有物体重影，换色首次出现黑图，耗时取同参数复测成功的一次 |

默认选用 [chinoll](https://huggingface.co/chinoll/Moss-Image-Edit) 的 ComfyUI 格式权重。多图合成可能带入附图中的背景物体，建议选背景干净的附图。[HQ armV5 模型说明](https://huggingface.co/akhaliq/MOSS-Image-Edit-HQ)

## 分场景表现

### 多人复杂场景

Silvermoon 的多角色外貌、动作和场景元素遵循最稳；anima29 的构图与细节突出但速度较慢。

### 单角色还原

知名角色在现役工作流中均能较好还原，Silvermoon 与 Anima 2.9B 系列较稳定。角色标志物、服装和复杂道具仍可能随 seed 出错。

### 指定画师风格

Fuse / Turbo 1.2 的质量词提示词体系对画师 tag 响应较好；Silvermoon 使用 `score_N` 前缀，Anima 2.9B 系列需显式使用 `@画师` 锚定画风。

### NSFW

- 常规姿势：现役各工作流都能正常出图。
- 假签名 / 乱码水印：turbo 系可写文字类 `neg` 并配 cfg 1.2；Fuse 与 Silvermoon 系走无负面，偶发时可用 reroll。
- 复杂解剖和非常规构图仍可能失败，不能保证提示词全部命中。

## 选型建议

- **日常快速出图**：`anima29_turbo` 或 `fuse`
- **最终成稿**：`anima29`
- **指令遵循 / 角色还原优先**：`silvermoon`
- **经典日系与 Aesthetic 画风**：`turbo_v1.2` / `aesthetic_v1.1`
- **写实照片风**：`ultrareal`；**写实插画**：`cyberreal`
- **MOSS Layout、漫画分格与字面文字**：使用独立的 `/moss/*` 工作流
