#!/usr/bin/env python3
import subprocess
import time
import webbrowser
import sys
import os
import socket # 新增：用于获取IP

def get_local_ip():
    """获取本机局域网 IP"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = '127.0.0.1'
    finally:
        s.close()
    return ip

def main():
    cwd = os.path.dirname(os.path.abspath(__file__))
    local_ip = get_local_ip()
    ui_port = 8080
    ws_port = 3001

    print("--- Nanobot Local Lite ---")
    
    # 1. 启动 WebSocket Server
    print(f"1. 启动 Bridge Server (端口 {ws_port})...")
    server_process = subprocess.Popen([sys.executable, 'server.py'], cwd=cwd)

    # 2. 启动 UI Server
    print(f"2. 启动 UI Server (端口 {ui_port})...")
    ui_process = subprocess.Popen(
        [sys.executable, '-m', 'http.server', str(ui_port)], 
        cwd=cwd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    time.sleep(1)

    # 打印访问信息
    print("\n" + "="*50)
    print("🚀 服务已全面启动！")
    print(f"💻 本地访问: http://localhost:{ui_port}")
    print(f"📱 局域网访问 (手机/平板): http://{local_ip}:{ui_port}")
    print("\n⚠️  注意：请确保手机和电脑连接的是同一个 WiFi")
    print("="*50 + "\n")

    # 3. 打开浏览器
    webbrowser.open(f"http://localhost:{ui_port}")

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