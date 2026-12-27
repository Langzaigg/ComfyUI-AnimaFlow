# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- **MOSS Anime Turbo AIO v2.1 三画风系列（2026-12-27）**: 新增 v2.1 三画风版本——**2.1**（不带后缀，通用/中性画风，仓库默认）、**2.1m**（厚涂风格预训练）、**2.1s**（平涂风格预训练），三者均全量基于 turbo 训练且 Turbo/模型 LoRA 已合并进权重（推理勿叠加 Turbo LoRA）。新增配置项 `moss_variant`（`AnimaToolConfig.moss_variant`、环境变量 `ANIMATOOL_MOSS_VARIANT` 或单次请求字段 `moss_variant`，可选 `2.1` / `2.1m` / `2.1s`；显式传 `unet_name` 或配置 `moss_unet_name` / `ANIMATOOL_MOSS_UNET_NAME` 可优先指定具体 DiT 文件名），`GET /moss/info` 新增返回 `model.moss_variant` 与实际生效的 `model.diffusion_model`。默认采样沿用 turbo 工作流不变（8 步 `euler + simple`、CFG 1.0、空负面），默认格式为 INT8 ConvRot（各变体另有 BF16 文件）。发布验证：三变体 BF16 各 4 张同 prompt/seed/尺寸 SFW 示例共 12 张全部生成成功（用于 README 三模型并排对比图），三变体 INT8 经 `moss_variant` 选择各 2 场景冒烟共 6 次全部成功并核对实际加载权重无误。三个变体的 INT8 ConvRot 与 BF16 均发布于 [Langzaigg/moss_anime_turbo_aio](https://huggingface.co/Langzaigg/moss_anime_turbo_aio)，仓库内早期 v2.0m / v2.0s 等历史文件保留。

- **Fuse v1.5 与 MOSS v2.0m（2026-12-27）**: `fuse` 默认融合 UNET 换为 `anima29b-sm29t-fuse1.5.safetensors`（基于 Silvermoon29B Turbo V2.3 系全量 turbo 微调基底、含 12 个 Silvermoon 扩展块层迁移适配，融合 NextGen 2.9bV1 LoRA@0.3，BF16 单文件；fuse v1.4 / v1.3 文件继续在 HF 仓库保留）；MOSS 默认 DiT 换为 `moss_anime_turbo_aio_v2.0m_int8_convrot_diffusion.safetensors`（厚涂 painterly 风格微调，全量按 turbo 微调；同版本另有 BF16 版，平涂 cel-shading 画风 v2.0s 继续保留在 HF 仓库可选）。两者采样工作流均沿用各自 turbo 默认不变（fuse：10 步、cfg 1.0、`euler_ancestral + normal`、无负面；MOSS：8 步、cfg 1.0、`euler + simple`、空负面）。完整 19 场景本地库实测：fuse v1.5 为 19/19 成功、近黑告警 0 张，墙钟中位 19.4s / 均值 18.0s，ComfyUI 纯执行中位 19.0s（匹配 19 张）；MOSS v2.0m INT8 为 19/19 成功，墙钟中位 28.6s / 均值 31.9s，纯执行中位 28.1s；MOSS v2.0m BF16 为 19/19 成功，墙钟中位 47.4s / 均值 47.7s，纯执行中位 46.7s（ComfyUI 队列同期有外部任务并发，纯执行耗时取 ComfyUI execution_start→execution_success 时间戳）。权重发布于 [Langzaigg/anima29b-turbo-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo-unofficial) 与 [Langzaigg/moss_anime_turbo_aio](https://huggingface.co/Langzaigg/moss_anime_turbo_aio)。

- **MOSS Anime Turbo AIO v2.0s（2026-12-21）**: 默认 DiT 换为 `moss_anime_turbo_aio_v2.0s_int8_convrot_diffusion.safetensors`（二次元画风微调版，Turbo 与 NSFW 向 adapter 已融合进权重；BF16 版同名可选），默认采样由 `res_multistep + simple` 改为 `euler + simple`，默认步数由 4 调整为 8（建议范围 4-10，4 步可作快速档），CFG 1.0 不变。使用 HF 模型卡 4 个发布场景同提示词、同 seed 测试，`euler` 相比 `res_multistep` 在发色、服装还原和色彩明度上更稳；19 场景全量回归 19/19 成功，INT8 版另过 4 场景冒烟。权重发布于 [Langzaigg/moss_anime_turbo_aio](https://huggingface.co/Langzaigg/moss_anime_turbo_aio)，v1.3 / v1.2 文件继续保留。INT8 DiT 默认后跨任务前置卸载不再必需（`ANIMATOOL_UNLOAD_ON_MODEL_SWITCH` 保持关闭，功能保留为可选）。

- **MOSS 参考图编辑（2026-12-17）**。带参考图的请求默认通过 ComfyUI 原生 `TextEncodeMOSSImageEdit` 和 chinoll 编辑 LoRA 保留首图构图，支持 1 到 4 张图。默认使用 4 步、CFG 1、`res_multistep` 和 `simple`。需要原有视觉参考行为的调用方可传 `reference_mode="vision"`。安装和迁移步骤见 [迁移指南](MIGRATION.md)。

### Added

- **MOSS Anime Turbo AIO v1.3（2026-12-10）**: 默认 DiT 换为 `moss_anime_turbo_aio_v1.3_bf16_diffusion.safetensors`，基底升级为 MossYume v02，保留 DMD2@1.0 + pussy@0.3，cute-anime DoRA 由 0.3 调整为 0.2。v02 在 8 个固定 seed 场景中比较 cute 0 / 0.2 / 0.3，并与现役 v1.2 历史结果横评，最终由用户选定 cute 0.2；采样保持 4 步、CFG 1、`res_multistep + simple`。BF16 与 INT8 ConvRot 发布于 [Langzaigg/moss_anime_turbo_aio](https://huggingface.co/Langzaigg/moss_anime_turbo_aio)，v1.2 文件继续保留。

- **fuse v1.3 与独立 Turbo v1.2（2026-12-10）**: `fuse` 预设换用 `anima29b-sm29t-fuse1.3.safetensors`：Silvermoon29 Turbo × anima-turbo-v1.2b 按 0.2/0.8 加权融合共享块，保留 Silvermoon 的 12 个扩展块，再融合 NextGen 2.9bV1 LoRA@0.6。Turbo v1.2/v1.2b × 0.3/0.7/0.8/1.0 八变体完成 8 场景同 seed 横评（72/72 成功），随后复测 NextGen 0.3/0.5/0.6（24/24 成功），最终选定 Turbo v1.2b@0.8 + NextGen@0.6。正式模型无运行时 LoRA 的烟测与选定原图逐像素一致；采样保持 10 步、cfg 固定 1.0、Euler a + normal、无负面。新权重发布于 [Langzaigg/anima29b-turbo-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo-unofficial)。独立 Turbo 公开 workflow 更名为 `turbo_v1.2`，权重换为 `anima-turbo-v1.2.safetensors`（非 b 版），旧 `_v1` 兼容端点保留。

- **工作流清理与版本命名修正（2026-11-24）**: 移除 `fuse1.0`、`anima29_rdbt`、`aura`、`aura-speed` 及其执行器预设、schema、knowledge、专用测试和本地权重。Turbo / Aesthetic 公开工作流更正为 `turbo_v1.1` / `aesthetic_v1.1`，内部预设为 `turbo1.1` / `aesthetic1.1`，与实际模型文件一致；旧 `_v1` 兼容端点路径保留。

- **MOSS Anime Turbo AIO v1.2（2026-11-24）**: 默认 DiT 换为 `moss_anime_turbo_aio_v1.2_bf16_diffusion.safetensors`，配方为 MossYume + DMD2@1.0 + pussy@0.3 + cute-anime DoRA@0.3。两种 Turbo 基底、pussy 0.3/0.7 与 cute 叠加方案均在同一 19 场景库以 4 步、CFG 1、`res_multistep + simple`、固定 seed 完成横评，最终采用 pussy 0.3 + cute 0.3。BF16 与 INT8 ConvRot 发布于 [Langzaigg/moss_anime_turbo_aio](https://huggingface.co/Langzaigg/moss_anime_turbo_aio)。MOSS 前置卸载改为独立队列节点，在主任务前顺序释放模型和显存，不再因队列非空拒绝提交；此功能默认关闭，可通过 `ANIMATOOL_UNLOAD_ON_MODEL_SWITCH=1` 开启。

- **MOSS BF16 三段式工作流与横评（2026-10-26）**: 默认 DiT 换为 `moss_anime_bf16_diffusion.safetensors`，改用 `UNETLoader + CLIPLoader(type=moss_image) + VAELoader` 分别加载 DiT、INT8 TE 与 FLUX.2 VAE；旧 AIO INT8 保留为历史版本。19 个同 seed 场景最终全部成功（一次设备丢失后重启续跑），相对旧版目检 14 项更好、1 项更差、4 项持平，中位耗时 27.4s 对 28.2s。默认继续使用 `res_multistep + simple + 4 步`。结果：`examples/results/moss_res_multistep_s4_20261026_153414/`。同时发布低显存变体 `moss_anime_int8_convrot_diffusion.safetensors`，已完成一次 4 步生成实测。

- **MOSS ↔ Anima 跨模型族防御性卸载（2026-10-26）**: 所有 Anima 与 MOSS 生成入口统一记录上一任务模型族；跨族切换且 ComfyUI 队列空闲时先调用 `/free` 卸载模型并释放显存，避免 MOSS 残留 TE/DiT 与 Anima 加载峰值叠加。同族连续生成保留缓存；队列非空、状态查询或释放失败时不提交新任务。默认开启，可用 `ANIMATOOL_UNLOAD_ON_MODEL_SWITCH=0` 关闭。

- **MOSS 新版权重及采样组合全场景复测（2026-10-24）**: 模型文件更新后卸载旧权重缓存，复跑新版 Euler 4/6 步并新增 `res_multistep + simple` 4 步，57/57 成功；与旧版 38 张同 seed 结果横评。新版画面细节、服装和复杂动作明显增强，Euler 4/6 步差距缩小；res_multistep 4 步与 Euler 4 步质量/耗时同档、部分细节略清楚。新版 Euler 4/6 与 res_multistep 4 步中位耗时 27.5/34.3/28.2s，项目默认改为 **res_multistep + simple + 4 步**。结果：`examples/results/moss_steps_20261024_171822/`、`examples/results/moss_res_multistep_s4_20261024_174055/`。

- **MOSS 4/6 步全场景对比与默认步数调整（2026-10-24）**: `examples/moss_steps_test.py` 复用完整 19 场景库，同 seed、提示词和分辨率各跑一轮，38/38 成功。人工目检 6 步在部分服装、道具和局部细节上略稳，整体无跨档提升；4/6 步中位耗时 29.3/38.4s，项目默认由官方 8 步调整为实测折中值 6 步，4 步保留作快速草图档。结果与并排图：`examples/results/moss_steps_20261024_160352/`。

- **XPU 设备守护（2026-10-22）**: 新增 `device_guard.py`。Arc 上跑 MOSS 这类「单文件 checkpoint = 9.7GB TE + 5.4GB DiT」的模型时，16GB 显存装不下全部权重，改提示词就要把 TE 与 DiT 换进换出；换页时显存吃紧会让 Level Zero 复位上下文并报 `UR_RESULT_ERROR_DEVICE_LOST`，之后进程内所有 xpu 调用都会失败。守护做两件事：后台每 20s `torch.xpu.synchronize()` 探活（连续 2 次失败才判定，避免驱动抖动误杀），判定后按 `ANIMATOOL_DEVICE_RESTART_MODE=exit|off` 结束自身进程（交给外部守护拉起，插件不自己 spawn），带 300s 冷却与 30 分钟最多 3 次的熔断。新增 `GET /device/health`、`POST /device/restart`（FastAPI 同路由）。MOSS 执行失败时也会解析 ComfyUI history 的 error，命中 DEVICE_LOST 就主动上报守护并把错误原样返回给调用方。

- **MOSS 提示词改为混合写法 + 复用 Anima 字段（2026-10-22）**: 去掉 `prompt_style` 三选一，统一为混合写法：结构化 tag 字段（`quality_meta_year_safe` / `count` / `character` / `series` / `appearance` / `artist` / `style` / `tags` / `environment`）按序拼成 tag 块，换行后接 `nltags` 自然语言句子；`quality_meta_year_safe` 一个字段承载 Quality → Score → Meta → Year → Safe，顺序在 knowledge 里注明。Layout 模式下 tag 块并入 `summary.caption`。`knowledge/moss_expert.md` 按 Anima 风格重写（拼接顺序 + 字段表 + 写法要点），`moss_examples.md` 换成 单幅 / 四格 Layout / 参考图 三例。旧字段 `prompt` 保留为 `nltags` 别名。

- **主采样权重换成 moss_image_anime_turbo（2026-10-22）**: `MOSS_CKPT_NAME` 由 `moss_image_sft_turbo_int8_convrot_aio.safetensors` 改为 `moss_image_anime_turbo.safetensors`。新文件是把社区合并的 DiT（`moss_miaoka_turbo1_nsfw0.7_int8_merged`，miaoka turbo1 + NSFW LoRA 0.7 融合，**fused-qkv** 布局）按张量级并进原 AIO：保留原生 Qwen3.5-9B TE（1409 张量）与 FLUX.2 VAE（251 张量），DiT 用新的 757 张量替换。融合布局由 ComfyUI 按 `layers.0.proj.qkv.weight` 自动识别，无需拆分权重。采样参数不变（8 步 / CFG 1 / euler + simple）。

- **图像反推改纯 CPU（2026-10-22）**: `tagger/service.py` 的 `_resolve_device()` 固定返回 `cpu`，去掉 XPU/CUDA 探测与 `ANIMA_TAGGER_DEVICE` 覆盖。反推是偶发调用，不值得占显存；Arc 上 MOSS 这类大模型会把 16GB 显存吃到见底，反推再抢显存容易把驱动推到 `DEVICE_LOST`。

- **MOSS-Image 独立接口 `/moss/*`（2026-10-22）**: 接入 `moss_image_sft_turbo_int8_convrot_aio.safetensors`（单文件 AIO：DiT INT8 ConvRot + Qwen3.5-9B TE + FLUX.2 VAE）。与 Anima 系**不共用** `/anima/*` 的 workflow 注册表：MOSS 的提示词是 Layout JSON（`summary` + `items` + 像素框位），不是 tag 字段。新增 `GET /moss/info`、`GET /moss/schema`、`GET /moss/knowledge`、`POST /moss/generate`（FastAPI 独立服务同名路由，MCP 工具 `generate_moss_image`）；`schemas/tool_schema_moss.json` + `knowledge/moss_expert.md` / `moss_examples.md`（由官方 prompt skill 与 USERGUIDE 整理）；`executor/workflow_template_moss.json`；执行器新增 `compile_moss_layout()`（把顶左像素 `xyxy` 草稿编译成 `abs_centralized` / `yxyx`，算法与官方 `compile_prompt.py` 逐位一致）、`_inject_moss()`、`generate_moss()`，历史记录独立存 `outputs/history_moss.jsonl`。官方推荐采样：8 步 / CFG 1 / `euler` + `simple` / 无负面。
- **MOSS 参考图（TE 视觉分支，2026-10-22）**: `reference_image` / `reference_images`（最多 4 张）。参考图走文本编码器视觉分支 `TextEncodeMingImageEdit`，提示词自动补 Qwen 模板占位符 `Picture N: <|vision_start|><|image_pad|><|vision_end|>`，每张缩到约 384²（`ImageScaleToTotalPixels`，0.147456 MP，保留比例），不带 VAE latent、负向保持纯文本。本地绝对路径按内容哈希复制进 ComfyUI input 目录。实现方案对照 `Langzaigg/minimax-h3-onepage-studio` 的多图接入提交，先用原始工作流验证（角色 + 道具双图四格漫画）再落到插件。

- **fuse v1.2 衍生模型发布（2026-10-12）**: `fuse` 预设换用融合 UNET `anima29b-sm29t-fuse1.2.safetensors`（fuse v1.1 融合 NextGen 2.9bV1 LoRA@0.3，`examples/merge_fuse_nextgen_1_2.py` 本地生成）。横评 `examples/nextgen_lora_strength_test.py`：0.2/0.3/0.6 三强度 × 8 场景（4 SFW + 4 NSFW）同 seed 对照，结论——NSFW 解剖部位清晰度/准确度随强度提升、无打码/审查倾向，SFW 构图与人物遵循全部无带偏；0.3 为甜区（0.6 偶发非指令小道具、阴影偏移略增）。采样参数不变（10 步、cfg 固定 1.0、Euler a + normal、无负面），烟测见 `outputs/2026-10/Fuse12Smoke_*`。

- **测试场景库变更（2026-10-12）**: 移除 s6_holo_onsen（赫萝温泉）；新增 s13_wolf_archer（@makihitsuji 白毛狼娘传统木弓箭右搭拇指射法瞄准镜头，fuse 两轮探针调稳，examples/fuse_bow_prompt_probe_test.py）与 s14_yukikaze_defeated（@makihitsuji 大破雪风战败牢房奴役，用户提供提示词）。

- **knowledge NSFW 提示词建议（2026-10-12）**: 全部现役 expert 文档补 NSFW 写法——正面强调 `uncensored, detailed anatomy`；cfg>1 的模型负面追加审查类词 `censored, mosaic, mosaic censoring, bar censor, black bar, pixelated, censored genitalia`（fuse cfg 固定 1.0 负面惰性，仅正向规避）。

- **图像反推接口（2026-10-10）**: 新增 `tagger/` 包（`core.py` timm/WD14 系推理核心；`service.py` 懒加载 + 线程安全缓存 + Anima 字段映射；`routes.py` aiohttp 路由；`download.py` 模型下载 CLI `python -m tagger.download`），模型固定 [wd-eva02-tagger-2026-canary](https://huggingface.co/ashen-sensored/wd-eva02-tagger-2026-canary)（Danbooru 标签 16,473 个，含 2024-07 后新角色），本地推理不经过 ComfyUI 后端（Intel XPU 可用时自动加速，可用 `ANIMA_TAGGER_DEVICE` 覆盖；CPU 单张约 3.5s）。三端接口：ComfyUI 路由 `GET /anima/tagger/models` + `POST /anima/reverse_tag`（image_base64 / image_path，阈值可调，返回标签 + `anima` 字段映射），FastAPI 独立服务 `GET /tagger/models` + `POST /reverse_tag`，MCP 工具 `reverse_tag_image`。字段映射：rating → `quality_meta_year_safe`（general→safe / questionable→nsfw 等）、人数标签 → `count`、角色（去下划线）→ `character`、括号作品 → `series`、一般标签 → `tags`。对比测试脚本 `examples/reverse_tag/run_test.py`（复用 anima29 横评 8 图，报告存 `examples/results/reverse_tag_*`）。模型文件存 `model_repos/huggingface/`（约 1.3GB，已在 gitignore）。

- **人设库 `/anima/characters`（2026-09-30）**: 新增 `characters/` 包（`store.py` JSON 文件存储：进程内锁 + 原子写 + `.bak` + 按 mtime 自动重载 + revision/ETag；`routes.py` aiohttp 路由），接口 `GET|POST /anima/characters`、`GET|PUT|PATCH|DELETE /anima/characters/{id}`、`POST /anima/characters/match`、`POST /anima/characters/import`（merge / replace）、`GET /anima/characters/schema`。人设字段：name/aliases/tag_name/series/count/tags/description/outfits/artist/labels/nsfw/source/extra（自然语言只有 description 一个字段，绘制注意也写在里面；早期草案的 notes 读取时并入 description，personality 丢弃）。数据默认存 `data/characters.json`（新增 gitignore，含私人设定不进仓库），可用 `ANIMATOOL_CHARACTERS_FILE` 覆盖。供 Web 画图前端与聊天机器人等下游共用。

### Changed

- **requirements.txt**: `mcp` 固定 `<2`（mcp 2.x 移除了 `Server.list_tools/call_tool` 装饰器 API）；新增反推依赖 `timm`。

- **fuse 1.1 / Turbo LoRA 1.1 横评与转正（2026-09-18）**: `examples/anima29_newmodels_test.py` + 融合/重映射脚本 `merge_sm29t_fuse_turbo.py` / `merge_sm29_fuse_turbo.py` / `merge_fuse29aes_turbo.py` / `remap_turbo_v4_lora_29b.py`，14 场景（含新单人例 s11_tuchan_autumn / s12_tuchan_coat 兔酱秋装）× 多模型同 seed 横评。结论：silvermoon29_turbo × turbo1.1 融合比例 0.3 为甜区（3.5 第一/2 垫底），改走旧 fuse 参数（8 步 cfg1.2+文字负面）无稳定收益；r030 + silvermoon_turbo 官方参数（10 步 cfg1 euler a+normal 无负面）转正为新 fuse。报告：`examples/results/anima29_newmodels_20260918_101609/report.md`。
- **fuse v1.1 工作流**: `fuse` 预设换用融合 UNET `anima29b-sm29t-fuse1.1.safetensors`（[SilvermoonMix Anima Evolved](https://civitai.com/models/2639339/silvermoonmix-anima-evolved) v2329B Turbo × anima-turbo-v1.1 按 0.3/0.7 加权，非官方衍生），采样 10 步、cfg 固定 1.0、Euler a + normal、无负面；`knowledge/fuse_expert.md` 与 `schemas/tool_schema_fuse.json` 重写（neg 字段改为惰性说明，cfg 字段移除）。
- **fuse1.0 工作流（已过期）**: 旧 fuse（`anima29b-p1-turbo1.1.safetensors`，8 步 euler+sgm_uniform，内置文字类负面 cfg 1.2）平移为 `fuse1.0` 并标记 `deprecated: true`；schema/knowledge 快照为 `tool_schema_fuse10.json` / `fuse10_expert.md`。
- **silvermoon_turbo 工作流**: 新增 `silvermoon_turbo` workflow（v2329B Turbo 变体 `silvermoonmixAnima_v2329BTurbo.safetensors`：10 步（8-12）、cfg 1.0（写 neg 默认 1.2）、Euler a + normal、默认无负面）；新增 `schemas/tool_schema_silvermoon_turbo.json` 与 `knowledge/silvermoon_turbo_expert.md`，两处 WORKFLOWS 注册表与 generate 分发已同步。
- **Turbo LoRA v1.1（anima29_turbo）**: 默认 LoRA 换为 `anima29b-turbolora1.1.safetensors`（[Turbo-ANIMA](https://civitai.com/models/2619830/turbo-for-anima-less-steps) v4 的 2.9B 免补丁重映射版，非官方衍生；`examples/remap_turbo_v4_lora_29b.py` 生成，1362 键/1248 重映射），强度 0.8 与采样参数不变，不再需要 loraPatch 运行时补丁。
- **v1.1 衍生模型发布**: Hugging Face 仓库 <https://huggingface.co/Langzaigg/anima29b-turbo1.1-unofficial>（fuse 融合 UNET v1.1 + Turbo LoRA v1.1 双产物，CircleStone 非商业许可）。

### Changed

- **silvermoon 升级 v2329B**: `silvermoonmixAnima_v23` → `silvermoonmixAnima_v2329B.safetensors`，24 步（20-28）cfg 4.5（4-5）Euler a + normal，默认无负面（官方建议）。
- **cyberreal 升级 v7.0 Turbo**: `cyberrealisticAnima_v60AestheticV11` → `cyberrealisticAnima_v70Turbo_bf16.safetensors`（基于 Anima Turbo V1.1；[CyberRealistic Anima (Civitai)](https://civitai.com/models/2668799/cyberrealistic-anima)），官方推荐 cfg 1-1.5 / steps 8-12：预设改为 10 步、cfg 1.0（写 neg 默认 1.2）、euler；旧版内置 baseline 负面取消（负面默认惰性）；提示词写法（score_N + 风格槽）不变。`knowledge/cyberreal_expert.md` 与 `schemas/tool_schema_cyberreal.json` 已同步。
- **turbo/aesthetic 模型文件名数字更新**: `anima-turbo-v1.1.safetensors` / `anima-aesthetic-v1.1.safetensors`。
- **测试注册表收敛**: `examples/model_test/models.py` 移除引用已清理探针 checkpoint 的条目（sm29t/sm29 融合比例探针、fuse29aes、v23 对照、旧 fuse 强度/采样探针、v2.9/v3 LoRA 探针等）；`fuse` 描述更新、`fuse1.0` 标记 `deprecated: true`、`exp29_turbov4` 改用 turbolora1.1。

### Removed

- **未转正探针 checkpoint 清理**: 融合探针 `anima29_fuse_turbo_r080/r090/r100`、`sm29t_fuse_turbo_r050/r080`、`sm29_fuse_turbo_r080`、`anima29b-aes-turbo1.1`，旧模型 `silvermoonmixAnima_v23`、`anima29B_v10_int8`、`cyberrealisticAnima_v60AestheticV11`（被 v7.0 Turbo 取代），已移除工作流的旧模型 `miaomiaoHarem_anima15` / `miaomiaoHarem_anima8Step10` / `novaAnimeAM_v40` / `nyaIrisAnima` / `anima-kirazuri-v4`（kira/nova/miao 工作流 2026-08-28 已移除，测试注册表 kira 死条目一并删除），旧 LoRA `Turbo-ANIMA-v2.9`、`anima29b-turbo-v2.9-remap`、`Turbo-ANIMA-v3`、`Anima-2.9B_Turbo-BF16`、`Turbo-ANIMA-v4`（28 块原版）、`kirazuri-anima-turbo-v4-8step`——均无现役预设引用，共释放约 71GB。

### Changed

- **README 重写**: 精简为快速入口（安装 / 三种接入 / 工作流一览与选型 / 文档导航），详细参数与故障排查移至 wiki；新增「工作流特点与选型」章节与同 prompt 同 seed 的多人兽耳娘场景六工作流对比例图（`assets/example_picnic_compare.webp`）；测试脚本与生成结果（`examples/` 测试代码、`outputs/`）不再进 git，仅保留 `examples/requests/` 与 `examples/loras/` 示例。

### Added

- **Anima 2.9B 工作流**: 新增 `anima29` / `anima29_turbo` workflow，使用 `anima29B_v10.safetensors`（Anima base 的 28→40 层扩展微调，知识截止 2026-07）。
  - 参数：Euler + sgm_uniform, CFG 3.5-5, steps 28-50 默认 30；turbo 变体加载 `Anima-2.9B_Turbo-BF16.safetensors` LoRA（strength 1.0），CFG 固定 1，steps 8-12 默认 8。
  - `_V2_MODEL_PRESETS` 新增 `anima29` / `anima29_turbo` 两个预设；`_inject_v2` 支持预设级 LoRA（`lora` / `lora_strength`，可被 payload 覆盖）。
  - 新增文件：`knowledge/anima29_expert.md`；注册入口：包 `__init__.py` 与 `servers/http_server.py` 均已注册并分发。
  - int8 量化预设（`anima29_int8` / `anima29_int8_turbo`）在 XPU 上实测更慢且加载不稳定（曾致 ComfyUI 崩溃），已从预设与测试注册表移除；确需量化版时可在 anima29 工作流下用 payload `unet_name` 手动覆盖。
- **可复用模型测试框架**: `examples/model_test/`（场景库 `scenes.py` + 模型注册表 `models.py` + 运行器 `runner.py`），测试结果统一保存到 `examples/results/<run_name>_<时间戳>/`（prompts.json / summary.json / images/），新模型测试只需在注册表加条目后选定场景运行。首个使用案例：`examples/anima29_compare_test.py`。
- **cfg=1 时保留负面提示词（可选，三种互斥）**: payload 传 `neg_scale`（PerpNegGuider，>1，推荐 1.5-3.0）/ `nag_scale`（内核 NAGuidance，推荐 4-6）/ `anima_nag_scale`（ComfyUI-Anima-NAG 插件，推荐 2.0，Anima 系首选）之一即可让 cfg=1 的 turbo 工作流（turbo_v1 / anima29_turbo 等）下负面提示词生效；PerpNeg 每步多约 2 次前向，NAG 系为模型补丁开销更小。`schemas/tool_schema_simple.json` 已新增对应参数。对比测试：`examples/anima29_negprobe_test.py`。
- **工作流弃用标记与查询接口**: `turbo`(0.2) / `kira` / `kira_turbo` / `nova` / `miao` / `miao_turbo` 标记 `deprecated`；`GET /anima/workflows`（ComfyUI 路由）与 `GET /workflows`（独立 FastAPI）现在返回每个工作流的一句话描述、弃用状态与相关接口（generate / schema / knowledge）。
- **角色测试场景修正与扩充**: `scenes.py` 的 `s2_cpk_trio` 修正超时空辉夜姬角色要点（辉夜金瞳+月牙镂空黑T恤，彩叶不写死瞳色，八千代蓝紫长发）；新增 `s10_ananta_requiem`（异环 Neverness to Everness 的安魂曲/Lacrimosa）；复测脚本 `examples/anima29_charfix_test.py`（s2 修正版 + s10 + s3_rossi）。
- **cfg=1 负面引导对比测试（第二轮）**: 新增 `np_text` / `np_detail` 探针场景与 `examples/anima29_negprobe2_test.py`，对 turbo_v1 / anima29_turbo × baseline/perpneg/nag_core/anima_nag 共 16 张对比；结论：场景级概念（text/sign）三方案全部压制失败，PerpNeg 仅对简单属性词（blush）在 turbo_v1 上有效但有改构图/引入反义元素副作用，内核 NAG 全无效，Anima-NAG 仅个别部分生效——turbo（cfg=1）下推荐正向写法规避负词。报告：`examples/results/anima29_negprobe2_20260818_113417/report.md`。
- **新提示词规范全场景复测**: `examples/turbo_newrule_compare_test.py`（anima29_turbo / turbo_v1 × 14 场景，含 4 个 NSFW）、`examples/anima29_year2025_probe_test.py`（year 2025 vs 2026 探针，6 场景）与 `examples/anima29_noyear_probe_test.py`（无年份探针，质量前缀仅 `<rating>`，6 场景）。结论：anima29_turbo 去掉质量词后 10 个同 seed 对照场景 0 劣化（1 优 2 平偏优 7 平）；turbo_v1 同 seed 全部可复现；year 2025 与 2026 基本无差别（仅一个 NSFW 场景 2025 版出文字伪影）；无年份组三方对比 5/6 场景与 2025/2026 版近乎逐像素同构、角色还原（含 2026 新番/新游）不依赖年份词，NSFW 场景文字伪影与是否写年份无关（2025 版与无年份版各出一次伪签名，2026 版两批均干净，样本小仅作倾向）——默认仍保留 `year 2026`。报告：`examples/results/newrule_compare_20260818_145526/report.md`。
- **Silvermoon vs Anima 2.9B Turbo 全场景对比**: `examples/silvermoon_vs29_compare_test.py`（silvermoon 20 步现行默认 × 14 场景，同 seed 对照 anima29_turbo 8 步）。结论：silvermoon 10 胜 2 负 2 平——指令遵循/角色还原/画师画风全面占优（复杂构图 s9 与多人归属优势最明显），anima29_turbo 胜在环境氛围与速度（~8-16s vs ~26-49s/张）；文字伪影双方均有发作，silvermoon 靠精简负面大部分场景压住，anima29_turbo 无负面反而发作更频繁。历史 2026-08-13 的 silvermoon 图经 PNG 元数据确认为旧默认 25 步，本轮为 20 步首次受控对比。报告：`examples/results/silvermoon_vs29_20260818_160327/report.md`。
- **Silvermoon vs Anima 2.9B（非turbo）全场景对比**: anima29（30 步 cfg4）侧复用 2026-08-17 历史出图 10 场景（旧质量词前缀）+ `examples/anima29_fill_test.py` 新前缀补缺 4 场景（cpk1/cpk2/sm_single/sm_dual）。结论：silvermoon 11 胜 2 负 1 平——指令遵循/角色还原继续全面占优且比 anima29 快约 2 倍（26-49s vs 66-114s/张）；anima29 胜在暖调氛围与画师贴合（s1、s6）；霓虹夜景乱码是双方共同弱项。综合本批两轮对比：指令遵循/还原优先选 silvermoon，速度优先 anima29_turbo，anima29 系画风氛围优先选 anima29。报告：`examples/results/silvermoon_vs29_20260818_160327/report_vs_anima29.md`。
- **rdbt v2.0 LoRA 探针（测试专用，未落 API）**: `examples/anima29_rdbt_probe_test.py` + `examples/model_test` 新增 kind=custom 生成钩子，注册 `anima29_rdbt`（base→distilled addon 双 LoRA）/ `anima29_rdbt_base`（仅 base）两个变体（cfg=1，16 步，提示词结构与 anima29_turbo 共通），12 场景 × 4 配置（对照 anima29_turbo 8 步与 anima29 30 步）同 seed 对比。结论：distilled addon 12/12 场景一致提升（仅 base 普遍发灰软糊、要素漂移，不可用）；rdbt 双 LoRA 同 cfg=1 档 10/12 场景胜 turbo，8/12 场景追平或反超 30 步裸模型（含全部 NSFW 场景），耗时 ~17-31s/张（turbo 的 2 倍、30 步的 1/3-1/4），为当前 anima29 系性价比最优配置；建议后续正式落入插件 API。报告：`examples/results/anima29_rdbt_probe_20260818_210509/report.md`。
- **rdbt 仅 base LoRA 步数收敛性追测（20/25 步）**: `examples/anima29_rdbt_basesteps_test.py <steps>`（参数化步数探针，替代已删除的 base20 专用脚本）；models.py 新增 `anima29_rdbt_base20` / `anima29_rdbt_base25` 变体。结论：20 步未收敛（人工目检后中止，`anima29_rdbt_base20_20260818_213625`）；25 步 7/12 场景收敛、3/12 改善但未完全、2/12（s3/s10）与 16 步逐像素级一致（残余软糊为 base LoRA 固有油画风而非步数问题），且 25 步单 LoRA 仍追不平 16 步双 LoRA 并更慢（~40-47s/张）——仅 base 在任何步数下都不值得用。结果目录：`anima29_rdbt_base25_20260818_214239`，结论已并入 rdbt 探针报告第四节之二。
- **测试注册表收敛**：`examples/model_test/models.py` 仅保留 `anima29_rdbt`（双 LoRA 16 步）为可用状态，`anima29_rdbt_base` / `anima29_rdbt_base20` / `anima29_rdbt_base25` 三个单 LoRA 变体标记 `deprecated: true`（仍可显式复测，runner 会打印弃用警告）。
- **anima29_rdbt 工作流正式落入插件 API**: 新增 `anima29_rdbt` workflow（rdbt v2.0 双 LoRA：`rdbt_v2.0_base_anima2.9b_p1_lora.safetensors` → `rdbt_v2.0_distilled_addon_anima2.9b_p1_lora.safetensors` 串联，cfg 固定 1，steps 8-32 默认 16，euler + sgm_uniform）。`_V2_MODEL_PRESETS` 新增预设并支持 `lora_addon` 第二 LoRA 串联（`_inject_v2` 内与 `_inject_loras` 同构的链式注入）；新增 `schemas/tool_schema_anima29_rdbt.json` 与 `knowledge/anima29_rdbt_expert.md`（提示词规范与 anima29 系一致：year 2026 前缀、无质量词、不写负面）；两处 WORKFLOWS 注册表与 generate 分发（`__init__.py` / `servers/http_server.py`）已同步，下次重启 ComfyUI 生效；测试注册表 `anima29_rdbt` 已切换到官方预设路径。

- **Silvermoon 工作流**: 新增 `silvermoon` workflow，使用 `silvermoonmixAnima_v23.safetensors` 完整 UNET。
  - 参数：Euler a + normal, CFG 4-5, steps 20-30。步数实测 20 步已收敛且更高步数文字伪影增多，默认 20 步。
  - 默认精简负面 `text, letters, sign, logo, watermark, signature, ui, interface`；nsfw/explicit 分级时自动追加 `mosaic, censored`。
  - 新增文件：`schemas/tool_schema_silvermoon.json`、`knowledge/silvermoon_expert.md`、`knowledge/silvermoon_examples.md`。
  - 注册入口：包 `__init__.py`（ComfyUI 路由）与 `servers/http_server.py`（独立 FastAPI 服务）均已注册并分发。
  - 新增测试脚本与报告：`examples/silvermoon_nova_compare_test.py`、`examples/silvermoon_nova_compare_report.md`、`examples/silvermoon_steps_test.py`、`examples/silvermoon_steps_report.md`。
- **anima29_turbo Turbo LoRA 强度探针（0.7 / 0.5）**: `examples/anima29_turbo_lorastrength_test.py` + 注册表变体 `anima29_turbo_s07` / `anima29_turbo_s05`（payload 级 `lora_strength` 覆盖，executor 零改动），12 场景（含 4 NSFW）× 0.7/0.5，同 seed 对照 1.0 基准。结论：12/12 场景排序一致为 1.0 ≥ 0.7 > 0.5——0.7 全场景可用平替（差异在种子噪声范围内，无速度收益）但无下调理由；0.5 全部劣化（5 轻微 / 7 明显），普遍出现欠收敛（发灰、对比度降、线条变肉、上色变薄）并伴随指令稳定性损失（瞳色错 ×3、狼尾丢失、武器畸形、构图噱头失败、文字伪影失控 ×2）——默认强度维持 1.0，0.7 为安全下限，0.5 不可用。报告：`examples/results/anima29_turbo_lstrength_20260819_090216/report.md`。
- **AuraAnima 2.9B qpolaP101 Int8 W8a8 量化冒烟测试**: `examples/auranima29_smoke_test.py` + 注册表 6 个 custom 变体（`auranima29_speed_*` euler+simple 10 步 / `auranima29_prec_*` er_sde+beta 12 步，cfg 5，各配 `anime color` / `photo real` / `real skin` 风格质量标签，payload `unet_name` 覆盖 + 注入后改采样参数绕过预设钳制）；scenes.py 新增 `s4r_noartist`（s4 同 seed 去画师对照）。结论：量化版无 artifacts 且速度与 BF16 同档（~2.7 s/步，12 张全无异常）；风格标签三档全部有效（ac=动画平涂，pr/rs=真人写实）；prec 方案 2:1 综合优胜（rs 风格下有乱码文字风险时 speed 更稳）；画师 tag 3/3 组生效显著且优先级高于 pr/rs 写实标签。报告：`examples/results/auranima29_smoke_20260819_092133/report.md`。
- **AuraAnima 2.9B Int8 完整场景测试（4 组 × 12 场景）**: `examples/auranima29_full_test.py`；runner 新增模型级 `strip_artist`（build_payload 剥掉场景 artist 字段），注册表新增 `auranima29_speed_pr_na` / `auranima29_prec_pr_na`（photo real 无画师）；rs 风格弃用，保留 ac（带画师）与 pr（无画师）两条路线 × speed/prec 双方案。评估标准含速度权衡（prec ≈ 1.7× speed 耗时，需实质提升才判值）。结论：prec_ac 11/12 质量第一、9/12 性价比第一——提升落在氛围要素/细节密度/指令修复；speed_ac 3/12 性价比胜（简单场景 s5/s10 仅抛光、复杂构图噱头 s9 prec 构图反而漂移）；pr_na 路线与角色/画师驱动场景结构性错配 0/12 推荐（真人化丢动画特征），speed_pr_na 塑料感/恐怖谷频发全部垫底；48 张量化 artifacts 全无。生产档位建议：默认 prec_ac，批量/简单/复杂构图用 speed_ac，原创写实用 prec_pr_na。报告：`examples/results/auranima29_full_20260819_094553/report.md`。
- **aura / aura-speed 工作流正式落入插件 API**: 新增 `aura`（精度重视：er_sde+beta，steps 8-30 默认 12）与 `aura-speed`（速度重视：euler+simple，steps 8-30 默认 10）两个 workflow，共用 AuraAnima 2.9B qpolaP101 Int8 W8a8 量化模型（`auranima29B_qpolaP101Int8W8a8.safetensors`），cfg 4.0-5.0 可调默认 5.0（负面正常生效）。`_V2_MODEL_PRESETS` 新增两预设（config.py 新增 AURA_* 常量）；新增 `schemas/tool_schema_aura.json` / `tool_schema_aura_speed.json` 与 `knowledge/aura_expert.md` / `aura_speed_expert.md`（按唯一工作流视角分文件）：风格质量标签三选一——`photo real`（默认，用户无指定时用）/ `anime color` / `real skin`，写实路线禁带画师 tag，版权角色还原建议 anime color；两处 WORKFLOWS 注册表与 generate 分发（`__init__.py` / `servers/http_server.py`）已同步，下次重启 ComfyUI 生效。
- **anima29_turbo 默认 LoRA 强度定案 0.8**: `examples/anima29_turbo_lstrength08_test.py` 补测 0.8（注册表 `anima29_turbo_s08`），与 0.7/1.0 同 seed 三方对比（聚焦锐利程度与签名/文字伪影）。结论：0.8 获 7/12 场景最优（1.0 为 5/12，0.7 为 0），锐利度保住 1.0 九成以上且伪影发作最少（2 处 vs 1.0 与 0.7 各 4 处）——`_V2_MODEL_PRESETS["anima29_turbo"]` 的 `lora_strength` 默认改为 0.8（payload 仍可覆盖）。报告：`examples/results/anima29_turbo_lstrength08_20260819_104351/report.md`。
- **fuse 工作流**: 新增 `fuse` workflow（turbo v1.0（实为 turbo 1.1）与 Anima 2.9B preview1 经 AnimaModelMerge 融合的 UNET `anima29b-p1-turbo1.1.safetensors`，turbo 权重 0.8，euler + sgm_uniform，steps 8-12 默认 8，cfg 1.0-1.6）。内置文字类默认负面（text/letters/sign/logo/watermark/signature/username/artist name）并默认以 cfg 1.2 采样使其生效，角落假签名/@用户名水印/logo 类伪影显著减少（对内容型文字如霓虹招牌无效）；payload 填 `neg` 会替换内置负面。新增 `schemas/tool_schema_fuse.json` 与 `knowledge/fuse_expert.md`；两处 WORKFLOWS 与 generate 分发已同步。融合强度定案：r080 与 r100 全场景横评 SFW 持平、NSFW 解剖细节略优，100% 放大细节对比同档，取 0.8 转正为独立模型。横评与探针报告：`examples/results/turbo_fusion_full_20260827_122034/report.md`、`turbo_fusion_v2_20260827_134448/report.md`、`turbo_fusion_neg_20260827_141033/report.md`、`turbo_fusion_r080_20260827_165552/report.md`。
- **fuse 融合强度 NSFW 复评（r080/r090/r100）**: `examples/turbo_fusion_r090_test.py` 追加 r090（turbo 权重 0.9）变体，三权重 × cfg1.2/cfg1.0 裸奔 × 4 NSFW 场景同 seed 对比。结论：马赛克/黑条 24 张全程零发作；假签名/logo 的决定性因素是 cfg 1.2 负面分支而非配比（cfg1.0 裸奔三权重在画师场景全部发作、程度相当，cfg1.2 全部干净）；人体解剖细节三方同档，0.9 无可辨收益——维持 r080 转正不变，`anima29b-p1-turbo1.1.safetensors` 内容与 fuse 预设均不动。报告：`examples/results/turbo_fusion_r090_20260828_093043/report.md`。
- **turbo 系 cfg 1.2 负面分支**: turbo_v1 / anima29_turbo / fuse / anima29_rdbt 的 cfg 范围统一为 1.0-1.6；payload 不写 `neg` 时默认 cfg 1.0（负面惰性），写 `neg` 时默认 cfg 1.2 使负面生效（预设级 `cfg_neg`；fuse 因内置负面常驻，默认即 1.2）。v2.9 LoRA 对照探针：cfg1.2+文字类负面 2 胜 5 平 0 负、零副作用。报告：`examples/results/turbo29_neg_20260827_143016/report.md`。
- **Turbo-ANIMA-v2.9 LoRA 离线重映射产物**: `examples/remap_turbo_lora_29b.py` 按 2.9B 深度扩展布局（28→40 块，插入索引 2,5,8,11,14,17,21,24,27,30,33,36）把 28 块 Turbo LoRA 离线重写为 40 块布局 `anima29b-turbo-v2.9-remap.safetensors`，免 ComfyUI-Anima-2.9B-loraPatch 运行时补丁；全场景 A/B（`examples/lora_remap_ab_test.py`，6 场景含 3 NSFW）同 seed 逐像素一致，耗时同档。报告：`examples/results/lora_remap_ab_20260828_105803/report.md`。测试注册表条目 `anima29_turboani29_remap`（payload `lora_name` 覆盖即用）。
- **fuse / 重映射 LoRA 发布工程（非官方拼接/重映射衍生）**: Hugging Face 仓库已发布 <https://huggingface.co/Langzaigg/anima29b-turbo-unofficial>（融合 UNET + 重映射 LoRA 双产物）；Civitai 拆分为两个独立工程发布（完整模型，fuse 工作流同款 / LoRA，配合原版 2.9B），各含示例图（PNG 内嵌工作流）与说明文档；许可遵循上游 CircleStone Labs Non-Commercial License。

### Changed

- **cfg=1 负面提示词规范收敛**: 依据 negprobe 两轮对比实测，所有 cfg=1 turbo 工作流（turbo_v1 / anima29_turbo / miao_turbo / kira_turbo / turbo）的 knowledge 与 schema 统一改为"不要写负面，不想要的元素用正向写法规避（不提及、用正向描述替代），仅 nsfw/explicit 分级时在 `tags` 末尾保留无码提示词 `no mosaic, uncensored`"；`neg_scale` / `nag_scale` / `anima_nag_scale` 三个引导参数降级标注为实验性（压制力有限，仅留作后续模型复测）。
- **MIGRATION.md 新增 2026-08-18 版本说明**: 汇总 Anima 2.9B 双工作流、弃用标记、int8 移除与 cfg=1 负面规范；补充 `/workflows` 发现 API 的返回结构说明与"下游服务免适配接入约定"（动态拉取 workflows/schema/knowledge，不硬编码工作流清单与提示词规则）。
- **Anima 2.9B 提示词规则修正**: `anima29` / `anima29_turbo` 的质量前缀改为避免一切质量/分数标签（masterpiece、best quality、score_N 等都不用），只保留年份 + 安全标签（如 `year 2026, safe`）；角色/作品/画师标签避免下划线（写 `hatsune miku` 而非 `hatsune_miku`，其余标签带下划线影响不大）。已同步 `knowledge/anima29_expert.md`、`schemas/tool_schema_simple.json` 字段描述与测试注册表 `examples/model_test/models.py` 的 anima29 质量前缀。
- **knowledge/schema 按"唯一工作流"视角拆分**: 共享文件中不再为某个工作流写条件特例，规则有出入即拆成独立文件。schema 拆分：`tool_schema_simple.json`（aesthetic_v1 / kira / nova / miao，cfg>1，移除实验性引导参数）、`tool_schema_simple_turbo.json`（turbo_v1 / miao_turbo，cfg=1 不写负面 + 实验性参数）、`tool_schema_anima29.json` / `tool_schema_anima29_turbo.json`（无质量词前缀、无下划线规则；turbo 版不写负面 + 实验性参数）。knowledge 拆分：新增 `turbo_v1_expert.md` / `turbo_v1_examples.md` / `kira_turbo_expert.md` / `anima29_turbo_expert.md`，`simple_expert.md` / `kira_expert.md` / `anima29_expert.md` 收回为各自单一工作流视图。两处 WORKFLOWS 注册表（`__init__.py` / `servers/http_server.py`）已同步，下次重启 ComfyUI 生效。
- **anima29_turbo 默认 Turbo LoRA 更换**: `Anima-2.9B_Turbo-BF16.safetensors` → `Turbo-ANIMA-v2.9.safetensors`（strength 0.8 不变）。横评结论：v2.9 与 v3 的强度甜点均为 0.8，v2.9@0.8 综合最优（v3@1.0 仅 SFW 可试）。报告：`examples/results/turbo_fusion_full_20260827_122034/report.md`、`turbo_fusion_v2_20260827_134448/report.md`。
- **移除 cfg=1 实验性负面引导参数**: `neg_scale` / `nag_scale` / `anima_nag_scale` 及其附属调参（nag_alpha/nag_tau 等）从 executor 与全部 tool schema 删除——turbo 系已有 cfg 1.2 原生负面分支，三个实验参数完成复测使命退役。payload 再传这些字段会被忽略。
- **NSFW 提示词规则简化**: 现役 turbo 系工作流（turbo_v1 / anima29_turbo / fuse / anima29_rdbt）不再要求在 `tags` 末尾写 `no mosaic, uncensored`；需要排除的元素写 `neg`（默认 cfg 1.2 生效），不需要则留空（默认 cfg 1.0）。
- **工作流 description 统一口径**: 两处 WORKFLOWS 注册表与全部 tool schema 的顶层 description 统一为 turbo 系 / 非 turbo 系 / 写实系三种口径的工具介绍，不再逐工作流解释差异（选型信息仍在 README/wiki）；miao_turbo 随之拆出独立 `tool_schema_miao_turbo.json`（原与 turbo_v1 共享 `tool_schema_simple_turbo.json`，后者规则已按 turbo_v1 的 cfg 1.2 分支更新）。

### Removed

- **6 个废弃工作流彻底移除**: `turbo`(0.2) / `kira` / `kira_turbo` / `nova` / `miao` / `miao_turbo`（2026-08-18 起标记 deprecated）从 WORKFLOWS 注册表（`__init__.py` / `servers/http_server.py`）、generate 分发与 `_V2_MODEL_PRESETS` 删除，调用返回 400 未知 workflow。配套清理：Turbo 0.2 专属兼容端点（`POST /anima/generate_turbo`、`GET /anima/schema_turbo`、`GET /anima/knowledge_turbo`）移除（turbo_v1 / aesthetic_v1 兼容端点保留）；executor 删除 `generate_turbo` / `generate_kira` / `_inject_kira` / `_inject_turbo`（引用从未加载模板的死代码）/ `_history_failed` 与 `KIRA_*` / `NOVA_*` / `MIAO_*` 常量，`_inject_unified` 收回为纯 base 注入；资源文件删除 `tool_schema_turbo.json` / `tool_schema_kira_turbo.json` / `tool_schema_miao_turbo.json`、turbo/kira/nova/miao 各 expert/examples 知识文件与孤儿模板 `workflow_template_turbo.json`（`tool_schema_simple.json` 等共用资源保留）；wiki（API-Reference / Model-Comparison / Installation）与 MIGRATION.md 同步。迁移建议见 MIGRATION.md 2026-08-28 节。

## [1.0.0] - 2026-02-03

### Added

- Initial release
- **MCP Server**: Native image display in Cursor/Claude chat window
- **ComfyUI HTTP API**: Routes `/anima/health`, `/anima/schema`, `/anima/knowledge`, `/anima/generate`
- **Standalone HTTP Server**: FastAPI-based server for external integrations
- **CLI Tool**: Command-line interface for batch generation
- **Structured Prompt System**: Quality/Artist/Character/Tags/Environment fields
- **Aspect Ratio Support**: 14 presets from 21:9 to 9:21, auto-calculates ~1MP resolution
- **Expert Knowledge Base**: Anima prompting guidelines, artist list, examples

### Technical Details

- Uses `circlestone-labs/Anima` model (2B params, anime/illustration focused)
- Requires Qwen3 tokenizer (`qwen_3_06b_base.safetensors`) and VAE (`qwen_image_vae.safetensors`)
- Artist tags must use `@` prefix (e.g., `@fkey, @jima`)
- Safety labels required: `safe`, `sensitive`, `nsfw`, `explicit`
