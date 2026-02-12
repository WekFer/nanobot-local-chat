#!/usr/bin/env python3
import subprocess
import time
import webbrowser
import sys
import os

def main():
    cwd = os.path.dirname(os.path.abspath(__file__))
    ui_port = 8080
    ws_port = 3001

    # 设置环境变量，让 server.py 知道 UI 端口
    os.environ['UI_PORT'] = str(ui_port)
    
    print("启动 Nanobot 本地轻量版聊天界面...")
    
    # 1. 启动 WebSocket Server
    server_process = subprocess.Popen([sys.executable, 'server.py'], cwd=cwd)

    # 2. 启动 UI Server
    ui_process = subprocess.Popen(
        [sys.executable, '-m', 'http.server', str(ui_port)], 
        cwd=cwd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    time.sleep(1)

    # 3. 打开浏览器
    webbrowser.open(f"http://localhost:{ui_port}")

    try:
        server_process.wait()
    except KeyboardInterrupt:
        print("\n正在停止服务...")
    finally:
        server_process.terminate()
        ui_process.terminate()
        print("服务已停止。")

if __name__ == "__main__":
    main()