# 内置 tokenizer

evalscope 的 `random` / `random_multi_turn` 数据集要求 `--tokenizer-path`，但 evalscope
本身不附带 tokenizer 文件。本目录随项目打包了四个常用词表，前端可直接选择，未填写路径时
后端会按模型名自动匹配（见根目录 `builtin_tokenizers.py`）。

| 目录 | 用途 | 来源 | 文件 |
|---|---|---|---|
| `openai/` | GPT-4o / o 系列（o200k_base） | [Xenova/gpt-4o](https://huggingface.co/Xenova/gpt-4o) | `tokenizer.json`、`tokenizer_config.json`、`special_tokens_map.json` |
| `deepseek/` | DeepSeek V3 / V4 | `deepseek-v4-flash-tokenizer`（与 deepseek-ai/DeepSeek-V3 同源） | `tokenizer.json`、`tokenizer_config.json`、`chat_template.jinja` |
| `qwen/` | Qwen2.5 / Qwen3 | [Qwen/Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B) | `tokenizer.json`、`tokenizer_config.json` |
| `glm/` | GLM-4.5 / GLM-4.6 | [zai-org/GLM-4.6](https://huggingface.co/zai-org/GLM-4.6) | `tokenizer.json`、`tokenizer_config.json`、`chat_template.jinja` |

说明：

- 只保留加载 tokenizer 与 chat template 所需的文件，不含模型权重，总大小约 48 MB。
- `openai/tokenizer_config.json` 补了一份简化的 chat 模板（`role: content` 拼接），
  仅用于 random 任务按 chat 消息估算 token 数；OpenAI 各模型真实 chat 模板并未公开，
  因此该词表对 prompt token 的计数是近似值，对吞吐 / 延迟压测足够。
- 更新词表时替换对应目录下的 `tokenizer.json` 等文件，并确认
  `evalscope.perf.plugin.datasets.utils.load_tokenizer()` 仍能加载。
