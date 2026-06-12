#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
聊天记录分析工具
分析你的聊天记录，提取说话风格
"""

import re
from collections import Counter

def analyze_chat_style(chat_file, your_name):
    """
    分析聊天记录，提取说话风格
    
    参数:
        chat_file: 聊天记录文件路径
        your_name: 你在聊天中的昵称
    """
    try:
        with open(chat_file, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"[错误] 找不到文件: {chat_file}")
        return None
    
    # 提取你的发言
    lines = content.split('\n')
    your_messages = []
    
    for line in lines:
        # 匹配格式: "昵称: 消息内容" 或 "昵称 ：消息内容"
        if your_name in line:
            # 提取消息内容
            msg = re.sub(r'^.*?[:：]\s*', '', line).strip()
            if msg and len(msg) > 1:
                your_messages.append(msg)
    
    if not your_messages:
        print(f"[错误] 没有找到'{your_name}'的发言")
        return None
    
    print(f"[成功] 找到 {len(your_messages)} 条你的发言")
    
    # 分析说话风格
    style = analyze_style(your_messages)
    
    return style


def analyze_style(messages):
    """分析说话风格"""
    
    # 统计常用词
    all_words = []
    short_msgs = []  # 短消息（常用表达）
    
    for msg in messages:
        # 提取中文词语
        words = re.findall(r'[\u4e00-\u9fff]+', msg)
        all_words.extend(words)
        
        # 收集短消息（2-10个字）
        if 2 <= len(msg) <= 10:
            short_msgs.append(msg)
    
    # 统计词频
    word_counter = Counter(all_words)
    common_words = word_counter.most_common(20)
    
    # 统计常用短消息
    msg_counter = Counter(short_msgs)
    common_msgs = msg_counter.most_common(10)
    
    # 分析特征
    features = {
        'common_words': common_words,
        'common_phrases': common_msgs,
        'avg_length': sum(len(m) for m in messages) / len(messages),
        'total_messages': len(messages)
    }
    
    return features


def generate_persona(features, bot_name="AI助手"):
    """根据分析结果生成人设描述"""
    
    if not features:
        return None
    
    # 提取常用词
    common_words = [word for word, count in features['common_words'][:10] if count >= 2]
    
    # 提取常用短语
    common_phrases = [msg for msg, count in features['common_phrases'][:5] if count >= 2]
    
    # 判断说话风格
    avg_len = features['avg_length']
    
    style_desc = []
    
    if avg_len < 10:
        style_desc.append("说话简洁，喜欢用短句")
    elif avg_len < 20:
        style_desc.append("说话适中，表达清晰")
    else:
        style_desc.append("说话详细，喜欢解释")
    
    # 生成人设
    persona = f"""你是一个AI助手，名叫{bot_name}。

## 你的说话风格：
- {', '.join(style_desc)}
- 常用词语：{', '.join(common_words[:5]) if common_words else '无'}

## 参考发言样本（模仿这种风格）：
"""
    
    if common_phrases:
        for i, phrase in enumerate(common_phrases[:5], 1):
            persona += f'{i}. "{phrase}"\n'
    else:
        persona += '1. "好的"\n2. "哈哈"\n3. "没问题"\n'
    
    return persona


def main():
    """主函数"""
    print("""
╔══════════════════════════════════════════════════════════════╗
║                   聊天记录分析工具                           ║
║                                                              ║
║  功能：分析你的聊天记录，提取说话风格                       ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
    """)
    
    # 获取文件路径
    chat_file = input("[输入] 聊天记录文件路径: ").strip()
    your_name = input("[输入] 你在聊天中的昵称: ").strip()
    bot_name = input("[输入] 机器人名称 (默认: AI助手): ").strip() or "AI助手"
    
    # 分析聊天记录
    features = analyze_chat_style(chat_file, your_name)
    
    if features:
        # 生成人设
        persona = generate_persona(features, bot_name)
        
        print("\n" + "="*50)
        print("[生成的人设描述]")
        print("="*50)
        print(persona)
        print("="*50)
        
        # 保存到文件
        save_path = "generated_persona.txt"
        with open(save_path, 'w', encoding='utf-8') as f:
            f.write(persona)
        print(f"\n[保存] 人设已保存到: {save_path}")
        print("[使用] 请将人设内容复制到 config.py 的 BOT_PERSONA 中")


if __name__ == '__main__':
    main()
