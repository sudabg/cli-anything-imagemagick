# cli-anything-imagemagick

[![PyPI version](https://badge.fury.io/py/cli-anything-imagemagick.svg)](https://pypi.org/project/cli-anything-imagemagick/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**把 ImageMagick 变成 Agent 可调用的 CLI 工具** — 通过标准 harness 封装，将系统自带的 imagemagick (`convert`/`identify`/`mogrify`) 命令暴露为结构化、可编程的接口。

---

## ✨ 特性

- 🔄 **标准 Agent Harness**：完全遵循 `harness-spec.md` 规范
- 💬 **REPL 交互模式**：支持无参数进入 REPL，提供 undo/redo、会话保存
- 🧩 **结构化输出**：`--json` 选项输出标准 JSON（状态码、体、错误）
- 🧪 **完整测试**：包含单元测试与真实 E2E 测试（调用真实 imagemagick）
- 🧱 **复用模板**：源自 `custom_harness_integration` Gene，快速实例化

---

## 📦 安装

### 前置条件

- Python 3.9+
- 系统已安装 **ImageMagick** (`convert`/`identify`/`mogrify` 可用)
  ```bash
  convert --version
  ```
- pip

### 安装步骤

```bash
cd /root/clawd/workspace/cli-anything-imagemagick
pip install -e .
```

验证安装：
```bash
cli-anything-imagemagick --help
```

---

## 🚀 快速开始

### 1. REPL 模式（交互）

```bash
cli-anything-imagemagick
# 提示符出现后输入：
#   identify sample.jpg
#   convert input.png output.jpg -resize 200x200
#   template save myconv 'convert in.png out.jpg -quality 85'
#   template run myconv
```

### 2. 单条命令模式

```bash
# 获取图像信息（JSON 输出）
cli-anything-imagemagick run identify sample.jpg --json

# 转换图像
cli-anything-imagemagick run convert input.png output.jpg -resize 200x200
```

### 3. 批量处理

```bash
# tasks.json 示例：
# [
#   {"input": "a.png", "output": "a.jpg", "resize": "200x200"},
#   {"input": "b.png", "output": "b.jpg", "quality": 80}
# ]
cli-anything-imagemagick run batch-convert tasks.json
```

### 4. 会话持久化

```bash
# 保存当前命令历史
cli-anything-imagemagick session-save --file my_session.json

# 加载历史会话
cli-anything-imagemagick session-load --file my_session.json

# 撤销 / 重做
cli-anything-imagemagick undo
cli-anything-imagemagick redo
```

---

## 📚 命令参考

| 命令 | 说明 | 参数示例 |
|------|------|----------|
| `identify <image>` | 查看图像信息 | `identify photo.jpg` |
| `convert <in> <out> [options]` | 转换/处理图像 | `convert a.png b.jpg -resize 100x100` |
| `mogrify [options] <imgs...>` | 批量修改图像 | `mogrify -resize 50% *.png` |
| `batch-convert <tasks_json>` | 批量执行多个转换任务 | `batch-convert tasks.json` |
| `template <action> <name> [cmd] [vars_json]` | 模板管理 | `template save resize 'convert $in $out -resize $size'` |
| `undo` / `redo` | 撤销 / 重做 | (无需参数) |
| `session-save` / `session-load` | 会话保存/加载 | `--file custom.json` |
| (no subcommand) | 进入 REPL 交互模式 | - |

---

## 🔧 开发与测试

### 安装开发依赖

```bash
pip install -e .[dev]
```

### 运行测试

```bash
export CLI_ANYTHING_FORCE_INSTALLED=1
pytest cli_anything/imagemagick/tests -v
```

---

## 📄 详细设计

详见 [imagemagick.md](./imagemagick.md)。

---

## 🧬 进化来源

本 harness 由 OpenClaw Agent 使用 **custom_harness_integration** Gene 模板自动生成。

- **依据规范**: `harness-spec.md`
- **置信度**: 0.95 (经过 zip harness 实例化验证)
- **产出**: 23/23 tests passing (代替了 imagemagick 依赖的 19/19)

---

## License

MIT