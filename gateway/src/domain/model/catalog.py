from dataclasses import dataclass
from enum import Enum


class Fit(str, Enum):
    SAFE = "safe"       # uses < 50% available RAM
    OK = "ok"           # uses 50–75% available RAM
    TIGHT = "tight"     # uses 75–95% available RAM
    TOO_LARGE = "too_large"  # won't fit


@dataclass(frozen=True)
class ModelInfo:
    name: str
    family: str
    params: str
    ram_mb: int
    description: str
    tags: list[str]

    def fit(self, available_mb: int) -> Fit:
        ratio = self.ram_mb / available_mb if available_mb else 1.0
        if ratio < 0.5:
            return Fit.SAFE
        if ratio < 0.75:
            return Fit.OK
        if ratio < 0.95:
            return Fit.TIGHT
        return Fit.TOO_LARGE


# Sorted by RAM requirement (ascending).
# All models here are quantized (Q4) and CPU-runnable.
CPU_MODEL_CATALOG: dict[str, ModelInfo] = {
    "qwen2.5:0.5b": ModelInfo(
        name="qwen2.5:0.5b",
        family="Qwen 2.5",
        params="0.5B",
        ram_mb=400,
        description="Ultra-light. Ideal for validating autoscaling mechanics — fills the queue fast.",
        tags=["tiny", "recommended-dev"],
    ),
    "tinyllama:latest": ModelInfo(
        name="tinyllama:latest",
        family="TinyLlama",
        params="1.1B",
        ram_mb=600,
        description="Designed for low-resource inference. Good throughput benchmark baseline.",
        tags=["tiny"],
    ),
    "llama3.2:1b": ModelInfo(
        name="llama3.2:1b",
        family="Llama 3.2",
        params="1B",
        ram_mb=700,
        description="Meta's smallest Llama. Solid instruction following for its size.",
        tags=["small"],
    ),
    "qwen2.5:1.5b": ModelInfo(
        name="qwen2.5:1.5b",
        family="Qwen 2.5",
        params="1.5B",
        ram_mb=900,
        description="Sweet spot of quality vs RAM. Recommended first upgrade from 0.5B.",
        tags=["small", "recommended-dev"],
    ),
    "deepseek-r1:1.5b": ModelInfo(
        name="deepseek-r1:1.5b",
        family="DeepSeek R1",
        params="1.5B",
        ram_mb=1000,
        description="Reasoning model with chain-of-thought. Surprisingly capable for its size.",
        tags=["small", "reasoning"],
    ),
    "smollm2:1.7b": ModelInfo(
        name="smollm2:1.7b",
        family="SmolLM2",
        params="1.7B",
        ram_mb=1100,
        description="HuggingFace efficient small model. Great coding + instruction tasks.",
        tags=["small"],
    ),
    "gemma2:2b": ModelInfo(
        name="gemma2:2b",
        family="Gemma 2",
        params="2B",
        ram_mb=1600,
        description="Google's 2B. Better quality than size suggests.",
        tags=["small"],
    ),
    "qwen2.5:3b": ModelInfo(
        name="qwen2.5:3b",
        family="Qwen 2.5",
        params="3B",
        ram_mb=2000,
        description="Strong reasoning and coding. Best quality/RAM ratio in the Qwen line.",
        tags=["medium"],
    ),
    "llama3.2:3b": ModelInfo(
        name="llama3.2:3b",
        family="Llama 3.2",
        params="3B",
        ram_mb=2000,
        description="Meta's 3B. Excellent instruction following, good for chat workloads.",
        tags=["medium"],
    ),
    "phi3.5:mini": ModelInfo(
        name="phi3.5:mini",
        family="Phi 3.5",
        params="3.8B",
        ram_mb=2300,
        description="Microsoft's reasoning-focused model. Strong maths and code at 3.8B.",
        tags=["medium", "reasoning"],
    ),
    "mistral:7b": ModelInfo(
        name="mistral:7b",
        family="Mistral",
        params="7B",
        ram_mb=4700,
        description="Strong general-purpose 7B. Needs ~5GB RAM — for machines with 8GB+.",
        tags=["large"],
    ),
    "qwen2.5:7b": ModelInfo(
        name="qwen2.5:7b",
        family="Qwen 2.5",
        params="7B",
        ram_mb=4500,
        description="Top-tier Qwen quality. Needs ~4.5GB — viable on 8GB machines.",
        tags=["large"],
    ),
    "llama3.1:8b": ModelInfo(
        name="llama3.1:8b",
        family="Llama 3.1",
        params="8B",
        ram_mb=5000,
        description="Meta flagship 8B. Excellent quality — requires 8GB+ RAM machine.",
        tags=["large"],
    ),
}


def get_model(name: str) -> ModelInfo | None:
    return CPU_MODEL_CATALOG.get(name)


def list_models() -> list[ModelInfo]:
    return sorted(CPU_MODEL_CATALOG.values(), key=lambda m: m.ram_mb)
