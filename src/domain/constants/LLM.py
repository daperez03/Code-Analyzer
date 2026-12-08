
import os

LLM_MODEL = os.getenv("LLM_MODEL")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS"))
LLM_TOP_P = float(os.getenv("LLM_TOP_P"))
LLM_DO_SAMPLE = bool(int(os.getenv("LLM_DO_SAMPLE")))
LLM_PARAMETERS = {
    "max_new_tokens": LLM_MAX_TOKENS,
    "temperature": LLM_TEMPERATURE,
    "top_p": LLM_TOP_P,
    "do_sample": LLM_DO_SAMPLE,
}

LOCAL_LLM_SUPPORTED_MODELS = [
    "Qwen2.5-0.5B-Instruct",
    "Qwen3-0.6B",
    "Qwen3-8B"
]

GOOGLE_LLM_SUPPORTED_MODELS = [
    "gemini-3.8-flash",
    "gemini-4-argon"
]

HUGGINGFACE_MODELS_PROVIDERS = {
    "Qwen/Qwen3-0.6B": "featherless-ai",
    "fdtn-ai/Foundation-Sec-1.1-8B-Instruct": "featherless-ai",
    "Qwen/Qwen3.8-Flash-Next": "featherless-ai",
    "deepseek-ai/DeepSeek-V3.2": "deepinfra",
    "moonshotai/Kimi-K3.1-Pro": "deepinfra",
    "deepseek-ai/DeepSeek-V4.1-Flash": "deepinfra",
    "Qwen/Qwen3-Coder-480B-A35B-Instruct": "auto",
    "Qwen/Qwen3-Coder-Next": "auto",
    "Qwen/Qwen3.8-27B:nebius": "auto",
    "deepseek-ai/DeepSeek-V4.1-Flash-1017:deepinfra": "auto",
    "Qwen/Qwen3-Coder-Next:parasail": "auto",
    "zai-org/GLM-5.3-Flash:cohere": "auto"
}

HUGGINGFACE_LLM_SUPPORTED_MODELS = HUGGINGFACE_MODELS_PROVIDERS.keys()