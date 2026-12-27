# MOSS Anime Turbo AIO v2.0m 提示词规范

OpenMOSS 的 5B 单流 DiT（FLUX.2 latent 空间 + Qwen3.5-9B 文本编码器 + FLUX.2 VAE）。
本项目默认使用 `moss_anime_turbo_aio_v2.1_int8_convrot_diffusion.safetensors`（INT8 ConvRot；追求极限精度可用 `unet_name` 换同名 BF16 版）：
v2.1 为通用（中性）画风，全量基于 turbo 预训练/微调，权重内已含 Turbo 与 NSFW 向微调组件。另有 `2.1m`（厚涂风格预训练）与 `2.1s`（平涂风格预训练）两个变体，
可通过配置项 `moss_variant`（环境变量 `ANIMATOOL_MOSS_VARIANT` 或请求字段 `moss_variant`）选择，采样工作流三者完全相同。
配 Qwen3.5 INT8 TE 与 FLUX.2 VAE。这里的 AIO 指整套生成配方；本文件是 DiT 分量，TE 与 VAE 分开加载。
两个卖点是**原生 Layout 框位控制**与**画面内字面文字渲染**。

提示词固定用**混合写法**：结构化 tag 字段在前，`nltags` 自然语言句子在后。
字段名与 Anima 系完全一致，同一份人设/标签数据可以直接复用。

## 拼接顺序

```
quality_meta_year_safe → count → character → series → appearance → artist → style → tags → environment
（, 分隔）→ 换行 → nltags（自然语言句子）
```

`quality_meta_year_safe` 一个字段承载四段，字段内按 **Quality → Score → Meta → Year → 安全等级** 排列：

```
masterpiece, best quality, score_8, highres, year 2026, safe
└──── Quality ───┘  └Score┘  └Meta┘  └─Year─┘  └Safe┘
```

服务端按上面的顺序拼，调用方不用自己排；只有手写 `positive` 时才需要自己保证顺序。

## 字段规则

| 字段 | 写法 |
|------|------|
| `quality_meta_year_safe` | 见上，四段合一。质量词点到为止（`masterpiece, best quality` 足够）；MOSS 没有明确的 score 训练体系，`score_N` 可留空；安全等级必须明确（safe/sensitive/nsfw/explicit）。 |
| `count` | `1girl` / `2girls` / `1boy` / `no humans`。 |
| `character` / `series` | 角色名可带作品 `hatsune miku`，作品单独放 `series`。**避免下划线**。 |
| `appearance` | 逗号分隔的标准 Danbooru 标签：发色发型、瞳色、服装、饰品。仅单角色使用；多角色留空，外貌写进 `nltags` 逐角色描述。 |
| `artist` | `@` 开头，如 `@wlop`。写实向题材慎用。 |
| `style` | 画风/媒介/渲染：`anime color`、`watercolor`、`flat illustration`、`monochrome`、`gouache`。 |
| `tags` | 通用标签：动作、服装细节、构图、道具，如 `white dress, standing, holding cup, outdoors`。 |
| `environment` | 场景/天气/时间/背景：`sunflower field, sunlight, outdoors, depth of field`。 |
| `nltags` | **英文完整句子**，写动作、镜头、光线、材质、氛围与剧情。排在 tag 块之后换行分隔，是氛围与叙事的主要载体。也接受旧字段名 `prompt`。 |
| `neg` | 一般留空（默认 CFG 1，负面不进采样）。填写后默认以 CFG 1.2 采样。 |
| `aspect_ratio` | `16:9` `3:2` `1:1` `2:3` `9:16`，默认 `1:1`；宽高须为 16 的倍数，约 1MP 最稳。 |

## 写好的要点

- **tag 块定元素，nltags 定氛围**：人数、发色、服装、构图词放 tag；镜头、光线、材质、情绪放句子。
- 质量词不是越多越好。MOSS 训练里没有「堆质量词提升画质」的机制，堆多了只会挤占正文。
- 多角色时 `appearance` 留空，`nltags` 里逐角色就近描述外貌（"The girl with crimson hair and wolf ears…"），
  不要用「左边是谁、右边是谁」这种位置分割。
- 想要干净背景：写 `simple background`（正向），而不是把 "no background" 塞进负面。

## 提示词写法实测（Turbo4 参考包）

- 同一画面用 tag 堆叠 / 英文整句 / 中文短句 / 极简 brief 都能出图；带 `@<画师>, <作品>, <角色>` 身份前缀时画风与角色还原更稳。
- 多物件互动（倒茶、系围巾等）用自然语言写清因果与方位：谁的手、做什么、物体在哪个位置，比堆 tag 稳。
- 多角色把各自外貌、动作就近写进各自分句，配 on the left / on the right 位置词。
- 要摆准手与物体接触点时走 Layout：`summary` 写整图氛围，`items` 拆主体/肢体/道具小框，caption 用 "Belongs to the same person" 标明归属（见下节）。

## Layout 模式（框位控制）

给了 `elements` 就走 Layout：`nltags` 变成整图描述（进 `summary.caption`，tag 块拼在它前面），每个元素单独给框位。
适合漫画分格、海报、贴纸文案、UI 稿。

- 坐标系是**画布左上角原点、像素单位**，`[x1, y1, x2, y2]` 且 `x1 < x2`、`y1 < y2`。不要用 0-1 归一化坐标。
- 服务端按官方算法换算：先向外取整成像素边界，再减画布中心，输出 `yxyx` 顺序的中心原点坐标
  （例：1536×1024 上 `[176, 224, 800, 864]` → `[-288, -592, 352, 32]`）。
- **框只是摆放约束，不会画出边框或贴纸**。要分格黑框、白边、留白，写在 `nltags` 里。
- 一个元素 = 一个可独立摆放的可见单元；同一主体不要拆框；允许自然遮挡。框必须落在画布内，超出会被拒绝。

## 分格漫画写法

1. `canvas: "multi_panel"`，`nltags` 交代版面：2×2 或 1×4、格线粗细、留白、阅读顺序。
2. 每格给一个 `object`/`character` 框，`caption` 用 "Top-left panel: ..." 指明归属。
3. 每句台词单独一个 `text` 框，`text` 放原文字面文字，`caption` 描述气泡样式。
4. 1536×1024 的 2×2 可用四角 (56,56,748,492) / (788,56,1480,492) / (56,532,748,968) / (788,532,1480,968)。
5. 一次出整页比四次单格省时（约 45-55 s/页），代价是单格细节密度低于单幅大图。
6. **阅读顺序从右往左**（日式/国漫通用）：分格与气泡都是**右 → 左、上 → 下**；
   `caption` 按这个顺序写并点明位置（"bottom-right panel: …" / "bottom-middle panel: …" / "bottom-left panel: …"）。
   竖排气泡同样是右栏在前、左栏在后。

## 参考图作画（`reference_image` / `reference_images`）

默认 `reference_mode="chinoll"` 使用原生 Moss-Image-Edit。第一张是编辑源图，后面的图用来提供道具、服饰等细节，合计最多 4 张。单独给出的 `reference_image` 排在最前。

- 在 `nltags` 里写清要改的部位、目标和需要保留的细节。例如「只把黄色大衣改成深青色，保留人物五官、帽子、画册与背景」。
- `width` 和 `height` 决定输出尺寸，建议与首图保持相同宽高比。首图按输出像素数缩放，最多约 1 MP，后续每图最多约 0.25 MP。
- 多图可能带入其他图片的背景细节。描述清楚每张图的作用和物体位置，尽量用背景干净的附图。
- 大幅改变姿势、场景或分镜时，选 `reference_mode="vision"`。这个模式由文本编码器读取图片，自动添加 Picture 编号。请描述新构图和需要沿用的主体特征。

## 改图模式（`edit_image` / `edit_denoise`）

以一张已有图为起点（p 图、换装、换表情、换人、换文字、换背景），走 **VAE latent**，
与参考图是两条独立路径：

- 服务端 `LoadImage → ImageScale → VAEEncode` 作为采样初始 latent。
- 不给宽高时按原图尺寸，宽高各向上取整到 16 的倍数。
- 单独使用 `edit_image` 时，提示词描述改完之后的最终画面。
- `edit_image` 与 `reference_images` 可以同时给。底图提供采样起点，参考图提供额外条件。底图不占用参考图名额。

### 文字密集的图（截图/海报/招牌/包装/漫画气泡）

- 要出现的文字用 `label=text` 的 elements 写出，`text` 放该框的原文（保持语言、标点、换行）。
- 一个文本块一个框：框高约等于该行字号的一倍半，宽度包住整行；不要一个大框塞多行。
- 徽章、图标这类紧跟文字的短标记并进相邻文本框，不单独占框。
- 看不清的小字按上下文补一句通顺的，不要硬描。


## 采样参数

项目默认 steps 8（建议范围 4-10），CFG 1.0（1.0-1.6），`euler` + `simple`，denoise 1.0。shift 固定 5 由模型侧自动应用。
同 seed 对比中 `euler` 比 `res_multistep` 色彩更亮、发色与服装还原更稳；4 步可作快速档（约省一半时间），最终成图建议 8 步。备选组合为 `res_multistep` + `simple`。
turbo 蒸馏权重**不要**开到 20 步以上。

## 分辨率

约 1MP 最稳（1024×1024、1536×1024、1024×1536）；支持 0.25-4MP，高分辨率更慢且多元素 layout 容易漏框。
宽高一律取 16 的倍数。

## 模型限制

- 提示词上限 4K token；`elements` 越多越容易漏框，四格漫画 6-10 个元素是甜区。
- 不支持画面内多段落小字排版；细排文字建议单幅大图 + 少量 text 元素。
- 质量/分数标签不是它的训练重点，堆砌无收益；`score_N` 尤其可疑。
- 与 Anima 系人设库字段通用（`count` / `character` / `series` / `appearance` / `artist` / `tags`），
  但 MOSS 还会读 `nltags` 的叙事，别只给 tag 串。
- 该权重已融合 NSFW 向 adapter，默认倾向比官方 SFT 更偏；需要保守输出时在 `quality_meta_year_safe` 标明 `safe` 并在 `appearance` / `nltags` 里明确服装、姿态与场景。
