# ComfyUI-AnimaFlow

ComfyUI 的 Anima / MOSS-Image 画图插件：内置 HTTP API 与 MCP 工具，覆盖文生图、漫画分格、参考图改图、人设库与标签反推。

## 功能

- **多工作流文生图**：`anima29`（质量档）/ `anima29_turbo`（8 步快速档）/ `fuse`（Fuse v1.5 融合微调模型，10 步快速档）/ `turbo_v1.2`，提示词为 tag + 自然语言混合写法。
- **MOSS-Image v2.1 系列（独立 `/moss/*` 接口）**：全量基于 turbo 预训练/微调，**默认 `2.1` 为通用（中性）画风**，配置项 `moss_variant` 可选 **`2.1m`（厚涂风格预训练）** 或 **`2.1s`（平涂风格预训练）**。默认 INT8 ConvRot、**8 步（范围 4-10）`euler + simple`、CFG 1.0**，4 步可作快速档。支持原生 Layout 框位控制、画面内文字渲染、参考图编辑（`chinoll` 局部改图 / `vision` 语义参考）与 VAE 底图重绘。
- **人设库** `/anima/characters`：角色/群友外观统一维护，画图时自动读取。
- **标签反推** `/anima/reverse_tag`：WD EVA02 tagger 反推 Danbooru 标签并直接映射成生成字段（CPU 推理，不占显存）。
- **三端等价调用**：ComfyUI 内置 HTTP、独立 FastAPI、MCP Server。

## 模型必备

| 文件 | 放入目录 | 出处 | 用途 |
|------|------|------|------|
| [`moss_anime_turbo_aio_v2.1_int8_convrot_diffusion.safetensors`](https://huggingface.co/Langzaigg/moss_anime_turbo_aio) | `models/diffusion_models/` | [Langzaigg/moss_anime_turbo_aio](https://huggingface.co/Langzaigg/moss_anime_turbo_aio) | MOSS v2.1 通用画风默认 DiT（INT8 ConvRot） |
| `moss_anime_turbo_aio_v2.1m_int8_convrot_diffusion.safetensors` | `models/diffusion_models/` | [Langzaigg/moss_anime_turbo_aio](https://huggingface.co/Langzaigg/moss_anime_turbo_aio) | MOSS v2.1m 厚涂可选 DiT（`moss_variant="2.1m"`） |
| `moss_anime_turbo_aio_v2.1s_int8_convrot_diffusion.safetensors` | `models/diffusion_models/` | [Langzaigg/moss_anime_turbo_aio](https://huggingface.co/Langzaigg/moss_anime_turbo_aio) | MOSS v2.1s 平涂可选 DiT（`moss_variant="2.1s"`） |
| `moss_anime_turbo_aio_v2.1_bf16_diffusion.safetensors` | `models/diffusion_models/` | 同上 | MOSS v2.1 通用 BF16 版（可选） |
| `moss_anime_turbo_aio_v2.1m_bf16_diffusion.safetensors` | `models/diffusion_models/` | 同上 | MOSS v2.1m 厚涂 BF16 版（可选） |
| `moss_anime_turbo_aio_v2.1s_bf16_diffusion.safetensors` | `models/diffusion_models/` | 同上 | MOSS v2.1s 平涂 BF16 版（可选） |
| `mossImage_sft_txt_int8.safetensors` | `models/text_encoders/` | [OpenMOSS-Team/MOSS-Image-SFT](https://huggingface.co/OpenMOSS-Team/MOSS-Image-SFT) | MOSS Qwen3.5-9B INT8 文本编码器（`type=moss_image`） |
| `flux2-vae.safetensors` | `models/vae/` | FLUX.2 VAE | MOSS VAE |
| [`moss_image_edit_lora_bf16.safetensors`](https://huggingface.co/PedroMarinhoDev/Moss-Image-Edit-ComfyUI) | `models/loras/` | [PedroMarinhoDev/Moss-Image-Edit-ComfyUI](https://huggingface.co/PedroMarinhoDev/Moss-Image-Edit-ComfyUI) | MOSS 参考图编辑（`chinoll`） |
| [`anima29B_v10.safetensors`](https://huggingface.co/Gazingstars123/Anima-2.9B) | `models/diffusion_models/` | [Gazingstars123/Anima-2.9B](https://huggingface.co/Gazingstars123/Anima-2.9B) | anima29 / anima29_turbo |
| [`anima29b-turbolora1.1.safetensors`](https://huggingface.co/Langzaigg/anima29b-turbo1.1-unofficial) | `models/loras/` | [Langzaigg/anima29b-turbo1.1-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo1.1-unofficial) | anima29_turbo 的 Turbo LoRA（非官方重映射） |
| [`anima29b-sm29t-fuse1.5.safetensors`](https://huggingface.co/Langzaigg/anima29b-turbo-unofficial) | `models/diffusion_models/` | [Langzaigg/anima29b-turbo-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo-unofficial) | fuse 融合微调 UNET v1.5（非官方衍生） |
| [`anima-turbo-v1.2.safetensors`](https://huggingface.co/circlestone-labs/Anima) | `models/diffusion_models/` | [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima) | turbo_v1.2 独立工作流 |
| `qwen_3_06b_base.safetensors` / `qwen_image_vae.safetensors` | `models/text_encoders/`、`models/vae/` | [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima) | Anima 系文本编码器与 VAE |

## 快速开始

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/Langzaigg/ComfyUI-AnimaFlow.git
# 按上表放入模型文件后重启 ComfyUI
```

重启后验证：

```bash
curl http://127.0.0.1:8188/moss/info        # 默认应显示 v2.1 INT8 + euler/simple + 8 步（设 ANIMATOOL_MOSS_VARIANT 后对应 2.1m / 2.1s）
curl "http://127.0.0.1:8188/anima/health"
```

一次 MOSS 出图：

```bash
curl -X POST "http://127.0.0.1:8188/moss/generate" \
  -H "Content-Type: application/json" \
  -d '{"quality_meta_year_safe":"masterpiece, best quality, year 2026, safe","count":"1girl","appearance":"long silver hair, blue eyes, white dress","environment":"sunflower field, sunlight","nltags":"She stands with one hand shading her eyes, wind pushing the flowers sideways.","aspect_ratio":"2:3"}'
```

字段说明、漫画分格（Layout）、参考图编辑与 MCP 配置见下方文档。

## 图片展示

同一提示词、同一 seed 下各工作流出图对比：

![Workflow Compare](assets/example_picnic_compare.webp)

Fuse v1.5 示例图（turbo 默认工作流：10 步、CFG 1.0、Euler a / normal、无负面）：

| Picnic | Rossi |
|:---:|:---:|
| ![Fuse v1.5 Picnic](assets/fuse_v15_picnic.jpg) | ![Fuse v1.5 Rossi](assets/fuse_v15_rossi.jpg) |

| Autumn | Wolf Archer |
|:---:|:---:|
| ![Fuse v1.5 Autumn](assets/fuse_v15_autumn.jpg) | ![Fuse v1.5 Wolf Archer](assets/fuse_v15_archer.jpg) |

MOSS v2.1 三模型同提示词、同 seed、同尺寸出图对比（**左：v2.1 通用画风，中：v2.1m 厚涂，右：v2.1s 平涂**；均为 BF16、turbo 默认 8 步 `euler + simple`、CFG 1.0、空负面）：

| Picnic（左 2.1 / 中 2.1m / 右 2.1s） | Rossi（左 2.1 / 中 2.1m / 右 2.1s） |
|:---:|:---:|
| ![MOSS v2.1 variants Picnic](assets/moss_v21_compare_picnic.jpg) | ![MOSS v2.1 variants Rossi](assets/moss_v21_compare_rossi.jpg) |

| Autumn（左 2.1 / 中 2.1m / 右 2.1s） | Archer（左 2.1 / 中 2.1m / 右 2.1s） |
|:---:|:---:|
| ![MOSS v2.1 variants Autumn](assets/moss_v21_compare_autumn.jpg) | ![MOSS v2.1 variants Archer](assets/moss_v21_compare_archer.jpg) |

切换 MOSS 画风变体（配置项 `moss_variant`，默认 `"2.1"`）：

- 全局配置：`AnimaToolConfig(moss_variant="2.1m")`（或 `"2.1s"`、`"2.1"`），或环境变量 `ANIMATOOL_MOSS_VARIANT=2.1m`；直接指定 DiT 文件名可用 `moss_unet_name` / `ANIMATOOL_MOSS_UNET_NAME`（例如换用同名 BF16 文件）。
- 单次请求：调用 `/moss/generate`（或 MCP `generate_moss_image`）时传 `"moss_variant": "2.1m"` / `"2.1s"`；显式传 `unet_name` 时优先使用 `unet_name`。
- 查看当前生效变体：`GET /moss/info` 返回 `model.diffusion_model` 与 `model.moss_variant`。

MOSS 提示词写法实测（同一模型在 tag / natural / en / zh / brief / compact 与 Layout 拆框下均可出图；下图示例由 v2.0s 生成，v2.0m 沿用同一提示词规范）：

| 单角色：六种写法 | 双人互动：自然语言 vs Layout |
|:---:|:---:|
| ![单角色六种写法](assets/moss_v20s_prompt_variants_single.jpg) | ![双人互动写法](assets/moss_v20s_prompt_variants_dual.jpg) |

## 文档

- [wiki/Installation.md](wiki/Installation.md)：安装与模型下载
- [wiki/API-Reference.md](wiki/API-Reference.md)：全部接口字段
- [wiki/Prompt-Guide.md](wiki/Prompt-Guide.md)：提示词规范（tag 混合写法、Layout 框位、文字渲染）
- [wiki/Model-Comparison.md](wiki/Model-Comparison.md)：工作流选型与实测
- [wiki/MCP-Setup.md](wiki/MCP-Setup.md)：MCP 配置
- [CHANGELOG.md](CHANGELOG.md) / [MIGRATION.md](MIGRATION.md)：更新与迁移记录
