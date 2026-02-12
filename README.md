# nanobotGUI

一个轻量级、本地运行的 Web 聊天界面，用于与 [nanobot](https://github.com/nanobot-ai/nanobot) AI 助手交互。  
本项目是原 NiceGUI 方案的极简替代，依赖极小（仅 `websockets`），启动迅速，适合本地开发与调试。

---

## ✨ 特性

- **极简依赖**：仅需 `websockets` 库，虚拟环境约 **20MB**（原 NiceGUI 方案约 100MB+）
- **现代界面**：Discord 风格暗色主题，支持 Markdown 渲染、消息复制、快捷键操作
- **实时状态**：实时显示 nanobot 连接状态（在线/离线）
- **双向通信**：完整的 WebSocket 桥接，支持消息双向转发
- **一键启动**：自动启动 WebSocket 服务器、静态文件服务器并打开浏览器
- **调试友好**：详细的连接日志，便于排查通信问题
- **离线可用**：所有 JavaScript 库本地化，无需 CDN 连接即可运行

---

## 🚀 快速开始

### 0. 克隆项目
```bash
git clone https://github.com/你的用户名/nanobotGUI.git
cd nanobotGUI
```

### 1. 安装依赖
```bash
uv pip install -r requirements.txt
```
*注：如果尚未安装 `uv`，请先安装 [uv](https://github.com/astral-sh/uv)*

### 2. 配置 nanobot
在 nanobot 配置文件中，将 `bridge_url` 修改为：
```yaml
bridge_url: "ws://localhost:3001"
```

### 3. 启动聊天界面（两种方式）
**方式一：使用 Python 启动器（推荐）**
```bash
uv run launcher.py
```

**方式二：使用批处理文件（Windows）**
双击 `run_script.bat` 或命令行执行：
```cmd
run_script.bat
```

启动器会自动：
- 启动 WebSocket 服务器（端口 3001）
- 启动静态文件服务器（端口 8080）
- 打开浏览器访问 `http://localhost:8080/index.html`

### 4. 启动 nanobot
正常启动 nanobot，它将自动连接到 `ws://localhost:3001`。

---

## 📁 项目结构

```
nanobotGUI/
├── server.py          # WebSocket 服务器（端口 3001）
├── index.html         # 前端聊天界面（Discord 风格）
├── launcher.py        # 启动器（自动启动服务并打开浏览器）
├── requirements.txt   # 依赖列表（仅 websockets）
├── run_script.bat     # Windows 批处理启动脚本
├── js/                # 本地 JavaScript 库
│   ├── marked.min.js  # Markdown 渲染引擎
│   └── qrcode.min.js  # 二维码生成库（备用）
├── .gitignore         # Git 忽略规则
└── README.md          # 本文档
```

---

## 🔧 工作原理

### 数据流
```
用户输入 → 浏览器(JS) → WebSocket(/ui) → server.py → nanobot
nanobot 响应 → server.py → 广播给所有 UI 客户端 → 浏览器渲染
```

### 端口说明
| 服务 | 端口 | 用途 |
|------|------|------|
| WebSocket 服务器 | 3001 | nanobot 与 UI 之间的消息桥接 |
| HTTP 静态服务器 | 8080 | 提供 `index.html` 聊天界面 |

### 连接管理
- **UI 连接**：通过路径 `/ui` 标识，用于浏览器界面
- **nanobot 连接**：通过其他路径标识，用于 nanobot 客户端
- **状态广播**：当 nanobot 连接/断开时，所有 UI 客户端会实时更新状态显示

---

## 🎨 界面功能

- **Markdown 渲染**：使用 `marked.js` 解析消息，支持粗体、斜体、列表、代码块等
- **消息复制**：每条消息右侧悬停显示复制按钮，一键复制内容
- **快捷键**：
  - `Ctrl + Enter`：快速发送消息
  - `Enter`（默认）：换行（可在设置中切换）
- **连接状态指示器**：顶部显示 nanobot 在线（🟢）或离线（🔴）
- **响应式布局**：适应不同屏幕尺寸

---

## ⚙️ 配置与自定义

### 修改端口
如需修改端口，请编辑以下文件：

**server.py**（WebSocket 端口）：
```python
start_server = websockets.serve(handler, "localhost", 3001)  # 修改 3001
```

**launcher.py**（HTTP 端口）：
```python
subprocess.Popen([sys.executable, "-m", "http.server", "8080"])  # 修改 8080
```

### 自定义界面样式
直接编辑 `index.html` 中的 CSS 部分，调整颜色、字体、布局等。

---

## 🐛 常见问题

### 1. 端口冲突
如果端口 3001 或 8080 已被占用，请修改上述端口配置。

### 2. nanobot 无法连接
- 确认 nanobot 配置中的 `bridge_url` 为 `ws://localhost:3001`
- 检查防火墙是否阻止了本地端口通信
- 查看 `server.py` 日志，确认 nanobot 连接是否成功建立

### 3. 界面无法打开
- 确保 `launcher.py` 已启动 HTTP 服务器（端口 8080）
- 尝试手动访问 `http://localhost:8080/index.html`

### 4. 切换回原 NiceGUI 方案
将 nanobot 配置中的 `bridge_url` 改回 `ws://localhost:8080/ws`，并重启 nanobot。

---

## 📊 与原 NiceGUI 方案对比

| 特性 | NiceGUI 方案 | nanobotGUI（精简版） |
|------|--------------|----------------------|
| 依赖大小 | 100MB+ | ~20MB |
| 启动速度 | 较慢（需加载框架） | 极快（直接启动） |
| 代码复杂度 | 高（框架封装） | 低（直接控制） |
| 自定义程度 | 受限（框架限制） | 完全自由 |
| 调试友好度 | 一般 | 优秀（详细日志） |
| 适用场景 | 快速原型开发 | 生产调试、轻量级部署 |

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！  
如需添加新功能或修复问题，请确保：
1. 保持极简依赖原则
2. 提供详细的测试说明
3. 更新相关文档

---

## 📄 许可证

本项目基于 MIT 许可证开源。  
详见 [LICENSE](LICENSE) 文件（如需可添加）。

---

## 🙏 致谢

- 感谢 [nanobot](https://github.com/nanobot-ai/nanobot) 项目提供的 AI 助手框架
- 原 NiceGUI 方案为本项目提供了设计灵感
- 使用 [marked.js](https://marked.js.org/) 进行 Markdown 渲染
- 界面风格参考 Discord 的暗色主题

---

**Happy Chatting!** 🚀