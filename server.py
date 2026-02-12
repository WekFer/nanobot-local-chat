#!/usr/bin/env python3
import asyncio
import json
import websockets
import logging
import socket
import os

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s', datefmt='%H:%M:%S')
logger = logging.getLogger("Bridge")
logging.getLogger("websockets").setLevel(logging.WARNING)

# 全局变量
nanobot_ws = None
ui_clients = {}  # websocket -> 设备名称


def parse_device_name(user_agent):
    """从 User-Agent 解析设备名称"""
    if not user_agent:
        return "未知设备"
    
    ua = user_agent.lower()
    
    if 'iphone' in ua:
        device = "iPhone"
    elif 'ipad' in ua:
        device = "iPad"
    elif 'android' in ua:
        device = "Android 手机" if 'mobile' in ua else "Android 平板"
    elif 'macintosh' in ua or 'mac os' in ua:
        device = "Mac"
    elif 'windows' in ua:
        device = "Windows"
    elif 'linux' in ua:
        device = "Linux"
    else:
        device = "未知设备"
    
    if 'edg/' in ua:
        browser = "Edge"
    elif 'chrome' in ua and 'safari' in ua:
        browser = "Chrome"
    elif 'safari' in ua and 'chrome' not in ua:
        browser = "Safari"
    elif 'firefox' in ua:
        browser = "Firefox"
    else:
        browser = ""
    
    return f"{device} ({browser})" if browser else device


def get_all_ips():
    """获取本机所有可能的局域网 IP 地址"""
    ips = [('本地回环', '127.0.0.1')]
    try:
        hostname = socket.gethostname()
        for ip in socket.gethostbyname_ex(hostname)[2]:
            if not ip.startswith("127."):
                ips.append(('局域网', ip))
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        primary_ip = s.getsockname()[0]
        if ('局域网', primary_ip) not in ips:
            ips.append(('推荐局域网', primary_ip))
        s.close()
    except:
        pass
    return list(set(ips))


def print_connected_devices():
    """打印当前所有已连接的设备"""
    if not ui_clients:
        logger.info("   当前无 UI 设备连接")
    else:
        devices = list(ui_clients.values())
        logger.info(f"   当前已连接 ({len(devices)}): {', '.join(devices)}")


async def broadcast_typing(status):
    """广播 typing 状态给所有 UI 客户端"""
    msg = json.dumps({"type": "typing", "status": status})
    for client in ui_clients:
        try:
            await client.send(msg)
        except:
            pass


async def handler(websocket):
    global nanobot_ws
    path = websocket.request.path
    
    if path == '/ui':
        user_agent = websocket.request.headers.get('User-Agent', '')
        device_name = parse_device_name(user_agent)
        
        ui_clients[websocket] = device_name
        logger.info(f"💻 {device_name} 已连接")
        print_connected_devices()
        
        await websocket.send(json.dumps({"type": "status", "connected": nanobot_ws is not None}))
        
        ui_port = int(os.environ.get('UI_PORT', '8080'))
        ips = get_all_ips()
        addresses = []
        primary_mobile_addr = None
        for name, ip in ips:
            if name == '推荐局域网':
                primary_mobile_addr = f"http://{ip}:{ui_port}"
            addresses.append({"name": name, "url": f"http://{ip}:{ui_port}"})
        if not primary_mobile_addr:
            for name, ip in ips:
                if ip != '127.0.0.1':
                    primary_mobile_addr = f"http://{ip}:{ui_port}"
                    break
        if not primary_mobile_addr:
            primary_mobile_addr = f"http://127.0.0.1:{ui_port}"
        
        await websocket.send(json.dumps({
            "type": "addresses",
            "addresses": addresses,
            "primaryMobile": primary_mobile_addr
        }))
    else:
        nanobot_ws = websocket
        logger.info("🤖 Nanobot 核心已连接")
        status_msg = json.dumps({"type": "status", "connected": True})
        for client in ui_clients:
            await client.send(status_msg)

    try:
        async for message in websocket:
            if websocket in ui_clients:
                if nanobot_ws:
                    await broadcast_typing("start")
                    await nanobot_ws.send(message)
                    
                    # ===== 新增：多端同步 =====
                    # 把发送的消息同步给其他设备
                    try:
                        original_msg = json.loads(message)
                        sync_msg = json.dumps({
                            "type": "sync_sent",
                            "from_device": ui_clients.get(websocket, "未知设备"),
                            "message": original_msg
                        })
                        for client in ui_clients:
                            if client != websocket:  # 不发给发送者自己
                                try:
                                    await client.send(sync_msg)
                                except:
                                    pass
                    except json.JSONDecodeError:
                        pass
                    # ===== 同步结束 =====
                    
            elif websocket == nanobot_ws:
                await broadcast_typing("stop")
                for client in ui_clients:
                    try:
                        await client.send(message)
                    except:
                        pass
    except websockets.exceptions.ConnectionClosed:
        pass
    finally:
        if websocket in ui_clients:
            device_name = ui_clients.pop(websocket)
            logger.info(f"💻 {device_name} 已断开")
            print_connected_devices()
        elif websocket == nanobot_ws:
            nanobot_ws = None
            logger.warning("⚠️ Nanobot 核心已断开")
            await broadcast_typing("stop")
            status_msg = json.dumps({"type": "status", "connected": False})
            for client in ui_clients:
                await client.send(status_msg)


async def main():
    port = 3001
    ui_port = int(os.environ.get('UI_PORT', '8080'))
    ips = get_all_ips()
    
    lan_ip = None
    for name, ip in ips:
        if name == '推荐局域网':
            lan_ip = ip
            break
        elif ip != '127.0.0.1' and not lan_ip:
            lan_ip = ip
    
    print("\n" + "═"*50)
    print("🚀 Nanobot 本地轻量版聊天界面已启动")
    
    print("\n📡 WebSocket 桥接服务:")
    print(f"   Agent 配置地址: ws://127.0.0.1:{port}")
    
    print("\n🌐 Web 界面访问地址:")
    print(f"   本机访问: http://127.0.0.1:{ui_port}")
    if lan_ip:
        print(f"   局域网  : http://{lan_ip}:{ui_port}")
    
    print("═"*50 + "\n")
    
    async with websockets.serve(handler, "0.0.0.0", port, ping_interval=None):
        await asyncio.Future()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n服务已停止")