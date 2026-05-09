# SimForge

<div align="center">

**面向工业仿真软件的本地优先智能工作台**

*AI-Powered Workbench for Industrial Simulation Engineering*

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)](https://fastapi.tiangolo.com/)
[![Electron](https://img.shields.io/badge/Electron-Latest-47848F.svg)](https://www.electronjs.org/)
[![Version](https://img.shields.io/badge/Version-V16.0.0-orange.svg)](https://github.com)
[![Patent](https://img.shields.io/badge/Patent-Pending-red.svg)](https://github.com)

[English](#english) | [中文](#中文)

</div>

---

## 中文

### 📖 项目简介

SimForge 是一个面向 **Fluent、COMSOL 等工业仿真软件** 的本地优先智能工作台系统。通过 AI Agent 技术，将用户自然语言输入转化为可执行的仿真任务流程，实现从需求描述到仿真执行的自动化闭环。

**🎯 核心价值**
- 降低仿真门槛：自然语言描述需求，无需记忆复杂命令
- 本地环境感知：自动检测仿真软件安装状态和 Python 环境
- 知识库增强：沉淀仿真经验，支持案例复用
- 数据可控：本地优先架构，保护工业数据隐私
- 自动化执行：支持 PyFluent 等接口的自动化仿真流程

**📜 专利状态**：已提交技术交底书，申请中

---

### 🏗️ 技术架构

```
┌─────────────────────────────────────────────────────────┐
│                  Electron 桌面应用                       │
│  用户交互界面 | 会话管理 | 知识库管理                    │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP REST API
┌────────────────────┴────────────────────────────────────┐
│                  FastAPI 后端服务                        │
│  ┌─────────────────────────────────────────────────┐   │
│  │  环境发现 | 任务结构化 | 软件识别 | 资料库管理   │   │
│  │  上下文构造 | 任务编排 | API接入 | 执行器管理    │   │
│  └─────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────┐   │
│  │         仿真软件适配层                           │   │
│  │  Fluent执行器(PyFluent) | COMSOL执行器(预留)   │   │
│  └─────────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────────┘
                     │
┌────────────────────┴────────────────────────────────────┐
│  本地仿真软件 | Python环境 | 知识库文件                 │
└─────────────────────────────────────────────────────────┘
```

---

### ⭐ 核心功能

#### 1. 智能对话工作区
- ✅ 自然语言输入仿真需求
- ✅ 多轮对话上下文管理
- ✅ 实时显示 AI 回复
- ✅ Markdown 格式渲染

#### 2. 环境自动检测
- ✅ Python 解释器路径识别
- ✅ Fluent/COMSOL 安装路径检测
- ✅ 依赖库可用状态验证
- ✅ 工作目录权限检查

#### 3. 个人知识库
- ✅ 选择本地文件夹作为知识库
- ✅ 支持 .txt、.md、.pdf、.docx 格式
- ✅ 文件列表查看与内容预览
- ✅ AI 按需读取知识库内容

#### 4. 任务结构化
- ✅ 自然语言 → 结构化任务对象
- ✅ 字段提取（几何、网格、边界条件等）
- ✅ 缺失参数识别与提示
- ✅ 默认值智能建议

#### 5. 仿真软件适配
- ✅ Fluent 执行器（基于 PyFluent）
- 🔄 COMSOL 执行器（开发中）
- 🔄 其他仿真软件（可扩展）

---

### 🔬 技术亮点

#### 1. 环境发现技术 ⭐⭐⭐⭐⭐
通过注册表扫描、环境变量读取、预设目录遍历等方式，自动检测仿真软件安装状态，解决了现有 AI 工具缺乏本机环境感知的问题。

#### 2. 任务结构化处理 ⭐⭐⭐⭐⭐
将用户自然语言输入转换为包含几何参数、网格参数、边界条件等字段的结构化任务对象，提高了仿真任务描述的规范性。

#### 3. 资料库增强技术 ⭐⭐⭐⭐
通过案例库、提示词库、技能库的检索与增强，将历史经验与当前任务结合，提高了 AI 输出的针对性和可执行性。

#### 4. 执行路径路由 ⭐⭐⭐⭐⭐
在对话规划路径与本地执行路径之间智能切换，缩短了从需求描述到仿真执行的处理链路。

#### 5. 本地优先架构 ⭐⭐⭐⭐
环境检测、任务执行、结果保存均在本机完成，外部 AI 接口由用户自行配置，提高了工业场景下的数据可控性和隐私安全性。

---

### 📊 技术栈

| 层级 | 技术 | 版本 | 用途 |
|------|------|------|------|
| 桌面应用 | Electron | Latest | 跨平台桌面框架 |
| 后端框架 | FastAPI | 0.100+ | 高性能异步 Web 框架 |
| 开发语言 | Python | 3.8+ | 后端开发 |
| 数据验证 | Pydantic | 2.0+ | 数据验证与序列化 |
| HTTP 客户端 | httpx | Latest | 异步 HTTP 请求 |
| 仿真接口 | PyFluent | Latest | Fluent Python 接口 |
| Markdown | Marked.js | Latest | Markdown 渲染 |

---

### 🚀 快速开始

#### 环境要求
- **操作系统**：Windows 10/11, macOS 10.14+, Linux
- **Python**：3.8 或更高版本
- **仿真软件**：Fluent 2021 R1+ 或 COMSOL 5.6+（可选）
- **内存**：建议 4GB 以上

#### 安装步骤

1. **克隆仓库**
```bash
git clone https://github.com/你的用户名/SimForge-AI-Workbench.git
cd SimForge-AI-Workbench
```

2. **安装 Python 依赖**
```bash
cd backend
pip install -r requirements.txt
```

3. **配置 API**
编辑 `backend/main.py`，配置你的 AI API：
```python
FIXED_API_CONFIG = {
    "api_key": "your_api_key",
    "base_url": "your_api_base_url",
    "model": "claude-sonnet-4-20250514"
}
```

4. **启动后端服务**
```bash
python main.py
```

5. **启动桌面应用**
```bash
npm install
npm start
```

---

### 📖 使用指南

#### 添加知识库
1. 点击「知识库」页面
2. 点击「选择知识库文件夹」
3. 选择包含仿真经验文档的文件夹

#### 使用知识库
在对话中明确告诉 AI：
```
请查看知识库中的 fluent_setup.txt 文档
```

#### 执行仿真任务
输入自然语言描述：
```
使用 Python 与 PyFluent 实现二维后向台阶流自动化流程，
要求完成几何参数化、网格划分、求解器设置、自动求解、
结果导出，并保存 case/data 文件、结果图和摘要文件。
```

---

### 🎯 应用场景

| 用户类型 | 痛点 | SimForge 解决方案 |
|---------|------|------------------|
| 仿真初学者 | 不熟悉软件操作流程 | 自然语言描述需求，系统自动执行 |
| 仿真工程师 | 重复性任务耗时 | 沉淀经验到知识库，一键复用 |
| 科研人员 | 需要快速验证多个方案 | 自动化执行，批量对比结果 |
| 企业用户 | 担心数据泄露 | 本地优先架构，数据不上传 |

---

### 📈 开发历程

| 版本 | 日期 | 主要更新 |
|------|------|----------|
| V16.0.0 | 2025-05-08 | 简化知识库功能，AI 按需读取 |
| V15.0.0 | 2025-05-07 | 增强知识库管理，支持自动加载 |
| V14.0.0 | 2025-05-06 | 实现基础对话功能和 API 接入 |

详见 [开发日志](./开发日志.md)

---

### 🔮 未来规划

#### 短期目标（1-3 个月）
- [ ] 完善 Fluent 执行器，支持更多案例模板
- [ ] 实现 COMSOL 执行器
- [ ] 增加结果可视化功能
- [ ] 支持实验设计（DOE）

#### 中期目标（3-6 个月）
- [ ] 支持多物理场耦合仿真
- [ ] 实现分布式执行
- [ ] 增加团队协作功能
- [ ] 构建仿真案例市场

#### 长期目标（6-12 个月）
- [ ] 支持更多仿真软件（Mechanical, CFX, Icepak）
- [ ] AI 自动优化仿真参数
- [ ] 云端部署版本
- [ ] 企业级权限管理

---

### 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

**注意**：本项目包含专利申请中的技术，商业使用请联系作者。

---

### 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/) - 高性能 Web 框架
- [Electron](https://www.electronjs.org/) - 跨平台桌面应用框架
- [PyFluent](https://github.com/ansys/pyfluent) - Fluent Python 接口
- [Claude AI](https://www.anthropic.com/) - AI 能力支持

---

## English

### 📖 Project Overview

SimForge is a local-first AI workbench for **industrial simulation software** such as Fluent and COMSOL. Using AI Agent technology, it transforms natural language inputs into executable simulation workflows, achieving an automated closed-loop from requirement description to simulation execution.

**🎯 Core Value**
- Lower simulation barriers: Natural language descriptions, no need to memorize complex commands
- Local environment awareness: Auto-detect simulation software installation and Python environment
- Knowledge base enhancement: Accumulate simulation experience, support case reuse
- Data control: Local-first architecture, protect industrial data privacy
- Automated execution: Support automated simulation workflows via PyFluent and other interfaces

**📜 Patent Status**: Technical disclosure submitted, patent pending

---

### ⭐ Key Features

#### 1. Intelligent Dialogue Workspace
- ✅ Natural language input for simulation requirements
- ✅ Multi-turn conversation context management
- ✅ Real-time AI response display
- ✅ Markdown format rendering

#### 2. Automatic Environment Detection
- ✅ Python interpreter path recognition
- ✅ Fluent/COMSOL installation path detection
- ✅ Dependency library availability verification
- ✅ Working directory permission check

#### 3. Personal Knowledge Base
- ✅ Select local folder as knowledge base
- ✅ Support .txt, .md, .pdf, .docx formats
- ✅ File list viewing and content preview
- ✅ AI reads knowledge base on demand

#### 4. Task Structuring
- ✅ Natural language → Structured task object
- ✅ Field extraction (geometry, mesh, boundary conditions, etc.)
- ✅ Missing parameter identification and prompts
- ✅ Intelligent default value suggestions

#### 5. Simulation Software Adaptation
- ✅ Fluent executor (based on PyFluent)
- 🔄 COMSOL executor (in development)
- 🔄 Other simulation software (extensible)

---

### 🔬 Technical Highlights

#### 1. Environment Discovery Technology ⭐⭐⭐⭐⭐
Automatically detects simulation software installation status through registry scanning, environment variable reading, and preset directory traversal, solving the problem of existing AI tools lacking local environment awareness.

#### 2. Task Structuring Processing ⭐⭐⭐⭐⭐
Converts user natural language input into structured task objects containing geometry parameters, mesh parameters, boundary conditions, and other fields, improving the standardization of simulation task descriptions.

#### 3. Knowledge Base Enhancement ⭐⭐⭐⭐
Through retrieval and enhancement of case libraries, prompt libraries, and skill libraries, combines historical experience with current tasks, improving the targeting and executability of AI outputs.

#### 4. Execution Path Routing ⭐⭐⭐⭐⭐
Intelligently switches between dialogue planning path and local execution path, shortening the processing chain from requirement description to simulation execution.

#### 5. Local-First Architecture ⭐⭐⭐⭐
Environment detection, task execution, and result saving are all completed locally. External AI interfaces are configured by users themselves, improving data controllability and privacy security in industrial scenarios.

---

### 📊 Tech Stack

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Desktop App | Electron | Latest | Cross-platform desktop framework |
| Backend Framework | FastAPI | 0.100+ | High-performance async web framework |
| Language | Python | 3.8+ | Backend development |
| Data Validation | Pydantic | 2.0+ | Data validation and serialization |
| HTTP Client | httpx | Latest | Async HTTP requests |
| Simulation Interface | PyFluent | Latest | Fluent Python interface |
| Markdown | Marked.js | Latest | Markdown rendering |

---

### 🚀 Quick Start

#### Requirements
- **OS**: Windows 10/11, macOS 10.14+, Linux
- **Python**: 3.8 or higher
- **Simulation Software**: Fluent 2021 R1+ or COMSOL 5.6+ (optional)
- **Memory**: 4GB+ recommended

#### Installation

1. **Clone Repository**
```bash
git clone https://github.com/your-username/SimForge-AI-Workbench.git
cd SimForge-AI-Workbench
```

2. **Install Python Dependencies**
```bash
cd backend
pip install -r requirements.txt
```

3. **Configure API**
Edit `backend/main.py` to configure your AI API:
```python
FIXED_API_CONFIG = {
    "api_key": "your_api_key",
    "base_url": "your_api_base_url",
    "model": "claude-sonnet-4-20250514"
}
```

4. **Start Backend Service**
```bash
python main.py
```

5. **Start Desktop App**
```bash
npm install
npm start
```

---

### 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) file for details.

**Note**: This project contains patent-pending technology. Please contact the author for commercial use.

---

<div align="center">

**如果这个项目对你有帮助，欢迎 Star ⭐**

**If this project helps you, please give it a Star ⭐**

Made with ❤️ by SimForge Team

</div>
