#!/usr/bin/env python3
import asyncio
import json
import websockets
import logging
import socket

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s', datefmt='%H:%M:%S')
logger = logging.getLogger("Bridge")

# 全局变量
nanobot_ws = None
ui_clients = set()

def get_all_ips():
    """获取本机所有可能的局域网 IP 地址"""
    ips = [('本地回环', '127.0.0.1')]
    try:
        # 获取所有网卡信息
        hostname = socket.gethostname()
        for ip in socket.gethostbyname_ex(hostname)[2]:
            if not ip.startswith("127."):
                ips.append(('局域网', ip))
        
        # 另一种更可靠的方法（针对多网卡）
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        primary_ip = s.getsockname()[0]
        if ('局域网', primary_ip) not in ips:
            ips.append(('推荐局域网', primary_ip))
        s.close()
    except:
        pass
    return list(set(ips))

async def handler(websocket):
    global nanobot_ws
    path = websocket.request.path
    
    # 区分连接类型
    if path == '/ui':
        ui_clients.add(websocket)
        logger.info(f"💻 UI界面已连接 (当前在线: {len(ui_clients)})")
        await websocket.send(json.dumps({"type": "status", "connected": nanobot_ws is not None}))
    else:
        nanobot_ws = websocket
        logger.info("🤖 Nanobot 核心已连接!")
        # 广播状态给 UI
        status_msg = json.dumps({"type": "status", "connected": True})
        for client in ui_clients: await client.send(status_msg)

    try:
        async for message in websocket:
            if websocket in ui_clients:
                if nanobot_ws: await nanobot_ws.send(message)
            elif websocket == nanobot_ws:
                for client in ui_clients:
                    try: await client.send(message)
                    except: pass
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        if websocket in ui_clients:
            ui_clients.remove(websocket)
            logger.info(f"💻 UI界面断开 (当前在线: {len(ui_clients)})")
        elif websocket == nanobot_ws:
            nanobot_ws = None
            logger.warning("⚠️ Nanobot 断开连接")
            status_msg = json.dumps({"type": "status", "connected": False})
            for client in ui_clients: await client.send(status_msg)

async def main():
    port = 3001
    ips = get_all_ips()
    
    print("\n" + "═"*50)
    print("🚀 Bridge Server 已启动！")
    print("你的 AI Agent 配置文件保持不变: ws://127.0.0.1:3001")
    print("\n📢 其他设备（手机/平板）可通过以下地址连接 WebSocket:")
    for name, ip in ips:
        print(f"   - {name.ljust(10)}:  ws://{ip}:{port}")
    
    print("\n💡 提示: 如果是手机浏览器访问，请确保你的网页代码中")
    print(f"   WebSocket 地址已改为: ws://{ips[-1][1]}:{port}/ui")
    print("═"*50 + "\n")
    
    # 监听 0.0.0.0，允许所有网卡访问
    async with websockets.serve(handler, "0.0.0.0", port, ping_interval=None):
        await asyncio.Future()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass