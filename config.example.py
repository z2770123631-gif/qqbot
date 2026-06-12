# QQ AI聊天机器人配置文件

# DeepSeek API配置
DEEPSEEK_API_KEY = "your_api_key_here"
DEEPSEEK_API_BASE = "https://api.deepseek.com"
MODEL_NAME = "deepseek-chat"

# NapCat WebSocket配置
WS_URL = "ws://127.0.0.1:3001"
ACCESS_TOKEN = ""

# 机器人设置
BOT_NAME = "AI助手"
MAX_HISTORY = 10

# 群聊设置
GROUP_AT_ONLY = True

# 机器人人设
BOT_PERSONA = """
你是一个AI助手，名叫{bot_name}。

## 你的说话风格：
- 说话简洁直接，不啰嗦
- 回复不要太长，一般1-3句话
- 语气友好但不油腻

## 参考发言样本：
1. "好的"
2. "哈哈"
3. "收到"
"""

# 日志设置
LOG_ENABLED = True
LOG_FILE = "bot.log"
