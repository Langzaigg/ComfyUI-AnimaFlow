# 安装指南

## 前置要求

- ComfyUI 已安装并可正常运行
- Python 3.10+
- 足够的显存（推荐 8GB+）

## 安装方法

### 方法 1：ComfyUI Manager

> ComfyUI Manager 暂时无法安装本插件，请使用方法 2 手动安装。

### 方法 2：手动安装

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/Langzaigg/ComfyUI-AnimaFlow.git
pip install -r ComfyUI-AnimaFlow/requirements.txt
```

## 模型文件

确保以下模型文件已放置到 ComfyUI 对应目录：

### 必需文件

| 文件 | 路径 | 说明 | 大小 |
|------|------|------|------|
| `anima-preview.safetensors` | `models/diffusion_models/` | Anima UNET | ~3.5GB |
| `qwen_3_06b_base.safetensors` | `models/text_encoders/` | Qwen3 CLIP | ~1.2GB |
| `qwen_image_vae.safetensors` | `models/vae/` | VAE | ~330MB |

### 按工作流选用的附加模型

| 文件 | 路径 | 用于工作流 |
|------|------|-----------|
| `anima-base-v1.0.safetensors` | `models/diffusion_models/` | base |
| `anima29B_v10.safetensors` | `models/diffusion_models/` | anima29 / anima29_turbo |
| `anima-turbo-v1.2.safetensors` | `models/diffusion_models/` | turbo_v1.2（非 b 版） |
| `anima-aesthetic-v1.1.safetensors` | `models/diffusion_models/` | aesthetic_v1.1 |
| `anima29b-sm29t-fuse1.5.safetensors` | `models/diffusion_models/` | fuse（融合微调 UNET v1.5，非官方衍生） |
| `anima29b-turbolora1.1.safetensors` | `models/loras/` | anima29_turbo（强度 0.8，免补丁重映射版） |
| `Anima_UltraReal_finetune_v3.safetensors` | `models/diffusion_models/` | ultrareal |
| `silvermoonmixAnima_v2329B.safetensors` | `models/diffusion_models/` | silvermoon |
| `silvermoonmixAnima_v2329BTurbo.safetensors` | `models/diffusion_models/` | silvermoon_turbo |
| `cyberrealisticAnima_v70Turbo_bf16.safetensors` | `models/diffusion_models/` | cyberreal |

> **模型下载**：独立 Turbo v1.2 来自 [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima)（`split_files/diffusion_models/anima-turbo-v1.2.safetensors`）。现行 fuse v1.5 与旧版 fuse v1.4 / v1.3 / v1.2 发布于 [Langzaigg/anima29b-turbo-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo-unofficial)；Turbo LoRA 重映射版与 fuse v1.1 存档于 [Langzaigg/anima29b-turbo1.1-unofficial](https://huggingface.co/Langzaigg/anima29b-turbo1.1-unofficial)。衍生模型原始出处为 [SilvermoonMix Anima Evolved](https://civitai.com/models/2639339/silvermoonmix-anima-evolved)、Anima 2.9B / Turbo 与 [Turbo-ANIMA](https://civitai.com/models/2619830/turbo-for-anima-less-steps)，遵循 CircleStone 非商业许可。

### MOSS 图片生成和编辑

| 文件 | ComfyUI 目录 | 用途 |
|---|---|---|
| [`moss_anime_turbo_aio_v2.1_int8_convrot_diffusion.safetensors`](https://huggingface.co/Langzaigg/moss_anime_turbo_aio) | `models/diffusion_models/` | 默认扩散模型（v2.1 通用/中性画风，INT8 ConvRot） |
| `moss_anime_turbo_aio_v2.1_bf16_diffusion.safetensors` | `models/diffusion_models/` | v2.1 通用画风 BF16 版（追求极限精度时可选） |
| `moss_anime_turbo_aio_v2.1m_int8_convrot_diffusion.safetensors` | `models/diffusion_models/` | v2.1m 厚涂风格预训练 DiT（INT8 ConvRot，`moss_variant="2.1m"` 时选用） |
| `moss_anime_turbo_aio_v2.1m_bf16_diffusion.safetensors` | `models/diffusion_models/` | v2.1m 厚涂 BF16 版（可选） |
| `moss_anime_turbo_aio_v2.1s_int8_convrot_diffusion.safetensors` | `models/diffusion_models/` | v2.1s 平涂风格预训练 DiT（INT8 ConvRot，`moss_variant="2.1s"` 时选用） |
| `moss_anime_turbo_aio_v2.1s_bf16_diffusion.safetensors` | `models/diffusion_models/` | v2.1s 平涂 BF16 版（可选） |
| `mossImage_sft_txt_int8.safetensors` | `models/text_encoders/` | Qwen3.5-9B INT8 文本编码器 |
| `flux2-vae.safetensors` | `models/vae/` | FLUX.2 VAE |
| [`moss_image_edit_lora_bf16.safetensors`](https://huggingface.co/PedroMarinhoDev/Moss-Image-Edit-ComfyUI) | `models/loras/` | 默认参考图模式 `chinoll` |

v2.1 系列三个变体：不带后缀的 **2.1** 为通用（中性）画风（插件默认）；**2.1m** 为厚涂风格预训练，**2.1s** 为平涂风格预训练。三者采样工作流相同（默认 8 步 `euler + simple`、CFG 1.0、空负面）。

- **全局配置项**：`AnimaToolConfig(moss_variant="2.1m")` 或环境变量 `ANIMATOOL_MOSS_VARIANT=2.1m`（可选 `2.1` / `2.1m` / `2.1s`，接受带 `v` 前缀写法），也可设 `ANIMATOOL_MOSS_UNET_NAME` 直接指定文件名（如换 BF16 版）。重启后 `GET /moss/info` 的 `model.diffusion_model` 与 `model.moss_variant` 会显示当前生效配置。
- **单次请求指定**：在 `/moss/generate` 或 MCP 请求里传 `"moss_variant": "2.1m"`（或 `"2.1s"`）即可单次切换画风变体；若显式传 `unet_name` 则以 `unet_name` 优先。

默认参考图流程使用 ComfyUI 自带的 `TextEncodeMOSSImageEdit` 和 `LoraLoaderModelOnly`。在 ComfyUI 0.49.2 上已验证。重启后访问 `/moss/info` 检查权重名及采样默认值。只做文生图、VAE 底图重绘或 `vision` 语义参考时可以省略编辑 LoRA。

### 下载方式

**方式 1：Hugging Face**

访问 [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima) 下载。

**方式 2：命令行**

```bash
# 需要安装 huggingface_hub
pip install huggingface_hub

# 下载模型
huggingface-cli download circlestone-labs/Anima anima-preview.safetensors --local-dir ./
```

## 验证安装

1. 启动 ComfyUI
2. 查看控制台，应该看到：

```
[ComfyUI-AnimaTool] Routes registered: /anima/health, /anima/workflows, /anima/schema, /anima/knowledge, /anima/generate (主 API，支持 workflow 参数，缺省 base), /anima/generate_turbo_v1, /anima/generate_aesthetic_v1, /anima/schema_turbo_v1, /anima/schema_aesthetic_v1, /anima/knowledge_new_models (兼容接口)
```

3. 访问 `http://127.0.0.1:8188/anima/health`，应该返回：

```json
{"status": "ok", "comfyui_url": "http://127.0.0.1:8188", ...}
```

## MCP Server 额外依赖

如果要使用 MCP Server（Cursor 原生图片显示），需要额外安装：

```bash
pip install mcp
```

详细配置见 [MCP Server 配置](MCP-Setup)。

## 故障排除

### 模型加载失败？

1. 确认文件路径正确
2. 确认文件完整（检查文件大小）
3. 确认 ComfyUI 版本支持 Anima 模型

### 路由未注册？

1. 确认 `ComfyUI-AnimaTool` 目录在 `custom_nodes/` 下
2. 检查 Python 导入错误（查看 ComfyUI 启动日志）
3. 确认依赖已安装
