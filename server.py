#!/usr/bin/env python3
import asyncio
import json
import websockets
import logging

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s', datefmt='%H:%M:%S')
logger = logging.getLogger("Bridge")

# 全局变量
nanobot_ws = None
ui_clients = set()

async def broadcast_status():
    """向所有 UI 客户端广播当前 Nanobot 的连接状态"""
    if not ui_clients:
        return
    
    status_msg = json.dumps({
        "type": "status",
        "connected": nanobot_ws is not None
    })
    
    # 向所有连接的浏览器发送状态
    for client in ui_clients:
        try:
            await client.send(status_msg)
        except:
            pass

async def handler(websocket):
    global nanobot_ws
    
    # 获取连接路径
    path = websocket.request.path
    
    if path == '/ui':
        ui_clients.add(websocket)
        logger.info(f"💻 UI界面已连接 (当前在线: {len(ui_clients)})")
        # UI 刚连上来时，立即告诉它当前 Nanobot 在不在
        await websocket.send(json.dumps({
            "type": "status",
            "connected": nanobot_ws is not None
        }))
    else:
        # 假设非 /ui 的连接都是 Nanobot
        nanobot_ws = websocket
        logger.info("🤖 Nanobot 核心已连接!")
        await broadcast_status() # 广播：Nanobot 来了

    try:
        async for message in websocket:
            # === 如果消息来自 UI ===
            if websocket in ui_clients:
                if nanobot_ws:
                    try:
                        await nanobot_ws.send(message)
                    except:
                        # 发送失败通常意味着 Nanobot 断了
                        await broadcast_status()
                else:
                    # 如果 Nanobot 没连，回传一个错误提示给 UI（可选）
                    pass
            
            # === 如果消息来自 Nanobot ===
            elif websocket == nanobot_ws:
                # 广播给所有 UI
                if ui_clients:
                    # Nanobot 发来的消息通常是 JSON，直接转发
                    for client in ui_clients:
                        try:
                            await client.send(message)
                        except:
                            pass

    except websockets.exceptions.ConnectionClosed:
        pass
    except Exception as e:
        logger.error(f"连接错误: {e}")
    finally:
        # 清理连接
        if websocket in ui_clients:
            ui_clients.remove(websocket)
            logger.info("💻 UI界面断开")
        elif websocket == nanobot_ws:
            nanobot_ws = None
            logger.warning("⚠️ Nanobot 断开连接")
            # 必须用 create_task 因为 finally 里 await 可能有问题，或者直接调用
            await broadcast_status() # 广播：Nanobot 走了

async def main():
    logger.info("🚀 Bridge Server 启动在 :3001")
    async with websockets.serve(handler, "0.0.0.0", 3001, ping_interval=None):
        await asyncio.Future()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass