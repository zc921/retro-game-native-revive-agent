# 贡献指南

感谢你对 **EtroGame Native Revive Agent** 项目的关注！我们欢迎各种形式的贡献。

## 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发流程](#开发流程)
- [代码规范](#代码规范)
- [提交规范](#提交规范)
- [Issue规范](#issue规范)
- [PR规范](#pr规范)

## 行为准则

本项目采用开放、友好的社区氛围。请尊重每一位参与者，禁止任何形式的骚扰、歧视或不当行为。

## 如何贡献

### 报告Bug

使用 [GitHub Issues](../../issues) 报告Bug，请包含：
- 清晰的标题和描述
- 复现步骤
- 期望行为与实际行为
- 环境信息（OS、Python版本等）
- 相关日志或截图

### 功能建议

欢迎提出新功能建议，请在Issue中说明：
- 功能描述和使用场景
- 预期实现方案
- 是否愿意参与实现

### 代码贡献

1. Fork本仓库
2. 创建功能分支：`git checkout -b feature/amazing-feature`
3. 提交更改：`git commit -m 'feat: add amazing feature'`
4. 推送分支：`git push origin feature/amazing-feature`
5. 创建Pull Request

## 开发流程

### 环境搭建

```bash
# 克隆你的Fork
git clone https://github.com/your-username/etro-game-native-revive-agent.git
cd etro-game-native-revive-agent

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 安装pre-commit hooks
pre-commit install
```

### 分支策略

- `main`: 稳定发布版本
- `develop`: 开发分支
- `feature/*`: 功能分支
- `fix/*`: 修复分支
- `docs/*`: 文档分支

## 代码规范

### Python

- 遵循 [PEP 8](https://peps.python.org/pep-0008/) 规范
- 使用类型注解（Type Hints）
- 函数和类必须有文档字符串
- 代码注释使用中文

### 文件组织

```
src/agents/xxx_agent/
├── __init__.py
├── agent.py          # Agent主类
├── config.py         # 配置定义
├── models.py         # 数据模型
├── utils.py          # 工具函数
└── README.md         # 模块说明
```

## 提交规范

采用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Type类型

| 类型 | 描述 |
|------|------|
| `feat` | 新功能 |
| `fix` | 修复Bug |
| `docs` | 文档更新 |
| `style` | 代码格式调整 |
| `refactor` | 代码重构 |
| `perf` | 性能优化 |
| `test` | 测试相关 |
| `chore` | 构建/工具链 |

### 示例

```
feat(agent): 添加游戏资产解析Agent

- 实现FC/NES ROM格式解析
- 支持地图图层提取
- 添加碰撞体数据导出

Closes #123
```

## Issue规范

### Bug报告模板

```markdown
## Bug描述
简要描述Bug

## 复现步骤
1. 执行命令 '...'
2. 输入参数 '...'
3. 出现错误

## 期望行为
描述期望的正确行为

## 实际行为
描述实际出现的问题

## 环境信息
- OS: [e.g. Windows 11]
- Python: [e.g. 3.11.0]
- 项目版本: [e.g. v0.1.0]
```

## PR规范

- PR标题遵循提交规范
- 包含变更描述和关联Issue
- 确保所有测试通过
- 更新相关文档
- 代码审查通过后合并

## 许可证

贡献的代码将采用与项目相同的 [MIT License](LICENSE)。

---

感谢你的贡献！🎉
