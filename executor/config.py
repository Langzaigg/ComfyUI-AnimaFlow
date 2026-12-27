from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional, List, Tuple


def _get_env_bool(key: str, default: bool) -> bool:
    """从环境变量获取布尔值"""
    val = os.environ.get(key, "").lower()
    if val in ("1", "true", "yes", "on"):
        return True
    if val in ("0", "false", "no", "off"):
        return False
    return default


def _get_env_float(key: str, default: float) -> float:
    """从环境变量获取浮点数"""
    val = os.environ.get(key)
    if val:
        try:
            return float(val)
        except ValueError:
            pass
    return default


def _get_env_int(key: str, default: int) -> int:
    """从环境变量获取整数"""
    val = os.environ.get(key)
    if val:
        try:
            return int(val)
        except ValueError:
            pass
    return default


# 默认模型文件名（preview 版本）
DEFAULT_UNET_NAME = "anima-preview.safetensors"
DEFAULT_CLIP_NAME = "qwen_3_06b_base.safetensors"
DEFAULT_VAE_NAME = "qwen_image_vae.safetensors"

# base v1.0 模型文件名
BASE10_UNET_NAME = "anima-base-v1.0.safetensors"

# Turbo v1.2 / Aesthetic v1.1 模型文件名
TURBO12_UNET_NAME = "anima-turbo-v1.2.safetensors"
AESTHETIC11_UNET_NAME = "anima-aesthetic-v1.1.safetensors"

# UltraReal (Danrisi/UltraReal_FineTune_Anima_base1_v3) 模型文件名
# Anima base1.0 的真实系微调：@ 前缀相机/灯光标签 + 自然语言 + @年份 score_N 后缀
ULTRAREAL_UNET_NAME = "Anima_UltraReal_finetune_v3.safetensors"
# UltraReal 默认采样组合（实测得出，详见 knowledge/ultrareal_expert.md）
ULTRAREAL_SAMPLER = ("er_sde", "simple")
ULTRAREAL_STEPS = 28
ULTRAREAL_CFG = 4.0

# Silvermoon (silvermoonmixAnima_v2329B，2.9B 架构) 模型文件名
# 官方推荐：Euler a + normal，CFG 4-5，steps 20-28；Turbo 版 CFG 1，steps 8-12。
# 官方建议从无负面开始（示例图均无负面生成），故默认负面为空。
# 画师 tag 必须带 @ 前缀（如 @makihitsuji），否则效果很弱。
SILVERMOON_UNET_NAME = "silvermoonmixAnima_v2329B.safetensors"
SILVERMOON_SAMPLER = ("euler_ancestral", "normal")
SILVERMOON_STEPS = 24
SILVERMOON_CFG = 4.5
# Turbo 变体（silvermoonmixAnima_v2329BTurbo）：官方推荐 CFG 1，steps 8-12，无负面
SILVERMOON_TURBO_UNET_NAME = "silvermoonmixAnima_v2329BTurbo.safetensors"
SILVERMOON_TURBO_STEPS = 10

# Anima 2.9B v1.0（preview）：Anima base 的层扩展微调（28→40 层，~2.9B 参数），
# 追加 1.7M 二次元/插画样本训练，知识截止 2026-07。训练数据无 score 标签（不用 score_N）。
# 官方推荐：Euler + sgm-uniform（或 res-multistep + linear-quadratic），steps 28-50（最高质量 50），
# CFG 3.5-5，分辨率 812x1216 / 1152x1536 / 1536x1536；提示词越详细越好。
ANIMA29_UNET_NAME = "anima29B_v10.safetensors"
ANIMA29_SAMPLER = ("euler", "sgm_uniform")
ANIMA29_STEPS = 30
ANIMA29_CFG = 4.0

# Anima 2.9B Turbo LoRA v1.1（Turbo-ANIMA-v4 重映射到 2.9B 40 块架构，见
# examples/remap_turbo_v4_lora_29b.py；原始 LoRA 出自
# https://civitai.com/models/2619830/turbo-for-anima-less-steps）：配合 CFG 1 + 8-12 步使用
ANIMA29_TURBO_LORA_NAME = "anima29b-turbolora1.1.safetensors"
ANIMA29_TURBO_STEPS = 8

# Fuse v1.5：Silvermoon29B Turbo V2.3 系全量 turbo 微调融合版本（含 12 个 Silvermoon 扩展块层迁移与
# NextGen 2.9bV1 LoRA@0.3 融合），单文件 BF16 UNET 推理无需运行时 LoRA。
# 采样沿用 turbo 工作流参数（Euler a + normal，CFG 固定 1，10 步，无负面）。
FUSE_UNET_NAME = "anima29b-sm29t-fuse1.5.safetensors"
FUSE_SAMPLER = ("euler_ancestral", "normal")
FUSE_STEPS = 10

# CyberRealistic Anima v7.0 Turbo BF16（写实向微调，基于 Anima Turbo V1.1）模型文件名
# 官方推荐：CFG 1-1.5，steps 8-12；基于 turbo 1.1，采样沿用 turbo 系组合 euler。
# turbo 系规则：默认 cfg 1.0（负面惰性），写 neg 时默认 cfg_neg 1.2 使负面生效。
CYBERREAL_UNET_NAME = "cyberrealisticAnima_v70Turbo_bf16.safetensors"
CYBERREAL_SAMPLER = ("euler", None)
CYBERREAL_STEPS = 10
CYBERREAL_CFG = 1.0

# MOSS-Image：拆成三段加载（UNETLoader + CLIPLoader + VAELoader），改权重只需换 diffusion 文件。
# MOSS Anime Turbo AIO v2.1 系列：全量基于 turbo 微调/预训练，无需运行时 LoRA。
# 2.1 = 通用（中性）画风（默认），2.1m = 厚涂风格预训练，2.1s = 平涂风格预训练。
# 默认使用各变体的 INT8 ConvRot 版（DiT 体积/显存约为 BF16 一半）；追求极限精度可用 unet_name 换同名 BF16 文件。
# TE = Qwen3.5-9B int8 ConvRot（type=moss_image）；VAE = FLUX.2 VAE。
# 独立接口 /moss/*，不进 Anima 工作流注册表：提示词是 Layout JSON，不是 tag 系写法。
# 沿用 turbo 工作流默认：8 步（范围 4-10）、euler + simple、CFG 1、无负面；4 步为快速档。
MOSS_VARIANT_UNET_NAMES = {
    "2.1": "moss_anime_turbo_aio_v2.1_int8_convrot_diffusion.safetensors",
    "2.1m": "moss_anime_turbo_aio_v2.1m_int8_convrot_diffusion.safetensors",
    "2.1s": "moss_anime_turbo_aio_v2.1s_int8_convrot_diffusion.safetensors",
}


def normalize_moss_variant(variant: Optional[str]) -> str:
    s = str(variant or "2.1").strip().lower()
    if s.startswith("v"):
        s = s[1:]
    return s if s in MOSS_VARIANT_UNET_NAMES else "2.1"


def resolve_default_moss_variant() -> str:
    return normalize_moss_variant(os.environ.get("ANIMATOOL_MOSS_VARIANT", "2.1"))


def resolve_default_moss_unet_name() -> str:
    explicit = os.environ.get("ANIMATOOL_MOSS_UNET_NAME", "").strip()
    if explicit:
        return explicit
    return MOSS_VARIANT_UNET_NAMES[resolve_default_moss_variant()]


MOSS_UNET_NAME = MOSS_VARIANT_UNET_NAMES["2.1"]
MOSS_CLIP_NAME = "mossImage_sft_txt_int8.safetensors"
MOSS_CLIP_TYPE = "moss_image"
MOSS_VAE_NAME = "flux2-vae.safetensors"
MOSS_EDIT_LORA_NAME = "moss_image_edit_lora_bf16.safetensors"
MOSS_REFERENCE_INFO = {
    "fields": ["reference_image", "reference_images", "reference_mode"],
    "mode": "chinoll",
    "modes": ["chinoll", "vision"],
    "lora": MOSS_EDIT_LORA_NAME,
    "note": "默认用 Moss-Image-Edit 保留首图构图，后续图片作补充参考，合计最多 4 张。大幅换场景或姿势可选 vision。",
}
# 兼容旧引用（历史代码/接口把它当 checkpoint 名）
MOSS_CKPT_NAME = MOSS_UNET_NAME
MOSS_SAMPLER = ("euler", "simple")
MOSS_STEPS = 8
MOSS_CFG = 1.0


@dataclass
class AnimaToolConfig:
    """
    Anima 工具配置。

    所有配置项都支持通过环境变量覆盖：
    - COMFYUI_URL: ComfyUI Web 服务地址（默认 http://127.0.0.1:8188）
    - ANIMATOOL_DOWNLOAD_IMAGES: 是否下载图片到本地（默认 true）
    - ANIMATOOL_OUTPUT_DIR: 图片输出目录
    - ANIMATOOL_TIMEOUT: 生成超时时间（秒，默认 600）
    - ANIMATOOL_POLL_INTERVAL: 轮询间隔（秒，默认 1）
    - ANIMATOOL_TARGET_MP: 目标像素数（MP，默认 1.0）
    - ANIMATOOL_ROUND_TO: 分辨率对齐倍数（默认 16）
    - ANIMATOOL_MOSS_VARIANT: MOSS 画风变体 2.1（通用默认）/ 2.1m（厚涂）/ 2.1s（平涂）
    - ANIMATOOL_MOSS_UNET_NAME: 直接指定 MOSS DiT 文件名（优先级高于 ANIMATOOL_MOSS_VARIANT）

    示例：
        # Windows PowerShell
        $env:COMFYUI_URL = "http://192.168.1.100:8188"

        # Linux/macOS
        export COMFYUI_URL=http://192.168.1.100:8188

        # Cursor MCP 配置中
        {
          "mcpServers": {
            "anima-tool": {
              "command": "python",
              "args": ["mcp_server.py"],
              "env": {
                "COMFYUI_URL": "http://192.168.1.100:8188"
              }
            }
          }
        }
    """

    # ComfyUI 服务地址
    # 支持：本地 (127.0.0.1)、局域网 (192.168.x.x)、Docker (host.docker.internal)
    comfyui_url: str = field(
        default_factory=lambda: os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188")
    )

    # 下载模式：把 /view 拿到的图片保存到本地
    download_images: bool = field(
        default_factory=lambda: _get_env_bool("ANIMATOOL_DOWNLOAD_IMAGES", True)
    )
    output_dir: Path = field(
        default_factory=lambda: Path(
            os.environ.get("ANIMATOOL_OUTPUT_DIR", "")
        ) if os.environ.get("ANIMATOOL_OUTPUT_DIR") else Path(__file__).resolve().parent.parent / "outputs"
    )

    # 轮询历史接口等待执行完成
    timeout_s: float = field(
        default_factory=lambda: _get_env_float("ANIMATOOL_TIMEOUT", 600.0)
    )
    poll_interval_s: float = field(
        default_factory=lambda: _get_env_float("ANIMATOOL_POLL_INTERVAL", 1.0)
    )

    # 月份切换后（当月第一个图片任务）自动清理 ComfyUI 原生 output 目录，
    # 使图片编号从 00001 重新计数；配合 outputs/YYYY-MM/ 按月归档，
    # 避免编号重置后与月份文件夹内同名旧图覆盖（预览依赖归档副本，不受清理影响）。
    # 可用 ANIMATOOL_CLEAN_OUTPUT_MONTHLY=0 关闭。
    clean_output_monthly: bool = field(
        default_factory=lambda: _get_env_bool("ANIMATOOL_CLEAN_OUTPUT_MONTHLY", True)
    )
    # ComfyUI 原生 output 目录；留空时优先从 ComfyUI 的 folder_paths 自动探测，
    # 探测失败（独立进程/远程场景）则跳过清理。可用 ANIMATOOL_COMFYUI_OUTPUT_DIR 手动指定。
    comfyui_output_dir: Optional[Path] = field(
        default_factory=lambda: (
            Path(os.environ["ANIMATOOL_COMFYUI_OUTPUT_DIR"])
            if os.environ.get("ANIMATOOL_COMFYUI_OUTPUT_DIR") else None
        )
    )
    # 可选：MOSS 每次生成、Anima 跨模型族切换时，在主任务前插入独立卸载节点。
    # 默认关闭。默认 INT8 DiT 后显存余量充足，通常不再需要；仅 BF16 版或
    # 极小显存场景通过 ANIMATOOL_UNLOAD_ON_MODEL_SWITCH=1 手动开启。
    unload_on_model_switch: bool = field(
        default_factory=lambda: _get_env_bool("ANIMATOOL_UNLOAD_ON_MODEL_SWITCH", False)
    )
    # MOSS 画风变体：2.1（通用/中性，默认）、2.1m（厚涂）、2.1s（平涂）；环境变量 ANIMATOOL_MOSS_VARIANT 可覆盖。
    moss_variant: str = field(
        default_factory=lambda: os.environ.get("ANIMATOOL_MOSS_VARIANT", "2.1")
    )
    # 可选：直接指定 MOSS DiT 文件名（如换用同名 BF16 文件），优先级高于 moss_variant 映射。
    moss_unet_name: str = field(
        default_factory=lambda: os.environ.get("ANIMATOOL_MOSS_UNET_NAME", "")
    )

    # 分辨率生成：当只给 aspect_ratio 时，按目标像素数估算宽高
    target_megapixels: float = field(
        default_factory=lambda: _get_env_float("ANIMATOOL_TARGET_MP", 1.048576)
    )
    # 宽高向上取整到 round_to 的倍数
    # 注意：Anima 基于 Cosmos 架构，VAE 缩放 8 倍后还需被 spatial_patch_size=2 整除
    # 所以必须是 8×2=16 的倍数，否则会报错 "should be divisible by spatial_patch_size"
    round_to: int = field(
        default_factory=lambda: _get_env_int("ANIMATOOL_ROUND_TO", 16)
    )

    # -------------------------
    # 模型配置
    # -------------------------
    # ComfyUI models 根目录（用于模型预检查）
    # 如果不设置，则尝试自动探测，探测失败则跳过预检查（远程 ComfyUI 场景）
    comfyui_models_dir: Optional[Path] = field(
        default_factory=lambda: (
            Path(os.environ["COMFYUI_MODELS_DIR"]) if os.environ.get("COMFYUI_MODELS_DIR") else 
            (Path.cwd() / "models" if (Path.cwd() / "models").exists() else 
             (Path(__file__).resolve().parent.parent.parent.parent / "models" if (Path(__file__).resolve().parent.parent.parent.parent / "models").exists() else None))
        )
    )

    # 模型文件名（可通过环境变量或参数覆盖）
    unet_name: str = field(
        default_factory=lambda: os.environ.get("ANIMATOOL_UNET_NAME", DEFAULT_UNET_NAME)
    )
    clip_name: str = field(
        default_factory=lambda: os.environ.get("ANIMATOOL_CLIP_NAME", DEFAULT_CLIP_NAME)
    )
    vae_name: str = field(
        default_factory=lambda: os.environ.get("ANIMATOOL_VAE_NAME", DEFAULT_VAE_NAME)
    )

    # 是否启用模型预检查（默认启用，但需要设置 COMFYUI_MODELS_DIR）
    check_models: bool = field(
        default_factory=lambda: _get_env_bool("ANIMATOOL_CHECK_MODELS", True)
    )

    def resolve_moss_unet(self, moss_variant: Optional[str] = None) -> str:
        if moss_variant:
            return MOSS_VARIANT_UNET_NAMES[normalize_moss_variant(moss_variant)]
        if self.moss_unet_name:
            return self.moss_unet_name
        return MOSS_VARIANT_UNET_NAMES[normalize_moss_variant(self.moss_variant)]

    def get_model_paths(self) -> dict:
        """
        返回模型文件的预期路径（相对于 ComfyUI models 目录）。
        """
        return {
            "unet": ("diffusion_models", self.unet_name),
            "clip": ("text_encoders", self.clip_name),
            "vae": ("vae", self.vae_name),
        }

    def check_models_exist(self) -> Tuple[bool, List[str]]:
        """
        检查模型文件是否存在。
        
        Returns:
            (all_exist, missing_files): 是否全部存在，缺失的文件列表
        """
        if not self.comfyui_models_dir:
            # 未配置 models 目录，跳过检查
            return True, []
        
        models_dir = Path(self.comfyui_models_dir)
        if not models_dir.exists():
            return False, [f"ComfyUI models 目录不存在: {models_dir}"]
        
        missing = []
        for model_type, (subdir, filename) in self.get_model_paths().items():
            model_path = models_dir / subdir / filename
            if not model_path.exists():
                missing.append(f"{model_type}: {subdir}/{filename}")
        
        return len(missing) == 0, missing
