#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
自动学习模块
机器人在运行过程中自动记录和学习用户的说话风格
"""

import json
import os
from collections import Counter
import re

# 学习数据存储路径
LEARNING_DATA_DIR = "learning_data"
USER_PROFILES_FILE = os.path.join(LEARNING_DATA_DIR, "user_profiles.json")


def ensure_learning_dir():
    """确保学习数据目录存在"""
    if not os.path.exists(LEARNING_DATA_DIR):
        os.makedirs(LEARNING_DATA_DIR)


def load_user_profiles():
    """加载用户画像数据"""
    ensure_learning_dir()
    if os.path.exists(USER_PROFILES_FILE):
        try:
            with open(USER_PROFILES_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_user_profiles(profiles):
    """保存用户画像数据"""
    ensure_learning_dir()
    with open(USER_PROFILES_FILE, 'w', encoding='utf-8') as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)


def record_user_message(user_id, nickname, message):
    """记录用户发言"""
    profiles = load_user_profiles()
    
    if user_id not in profiles:
        profiles[user_id] = {
            'nickname': nickname,
            'messages': [],
            'style_generated': False
        }
    
    # 添加消息
    if message and len(message) > 1:
        profiles[user_id]['messages'].append(message)
        # 只保留最近200条消息
        if len(profiles[user_id]['messages']) > 200:
            profiles[user_id]['messages'] = profiles[user_id]['messages'][-200:]
    
    save_user_profiles(profiles)
    return len(profiles[user_id]['messages'])


def analyze_user_style(user_id):
    """分析用户的说话风格"""
    profiles = load_user_profiles()
    
    if user_id not in profiles:
        return None
    
    user_data = profiles[user_id]
    messages = user_data.get('messages', [])
    
    if len(messages) < 10:
        return None  # 消息太少，无法分析
    
    # 分析说话风格
    all_words = []
    short_msgs = []
    msg_lengths = []
    
    for msg in messages:
        # 提取中文词语
        words = re.findall(r'[\u4e00-\u9fff]+', msg)
        all_words.extend(words)
        
        # 收集短消息
        if 2 <= len(msg) <= 15:
            short_msgs.append(msg)
        
        msg_lengths.append(len(msg))
    
    # 统计词频
    word_counter = Counter(all_words)
    common_words = [w for w, c in word_counter.most_common(15) if len(w) >= 2 and c >= 2]
    
    # 统计常用短语
    msg_counter = Counter(short_msgs)
    common_phrases = [m for m, c in msg_counter.most_common(10) if c >= 2]
    
    # 计算平均消息长度
    avg_length = sum(msg_lengths) / len(msg_lengths) if msg_lengths else 0
    
    # 判断风格特征
    style_features = []
    
    if avg_length < 8:
        style_features.append("说话非常简洁，喜欢用短句")
    elif avg_length < 15:
        style_features.append("说话简洁明了")
    elif avg_length < 25:
        style_features.append("表达清晰完整")
    else:
        style_features.append("说话详细，喜欢解释")
    
    # 检查是否有语气词
    if any(w in ''.join(messages) for w in ['哈哈', '嘿嘿', '呵呵', '233', '笑死']):
        style_features.append("喜欢用笑声表达")
    
    if any(w in ''.join(messages) for w in ['yyds', '绝了', '绷', '典', '孝']):
        style_features.append("常用网络用语")
    
    # 生成人设描述
    persona = f"""## 说话风格：
- {chr(10) + '- '.join(style_features)}
- 常用词语：{', '.join(common_words[:8]) if common_words else '无特别常用词'}

## 参考发言样本（模仿这种风格）：
"""
    
    if common_phrases:
        for i, phrase in enumerate(common_phrases[:8], 1):
            persona += f'{i}. "{phrase}"\n'
    else:
        persona += '1. "好的"\n2. "收到"\n3. "哈哈"\n'
    
    # 标记已生成风格
    profiles[user_id]['style_generated'] = True
    save_user_profiles(profiles)
    
    return persona


def get_learning_status(user_id):
    """获取用户学习状态"""
    profiles = load_user_profiles()
    
    if user_id not in profiles:
        return {'count': 0, 'ready': False}
    
    count = len(profiles[user_id].get('messages', []))
    return {
        'count': count,
        'ready': count >= 10
    }


def generate_full_persona(user_id, bot_name="AI助手"):
    """生成完整的人设描述"""
    style = analyze_user_style(user_id)
    
    if not style:
        return None
    
    persona = f"""你是一个AI助手，名叫{bot_name}。

{style}

## 注意事项：
- 保持自然，不要刻意模仿
- 回复要像真人聊天，不要太正式
- 适当使用参考样本中的表达方式
"""
    return persona


if __name__ == '__main__':
    # 测试代码
    print("自动学习模块已加载")
    print("此模块会在机器人运行时自动记录发言并学习风格")
