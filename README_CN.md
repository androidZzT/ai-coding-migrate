<div align="center">
  <h1>ai-coding-migrate</h1>
  <p><strong>AI 编程工具配置一键迁移</strong></p>
  <p><em>在 Claude Code / Codex CLI / Gemini CLI / Cursor / Qwen Code 之间无缝迁移配置</em></p>

  [![PyPI version](https://img.shields.io/pypi/v/ai-coding-migrate)](https://pypi.org/project/ai-coding-migrate/)
  [![Python](https://img.shields.io/pypi/pyversions/ai-coding-migrate)](https://pypi.org/project/ai-coding-migrate/)
  [![License: MIT](https://img.shields.io/github/license/androidZzT/ai-coding-migrate)](LICENSE)
  [![GitHub stars](https://img.shields.io/github/stars/androidZzT/ai-coding-migrate)](https://github.com/androidZzT/ai-coding-migrate/stargazers)

  [快速开始](#快速开始) | [支持工具](#支持工具) | [用法](#用法) | [架构](#架构) | [English](README.md)
</div>

---

## 为什么需要 ai-coding-migrate？

切换 AI 编程工具不应该意味着从头重建配置。每个工具都有自己的指令、Agent、Skill、Hook、Rule 格式。**ai-coding-migrate** 自动在它们之间转换。

## 快速开始

```bash
# 推荐：pipx（隔离环境）
pipx install ai-coding-migrate

# 或用 uv
uv tool install ai-coding-migrate

# 一次性运行（不安装）
uvx ai-coding-migrate migrate --from claude --to codex
```

```bash
# 将 Claude Code 配置迁移到 Codex CLI
ai-coding-migrate migrate --from claude --to codex --project .

# 预览会创建哪些文件（不实际写入）
ai-coding-migrate migrate --from claude --to codex --dry-run
```

## 支持工具

### 迁移矩阵

| 源 \ 目标 | Codex CLI | Gemini CLI | Cursor | Qwen Code | Trae |
|:-----------|:---------:|:----------:|:------:|:---------:|:----:|
| **Claude Code** | Yes | Yes | Yes | Yes | Soon |
| **Codex CLI**   | Yes | Yes | Yes | Yes | Soon |
| **Gemini CLI**  | Yes | Yes | Yes | Yes | Soon |
| **Cursor**      | Yes | Yes | Yes | Yes | Soon |
| **Qwen Code**   | Yes | Yes | Yes | Yes | Soon |
| **Trae**        | Soon | Soon | Soon | Soon | Soon |

### 配置映射关系

| 概念 | Claude Code | Codex CLI | Gemini CLI | Cursor | Qwen Code |
|:-----|:------------|:----------|:-----------|:-------|:----------|
| 指令文件 | `CLAUDE.md` | `AGENTS.md` | `GEMINI.md` | `.cursorrules` | `QWEN.md` |
| Agent | `.claude/agents/*.md` | `.codex/config.toml [agents.*]` | `.gemini/agents/*.md` | `.cursor/rules/*.mdc` * | -- |
| Skill | `.claude/skills/*/SKILL.md` | `.agents/skills/*/SKILL.md` | -- | `.cursor/rules/*.mdc` * | `.qwen/skills/*/SKILL.md` |
| 设置 | `.claude/settings.json` | `.codex/config.toml` | `.gemini/settings.json` | -- | `.qwen/settings.json` |
| Hook | `.claude/settings.json` | `.codex/hooks.json` | -- | -- | -- |
| Rule | -- | -- | -- | `.cursor/rules/*.mdc` | -- |

\* Cursor 没有 Agent/Skill 概念，迁移时会降级为 `.mdc` 规则文件。

## 用法

```bash
# 基本迁移
ai-coding-migrate migrate --from claude --to codex --project .

# 指定输出目录
ai-coding-migrate migrate --from claude --to gemini --output ./migrated

# 预览模式
ai-coding-migrate migrate --from cursor --to codex --dry-run

# 跨工具迁移
ai-coding-migrate migrate --from codex --to gemini --project ./my-project

# 从 Claude 迁移时，附带 Claude 记忆文件
ai-coding-migrate migrate --from claude --to gemini --include-claude-memory

# 查看支持的工具
ai-coding-migrate list
```

### Claude 记忆迁移（可选）

当 `--from claude` 时，可增加 `--include-claude-memory`，把 Claude 的记忆内容
追加到目标平台的指令文件中。

包含来源：
- `~/.claude/CLAUDE.md`（全局记忆）
- `<project>/CLAUDE.local.md`（项目本地记忆）
- `~/.claude/projects/<encoded-project-path>/memory/*.md`（自动记忆）

### 常见场景

**试用 Codex CLI，保留 Claude Code 配置：**
```bash
ai-coding-migrate migrate --from claude --to codex --output ./codex-config
```

**同步配置到多个工具：**
```bash
ai-coding-migrate migrate --from claude --to codex --output .
ai-coding-migrate migrate --from claude --to gemini --output .
ai-coding-migrate migrate --from claude --to cursor --output .
```

## 架构

```
┌─────────────┐     ┌────────────────────────┐     ┌──────────────┐
│   Reader     │     │   中间表示 (IR)         │     │   Writer     │
│              │     │                        │     │              │
│  Claude      │────>│  ProjectConfig         │────>│  Codex       │
│  Codex       │     │    .instructions       │     │  Gemini      │
│  Gemini      │     │    .agents             │     │  Cursor      │
│  Cursor      │     │    .skills             │     │  Qwen        │
│  Qwen        │     │    .settings           │     │  Trae (soon) │
│  Trae (soon) │     │    .hooks              │     │              │
│              │     │    .rules              │     │              │
└─────────────┘     └────────────────────────┘     └──────────────┘
```

N 个工具只需 **2N 个适配器**（N 个 Reader + N 个 Writer），而非 N x N 个转换器。

所有数据类都是 **frozen**（不可变的），无副作用，可安全传递。

## 开发

```bash
git clone https://github.com/androidZzT/ai-coding-migrate.git
cd ai-coding-migrate
pip install -e ".[dev]"

# 运行测试
python3 -m pytest tests/ -v
```

## 贡献

欢迎贡献！添加新工具支持：

1. 在 `src/ai_coding_bridge/readers/` 创建 Reader
2. 在 `src/ai_coding_bridge/writers/` 创建 Writer
3. 在各自的 `__init__.py` 中注册
4. 添加测试 fixture 和测试用例
5. 更新 README 中的迁移矩阵

## 许可

[MIT](LICENSE)
