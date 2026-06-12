#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
QQ AI聊天机器人
基于NapCat(OneBot协议)和DeepSeek API实现
"""

import json
import time
import logging
import asyncio
import websockets
from openai import OpenAI
from config import (
    DEEPSEEK_API_KEY,
    DEEPSEEK_API_BASE,
    MODEL_NAME,
    BOT_NAME,
    MAX_HISTORY,
    WS_URL,
    ACCESS_TOKEN,
    GROUP_AT_ONLY,
    BOT_PERSONA,
    LOG_ENABLED,
    LOG_FILE
)
from auto_learn import record_user_message, get_learning_status, generate_full_persona

if LOG_ENABLED:
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
logger = logging.getLogger(__name__)

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_API_BASE
)

user_histories = {}


def get_user_history(user_id):
    if user_id not in user_histories:
        user_histories[user_id] = []
    return user_histories[user_id]


def add_to_history(user_id, role, content):
    history = get_user_history(user_id)
    history.append({"role": role, "content": content})
    if len(history) > MAX_HISTORY * 2:
        history = history[-(MAX_HISTORY * 2):]
        user_histories[user_id] = history


def clear_history(user_id):
    if user_id in user_histories:
        del user_histories[user_id]


def chat_with_ai(user_id, message):
    try:
        add_to_history(user_id, "user", message)
        system_prompt = BOT_PERSONA.format(bot_name=BOT_NAME)
        messages = [
            {"role": "system", "content": system_prompt},
            *get_user_history(user_id)
        ]
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )
        ai_reply = response.choices[0].message.content
        add_to_history(user_id, "assistant", ai_reply)
        if LOG_ENABLED:
            logger.info(f"用户 {user_id}: {message}")
            logger.info(f"AI回复: {ai_reply}")
        return ai_reply
    except Exception as e:
        error_msg = f"AI服务出错: {str(e)}"
        if LOG_ENABLED:
            logger.error(error_msg)
        return error_msg


async def send_action(ws, action, params=None):
    """发送OneBot API请求"""
    msg = {"action": action}
    if params:
        msg["params"] = params
    msg["echo"] = str(int(time.time() * 1000))
    try:
        await ws.send(json.dumps(msg))
        print(f"[DEBUG] 发送API请求: {action}")
        response = await ws.recv()
        result = json.loads(response)
        print(f"[DEBUG] API响应: {result}")
        return result
    except Exception as e:
        print(f"[ERROR] API请求失败: {e}")
        return None


async def send_private_msg(ws, user_id, message):
    """发送私聊消息"""
    await send_action(ws, "send_private_msg", {
        "user_id": user_id,
        "message": message
    })


async def send_group_msg(ws, group_id, message, at_user_id=None):
    """发送群消息"""
    if at_user_id:
        message = [
            {"type": "at", "data": {"qq": str(at_user_id)}},
            {"type": "text", "data": {"text": " " + message}}
        ]
    print(f"[DEBUG] 发送群消息: group={group_id}, msg={message}")
    result = await send_action(ws, "send_group_msg", {
        "group_id": group_id,
        "message": message
    })
    return result


async def handle_message(ws, event):
    """处理接收到的消息"""
    msg_type = event.get("message_type")
    user_id = event.get("user_id")
    raw_message = event.get("raw_message", "") or event.get("message", "")
    sender = event.get("sender", {})
    nickname = sender.get("nickname", "未知")

    # 调试：打印所有接收到的消息
    print(f"[DEBUG] 收到消息: type={msg_type}, user={user_id}, raw={raw_message}")

    if msg_type == "private":
        user_key = f"private_{user_id}"
        text = raw_message if isinstance(raw_message, str) else ""
    elif msg_type == "group":
        group_id = event.get("group_id")
        message_list = event.get("message", [])
        if isinstance(message_list, list):
            text = ""
            for seg in message_list:
                if seg.get("type") == "text":
                    text += seg.get("data", {}).get("text", "")
        else:
            text = str(message_list)
        text = text.strip()

        if GROUP_AT_ONLY:
            is_at = any(
                seg.get("type") == "at" and str(seg.get("data", {}).get("qq", "")) == str(event.get("self_id", ""))
                for seg in (message_list if isinstance(message_list, list) else [])
            )
            print(f"[DEBUG] 群消息: text={text}, is_at={is_at}, self_id={event.get('self_id')}")
            if not is_at and text not in ['帮助', 'help', '清除历史', 'clear', '重置']:
                print(f"[DEBUG] 未@机器人，跳过")
                return

        user_key = f"group_{group_id}_{user_id}"
    else:
        return

    text = text.strip()
    if not text:
        return

    if text.lower() in ['清除历史', 'clear', '重置']:
        clear_history(user_key)
        reply = "[完成] 对话历史已清除。"
        if msg_type == "private":
            await send_private_msg(ws, user_id, reply)
        else:
            await send_group_msg(ws, group_id, reply, user_id)
        return

    if text.lower() in ['帮助', 'help', '功能']:
        reply = f"""[{BOT_NAME}] 功能说明：
1. 直接发消息即可与AI对话
2. 群聊中@机器人触发回复
3. 发送"清除历史"重置对话
4. 发送"学习状态"查看学习进度
5. 发送"生成人设"生成我的说话风格
6. 发送"帮助"查看此说明"""
        if msg_type == "private":
            await send_private_msg(ws, user_id, reply)
        else:
            await send_group_msg(ws, group_id, reply, user_id)
        return
    
    if text.lower() in ['学习状态', '学习进度']:
        status = get_learning_status(user_id)
        if status['count'] == 0:
            reply = f"[学习] 还没有记录到你的发言，多和我聊天吧！"
        elif status['ready']:
            reply = f"[学习] 已记录 {status['count']} 条你的发言，可以生成人设了！发送\"生成人设\"试试"
        else:
            reply = f"[学习] 已记录 {status['count']} 条你的发言，还需要 {10 - status['count']} 条才能生成人设"
        if msg_type == "private":
            await send_private_msg(ws, user_id, reply)
        else:
            await send_group_msg(ws, group_id, reply, user_id)
        return
    
    if text.lower() in ['生成人设', '学习我的风格']:
        persona = generate_full_persona(user_id, BOT_NAME)
        if persona:
            reply = f"[学习] 已根据你的发言生成人设：\n\n{persona}\n\n请将以上内容复制到 config.py 的 BOT_PERSONA 中，然后重启机器人。"
        else:
            reply = f"[学习] 还需要更多你的发言才能生成人设，继续和我聊天吧！"
        if msg_type == "private":
            await send_private_msg(ws, user_id, reply)
        else:
            await send_group_msg(ws, group_id, reply, user_id)
        return

    print(f"[{nickname}] {text}")
    
    # 记录用户发言（用于学习）
    msg_count = record_user_message(user_id, nickname, text)
    if msg_count % 20 == 0 and msg_count > 0:
        status = get_learning_status(user_id)
        if status['ready']:
            print(f"[学习] 已记录用户 {nickname} 的 {msg_count} 条消息，可以生成人设")
    
    reply = chat_with_ai(user_key, text)
    print(f"[{BOT_NAME}] {reply}")

    if msg_type == "private":
        print(f"[DEBUG] 发送私聊回复")
        await send_private_msg(ws, user_id, reply)
    else:
        print(f"[DEBUG] 发送群聊回复: group_id={group_id}, user_id={user_id}")
        await send_group_msg(ws, group_id, reply, user_id)


async def main():
    print(f"""
╔══════════════════════════════════════════════════════════════╗
║                   QQ AI聊天机器人                            ║
║                   (基于NapCat + DeepSeek)                    ║
║                                                              ║
║  使用说明:                                                   ║
║     1. 先启动NapCat并登录QQ                                 ║
║     2. 运行此程序连接NapCat                                  ║
║     3. 好友/群发消息即可自动回复                             ║
║                                                              ║
║  命令:                                                       ║
║     - 发送"帮助"查看功能说明                                ║
║     - 发送"清除历史"重置对话                                ║
║     - 按 Ctrl+C 退出程序                                    ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)

    if DEEPSEEK_API_KEY == "your_api_key_here":
        print("[错误] 请先在config.py中配置DeepSeek API Key!")
        return

    print("[启动] 正在连接NapCat...")
    print(f"[地址] {WS_URL}")

    headers = {}
    if ACCESS_TOKEN:
        headers["Authorization"] = f"Bearer {ACCESS_TOKEN}"

    try:
        async with websockets.connect(WS_URL, additional_headers=headers) as ws:
            print("[成功] 已连接到NapCat!")
            print(f"[就绪] {BOT_NAME}已就绪，开始监听消息...")
            print("[退出] 按 Ctrl+C 退出")

            while True:
                try:
                    msg = await ws.recv()
                    event = json.loads(msg)

                    if event.get("post_type") == "message":
                        asyncio.create_task(handle_message(ws, event))

                except websockets.ConnectionClosed:
                    print("[断开] 与NapCat的连接已断开，5秒后重连...")
                    await asyncio.sleep(5)
                    break

                except Exception as e:
                    if LOG_ENABLED:
                        logger.error(f"处理消息异常: {str(e)}")
                    continue

    except ConnectionRefusedError:
        print("[错误] 无法连接到NapCat！")
        print("[提示] 请确保:")
        print("   1. NapCat已启动")
        print("   2. WebSocket地址正确 (config.py中的WS_URL)")
        print("   3. NapCat的WebSocket端口与配置一致")
    except Exception as e:
        print(f"[错误] {str(e)}")


if __name__ == '__main__':
    asyncio.run(main())
