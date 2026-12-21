# AnimaFlow

> 前身 ComfyUI-AnimaTool。把 ComfyUI 上的 Anima 系列模型包装成 AI Agent 可直接调用的统一 Tool Use API，现已整合 **Anima 2.9B 完整模型、Turbo LoRA（8 步）与融合 UNET（10 步）**。

<p align="center">
  Cursor / Claude / Gemini / OpenAI → MCP / HTTP API → ComfyUI → Anima 模型
</p>

## 特性

- **整合 Anima 2.9B 系列**：`anima29` 完整 UNET + `anima29_turbo`（Turbo LoRA，8 步）+ `fuse`（融合 UNET，10 步，cfg 固定 1.0 无负面），质量与速度多档可选
- **多工作流统一 API**：base / turbo 系 / 2.9B 等多模型，通过 `workflow` 参数切换
- **工作流发现 API**：`GET /anima/workflows` 返回全部工作流的 schema、知识与弃用状态，下游服务启动时动态拉取即可，工作流增删改无需额外适配
- **人设库 API**：`/anima/characters` 维护角色人设（外观标签、造型、画师、自然语言描述），支持文本按名称/别名匹配与批量导入，供 Web 画图前端、聊天机器人等下游共用；数据存本地 JSON 文件，含私人设定不进仓库
- **图像反推 API**：`/anima/reverse_tag` 把参考图反推为 Danbooru 标签 + 映射好的 Anima 生成字段（分级/人数/角色/作品/标签），本地推理固定 CPU、不占显存（不与生成模型抢显存）
- **三种接入方式**：MCP Server（图片原生显示在聊天窗口）、ComfyUI 内置 HTTP API、独立 FastAPI / CLI
- **结构化提示词**：按各模型规范自动拼接（tag 系 / 自然语言系各自匹配）
- **14 种长宽比预设**（21:9 ~ 9:21）、`repeat` / `batch_size` 批量生成、历史记录与 reroll

## 安装

> ComfyUI Manager 暂时无法安装本插件，请使用手动安装。

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/Langzaigg/ComfyUI-AnimaFlow.git
pip install -r ComfyUI-AnimaFlow/requirements.txt
```

安装后重启 ComfyUI。

所需模型文件（按工作流选用，文件名可用环境变量覆盖）：

| 文件 | 路径 | 说明 |
|------|------|------|
| `anima-preview.safetensors` | `models/diffusion_models/` | Anima base UNET |
| `anima29B_v10.safetensors` | `models/diffusion_models/` | Anima 2.9B UNET |
| [`anima-turbo-v1.2.safetensors`](https://huggingface.co/circlestone-labs/Anima) | `models/diffusion_models/` | turbo_v1.2 独立 Turbo UNET v1.2（非 b 版） |
| [`anima29b-sm29t-fuse1.3.safetensors`](https://huggingface.co/Langzaigg/anima29b-turbo-unofficial) | `models/diffusion_models/` | fuse 融合 UNET v1.3（Silvermoon29 Turbo × Turbo v1.2b@0.8 + NextGen 2.9bV1 LoRA@0.6，非官方衍生） |
| `anima29b-turbolora1.1.safetensors` | `models/loras/` | anima29_turbo 的 Turbo LoRA v1.1（强度 0.8，免补丁重映射版，非官方衍生） |
| `qwen_3_06b_base.safetensors` | `models/text_encoders/` | Qwen3 CLIP |
| `qwen_image_vae.safetensors` | `models/vae/` | VAE |
| [`moss_anime_turbo_aio_v2.0s_int8_convrot_diffusion.safetensors`](https://huggingface.co/Langzaigg/moss_anime_turbo_aio) | `models/diffusion_models/` | **MOSS Anime Turbo AIO v2.0s** INT8 ConvRot DiT（二次元画风微调，Turbo / NSFW 向 adapter 已融合），当前默认 |
| [`moss_anime_turbo_aio_v2.0s_bf16_diffusion.safetensors`](https://huggingface.co/Langzaigg/moss_anime_turbo_aio) | `models/diffusion_models/` | MOSS Anime Turbo AIO v2.0s 的 BF16 版（追求极限精度时可选） |
| `mossImage_sft_txt_int8.safetensors` | `models/text_encoders/` | MOSS-Image Qwen3.5-9B INT8 文本编码器（`type=moss_image`） |
| `flux2-vae.safetensors` | `models/vae/` | MOSS-Image / FLUX.2 VAE |
| [`moss_image_edit_lora_bf16.safetensors`](https://huggingface.co/PedroMarinhoDev/Moss-Image-Edit-ComfyUI) | `models/loras/` | MOSS 默认参考图模式 `chinoll` 使用的编辑 LoRA |

模型下载：[circlestone-labs/Anima on Hugging Face](https://huggingface.co/circlestone-labs/Anima)（base 与独立 Turbo v1.2）、[Gazingstars123/Anima-2.9B](https://huggingface.co/Gazingstars123/Anima-2.9B)（2.9B）、[Turbo-ANIMA on Civitai](https://civitai.com/models/2619830/turbo-for-anima-less-steps)（Turbo LoRA 原始出处）、[SilvermoonMix Anima Evolved on Civitai](https://civitai.com/models/2639339/silvermoonmix-anima-evolved)（silvermoon / fuse 融合基底）。fuse 融合 UNET 与 Turbo LoRA 重映射版为本项目的**非官方**融合/重映射衍生（CircleStone 非商业许可）：fuse v1.3（现行）、v1.2 与 v1.0 存档发布于 [Langzaigg/anima29b-turbo-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo-unofficial)；fuse v1.1 / Turbo LoRA v1.1 存档于 [Langzaigg/anima29b-turbo1.1-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo1.1-unofficial)（已废弃）。MOSS 当前默认 **MOSS Anime Turbo AIO v2.0s** 发布于 [Langzaigg/moss_anime_turbo_aio](https://huggingface.co/Langzaigg/moss_anime_turbo_aio)，v1.3 / v1.2 BF16 与 INT8 也在该仓库保留；v1.1 BF16 / INT8 变体存档于 [Langzaigg/moss_anime_turbo_merged](https://huggingface.co/Langzaigg/moss_anime_turbo_merged)，旧 AIO INT8 版本存档于 [Langzaigg/moss-image-anime-turbo](https://huggingface.co/Langzaigg/moss-image-anime-turbo)。各工作流对应的具体模型文件见其 schema / knowledge 文档。

## 使用

### 方式 1：MCP Server（推荐，图片原生显示）

在 Cursor 项目根目录创建 `.cursor/mcp.json`：

```json
{
  "mcpServers": {
    "anima-tool": {
      "command": "C:\\ComfyUI\\.venv\\Scripts\\python.exe",
      "args": ["C:\\ComfyUI\\custom_nodes\\ComfyUI-AnimaFlow\\servers\\mcp_server.py"]
    }
  }
}
```

重启 Cursor 后直接对 AI 说「画一个穿白裙的少女在花园里，竖屏 9:16，safe」即可。详见 [MCP_SETUP.md](MCP_SETUP.md)。

> 云端/远程 ComfyUI 或不想装到 custom_nodes：可用独立 PyPI 包 `uvx --from comfyui-animatool animatool-mcp`，仅通过 ComfyUI 标准 API 工作。

### 方式 2：ComfyUI 内置 HTTP API

启动 ComfyUI 后自动注册：

| 路由 | 方法 | 说明 |
|------|------|------|
| `/anima/workflows` | GET | **列出所有工作流**（含描述与弃用状态），供下游动态适配 |
| `/anima/schema` | GET | Tool Schema（`?workflow=` 选择，缺省 base） |
| `/anima/knowledge` | GET | 专家知识（`?workflow=` 选择，缺省 base） |
| `/anima/generate` | POST | 生成（body 顶层 `workflow` 字段选择；支持 `repeat` 批量） |
| `/anima/history` | GET | 最近生成历史 |
| `/anima/reroll` | POST | 基于历史记录重新生成 |
| `/anima/characters` | GET / POST | 人设库列表（`?q=` / `?label=` / `?nsfw=0`，ETag 缓存校验）/ 新建 |
| `/anima/characters/{id}` | GET / PUT / PATCH / DELETE | 单个人设读取 / 部分更新 / 删除 |
| `/anima/characters/match` | POST | 文本按名称/别名匹配人设 `{text, limit}` |
| `/anima/characters/import` | POST | 批量导入 `{characters, mode: merge\|replace}` |
| `/anima/characters/schema` | GET | 人设记录 JSON Schema |
| `/anima/tagger/models` | GET | 反推模型信息与下载状态 |
| `/anima/reverse_tag` | POST | 图像反推（见下文「图像反推」） |

```bash
curl -X POST "http://127.0.0.1:8188/anima/generate" \
  -H "Content-Type: application/json" \
  -d '{"workflow":"anima29_turbo","aspect_ratio":"3:4","count":"1girl","tags":"white dress, smile, garden"}'
```

#### MOSS-Image（独立接口 `/moss/*`）

MOSS-Image 使用独立的 `/moss/*` 接口。普通生成可用 tag 和自然语言，漫画分格可加 `elements` 指定框位。编辑图片时可直接描述要修改的部分。

| 路由 | 方法 | 说明 |
|------|------|------|
| `/moss/info` | GET | 模型文件、参考图模式、默认采样参数、接口清单 |
| `/moss/schema` | GET | 当前参数、可选值与默认值 |
| `/moss/knowledge` | GET | 专家知识（框位规则、文字渲染、分格写法、示例） |
| `/moss/generate` | POST | 文生图、Layout、参考图编辑和底图重绘 |

```bash
# 四格漫画：prompt 描述整页，elements 给出每格与每句台词的位置
curl -X POST "http://127.0.0.1:8188/moss/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A four-panel black-and-white manga page in a 2x2 grid with thick black panel borders.",
    "canvas": "multi_panel",
    "width": 1536, "height": 1024,
    "elements": [
      {"label": "object", "caption": "Top-left panel: a tired programmer at a desk lit by a monitor error dialog.", "bbox": [56, 56, 748, 492]},
      {"label": "text", "caption": "Hand-lettered Chinese in a white speech bubble.", "text": "又崩了…", "bbox": [110, 80, 520, 190]}
    ]
  }'
```

- **提示词固定混合写法**：结构化 tag 字段（字段名与 Anima 完全一致：`quality_meta_year_safe` / `count` /
  `character` / `series` / `appearance` / `artist` / `style` / `tags` / `environment`）+ `nltags` 自然语言句子。
  服务端按上述顺序拼 tag 块、换行接 `nltags`；`quality_meta_year_safe` 一个字段承载
  **Quality → Score → Meta → Year → Safe** 四段，顺序见 knowledge。
- 框位用**画布左上角原点的像素** `[x1, y1, x2, y2]`，服务端换算成模型要求的 `abs_centralized` / `yxyx`。
- 要渲染的字必须放在 `elements[].text`（`label: "text"`）；宽高是 16 的倍数，约 1MP 最稳。
- 项目默认 8 步 / CFG 1 / `euler` + `simple`（同 seed 对比中发色与服装还原更稳；4 步可作快速档，范围 4-10），无负面；备选 `res_multistep` + `simple`。不写 `elements` 时退化为纯文本提示词。
- **参考图**使用 `reference_image` 或 `reference_images`，合计最多 4 张。默认 `reference_mode: "chinoll"` 通过 ComfyUI 原生 `TextEncodeMOSSImageEdit` 编辑首图，适合换色、添加配饰和调整背景。所需 LoRA 见上面的模型表。
  需要大幅改变姿势、视角或分镜时，可传 `reference_mode: "vision"` 使用原来的视觉参考流程。
- 也接受官方 prompt skill 的草稿格式（`summary` + `items`），字段名会自动归一。
- 独立 FastAPI（方式 3）与 MCP（`generate_moss_image` 工具）提供同样的能力。

**MOSS v2.0s 效果与旧版对比**——以下四组均为 HF 模型卡 v1.3 发布场景（同提示词、同 seed、同尺寸）：
左列为旧版 v1.3 发布原图（4 步 `res_multistep + simple`），右列为新版 v2.0s（4 步 `euler + simple`），CFG 均为 1.0。

| Picnic（左 v1.3 / 右 v2.0s） | Rossi（左 v1.3 / 右 v2.0s） |
|:---:|:---:|
| ![MOSS v1.3 vs v2.0s Picnic](assets/moss_v20s_vs_v13_picnic.jpg) | ![MOSS v1.3 vs v2.0s Rossi](assets/moss_v20s_vs_v13_rossi.jpg) |
| **Autumn** | **Archer** |
| ![MOSS v1.3 vs v2.0s Autumn](assets/moss_v20s_vs_v13_autumn.jpg) | ![MOSS v1.3 vs v2.0s Archer](assets/moss_v20s_vs_v13_archer.jpg) |

**提示词写法参考（Turbo4 实测）**——同一画面用多种写法均验证可出图，要点：

- 身份前缀 `@<画师>, <作品>, <角色>` 能同时稳住画风与角色还原。
- 互动动作写「因果 + 方位」的自然语言：谁的手、做什么、东西在哪个位置。
- 多角色把各自外貌与动作就近写在各自分句里；需要精确摆位/接触点时走 Layout 拆框，caption 里注明归属。

占位符示例（把 `<...>` 换成实际内容）：

```json
{
  "quality_meta_year_safe": "masterpiece, best quality, year 2026, safe",
  "count": "1girl",
  "appearance": "<发色发型>, <瞳色>, <服装>, <饰品>",
  "tags": "<动作>, <道具>, 构图词",
  "environment": "<场景>, <光线>",
  "nltags": "<英文整句：谁在哪里做什么，动作因果与方位写清>",
  "aspect_ratio": "2:3"
}
```

写法模板（同一画面实测均可出图，v2.0s / 约 1MP / 4 步快速档）：

- tags：`<@画师>, <作品>, <角色>, 1girl, solo, <发色发型>, <瞳色>, <服装>, <饰品>, <动作>, <道具>, <场景>, <光线词>`
- natural / en：`1girl, solo. <英文整句：外貌 + 动作因果与方位 + 光线氛围>`（en 版句首加身份前缀）
- zh：`1girl, solo. <中文短句：外貌 + 动作 + 场景 + 光线>`
- brief / compact：上述写法的极简短句版，适合快速草图；互动场景优先 natural / en 的因果句式
- Layout：`summary` 写整图氛围，`items` 拆主体/肢体/道具小框并注明归属（适合双人互动与精确摆位）

实测出图对比：

| 单角色：六种写法 | 双人互动：自然语言 vs Layout |
|:---:|:---:|
| ![单角色六种写法](assets/moss_v20s_prompt_variants_single.jpg) | ![双人互动写法](assets/moss_v20s_prompt_variants_dual.jpg) |


将 `artist.png` 放进 ComfyUI 的 `input/` 后可以直接试一次局部改色。

```bash
curl -X POST "http://127.0.0.1:8188/moss/generate" \
  -H "Content-Type: application/json" \
  -d '{"reference_image":"artist.png","nltags":"只把黄色大衣改成深青色，保留人物五官、帽子、画册和背景。","steps":4,"cfg":1}'
```

### XPU 设备守护（DEVICE_LOST 自动重启）

XPU 16 GB 显卡上跑 MOSS 这种「9.7 GB 文本编码器 + 约 5.1 GB INT8 ConvRot DiT」（BF16 版约 10.2 GB）的模型时，显存装不下全部权重，
每改一次提示词都要把 TE 与 DiT 换进换出。换页瞬间若显存吃紧，Level Zero 会复位上下文并报
`UR_RESULT_ERROR_DEVICE_LOST`——之后进程内所有 xpu 调用（连 `soft_empty_cache` 里的 `synchronize`）都失败，只能重启进程。

前置卸载是可选功能，默认关闭。开启后，插件会在每次 MOSS 生成及 **MOSS ↔ Anima 跨模型族切换**时，在主任务前插入独立的卸载节点；节点按队列顺序执行，卸载模型并释放显存，不会因队列非空拒绝提交。Anima 同族连续生成保留缓存。
v2.0s 默认 INT8 DiT 后显存余量充足，通常无需开启；仅在使用 BF16 版或显存极小的机器上建议设 `1`。
切换状态存于 `outputs/.last_model_family`，ComfyUI 内置 API、FastAPI 与 MCP 共用。

插件内置 `device_guard.py`：后台每 20s `torch.xpu.synchronize()` 探活，**连续两次失败**才判定丢失（避免驱动抖动误杀），
判定后**结束自身进程**，由外部守护拉起（不在插件里自己 spawn，避免和外部守护重复启动），并带冷却与次数熔断防止崩溃循环。

| 环境变量 | 默认 | 说明 |
|---|---|---|
| `ANIMATOOL_UNLOAD_ON_MODEL_SWITCH` | `0` | 设为 `1` 开启 MOSS 每次生成及跨模型族切换时的前置卸载；v2.0s INT8 默认后通常无需开启，用 BF16 或显存紧张时可设 `1` |
| `ANIMATOOL_DEVICE_GUARD` | `1` | 关闭守护填 `0` |
| `ANIMATOOL_DEVICE_GUARD_INTERVAL` | `20` | 探活间隔（秒） |
| `ANIMATOOL_DEVICE_GUARD_GRACE` | `60` | 启动后多久开始探活 |
| `ANIMATOOL_DEVICE_RESTART_MODE` | `exit` | `exit` 判定丢失后结束进程、由外部守护拉起（systemd / docker restart / 机器人 watchdog）/ `off` 只记录不退出 |
| `ANIMATOOL_DEVICE_RESTART_COOLDOWN` | `300` | 两次重启的最小间隔 |
| `ANIMATOOL_DEVICE_RESTART_LIMIT` | `3` | 30 分钟内最多重启次数，超过只标记不重启 |

```bash
curl http://127.0.0.1:8188/device/health
# {"enabled":true,"state":"ok","mode":"exit","exits_in_window":0,...}
curl -X POST http://127.0.0.1:8188/device/restart -H "Content-Type: application/json" -d '{"reason":"手动"}'
```

降风险建议：保持 `--reserve-vram 1`；同会话连续换提示词会反复重载 TE（实测第二次多花 ~35s），
批量出图尽量固定提示词；画幅别超 1.5MP；跑 MOSS 时关掉其它吃显存的进程（桌面合成、浏览器硬件加速、另一个 ComfyUI 实例）。

#### 人设库（`/anima/characters`）

给多个下游（Web 画图前端、聊天机器人、Agent）共用的一份角色人设。数据存插件目录 `data/characters.json`（已 gitignore，可用环境变量 `ANIMATOOL_CHARACTERS_FILE` 改位置），写入原子替换并保留 `.bak`，外部改写文件后按 mtime 自动重载。

一条人设（完整约束见 `GET /anima/characters/schema`）：

```json
{
  "id": "c_1a2b3c4d", "name": "兔酱", "aliases": ["兔兔"],
  "tag_name": "rabbit girl", "series": "original", "count": "1girl",
  "tags": "rabbit girl, light brown hair, long hair, amber eyes, rabbit ears",
  "description": "浅茶色及腰长发，琥珀色眼眸，长兔耳……夏装不戴礼帽。",
  "outfits": [{"name": "秋装", "tags": "white shirt, brown pinafore dress", "description": "", "default": true}],
  "artist": "@makihitsuji",
  "labels": ["本家"], "nsfw": false, "source": "web", "extra": {},
  "created_at": 1790700000.0, "updated_at": 1790700000.0
}
```

- 只存画图用的外观信息：组合提示词 = `count + tag_name + series + tags + 选中造型的 tags`，画师放 `artist`；自然语言只有 `description` 一个字段（外观描述，绘制注意也写在里面），性格/称呼等对话设定不在人设库维护。
- 名称全库唯一（大小写不敏感，重名 409）；`tags` 保存时规范为 `a, b, c`（去空项、去重、去零宽字符）。
- `match`：ASCII 名要求词边界（`cy` 不命中 `cyan`），被其他人设更长的命中词完全覆盖时丢弃（「Chaos前世」只命中别名为 Chaos前世 的人设）。
- 列表响应带 `revision`（每次写入 +1）与 `ETag: "chars-<revision>"`，下游可用 `If-None-Match` 低成本轮询。
- 早期草案的 `notes`（绘制注意）在读取时并入 `description`，`personality` 不再维护（读取时丢弃）；客户端再传这两个字段会被忽略。
- 该接口随 ComfyUI 插件注册在 `:8188`；方式 3 的独立 FastAPI 服务不提供人设库。

### 方式 3：独立 FastAPI / CLI

```bash
pip install fastapi uvicorn
python -m servers.http_server   # http://127.0.0.1:8000/docs
python -m servers.cli --help
```

### 图像反推（`/anima/reverse_tag`）

把参考图反推为 Danbooru 标签，并直接映射成 Anima 生成字段（`quality_meta_year_safe` / `count` / `character` / `series` / `tags`），可作为生成参数的底稿。推理在插件进程内本地执行（torch + timm），**不经过 ComfyUI 后端队列**；推理固定使用 CPU（约 3.5s/张），不占用显存——XPU 16 GB 显卡上 MOSS 这类大模型会把显存吃到见底，反推再抢显存容易把驱动推到 DEVICE_LOST。

**部署**（首次使用需下载模型，约 1.3GB）：

```bash
# 用 ComfyUI 的 Python 环境执行
cd ComfyUI/custom_nodes/ComfyUI-AnimaFlow
pip install timm                      # 或 pip install -r requirements.txt
python -m tagger.download             # 下载 wd-eva02-tagger-2026-canary 到 model_repos/huggingface/
```

模型固定为 [wd-eva02-tagger-2026-canary](https://huggingface.co/ashen-sensored/wd-eva02-tagger-2026-canary)（EVA02-Large，Danbooru 标准标签 16,473 个，覆盖 2024-07 之后的新角色/新标签）。国内下载可走镜像 `HF_ENDPOINT=https://hf-mirror.com` 或代理 `HTTPS_PROXY=http://127.0.0.1:7890`。

**调用**（三端等价）：

```bash
# ComfyUI 内置路由（随 ComfyUI 启动）
curl -X POST http://127.0.0.1:8188/anima/reverse_tag \
  -H "Content-Type: application/json" \
  -d '{"image_path": "D:/path/to/image.png"}'

# 独立 FastAPI 服务
curl -X POST http://127.0.0.1:8000/reverse_tag \
  -H "Content-Type: application/json" \
  -d '{"image_base64": "<base64 图片>"}'
```

MCP 客户端直接让 AI 调用 `reverse_tag_image` 工具（`image_path` / `image_base64` 二选一）。

**响应节选**：

```json
{
  "success": true, "model": "canary", "device": "xpu", "seconds": 0.22,
  "rating": {"general": 0.98},
  "character": {"senko_(sewayaki_kitsune_no_senko-san)": 0.99},
  "anima": {
    "quality_meta_year_safe": "safe",
    "count": "1girl",
    "character": "senko (sewayaki kitsune no senko-san)",
    "series": "sewayaki kitsune no senko-san",
    "tags": "tail, animal_ears, fox_tail, blue_eyes, ..."
  }
}
```

可选参数：`general_threshold`（默认 0.35）、`character_threshold`（默认 0.75）、`rating_threshold`（默认 0.35）、`max_tags`（映射进 `tags` 的一般标签上限，默认 40）。分级映射 `general→safe` / `sensitive→sensitive` / `questionable→nsfw` / `explicit→explicit`；角色/作品标签已按 Anima 规范去下划线。完整字段说明见 [wiki/API-Reference.md](wiki/API-Reference.md)。

## 工作流一览

`GET /anima/workflows` 始终返回最新列表（下游应以此为准）：

| 工作流 | 说明 |
|--------|------|
| `anima29_turbo` | Anima 2.9B + Turbo LoRA v1.1（默认 8 步）——速度优先推荐 |
| `fuse` | Silvermoon29 Turbo × turbo 1.2b@0.8 融合 UNET v1.3 + NextGen LoRA@0.6（默认 10 步，cfg 固定 1，Euler a，无负面） |
| `anima29` | Anima 2.9B 完整 UNET（cfg 3.5-5，默认 30 步）——质量优先 |
| `base` | Anima base 1.0 完整字段工作流（默认） |
| `turbo_v1.2` / `aesthetic_v1.1` | Turbo 1.2 独立 UNET（非 b 版）/ Aesthetic 1.1 高质量微调 |
| `ultrareal` / `silvermoon` / `silvermoon_turbo` | 写实照片风微调 / Silvermoon 混合模型（24 步）/ 其 Turbo 变体（10 步 cfg 1） |
| `cyberreal` | CyberRealistic Anima v7.0 Turbo（写实插画微调，默认 10 步 cfg 1，euler） |

各工作流的提示词规范、参数范围见对应的 schema 与 knowledge 文档（`schemas/`、`knowledge/`，或经 `/anima/schema?workflow=xxx` 获取）。

## 工作流特点与选型

同一提示词、同一 seed（3 人兽耳娘野餐场景，3:2）下各工作流的实际出图对比：

![Workflow Compare](assets/example_picnic_compare.webp)

**Anima 2.9B 系列（当前主力）**——提示词用自然语言长句 + Danbooru 标签混合，**不要**质量/分数标签，画师/角色/作品标签避免 `_`：

- `anima29`：细节刻画与复杂构图突出；代价是 30 步起步、BF16 显存约 16GB。适合最终成稿。
- `anima29_turbo`：8 步出图，速度最快档。负面首选**正向写法**规避；管不住的元素写 `neg`（默认以 cfg 1.2 生效），不写 neg 时默认 cfg 1.0。适合快速迭代、聊天实时出图。
- `fuse`：Silvermoon29 Turbo 与 turbo 1.2b 按 0.2/0.8 融合共享块，再融合 NextGen 2.9bV1 LoRA@0.6；10 步 Euler a + normal，cfg 固定 1、无负面，提示词走 turbo 体系（质量词有效）。现行 v1.3 经 Turbo 比例与 NextGen 0.3/0.5/0.6 同 seed 横评选定。

**MOSS v2.0s（独立 `/moss` 接口）**——二次元画风微调，4 步 `euler + simple` 极速出图（约 15–55s/张），支持原生 Layout 框位控制与画面内文字渲染，适合 Galgame 立绘、漫画分格和聊天实时配图；画质上限与复杂构图仍推荐 `anima29` 系列。

fuse 早期 v1.1 示例（仅作提示词与构图参考；现行 v1.3 配方见上）：

![Fuse v1.1 示例：野餐](assets/example_fuse11_picnic.png)
![Fuse v1.1 示例：兔酱秋装](assets/example_fuse11_tuchan_autumn.png)

**经典系列（base 1.0 谱系）**——提示词为 tag 系规范：质量/年份/安全标签必备，画师必须带 `@`：

- `base`：字段最完整的工作流（默认），提示词体系最成熟，兼容性最好。
- `turbo_v1.2`：独立 Turbo 1.2 UNET（非 b 版），8-12 步，画风偏经典日系。
- `aesthetic_v1.1`：Aesthetic 1.1 高质量微调（20-60 步），适合慢工出细活。
- `ultrareal`：写实照片风微调，提示词为「@前缀标签 + 自然语言 + @年份/score 后缀」三段式，与其他工作流差异最大。
- `silvermoon`：混合模型（24 步），score_N 质量前缀，画面明亮清透，介于动漫与半写实之间。
- `silvermoon_turbo`：v2329B 的 Turbo 变体（10 步 cfg 1，Euler a + normal，无负面），silvermoon 画风的快速档。
- `cyberreal`：写实插画微调 v7.0 Turbo（10 步 cfg 1，euler），score_N + 风格槽提示词（默认真实感写法 `real life, realistic`），肤质/面部细节强；负面默认惰性，写 neg 时以 cfg 1.2 生效。半写实角色与写实 leaning 场景优先。

## 配置

全部配置可用环境变量覆盖，常用项：

| 环境变量 | 默认值 | 说明 |
|----------|--------|------|
| `COMFYUI_URL` | `http://127.0.0.1:8188` | ComfyUI 地址（远程/Docker 时修改） |
| `COMFYUI_MODELS_DIR` | - | models 根目录，启用模型预检查与 LoRA sidecar 列表 |
| `ANIMATOOL_OUTPUT_DIR` | `./outputs` | 图片输出目录 |
| `ANIMATOOL_CHARACTERS_FILE` | `<插件目录>/data/characters.json` | 人设库数据文件（含私人设定，已 gitignore） |
| `ANIMATOOL_TIMEOUT` | `600` | 生成超时（秒） |
| `ANIMATOOL_TARGET_MP` | `1.0` | 目标像素数（MP） |

完整配置与远程部署说明见 wiki。

## 文档

- [📖 Wiki](wiki/Home.md)：安装教程、提示词指南、API 参考、模型对比
- [MCP_SETUP.md](MCP_SETUP.md)：MCP 客户端配置（含酒馆 SillyTavern）
- [MIGRATION.md](MIGRATION.md)：版本迁移说明与下游 API 适配指南
- [CURSOR_SKILL.md](CURSOR_SKILL.md)：给 Cursor/Windsurf 的 Agent Skill
- [CHANGELOG.md](CHANGELOG.md)：更新记录

## 相关项目

- [anima29b-turbo1.1-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo1.1-unofficial)：本项目发布的 fuse 融合 UNET v1.1（`anima29b-sm29t-fuse1.1`，[SilvermoonMix Anima Evolved](https://civitai.com/models/2639339/silvermoonmix-anima-evolved) × anima-turbo 衍生）与 Turbo LoRA v1.1（`anima29b-turbolora1.1`，[Turbo-ANIMA](https://civitai.com/models/2619830/turbo-for-anima-less-steps) v4 重映射版）——非官方融合/重映射衍生，CircleStone 非商业许可
- [anima29b-turbo-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo-unofficial)：现行 fuse v1.3（`anima29b-sm29t-fuse1.3`）及 v1.2/v1.0 历史权重、v2.9 重映射 LoRA——非官方拼接/融合/重映射衍生，CircleStone 非商业许可
- [SillyTavern MCP Client](https://github.com/Moeblack/sillytavern-mcp-client)：酒馆 MCP 客户端（stdio + Streamable HTTP）
- [SillyTavern Tool Use Fix](https://github.com/Moeblack/sillytavern-tooluse-fix)：工具调用体验修复
- [AnimaLoraToolkit](https://github.com/Moeblack/AnimaLoraToolkit)：Anima LoRA/LoKr 训练工具，产物可直接配合本工具 `loras` 参数使用

## License

AGPL-3.0 License - see [LICENSE](LICENSE) for details.
