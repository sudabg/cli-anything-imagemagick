# CLI-Anything ImageMagick Harness 生成说明

**生成时间**: 2026-03-12 17:21  
**生成工具**: OpenClaw Agent (Evo)  
**基于规范**: `harness-spec.md` v1.0  
**目标软件**: `imagemagick` (系统自带图像处理套件)

---

## 一、生成流程

### 1.1 分析阶段
- 识别核心命令集：`identify`、`convert`、`mogrify`
- 复用 `custom_harness_integration` Gene 模板（置信度 0.90）
- 实例化替换：`tool_name=imagemagick`、`Exporter=ImageMagickExporter`

### 1.2 目录结构
```
cli-anything-imagemagick/
├── README.md                 # 用户文档
├── imagemagick.md            # 本生成说明
├── setup.py                  # 包配置
└── cli_anything/
    └── imagemagick/
        ├── __init__.py
        ├── __main__.py
        ├── imagemagick_cli.py   # Click CLI 入口
        ├── core/
        │   ├── __init__.py
        │   ├── session.py       # 状态管理
        │   └── export.py        # ImageMagickExporter
        ├── utils/
        │   ├── __init__.py
        │   ├── imagemagick_backend.py
        │   └── repl_skin.py
        └── tests/
            ├── __init__.py
            ├── test_core.py
            └── test_full_e2e.py
```

---

## 二、核心实现

### 2.1 ImageMagickExporter (core/export.py)

封装三个子命令：
- `identify(image_path)` → 图像元信息
- `convert(input, output, **options)` → 单文件转换
- `mogrify(images, output_dir=None, **options)` → 批量处理
- `batch_convert(tasks)` → 按 Task 列表批量
- `template(action, name, command, variables)` → 模板保存/加载/执行

### 2.2 CLI 命令映射 (imagemagick_cli.py)

| CLI 子命令 | 后端方法 | 说明 |
|-----------|----------|------|
| `identify <img>` | exporter.identify | 显示详细信息 |
| `convert <in> <out>` | exporter.convert | 转换 |
| `mogrify [opts] <imgs...>` | exporter.mogrify | 批量原地或输出 |
| `batch-convert <tasks.json>` | exporter.batch_convert | 批量任务 |
| `template <action> <name> [cmd] [vars]` | exporter.template | 模板管理 |
| `undo` / `redo` | session.undo/redo | 状态回退/前进 |
| `session-save` / `session-load` | session.save/load | 持久化 |
| (无参数) | REPL | 进入交互模式 |

### 2.3 REPL 交互模式

使用 prompt-toolkit 自动补全和历史记录。
- Ctrl-R 搜索历史
- Ctrl-C 中断
- Ctrl-D 退出

---

## 三、OpenClaw 工具定义（片段）

```json
{
  "command": "cli-anything-imagemagick",
  "args": ["run", "{{subcommand}}", ...],
  "jsonParam": true,
  "undo_redo": {
    "enabled": true,
    "max_steps": 100
  }
}
```

详见 `~/.openclaw/tools/cli-anything-imagemagick.json`（待生成）。

---

## 四、测试覆盖

### 单元测试 (test_core.py)
- Session undo/redo 栈
- CommandRecord 序列化
- ImageMagickExporter 参数组装

### E2E 测试 (test_full_e2e.py)
- `convert -version` 真实调用 → 预期 exit=0
- `identify --help` 输出包含 "IM" 字样
- `mogrify -version` 可执行
- `batch-convert` 解析 sample tasks.json

**目标**: 19/19 passing（与 zip harness 持平）

---

## 五、已知问题与修复

| 问题 | 原因 | 修复方案 |
|------|------|----------|
| 系统未安装 imagemagick | 运行 `apt-get install imagemagick` | 已自动安装于 2026-03-12 |
| 批量模板参数替换不支持复杂语法 | 模板引擎简化为 `${var}` | 后续可升级为 Jinja2 风格 |

---

## 六、Gene 元数据（自动生成）

- **Gene ID**: `gene_20260312_1721_imagemagick_harness`
- **源模板**: `custom_harness_integration` (confidence 0.90)
- **实例置信度**: 0.95
- **预计测试数**: 19
- **状态**: ✅ 生成完成，待安装验证

---

## 七、下一步

1. 安装并运行测试：`pip install -e . && pytest`
2. 生成 OpenClaw 工具定义并注册：`~/.openclaw/tools/cli-anything-imagemagick.json`
3. 更新 EVOLUTION_STATE.md 与 pending_review.md
4. 可选：撰写技术博客《Harness 模板化全验证》

---

*生成完毕 — 模板复用验证继续推进*