# QQ AI智能聊天机器人

一个基于NapCat和DeepSeek大模型的QQ智能聊天机器人，支持私聊和群聊自动回复。

## 功能特点

- 私聊自动回复
- 群聊@机器人回复
- 多轮对话上下文
- DeepSeek AI智能对话
- 自动学习用户说话风格
- 自定义机器人人设

## 技术栈

- Python 3.10+
- NapCat (OneBot协议)
- DeepSeek API
- websockets

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置

复制 `config.example.py` 为 `config.py`，填入你的配置：

```bash
cp config.example.py config.py
```

### 3. 启动

```bash
python main.py
```

或者双击 `启动机器人.bat`

## 使用命令

| 命令 | 功能 |
|------|------|
| 帮助 | 查看功能说明 |
| 清除历史 | 重置对话 |
| 学习状态 | 查看学习进度 |
| 生成人设 | 生成说话风格 |

## 项目结构

```
qq-bot/
├── main.py           # 主程序
├── config.py         # 配置文件（需自行创建）
├── config.example.py # 配置示例
├── auto_learn.py     # 自动学习模块
├── analyze_chat.py   # 聊天记录分析工具
├── requirements.txt  # 依赖列表
├── 启动机器人.bat    # 启动脚本
├── .gitignore        # Git忽略文件
└── README.md         # 项目说明
```

## 配置说明

在 `config.py` 中配置以下内容：

```python
# DeepSeek API Key
DEEPSEEK_API_KEY = "your_api_key"

# NapCat WebSocket地址
WS_URL = "ws://127.0.0.1:3001"

# 机器人人设
BOT_PERSONA = """
你的自定义人设...
"""
```

## 更新日志

见 [CHANGELOG.md](CHANGELOG.md)

## 许可证

MIT License
