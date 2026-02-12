# NanobotLocalChat

以下内容都由 DeepSeek api 生成（这句是手动码的），如果不对我也不知道哪不对（
一个轻量级、本地运行的 Web 聊天界面，用于与 [nanobot](https://github.com/nanobot-ai/nanobot) AI 助手交互。  
依赖极小（仅 `websockets`），启动迅速，适合本地开发与调试。

---

## ✨ 特性

- **极简依赖**：仅需 `websockets` 库，虚拟环境约 **20MB**
- **现代界面**：Discord 风格暗色主题，支持 Markdown 渲染、消息复制、快捷键操作
- **实时状态**：实时显示 nanobot 连接状态（在线/离线）
- **双向通信**：完整的 WebSocket 桥接，支持消息双向转发
- **一键启动**：自动启动 WebSocket 服务器、静态文件服务器并打开浏览器
- **离线可用**：所有 JavaScript 库本地化，无需 CDN 连接即可运行

---

## 🚀 快速开始

### 0. 克隆项目
```bash
git clone https://github.com/WekFer/nanobot-local-chat.git
cd nanobot-local-chat
```

### 1. 安装依赖
```bash
uv pip install -r requirements.txt
```
*注：如果尚未安装 `uv`，请先安装 [uv](https://github.com/astral-sh/uv)*

### 2. 配置 nanobot
在 nanobot 配置文件中，添加或修改以下通道配置：
```json
"channels": {
  "whatsapp": {
    "enabled": true,
    "bridgeUrl": "ws://127.0.0.1:3001",
    "allowFrom": ["User", "localuser"]
  }
}
```
**重要**：本项目通过伪装成 WhatsApp 通道与 nanobot 通信，因此会占用 WhatsApp 配置。如需同时使用真实 WhatsApp，请配置其他通道。

### 3. 启动聊天界面
```bash
uv run launcher.py
```
或 Windows 用户直接双击 `run_script.bat`。

启动器会自动：
- 启动 WebSocket 服务器（端口 3001）
- 启动静态文件服务器（端口 8080）
- 打开浏览器访问 `http://localhost:8080/index.html`

### 4. 启动 nanobot
正常启动 nanobot，它将自动连接到 `ws://127.0.0.1:3001`。

---

## 📁 项目结构

```
NanobotLocalChat/
├── server.py          # WebSocket 服务器（端口 3001）
├── index.html         # 前端聊天界面
├── launcher.py        # 启动器（自动启动服务并打开浏览器）
├── requirements.txt   # 依赖列表（仅 websockets）
├── run_script.bat     # Windows 批处理启动脚本
├── js/                # 本地 JavaScript 库
│   ├── marked.min.js  # Markdown 渲染引擎
│   └── qrcode.min.js  # 二维码生成库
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

- **Markdown 渲染**：支持粗体、斜体、列表、代码块等
- **消息复制**：每条消息右侧悬停显示复制按钮，一键复制内容
- **快捷键**：`Ctrl + Enter` 快速发送消息
- **连接状态指示器**：顶部显示 nanobot 在线（🟢）或离线（🔴）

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

## ⚠️ 注意事项

1. **通道占用**：本项目使用 WhatsApp 通道与 nanobot 通信，因此会占用 nanobot 的 WhatsApp 配置。如需同时使用真实 WhatsApp，请考虑配置其他通道或使用不同的 nanobot 实例。
2. **局域网访问**：如需从同一网络的其他设备访问，请将 `bridgeUrl` 中的 `127.0.0.1` 替换为本机局域网 IP，并确保防火墙允许对应端口。
3. **离线运行**：所有 JavaScript 库已本地化，无需互联网连接即可使用。

---

## 🐛 常见问题

### 端口冲突
如果端口 3001 或 8080 已被占用，请修改上述端口配置。

### nanobot 无法连接
- 确认 nanobot 配置中的 `bridgeUrl` 为 `ws://127.0.0.1:3001`
- 检查防火墙是否阻止了本地端口通信
- 查看 `server.py` 日志，确认 nanobot 连接是否成功建立

### 界面无法打开
- 确保 `launcher.py` 已启动 HTTP 服务器（端口 8080）
- 尝试手动访问 `http://localhost:8080/index.html`

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！  
请保持极简依赖原则，并提供详细的测试说明。

---

## 🔮 未来计划 / TODO

- **「输入中」状态提示**：尝试实现类似聊天软件的"对方正在输入..."功能。目前实验发现需要扩展 nanobot 的通信协议，暂时放弃，未来如有合适时机可能重新尝试。

## 📄 许可证

MIT License