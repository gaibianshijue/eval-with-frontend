"""项目内置 tokenizer 注册表。

evalscope 的 ``random`` / ``random_multi_turn`` 数据集必须提供 ``--tokenizer-path``，
但 evalscope 本身不随包附带任何 tokenizer 文件。这里把 openai / deepseek / qwen / glm
四个常用词表打包在 ``tokenizers_builtin/`` 下，并在未显式填写路径时按模型名自动匹配。

``tokenizer_path`` 支持三种写法：
* 空字符串：按 ``model_name`` 自动匹配内置 tokenizer；
* ``openai`` / ``deepseek`` / ``qwen`` / ``glm`` 或 ``builtin:<id>``：使用对应内置词表；
* 其他任意值：视为本地路径或 HuggingFace / ModelScope 仓库 ID，原样交给 evalscope。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

BUILTIN_TOKENIZERS_DIR = Path(__file__).resolve().parent / "tokenizers_builtin"

# 顺序即自动匹配优先级；auto_keys 为小写子串，命中模型名即选用该 tokenizer。
BUILTIN_TOKENIZERS: tuple[dict[str, Any], ...] = (
    {
        "id": "openai",
        "label": "OpenAI（GPT-4o / o 系列，o200k_base）",
        "source": "Xenova/gpt-4o",
        "auto_keys": ("gpt", "chatgpt", "openai", "text-embedding", "davinci", "babbage", "o1", "o3", "o4"),
        "aliases": (),
        "note": "o200k_base 词表；补了一份简化的 chat 模板用于 random 任务按 chat 消息计数",
    },
    {
        "id": "deepseek",
        "label": "DeepSeek（V3 / V4 系列）",
        "source": "deepseek-ai/DeepSeek-V3 + 本地 deepseek-v4-flash-tokenizer",
        "auto_keys": ("deepseek",),
        "aliases": ("deepseek-v4-flash-tokenizer",),
        "note": "沿用项目原有 deepseek-v4-flash-tokenizer（fast tokenizer，含官方 chat 模板）",
    },
    {
        "id": "qwen",
        "label": "Qwen（Qwen2.5 / Qwen3 系列）",
        "source": "Qwen/Qwen3-8B",
        "auto_keys": ("qwen", "qwq", "tongyi"),
        "aliases": (),
        "note": "含 Qwen 官方 chat 模板",
    },
    {
        "id": "glm",
        "label": "GLM（GLM-4.5 / GLM-4.6 系列）",
        "source": "zai-org/GLM-4.6",
        "auto_keys": ("glm", "chatglm", "zhipu"),
        "aliases": (),
        "note": "含 GLM 官方 chat_template.jinja",
    },
)

_BY_ID = {entry["id"]: entry for entry in BUILTIN_TOKENIZERS}


def _entry_dir(entry: dict[str, Any]) -> Path:
    return BUILTIN_TOKENIZERS_DIR / entry["id"]


def _entry_available(entry: dict[str, Any]) -> bool:
    d = _entry_dir(entry)
    return d.is_dir() and (d / "tokenizer.json").is_file()


def list_builtin_tokenizers() -> list[dict[str, Any]]:
    """返回内置 tokenizer 列表（供模板/接口展示，path 为本机绝对路径）。"""
    items: list[dict[str, Any]] = []
    for entry in BUILTIN_TOKENIZERS:
        d = _entry_dir(entry)
        items.append({
            "id": entry["id"],
            "label": entry["label"],
            "source": entry["source"],
            "note": entry["note"],
            "path": str(d),
            "available": _entry_available(entry),
            "auto_match": ",".join(entry["auto_keys"]),
        })
    return items


def match_builtin_tokenizer(model_name: str) -> Optional[str]:
    """按模型名匹配内置 tokenizer，无法匹配返回 None。"""
    name = (model_name or "").strip().lower()
    if not name:
        return None
    for entry in BUILTIN_TOKENIZERS:
        if any(key in name for key in entry["auto_keys"]):
            return entry["id"]
    return None


def _resolve_builtin(tid: str) -> Optional[str]:
    entry = _BY_ID.get(tid)
    if entry is None:
        return None
    if not _entry_available(entry):
        return None
    return str(_entry_dir(entry))


def resolve_tokenizer_path(tokenizer_path: str, model_name: str = "") -> Optional[str]:
    """把前端/配置里的 tokenizer 值解析成 evalscope 可用的路径。

    返回 None 表示没有可用的 tokenizer：既没有显式路径，模型名也无法匹配内置词表。
    """
    raw = (tokenizer_path or "").strip()
    if raw:
        if raw.startswith("builtin:"):
            return _resolve_builtin(raw.split(":", 1)[1].strip().lower())
        lower = raw.lower()
        if lower in _BY_ID:
            return _resolve_builtin(lower)

        p = Path(raw)
        # 兼容项目搬迁 / 部署机没有旧 deepseek 目录的情况：路径不存在时按目录名回退内置词表
        if not p.exists():
            name = p.name.lower()
            if name in _BY_ID:
                return _resolve_builtin(name)
            for entry in BUILTIN_TOKENIZERS:
                if name in {alias.lower() for alias in entry["aliases"]}:
                    return _resolve_builtin(entry["id"])
        return raw

    tid = match_builtin_tokenizer(model_name)
    return _resolve_builtin(tid) if tid else None
