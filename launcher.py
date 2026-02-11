#!/usr/bin/env python3
import subprocess
import time
import webbrowser
import sys
import os

def main():
    # 获取当前脚本所在目录
    cwd = os.path.dirname(os.path.abspath(__file__))

    print("--- Nanobot Local Lite ---")
    
    # 1. 启动 WebSocket Server
    print("1. 启动 Bridge Server...")
    server_process = subprocess.Popen([sys.executable, 'server.py'], cwd=cwd)

    # 2. 启动简单的 HTTP Server (用于托管 index.html)
    print("2. 启动 UI Server...")
    # 使用 Python 内置 http.server，并指定端口 8080
    ui_process = subprocess.Popen(
        [sys.executable, '-m', 'http.server', '8080'], 
        cwd=cwd,
        stdout=subprocess.DEVNULL, # 隐藏日志
        stderr=subprocess.DEVNULL
    )

    time.sleep(1) # 等待启动

    # 3. 打开浏览器
    url = "http://localhost:8080"
    print(f"3. 打开浏览器: {url}")
    webbrowser.open(url)

    print("\n✅ 运行中。按 Ctrl+C 退出。\n")

    try:
        server_process.wait()
    except KeyboardInterrupt:
        print("\n正在停止...")
    finally:
        server_process.terminate()
        ui_process.terminate()
        print("已退出。")

if __name__ == "__main__":
    main()