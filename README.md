# Knowledge Agent

CLI 知识管理 Agent，基于 LangGraph 构建，支持学习计划生成、知识对话、进度追踪和学习推荐。

## 功能

- **学习计划生成** — 根据学习目标自动创建结构化学习计划
- **知识对话** — 讨论学习内容，自动总结并存储到知识库
- **进度追踪** — 查看学习计划完成情况和掌握程度
- **学习推荐** — 基于当前知识状态推荐下一步学习方向
- **混合存储** — SQLite 索引 + Markdown 文件（兼容 Obsidian）
- **多 LLM 支持** — 支持 OpenAI 和 Anthropic 协议，SDK 和 curl 两种调用方式

## 安装

```bash
# 克隆项目
git clone <repo-url>
cd knowledge-agent

# 创建虚拟环境并安装依赖
uv venv
uv pip install -e .

# 安装开发依赖（可选）
uv pip install -e ".[dev]"
```

### 全局安装（推荐）

使用 `uv tool install` 可以在任意目录直接运行 `ka` 命令：

```bash
cd /Users/syy/workspace/knowledge-agent
uv tool install -e .
```

安装后可以在任意位置使用：

```bash
ka chat
ka plan "学习 Java"
ka progress
```

更新或卸载：

```bash
# 更新（项目目录下执行）
uv tool install -e . --force

# 卸载
uv tool uninstall knowledge-agent
```

## 配置

复制 `.env.example` 为 `.env`，填入配置：

```bash
cp .env.example .env
```

编辑 `.env`：

```env
# 协议：openai 或 anthropic
PROTOCOL=openai

# 调用方式：sdk 或 curl
METHOD=sdk

# API Key（必填）
ANTHROPIC_API_KEY=your-api-key

# 模型 ID（必填）
MODEL_ID=claude-sonnet-4-6

# OpenAI 协议的 Base URL（可选）
OPENAI_BASE_URL=https://api.openai.com/v1

# Anthropic 协议的 Base URL（可选）
ANTHROPIC_BASE_URL=https://api.anthropic.com

# 知识库路径（可选，默认 ~/knowledge-base）
# KNOWLEDGE_BASE_PATH=~/knowledge-base

# Tavily API Key，用于网页搜索（可选）
# TAVILY_API_KEY=
```

### 支持的 LLM 提供商

| 协议      | 调用方式 | 说明                    |
| --------- | -------- | ----------------------- |
| openai    | sdk      | 使用 OpenAI 官方 SDK    |
| openai    | curl     | 使用 httpx 直接请求     |
| anthropic | sdk      | 使用 Anthropic 官方 SDK |
| anthropic | curl     | 使用 httpx 直接请求     |

## 使用

### 交互式对话

```bash
ka chat
```

支持的功能：

- 输入学习目标 → 自动生成学习计划
- 输入问题 → 知识对话并自动记忆
- 输入"进度" → 查看学习进度
- 输入"推荐" → 获取学习建议
- 输入 `quit` 或 `exit` 退出

### 创建学习计划

```bash
ka plan "学习 Java 基础"
```

### 查看学习进度

```bash
ka progress
```

### 调试模式

```bash
ka chat --verbose
```

日志输出到 `knowledge-agent.log`。

## 项目结构

```
knowledge-agent/
├── src/knowledge_agent/
│   ├── agents/          # LangGraph agents
│   │   ├── graph.py     # 图编排
│   │   ├── router.py    # 意图分类
│   │   ├── planner.py   # 学习计划生成
│   │   ├── memory.py    # 记忆整合
│   │   ├── query.py     # 进度查询
│   │   └── recommender.py # 学习推荐
│   ├── llm/             # LLM 提供商
│   │   ├── base.py      # 抽象接口
│   │   ├── factory.py   # 工厂方法
│   │   ├── openai_provider.py
│   │   └── anthropic_provider.py
│   ├── storage/         # 存储层
│   │   ├── database.py  # SQLite
│   │   ├── markdown.py  # Markdown 文件
│   │   └── models.py    # 数据模型
│   ├── tools/           # 工具
│   │   └── web_search.py # 网页搜索
│   ├── config.py        # 配置加载
│   └── main.py          # CLI 入口
├── tests/               # 测试
├── .env.example         # 配置模板
└── pyproject.toml
```

## 开发

```bash
# 运行测试
pytest

# 运行测试（详细输出）
pytest -v
```

## 待办

- [ ] 支持更多 LLM 提供商（DeepSeek、Kimi 等）
- [ ] 知识图谱可视化
- [ ] 学习计划编辑和删除
- [ ] 记忆合并优化（增量更新而非覆盖）
- [ ] Web UI
- [ ] 多语言支持
