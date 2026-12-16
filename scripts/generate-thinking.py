#!/usr/bin/env python3
"""
Math Thinking - Daily Thinking Training HTML Generator

Generates standalone HTML thinking training pages for a 5-year-old,
complementing the daily math practice. Targets 上海实验小学幼升小 exam prep.

Usage:
    python3 generate-thinking.py [date] [--output-dir DIR]
"""

import sys
import os
import json
import random
import hashlib
from datetime import date

# Import validation expert
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from validate import validate_thinking_questions, print_validation_report

HISTORY_FILE = '/Users/solomon/workspace/QoderWork/math-magic/question-history.json'

def load_history():
    """Load question history for deduplication."""
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return {"used_questions": {"thinking": {}}, "last_date": ""}

def save_history(history):
    """Save question history."""
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
    with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

def hash_question(q):
    """Generate a unique hash for a question."""
    key_parts = []
    if 'equation' in q:
        key_parts.append(('equation', q['equation']))
    if 'scene' in q:
        key_parts.append(('scene', q['scene']))
    if 'question' in q:
        key_parts.append(('question', q['question']))
    if 'answer' in q:
        key_parts.append(('answer', str(q['answer'])))
    if 'options' in q:
        key_parts.append(('options', str(q['options'])))
    raw = json.dumps(key_parts, ensure_ascii=False, sort_keys=True)
    return hashlib.md5(raw.encode('utf-8')).hexdigest()

START_DATE = date(2026, 4, 14)

def date_based_seed(d):
    """Generate a richer date-based seed with more entropy per day."""
    return int(hashlib.md5(f"thinking-{d.isoformat()}".encode()).hexdigest(), 16) % (2**31)

THEMES = {
    0: {'name': '超市购物', 'emoji': '🛒'},
    1: {'name': '太空探险', 'emoji': '🚀'},
    2: {'name': '海底世界', 'emoji': '🌊'},
    3: {'name': '动物园', 'emoji': '🦁'},
    4: {'name': '魔法城堡', 'emoji': '🏰'},
}

WEEKDAY_ZH = ['星期一', '星期二', '星期三', '星期四', '星期五', '星期六', '星期日']

def get_week_number(d):
    delta = (d - START_DATE).days
    return max(1, (delta // 7) + 1)

def get_day_in_week(d):
    """Get which day of the week (0=Mon, 4=Fri) for within-week progression."""
    return min(d.weekday(), 4)

def get_difficulty(week, day_in_week=0):
    """Get difficulty with within-week progression.
    
    Within each difficulty tier:
    - Mon/Tue: use lower end of number ranges
    - Wed/Thu: standard ranges  
    - Fri: upper ranges, sometimes preview next tier
    """
    if week <= 2: return 'week1_2'
    elif week <= 4: return 'week3_4'
    elif week <= 6: return 'week5_6'
    elif week <= 8: return 'week7_8'
    elif week <= 10: return 'week9_10'
    elif week <= 12: return 'week11_12'
    elif week <= 33: return 'week13_plus'
    # Phase 3: slow Grade-2 ramp (weeks 34+; 大班刚接触乘法，循序渐进，乘除题量逐周递增)
    elif week <= 36: return 'g2_mul_intro'
    elif week <= 39: return 'g2_mul_easy'
    elif week <= 42: return 'g2_mul_build'
    elif week <= 45: return 'g2_mul_div_intro'
    elif week <= 48: return 'g2_mul_div'
    elif week <= 51: return 'g2_remainder'
    elif week <= 54: return 'g2_mixed_ops'
    elif week <= 57: return 'g2_10000'
    else: return 'g2_mastery'

# ============ Dynamic Question Templates ============

# Word problem scene pools — diverse scenarios, completely different from Math Magic
# Math Magic uses: space/ocean fantasy items (火箭模型/太空种子/银河鱼)
# Math Thinking uses: real-life everyday objects (food, transport, sports, nature, etc.)
WORD_PROBLEM_SCENES = {
    'add_then_sub': [
        # Food & kitchen
        ('妈妈做了 {base} 个饺子🥟', '家人吃了 {sub} 个', '妈妈又做了 {add} 个', '现在盘子里有几个饺子？'),
        ('烤箱里有 {base} 块蛋糕🎂', '拿走了 {sub} 块', '又烤了 {add} 块', '烤箱里有几块蛋糕？'),
        ('碗里有 {base} 个汤圆🥣', '吃了 {sub} 个', '妈妈又盛了 {add} 个', '现在碗里有几个汤圆？'),
        ('桌上有 {base} 个包子🫓', '吃了 {sub} 个', '奶奶又蒸了 {add} 个', '桌上有几个包子？'),
        ('锅里有 {base} 个粽子🫔', '早上吃了 {sub} 个', '中午又煮了 {add} 个', '锅里有几个粽子？'),
        # Transport
        ('公交车上有 {base} 个人 🚌', '到站下了 {sub} 个人', '又上来了 {add} 个人', '现在车上有几个人？'),
        ('地铁站台有 {base} 个人 🚇', '走了 {sub} 个人', '又来了一群人 {add} 个', '现在站台上有几个人？'),
        ('火车上有 {base} 个乘客 🚄', '下车了 {sub} 个', '又上车 {add} 个', '火车上有几个乘客？'),
        # Sports
        ('操场上有 {base} 个足球 ⚽', '被踢走了 {sub} 个', '又拿来 {add} 个', '现在操场上还有几个足球？'),
        ('体育馆有 {base} 个篮球 🏀', '借走了 {sub} 个', '又买来 {add} 个', '现在体育馆有几个篮球？'),
        ('体育器材室有 {base} 根跳绳 🪢', '坏了 {sub} 根', '又买了 {add} 根', '现在有几根跳绳？'),
        # Nature
        ('花园里有 {base} 只蝴蝶 🦋', '飞走了 {sub} 只', '又飞来 {add} 只', '现在花园里有几只蝴蝶？'),
        ('草地上有 {base} 只兔子 🐇', '跑了 {sub} 只', '又来了 {add} 只', '现在草地上有几只兔子？'),
        ('池塘里有 {base} 只鸭子 🦆', '游走了 {sub} 只', '又来了 {add} 只', '现在池塘里有几只鸭子？'),
        ('树枝上有 {base} 只小鸟 🐦', '飞走了 {sub} 只', '又飞来 {add} 只', '树上有几只小鸟？'),
        # Shopping
        ('商店货架上有 {base} 瓶牛奶 🥛', '卖掉了 {sub} 瓶', '又补货 {add} 瓶', '现在货架上有几瓶牛奶？'),
        ('购物车里有 {base} 件商品 🛒', '退回了 {sub} 件', '又放了 {add} 件', '现在购物车里有几件商品？'),
        ('水果摊有 {base} 个西瓜 🍉', '卖掉了 {sub} 个', '又运来 {add} 个', '水果摊有几个西瓜？'),
    ],
    'sub_then_add': [
        # Food
        ('冰箱里有 {base} 个鸡蛋 🥚', '用了 {sub} 个做蛋糕', '又买了 {add} 个', '现在冰箱里有几个鸡蛋？'),
        ('水果盘里有 {base} 个香蕉 🍌', '吃了 {sub} 个', '妈妈又买了 {add} 个', '现在盘子里有几个香蕉？'),
        ('橱柜里有 {base} 个苹果 🍎', '吃了 {sub} 个', '爸爸又买了 {add} 个', '橱柜里有几个苹果？'),
        ('冰箱里有 {base} 瓶可乐 🥤', '喝了 {sub} 瓶', '妈妈又买了 {add} 瓶', '现在有几瓶可乐？'),
        # Nature
        ('花丛里有 {base} 只蜜蜂 🐝', '飞走了 {sub} 只', '又来了 {add} 只', '现在花丛里有几只蜜蜂？'),
        ('河里有 {base} 条鱼 🐟', '游走了 {sub} 条', '又游来 {add} 条', '现在河里有几条鱼？'),
        # Daily life
        ('书架上有 {base} 本书 📚', '借走了 {sub} 本', '还回来 {add} 本', '现在书架上有几本书？'),
        ('停车场有 {base} 辆车 🚗', '开走了 {sub} 辆', '又来了 {add} 辆', '现在停车场有几辆车？'),
        # Animals
        ('鸡窝里有 {base} 个鸡蛋 🐔', '拿走了 {sub} 个', '母鸡又下了 {add} 个', '现在鸡窝里有几个蛋？'),
        ('猫窝里有 {base} 条小鱼干 🐱', '小猫吃了 {sub} 条', '主人又放了 {add} 条', '现在猫窝里有几条鱼干？'),
        ('狗窝里有 {base} 根骨头 🦴', '小狗叼走了 {sub} 根', '主人又放了 {add} 根', '现在狗窝里有几根骨头？'),
    ],
    'sub_then_sub': [
        # Food
        ('袋子里有 {base} 个苹果 🍎', '上午吃了 {sub} 个', '下午吃了 {extra} 个', '袋子里还剩几个苹果？'),
        ('罐子里有 {base} 块巧克力 🍫', '小明吃了 {sub} 块', '小红吃了 {extra} 块', '罐子里还剩几块巧克力？'),
        ('盘子里有 {base} 块西瓜 🍉', '弟弟吃了 {sub} 块', '妹妹吃了 {extra} 块', '还剩几块西瓜？'),
        ('锅里有 {base} 个汤圆 🥣', '早上吃了 {sub} 个', '中午吃了 {extra} 个', '锅里还剩几个汤圆？'),
        ('餐桌上有 {base} 个橘子 🍊', '爸爸吃了 {sub} 个', '妈妈吃了 {extra} 个', '还剩几个橘子？'),
        ('零食柜有 {base} 包薯片 🥔', '哥哥吃了 {sub} 包', '姐姐吃了 {extra} 包', '零食柜还剩几包薯片？'),
        # Stationery
        ('笔袋里有 {base} 支铅笔 ✏️', '用掉了 {sub} 支', '又丢了 {extra} 支', '笔袋里还剩几支铅笔？'),
        ('书架上有 {base} 本漫画书 📖', '借给同学 {sub} 本', '又借给邻居 {extra} 本', '书架上还剩几本漫画书？'),
        # Toys
        ('玩具箱里有 {base} 个积木 🧱', '拿出来搭房子用了 {sub} 个', '搭桥又用了 {extra} 个', '还剩几个积木？'),
        ('气球架上有 {base} 个气球 🎈', '破了 {sub} 个', '又飞走了 {extra} 个', '还剩几个气球？'),
    ],
    'two_step': [
        # Nature
        ('果园里有 {base} 棵苹果树 🌳', '又种了 {add} 棵', '砍掉了 {sub} 棵老树', '果园里现在有几棵苹果树？'),
        ('花坛里有 {base} 朵玫瑰 🌹', '又开了 {add} 朵', '摘了 {sub} 朵送给老师', '花坛里现在有几朵玫瑰？'),
        # Food
        ('篮子里有 {base} 个鸡蛋 🥚', '母鸡又下了 {add} 个', '拿走了 {sub} 个做菜', '篮子里现在有几个鸡蛋？'),
        ('鱼缸里有 {base} 条金鱼 🐠', '又买了 {add} 条', '送了 {sub} 条给朋友', '鱼缸里有几条金鱼？'),
        # Shopping
        ('玩具店里有 {base} 个小汽车 🚙', '进货了 {add} 个', '卖掉了 {sub} 个', '店里现在有几个小汽车？'),
        # School
        ('教室里有 {base} 张桌子 🪑', '搬来了 {add} 张', '搬走了 {sub} 张旧的', '教室里有几张桌子？'),
        ('图书角有 {base} 本绘本 📕', '同学捐了 {add} 本', '借走了 {sub} 本', '图书角现在有几本绘本？'),
        # Animals
        ('农场里有 {base} 只小鸡 🐥', '又孵了 {add} 只', '送走了 {sub} 只', '农场里有几只小鸡？'),
        ('鸟窝里有 {base} 个鸟蛋 🥚', '又生了 {add} 个', '被风吹走了 {sub} 个', '鸟窝里有几个鸟蛋？'),
        ('羊圈里有 {base} 只小羊 🐑', '出生了 {add} 只', '卖了 {sub} 只', '羊圈里有几只小羊？'),
    ],
    'three_step': [
        # Food
        ('厨房里有 {base} 个番茄 🍅', '做菜用了 {sub} 个', '妈妈又买了 {add} 个', '做汤又用了 {extra} 个', '厨房里现在有几个番茄？'),
        ('冰箱里有 {base} 瓶果汁 🧃', '喝了 {sub} 瓶', '又买了 {add} 瓶', '请客人喝了 {extra} 瓶', '冰箱里有几瓶果汁？'),
        ('袋子里有 {base} 个橘子 🍊', '吃了 {sub} 个', '又买了 {add} 个', '分给朋友 {extra} 个', '袋子里有几个橘子？'),
        # Stationery
        ('文具盒里有 {base} 支彩笔 🖍️', '丢了 {sub} 支', '又买了 {add} 支', '借给同学 {extra} 支', '文具盒里有几支彩笔？'),
        # Nature
        ('花园里有 {base} 朵花 🌻', '枯萎了 {sub} 朵', '又开了 {add} 朵', '摘了 {extra} 朵做花环', '花园里有几朵花？'),
        # Money
        ('存钱罐有 {base} 元钱 💰', '买了零食花了 {sub} 元', '帮妈妈做家务挣了 {add} 元', '买本子花了 {extra} 元', '存钱罐里有几元钱？'),
        ('钱包里有 {base} 元零花钱 💵', '买糖花了 {sub} 元', '奶奶给了 {add} 元', '买气球花了 {extra} 元', '钱包里还剩几元？'),
        # Transport
        ('公交车上有 {base} 个人 🚌', '第一站下了 {sub} 人', '又上了 {add} 人', '第二站下了 {extra} 人', '车上有几个人？'),
    ],
    'money': [
        ('小明有 {base} 元钱 💰', '买文具花了 {sub} 元', '帮妈妈扫地挣了 {extra} 元', '小明现在有几元钱？'),
        ('小红存了 {base} 元钱 🏦', '买冰淇淋花了 {sub} 元', '过年得了 {extra} 元压岁钱', '小红现在有几元钱？'),
        ('钱包里有 {base} 元钱 👛', '买水花了 {sub} 元', '卖废品挣了 {extra} 元', '现在钱包里有几元钱？'),
        ('小明的储蓄罐有 {base} 元 🐷', '捐给灾区 {sub} 元', '卖旧书得了 {extra} 元', '储蓄罐里有几元钱？'),
        ('奶奶给了小明 {base} 元 🧧', '买书花了 {sub} 元', '帮邻居收快递挣了 {extra} 元', '小明现在有几元钱？'),
        ('小明带了 {base} 元去春游 🎒', '买门票花了 {sub} 元', '捡瓶子卖了 {extra} 元', '小明现在有几元钱？'),
        ('小华有 {base} 元零花钱 🪙', '买铅笔花了 {sub} 元', '帮爸爸洗车挣了 {extra} 元', '小华有几元钱？'),
    ],
}

# Logic chain templates — 16 diverse scenarios covering animals, objects, people, sports, etc.
LOGIC_CHAIN_SCENES = [
    {
        'scene': '小猫说："我比小狗大。"<br>小兔说："我比小猫大。"<br>请问：谁最大？',
        'answer': 'c', 'answer_text': '小兔最大',
        'options': [('a', '🐱 小猫'), ('b', '🐶 小狗'), ('c', '🐰 小兔')],
        'tags': ['animal', 'size'],
    },
    {
        'scene': '小明说："我比小红矮。"<br>小华说："我比小明高，但比小红矮。"<br>请问：谁最高？',
        'answer': 'c', 'answer_text': '小红最高',
        'options': [('a', '👦 小明'), ('b', '🧒 小华'), ('c', '👧 小红')],
        'tags': ['height', 'person'],
    },
    {
        'scene': '西瓜说："我比哈密瓜重。"<br>菠萝说："我比西瓜轻，但比哈密瓜重。"<br>请问：谁最轻？',
        'answer': 'c', 'answer_text': '哈密瓜最轻',
        'options': [('a', '🍉 西瓜'), ('b', '🍍 菠萝'), ('c', '🍈 哈密瓜')],
        'tags': ['weight', 'fruit'],
    },
    {
        'scene': '哥哥说："我比弟弟大3岁。"<br>姐姐说："我比哥哥大2岁。"<br>请问：谁最小？',
        'answer': 'b', 'answer_text': '弟弟最小',
        'options': [('a', '👦 哥哥'), ('b', '👶 弟弟'), ('c', '👧 姐姐')],
        'tags': ['age', 'family'],
    },
    {
        'scene': 'A车说："我比B车跑得快。"<br>C车说："我比A车慢，但比B车快。"<br>请问：谁最慢？',
        'answer': 'b', 'answer_text': 'B车最慢',
        'options': [('a', '🏎️ A车'), ('b', '🚗 B车'), ('c', '🚙 C车')],
        'tags': ['speed', 'vehicle'],
    },
    {
        'scene': '大象说："我比老虎重。"<br>老虎说："我比狮子重。"<br>请问：谁最轻？',
        'answer': 'c', 'answer_text': '狮子最轻',
        'options': [('a', '🐘 大象'), ('b', '🐯 老虎'), ('c', '🦁 狮子')],
        'tags': ['weight', 'animal'],
    },
    {
        'scene': '铅笔说："我比橡皮长。"<br>尺子说："我比铅笔长。"<br>请问：谁最短？',
        'answer': 'b', 'answer_text': '橡皮最短',
        'options': [('a', '✏️ 铅笔'), ('b', '🧹 橡皮'), ('c', '📏 尺子')],
        'tags': ['length', 'stationery'],
    },
    {
        'scene': '西瓜说："我比南瓜重。"<br>南瓜说："我比哈密瓜重。"<br>请问：谁最重？',
        'answer': 'a', 'answer_text': '西瓜最重',
        'options': [('a', '🍉 西瓜'), ('b', '🍈 哈密瓜'), ('c', '🎃 南瓜')],
        'tags': ['weight', 'fruit'],
    },
    {
        'scene': '小猴跳了4下，小兔比小猴少跳1下，<br>小熊比小兔多跳3下。<br>请问：谁跳的次数最少？',
        'answer': 'b', 'answer_text': '小兔最少',
        'options': [('a', '🐵 小猴'), ('b', '🐰 小兔'), ('c', '🐻 小熊')],
        'tags': ['count', 'animal'],
    },
    {
        'scene': '小明跑了5圈操场，小红比小明多跑2圈，<br>小华比小红少跑1圈。<br>请问：谁跑得最多？',
        'answer': 'b', 'answer_text': '小红最多',
        'options': [('a', '👦 小明'), ('b', '👧 小红'), ('c', '🧒 小华')],
        'tags': ['distance', 'person'],
    },
    {
        'scene': '第一天看了5页书📖，第二天比第一天多看3页，<br>第三天比第二天少看2页。<br>请问：哪天看得最多？',
        'answer': 'b', 'answer_text': '第二天最多',
        'options': [('a', '📅 第一天'), ('b', '📅 第二天'), ('c', '📅 第三天')],
        'tags': ['count', 'reading'],
    },
    {
        'scene': '甲班有8个人参加运动会，乙班比甲班少3人，<br>丙班比乙班多5人。<br>请问：哪个班参加的人数最少？',
        'answer': 'b', 'answer_text': '乙班最少',
        'options': [('a', '🏫 甲班'), ('b', '🏫 乙班'), ('c', '🏫 丙班')],
        'tags': ['count', 'school'],
    },
    {
        'scene': '红气球有6个，黄气球比红气球少2个，<br>蓝气球比黄气球多4个。<br>请问：哪种气球最少？',
        'answer': 'b', 'answer_text': '黄气球最少',
        'options': [('a', '🔴 红气球'), ('b', '🟡 黄气球'), ('c', '🔵 蓝气球')],
        'tags': ['count', 'object'],
    },
    {
        'scene': '小猫吃了3条鱼，小狗比小猫多吃2条，<br>小兔比小狗少吃1条。<br>请问：谁吃得最多？',
        'answer': 'b', 'answer_text': '小狗最多',
        'options': [('a', '🐱 小猫'), ('b', '🐶 小狗'), ('c', '🐰 小兔')],
        'tags': ['count', 'animal'],
    },
    {
        'scene': '大树高8米，小树比大树矮3米，<br>中树比小树高2米。<br>请问：哪棵树最高？',
        'answer': 'a', 'answer_text': '大树最高',
        'options': [('a', '🌳 大树'), ('b', '🌲 小树'), ('c', '🌿 中树')],
        'tags': ['height', 'nature'],
    },
    {
        'scene': '火箭飞行需要9秒🚀，飞机比火箭慢3秒，<br>汽车比飞机慢2秒。<br>请问：哪个最快？',
        'answer': 'a', 'answer_text': '火箭最快',
        'options': [('a', '🚀 火箭'), ('b', '✈️ 飞机'), ('c', '🚗 汽车')],
        'tags': ['speed', 'transport'],
    },
]

# Queue problem scenarios — diverse contexts beyond 排队做操
QUEUE_SCENES = [
    ('小朋友们排队上车去春游 🚌', '小明前面有 {front} 个人', '后面有 {back} 个人', '这一队一共有几个小朋友？'),
    ('小朋友们排队买冰淇淋 🍦', '小红前面有 {front} 个人', '后面有 {back} 个人', '排队的一共有几个人？'),
    ('小动物们排队过桥 🌉', '小兔前面有 {front} 个小动物', '后面有 {back} 个小动物', '一共有几个小动物？'),
    ('小朋友们排队滑滑梯 🎢', '小华前面有 {front} 个人', '后面有 {back} 个人', '排队的一共有几个小朋友？'),
    ('小朋友们排队进电影院 🎬', '小明前面有 {front} 个人', '后面有 {back} 个人', '这一队一共有几个人？'),
    ('小动物们排队领礼物 🎁', '小熊前面有 {front} 个动物', '后面有 {back} 个动物', '一共有几个动物在排队？'),
    ('小朋们排队等荡秋千 🎠', '小美前面有 {front} 个人', '后面有 {back} 个人', '排队等荡秋千的一共有几个人？'),
    ('小朋友们排队领新书 📚', '小刚前面有 {front} 个人', '后面有 {back} 个人', '这一队一共有几个小朋友？'),
    ('小動物们排队洗澡 🛁', '小鸭前面有 {front} 个动物', '后面有 {back} 个动物', '一共有几个小动物在排队？'),
]

# ============ New Question Type Pools (for Q4/Q5/Q8/Q11 rotation) ============

# Q4 alternatives — number decomposition, odd/even, missing number
NUMBER_DECOMPOSE = [
    ('{num} 可以分成几和几？写出一种答案即可', '拆分数字'),
    ('用两个数相加得到 {num}，可以是几加几？', '凑数'),
    ('{num} 个苹果分给两个小朋友，每人至少分1个，有几种分法？（写出一种）', '分苹果'),
]

ODD_EVEN_POOL = [
    ('下面哪个数是单数（奇数）？', 'odd'),
    ('下面哪个数是双数（偶数）？', 'even'),
    ('下面哪个数和其他不一样？', 'different'),
]

# Q5 alternatives — find different, classify, size sorting
FIND_DIFFERENT_POOL = [
    {'items': ['🍎 苹果', '🍌 香蕉', '🐱 小猫', '🍊 橘子'], 'answer': 'c', 'answer_text': '🐱 小猫',
     'reason': '小猫是动物，其他都是水果'},
    {'items': ['🚗 汽车', '✈️ 飞机', '🚢 船', '🌸 花'], 'answer': 'd', 'answer_text': '🌸 花',
     'reason': '花是植物，其他都是交通工具'},
    {'items': ['👕 上衣', '👖 裤子', '👟 鞋子', '🍕 披萨'], 'answer': 'd', 'answer_text': '🍕 披萨',
     'reason': '披萨是食物，其他都是穿戴用品'},
    {'items': ['🐶 小狗', '🐱 小猫', '🐟 鱼', '🚲 自行车'], 'answer': 'd', 'answer_text': '🚲 自行车',
     'reason': '自行车不是动物'},
    {'items': ['📕 红书', '📗 绿书', '📘 蓝书', '🍔 汉堡'], 'answer': 'd', 'answer_text': '🍔 汉堡',
     'reason': '汉堡是食物，其他都是书'},
    {'items': ['☀️ 太阳', '🌙 月亮', '⭐ 星星', '🎂 蛋糕'], 'answer': 'd', 'answer_text': '🎂 蛋糕',
     'reason': '蛋糕是食物，其他都是天上有的'},
    {'items': ['🏀 篮球', '⚽ 足球', '🏐 排球', '🍉 西瓜'], 'answer': 'd', 'answer_text': '🍉 西瓜',
     'reason': '西瓜是水果，其他都是球类运动'},
    {'items': ['🍞 面包', '🥛 牛奶', '🥚 鸡蛋', '✏️ 铅笔'], 'answer': 'd', 'answer_text': '✏️ 铅笔',
     'reason': '铅笔是文具，其他都是食物'},
]

SIZE_SORT_POOL = [
    {'items': [('🐜 蚂蚁', 2), ('🐱 小猫', 5), ('🐘 大象', 3000)], 'unit': '千克',
     'question': '按体重从小到大排列，中间的是谁？',
     'answer': 'b', 'answer_text': '🐱 小猫'},
    {'items': [('🌱 小草', 10), ('🌻 向日葵', 150), ('🌳 大树', 800)], 'unit': '厘米',
     'question': '按高度从矮到高排列，中间的是哪个？',
     'answer': 'b', 'answer_text': '🌻 向日葵'},
    {'items': [('🐢 乌龟', 0.05), ('🐇 兔子', 35), ('🐎 马', 70)], 'unit': '千米/小时',
     'question': '按速度从慢到快排列，跑第二快的是谁？',
     'answer': 'b', 'answer_text': '🐇 兔子'},
    {'items': [('🐟 小鱼', 20), ('🐬 海豚', 250), ('🐋 鲸鱼', 15000)], 'unit': '千克',
     'question': '按体重从轻到重排列，最重的是谁？',
     'answer': 'c', 'answer_text': '🐋 鲸鱼'},
    {'items': [('🍇 葡萄', 150), ('🍎 苹果', 200), ('🍉 西瓜', 5000)], 'unit': '克',
     'question': '按重量从轻到重排列，最重的是哪个？',
     'answer': 'c', 'answer_text': '🍉 西瓜'},
    {'items': [('🐭 老鼠', 0.3), ('🐰 兔子', 2.5), ('🐺 狼', 40)], 'unit': '千克',
     'question': '按体重从轻到重排列，最重的是谁？',
     'answer': 'c', 'answer_text': '🐺 狼'},
    {'items': [('🚲 自行车', 20), ('🚗 汽车', 120), ('✈️ 飞机', 900)], 'unit': '千米/小时',
     'question': '按速度从慢到快排列，最快的是哪个？',
     'answer': 'c', 'answer_text': '✈️ 飞机'},
    {'items': [('⚽ 足球', 430), ('🏐 排球', 270), ('🏀 篮球', 600)], 'unit': '克',
     'question': '按重量从轻到重排列，最重的是哪个？',
     'answer': 'c', 'answer_text': '🏀 篮球'},
]

# Q8 alternatives — substitution, true/false
SUBSTITUTION_POOL = [
    {'scene': '1个🍎苹果 = 2个🍐梨<br>1个🍐梨 = 3个🍒樱桃', 'question': '那1个🍎苹果 = 几个🍒樱桃？',
     'answer': 6, 'hint': '1个苹果=2个梨=6个樱桃'},
    {'scene': '1个🐟大鱼 = 2条🐟小鱼<br>1条🐟小鱼 = 2只🦐虾', 'question': '那1个🐟大鱼 = 几只🦐虾？',
     'answer': 4, 'hint': '1条大鱼=2条小鱼=4只虾'},
    {'scene': '1个🎈大气球 = 2个🎈小气球<br>1个🎈小气球 = 3颗⭐星星', 'question': '那1个🎈大气球 = 几颗⭐星星？',
     'answer': 6, 'hint': '1个大气球=2个小气球=6颗星星'},
    {'scene': '1个🐘大象 = 3只🐷小猪<br>1只🐷小猪 = 2只🐔小鸡', 'question': '那1个🐘大象 = 几只🐔小鸡？',
     'answer': 6, 'hint': '1头大象=3只小猪=6只小鸡'},
    {'scene': '1个🏀篮球 = 2个⚽足球<br>1个⚽足球 = 2个🏓乒乓球', 'question': '那1个🏀篮球 = 几个🏓乒乓球？',
     'answer': 4, 'hint': '1个篮球=2个足球=4个乒乓球'},
    {'scene': '1个🐕大狗 = 2只🐈小猫<br>1只🐈小猫 = 2只🐭老鼠', 'question': '那1个🐕大狗 = 几只🐭老鼠？',
     'answer': 4, 'hint': '1只大狗=2只小猫=4只老鼠'},
]

TRUE_FALSE_POOL = [
    {'statement': '5 + 3 = 9', 'answer': False, 'correct': '5 + 3 = 8'},
    {'statement': '10 - 4 = 6', 'answer': True, 'correct': '10 - 4 = 6，正确！'},
    {'statement': '7 + 6 = 12', 'answer': False, 'correct': '7 + 6 = 13'},
    {'statement': '15 - 3 = 12', 'answer': True, 'correct': '15 - 3 = 12，正确！'},
    {'statement': '8 + 5 = 14', 'answer': False, 'correct': '8 + 5 = 13'},
    {'statement': '20 - 7 = 13', 'answer': True, 'correct': '20 - 7 = 13，正确！'},
    {'statement': '6 + 6 = 13', 'answer': False, 'correct': '6 + 6 = 12'},
    {'statement': '18 - 5 = 13', 'answer': True, 'correct': '18 - 5 = 13，正确！'},
]

# Q11 alternatives — position, symmetry, find missing
POSITION_POOL = [
    {'scene': '桌上从左到右放着：🍎 🍌 🍊 🍇 🍓', 'question': '从左边数，🍊 橘子排第几个？',
     'answer': 3},
    {'scene': '小动物排队：🐱 🐶 🐰 🐻 🐼', 'question': '从右边数，🐶 小狗排第几个？',
     'answer': 4},
    {'scene': '书架上从下到上放着：📕 📗 📘 📙 📒', 'question': '从上面数，📘 蓝书排第几本？',
     'answer': 3},
    {'scene': '一排花盆从左到右：🌻 🌹 🌸 🌼 🌺', 'question': '从左边数第4盆是什么花？',
     'answer_text': '🌼', 'use_text': True},
    {'scene': '停车场从近到远停了5辆车：🚗 🚙 🚌 🚕 🚐', 'question': '从远处数第2辆是什么车？',
     'answer_text': '🚕', 'use_text': True},
]

MISSING_SHAPE_POOL = [
    {'scene': '下面图形排列缺少了一个：<br>🔵 🔴 🔵 🔴 ❓ 🔴 🔵', 'question': '❓ 应该是什么？',
     'options': [('a', '🔵 蓝色'), ('b', '🔴 红色'), ('c', '🟢 绿色')], 'answer': 'a'},
    {'scene': '下面图形排列缺少了一个：<br>⭐ 🌙 ⭐ 🌙 ⭐ ❓ ⭐', 'question': '❓ 应该是什么？',
     'options': [('a', '⭐ 星星'), ('b', '🌙 月亮'), ('c', '☀️ 太阳')], 'answer': 'b'},
    {'scene': '下面图形排列缺少了一个：<br>🔺 🔵 🔺 🔵 🔺 ❓ 🔺', 'question': '❓ 应该是什么？',
     'options': [('a', '🔺 三角形'), ('b', '🔵 圆形'), ('c', '🔷 菱形')], 'answer': 'b'},
]

COUNT_SPECIFIC_POOL = [
    {'scene': '数一数，下面一共有几个 🔵 蓝色的圆？', 'shapes': ['🔵', '🔴', '🔵', '🟢', '🔵', '🔴', '🔵'],
     'answer': 4},
    {'scene': '数一数，下面一共有几个 ⭐ 星星？', 'shapes': ['⭐', '🌙', '⭐', '☀️', '⭐', '🌙', '⭐', '⭐'],
     'answer': 5},
    {'scene': '数一数，下面一共有几个 🍎 红色的水果？', 'shapes': ['🍎', '🍌', '🍎', '🍊', '🍎', '🍇', '🍎'],
     'answer': 4},
    {'scene': '数一数，下面一共有几个 🐱 猫？', 'shapes': ['🐱', '🐶', '🐱', '🐰', '🐱', '🐶', '🐱', '🐱'],
     'answer': 5},
]


def gen_number_decompose(title, num_min, num_max):
    """Q4 alternative: number decomposition with TWO input fields."""
    num = random.randint(num_min, num_max)
    tpl = random.choice(NUMBER_DECOMPOSE)
    # Only use the template text, don't add extra question text
    scene = tpl[0].format(num=num)
    # Generate a valid answer pair
    a = random.randint(1, num - 1)
    b = num - a
    return {
        'type': 'dual_fill', 'title': title,
        'scene': scene,
        'question': '',
        'answer_a': a,
        'answer_b': b,
        'target_num': num,
    }


def gen_odd_even(title, num_min, num_max):
    """Q4 alternative: odd/even identification."""
    tpl = random.choice(ODD_EVEN_POOL)
    target = random.randint(num_min, num_max)
    if tpl[1] == 'odd':
        # Make sure target is odd
        if target % 2 == 0: target += 1
        correct_text = f'{target} 是单数'
        # Generate distractors (even numbers)
        opts = [target]
        while len(opts) < 3:
            d = random.randint(num_min, num_max)
            if d % 2 == 0 and d not in opts:
                opts.append(d)
    elif tpl[1] == 'even':
        if target % 2 != 0: target += 1
        correct_text = f'{target} 是双数'
        opts = [target]
        while len(opts) < 3:
            d = random.randint(num_min, num_max)
            if d % 2 != 0 and d not in opts:
                opts.append(d)
    else:  # different — pick one odd among evens or vice versa
        if random.random() < 0.5:
            # One odd among evens
            odd = target if target % 2 != 0 else target + 1
            opts = [odd]
            while len(opts) < 3:
                d = random.randint(num_min, num_max)
                if d % 2 == 0 and d not in opts:
                    opts.append(d)
            correct_text = f'{odd} 是单数，其他都是双数'
        else:
            # One even among odds
            even = target if target % 2 == 0 else target + 1
            opts = [even]
            while len(opts) < 3:
                d = random.randint(num_min, num_max)
                if d % 2 != 0 and d not in opts:
                    opts.append(d)
            correct_text = f'{even} 是双数，其他都是单数'

    random.shuffle(opts)
    answer_idx = opts.index(target if (tpl[1] in ('odd', 'even') or
                                       (tpl[1] == 'different' and (target in opts))) else opts[0])

    # For odd/even, target is the correct one; for different, target is the different one
    if tpl[1] == 'different':
        # The different one is the one with different parity
        parities = [x % 2 for x in opts]
        for i, p in enumerate(parities):
            if parities.count(p) == 1:
                answer_idx = i
                break

    answer = chr(ord('a') + answer_idx)
    opt_labels = [(chr(ord('a') + i), str(opts[i])) for i in range(3)]

    return {
        'type': 'choice', 'title': title,
        'scene': tpl[0],
        'options': opt_labels,
        'answer': answer, 'answer_text': correct_text,
    }


def gen_find_different(title):
    """Q5 alternative: find the different item."""
    item = random.choice(FIND_DIFFERENT_POOL)
    options = [(chr(ord('a') + i), v) for i, v in enumerate(item['items'])]
    return {
        'type': 'choice', 'title': title,
        'scene': f'找一找，下面哪个和其他不一样？<br>{" ".join(item["items"])}',
        'options': options,
        'answer': item['answer'], 'answer_text': item['answer_text'],
    }


def gen_size_sort(title):
    """Q5 alternative: size sorting with explicit data values."""
    item = random.choice(SIZE_SORT_POOL)
    unit = item.get('unit', '')
    # Build scene: show each item with its value
    item_parts = []
    for label, value in item['items']:
        item_parts.append(f'{label} = {value}{unit}')
    scene_text = '<br>'.join(item_parts) + '<br>' + item['question']
    labels = [x[0] for x in item['items']]
    options = [(chr(ord('a') + i), labels[i]) for i in range(3)]
    return {
        'type': 'choice', 'title': title,
        'scene': scene_text,
        'options': options,
        'answer': item['answer'], 'answer_text': item['answer_text'],
    }


def gen_substitution(title):
    """Q8 alternative: substitution/equivalence."""
    item = random.choice(SUBSTITUTION_POOL)
    return {
        'type': 'fill', 'title': title,
        'scene': item['scene'],
        'question': item['question'],
        'answer': item['answer'],
    }


def gen_true_false(title, num_min=5, num_max=20):
    """Q8 alternative: true/false judgment."""
    item = random.choice(TRUE_FALSE_POOL)
    answer_val = 'a' if item['answer'] else 'b'
    return {
        'type': 'choice', 'title': title,
        'scene': f'判断对错：<strong>{item["statement"]}</strong>',
        'options': [('a', '✅ 对'), ('b', '❌ 错')],
        'answer': answer_val,
        'answer_text': '正确' if item['answer'] else item['correct'],
    }


def gen_position(title):
    """Q11 alternative: position/spatial reasoning."""
    item = random.choice(POSITION_POOL)
    if item.get('use_text'):
        # Text answer — convert to fill type
        return {
            'type': 'fill', 'title': title,
            'scene': item['scene'],
            'question': item['question'],
            'answer': item['answer_text'],
            'is_text_answer': True,
        }
    return {
        'type': 'fill', 'title': title,
        'scene': item['scene'],
        'question': item['question'],
        'answer': item['answer'],
    }


def gen_missing_shape(title):
    """Q11 alternative: find missing shape in pattern."""
    item = random.choice(MISSING_SHAPE_POOL)
    return {
        'type': 'choice', 'title': title,
        'scene': item['scene'],
        'question': item['question'],
        'options': item['options'],
        'answer': item['answer'],
    }


def gen_count_specific(title, count_min, count_max):
    """Q11 alternative: count specific type among mixed items."""
    item = random.choice(COUNT_SPECIFIC_POOL)
    count = item['answer']
    options = [count]
    while len(options) < 4:
        opt = count + random.randint(-2, 2)
        if opt > 0 and opt not in options:
            options.append(opt)
    options.sort()
    answer_idx = options.index(count)
    answer = chr(ord('a') + answer_idx)
    opt_labels = [(chr(ord('a') + i), f'{x} 个') for i, x in enumerate(options)]
    return {
        'type': 'choice', 'title': title,
        'scene': item['scene'],
        'shapes': item['shapes'],
        'options': opt_labels,
        'answer': answer,
    }


# ============ Main Generation Functions with Q4/Q5/Q8/Q11 Rotation ============

def gen_q4_rotated(week):
    """Q4: rotate between number pattern, number decomposition, odd/even."""
    r = random.random()
    if week <= 4:
        # Weeks 1-4: 60% pattern, 30% decomposition, 10% odd/even
        if r < 0.6:
            return gen_pattern('找规律填数', random.choice(['increasing_step', 'increasing_diff']), 3, 5)
        elif r < 0.9:
            return gen_number_decompose('数字拆分', 8, 15)
        else:
            return gen_odd_even('单双数', 5, 15)
    elif week <= 8:
        # Weeks 5-8: 40% pattern, 30% decomposition, 30% odd/even
        if r < 0.4:
            return gen_pattern('找规律填数', random.choice(['decreasing', 'double_diff']), 15, 20)
        elif r < 0.7:
            return gen_number_decompose('数字拆分', 12, 18)
        else:
            return gen_odd_even('单双数', 10, 20)
    else:
        # Weeks 9+: equal rotation
        if r < 0.33:
            return gen_pattern('找规律填数', random.choice(['fib_like', 'complex']), 2, 5)
        elif r < 0.66:
            return gen_number_decompose('数字拆分', 15, 25)
        else:
            return gen_odd_even('单双数', 12, 30)


def gen_q5_rotated(week):
    """Q5: rotate between color pattern, find different, size sort."""
    r = random.random()
    if week <= 4:
        if r < 0.6:
            return gen_color_pattern('图形找规律', random.choice(['AABB', 'ABC', 'ABAB', 'ABA']))
        elif r < 0.8:
            return gen_find_different('找不同')
        else:
            return gen_size_sort('比大小排序')
    elif week <= 8:
        if r < 0.5:
            return gen_color_pattern('图形找规律', random.choice(['ABC', 'AABC', 'ABAB']))
        elif r < 0.75:
            return gen_find_different('找不同')
        else:
            return gen_size_sort('比大小排序')
    else:
        if r < 0.4:
            return gen_color_pattern('图形找规律', random.choice(['AABC', 'complex', 'ABC']))
        elif r < 0.7:
            return gen_find_different('找不同')
        else:
            return gen_size_sort('比大小排序')


def gen_q8_rotated(week):
    """Q8: rotate between which-largest, substitution, true/false."""
    r = random.random()
    if week <= 4:
        if r < 0.6:
            return gen_which_largest('哪个结果最大', ['a+b', 'c+d', 'e-f'],
                                     [(random.randint(10,14), random.randint(1,5)),
                                      (random.randint(8,12), random.randint(1,5)),
                                      (random.randint(15,19), random.randint(5,10))])
        elif r < 0.8:
            return gen_substitution('等量代换')
        else:
            return gen_true_false('判断对错')
    elif week <= 8:
        if r < 0.5:
            return gen_which_largest('哪个结果最大', ['a+b', 'c+d', 'e-f'],
                                     [(random.randint(10,18), random.randint(1,5)),
                                      (random.randint(8,15), random.randint(1,5)),
                                      (random.randint(15,19), random.randint(5,10))])
        elif r < 0.75:
            return gen_substitution('等量代换')
        else:
            return gen_true_false('判断对错')
    else:
        if r < 0.4:
            return gen_which_largest('哪个结果最大', ['a+b-c', 'd-e+f', 'g+h'],
                                     [(8,5,3), (15,6,4), (7,6)])
        elif r < 0.7:
            return gen_substitution('等量代换')
        else:
            return gen_true_false('判断对错')


def gen_q11_rotated(week):
    """Q11: rotate between count shapes, position, missing shape, count specific."""
    r = random.random()
    if week <= 4:
        if r < 0.5:
            return gen_count_shapes('数图形', 6, 10)
        elif r < 0.7:
            return gen_position('方位判断')
        elif r < 0.85:
            return gen_missing_shape('找缺失图形')
        else:
            return gen_count_specific('分类计数', 6, 10)
    elif week <= 8:
        if r < 0.4:
            return gen_count_shapes('数图形', 8, 14)
        elif r < 0.65:
            return gen_position('方位判断')
        elif r < 0.85:
            return gen_missing_shape('找缺失图形')
        else:
            return gen_count_specific('分类计数', 8, 14)
    else:
        if r < 0.3:
            return gen_count_shapes('数图形', 10, 18)
        elif r < 0.55:
            return gen_position('方位判断')
        elif r < 0.8:
            return gen_missing_shape('找缺失图形')
        else:
            return gen_count_specific('分类计数', 10, 18)


# Q12 alternative question types — rotate beyond just queue problems
Q12_ALTERNATIVES = {
    'age': [
        ('小明今年 {base} 岁 🎂', '小红比小明大 {diff} 岁', '小红今年几岁？'),
        ('哥哥今年 {base} 岁 🧑', '弟弟比哥哥小 {diff} 岁', '弟弟今年几岁？'),
        ('姐姐今年 {base} 岁 👧', '妹妹比姐姐小 {diff} 岁', '妹妹今年几岁？'),
    ],
    'floor': [
        ('小明家住在第 {base} 层 🏢', '小红家比小明家高 {diff} 层', '小红家住在第几层？'),
        ('小红从第 {base} 层开始上楼 🏠', '又爬了 {diff} 层', '现在小红在第几层？'),
        ('小明从第 {base} 层开始下楼 🏗️', '下了 {diff} 层', '现在小明在第几层？'),
    ],
    'time': [
        ('现在时钟指向 {base} 点 🕐', '过了 {diff} 个小时', '现在是几点？'),
        ('小明 {base} 点开始写作业 ✏️', '写了 {diff} 个小时', '几点写完的？'),
        ('电影 {base} 点开始 🎬', '还有 {diff} 小时开场', '现在是几点？'),
    ],
    'money': [
        ('小明有 {base} 元钱 💰', '买文具花了 {diff} 元', '还剩几元钱？'),
        ('小红有 {base} 元钱 🪙', '妈妈又给了她 {diff} 元', '现在有几元钱？'),
        ('存钱罐里有 {base} 元钱 🏦', '小明放进去 {diff} 元', '现在存钱罐里有几元？'),
    ],
    'distance': [
        ('小明走了 {base} 步 🚶', '又走了 {diff} 步', '一共走了几步？'),
        ('小红跑了 {base} 米 🏃', '又跑了 {diff} 米', '一共跑了几米？'),
        ('从家到学校有 {base} 米 🏫', '小明已经走了 {diff} 米', '还剩几米？'),
    ],
    'book': [
        ('一本书有 {base} 页 📖', '小明看了 {diff} 页', '还剩几页没看？'),
        ('书架上有 {base} 本书 📚', '又放上去 {diff} 本', '现在书架上有几本书？'),
        ('小明借了 {base} 本书 📕', '还了 {diff} 本', '还有几本书没还？'),
    ],
}


def gen_q12_varied(title, front_min, front_max, back_min, back_max, use_queue=None):
    """Q12 generator that rotates between queue problems and other types.
    Strongly prefers non-queue problems (only 20% queue, 80% other).
    """
    # Determine if we should use a queue problem this time
    if use_queue is None:
        # Only 20% chance of queue problem
        use_queue = random.random() < 0.2

    if use_queue:
        return gen_queue_problem_from_pool(title, front_min, front_max, back_min, back_max)

    # Pick an alternative type
    alt_type = random.choice(list(Q12_ALTERNATIVES.keys()))
    pool = Q12_ALTERNATIVES[alt_type]
    tpl = random.choice(pool)

    if alt_type == 'age':
        base = random.randint(5, 12)
        diff = random.randint(1, 5)
        if '大' in tpl[1]:
            answer = base + diff
        else:
            answer = base - diff
    elif alt_type == 'floor':
        base = random.randint(3, 15)
        diff = random.randint(1, 5)
        if '高' in tpl[1] or '爬' in tpl[1]:
            answer = base + diff
        else:
            # 下楼：确保结果至少在第 1 层，避免负数楼层
            diff = random.randint(1, min(5, base - 1))
            answer = base - diff
    elif alt_type == 'time':
        base = random.randint(1, 10)
        diff = random.randint(1, 4)
        if '过' in tpl[1] or '写了' in tpl[1]:
            answer = base + diff
        else:
            # 倒推时间：确保结果至少 1 点，避免 0 点或负数点数
            if base < 2:
                base = 2
            diff = random.randint(1, min(4, base - 1))
            answer = base - diff
    elif alt_type == 'money':
        base = random.randint(5, 15)
        diff = random.randint(1, 5)
        if '花了' in tpl[1]:
            answer = base - diff
        else:
            answer = base + diff
    elif alt_type == 'distance':
        base = random.randint(10, 30)
        diff = random.randint(1, 10)
        if '又' in tpl[1]:
            answer = base + diff
        else:
            answer = base - diff
    elif alt_type == 'book':
        base = random.randint(5, 15)
        diff = random.randint(1, 5)
        if '看了' in tpl[1] or '还了' in tpl[1]:
            answer = base - diff
        else:
            answer = base + diff
    else:
        base = random.randint(5, 15)
        diff = random.randint(1, 5)
        answer = base + diff

    scene = tpl[0].format(base=base, diff=diff)
    action = tpl[1].format(base=base, diff=diff)
    question = tpl[2]

    return {
        'type': 'fill', 'title': title,
        'scene': f'{scene}<br>{action}',
        'question': question,
        'answer': answer,
    }

# Color pattern templates — vary the emojis per day
COLOR_PATTERN_TEMPLATES = {
    'ABA': [
        {'seq': ['🔵', '🔴', '🔵', '🔵', '🔴', '🔵', '🔵'], 'answer': 'a', 'answer_text': '🔵 蓝色',
         'options': [('a', '🔵 蓝色'), ('b', '🔴 红色'), ('c', '🟢 绿色')]},
        {'seq': ['🟡', '🔴', '🟡', '🟡', '🔴', '🟡', '🟡'], 'answer': 'a', 'answer_text': '🟡 黄色',
         'options': [('a', '🟡 黄色'), ('b', '🔴 红色'), ('c', '🔵 蓝色')]},
        {'seq': ['🌸', '🌺', '🌸', '🌸', '🌺', '🌸', '🌸'], 'answer': 'a', 'answer_text': '🌸 粉色花',
         'options': [('a', '🌸 粉色花'), ('b', '🌺 红色花'), ('c', '🌼 黄色花')]},
    ],
    'AABB': [
        {'seq': ['🔵', '🔵', '🔴', '🔴', '🔵', '🔵'], 'answer': 'a', 'answer_text': '🔴 红色',
         'options': [('a', '🔴 红色'), ('b', '🔵 蓝色'), ('c', '🟡 黄色')]},
        {'seq': ['🟢', '🟢', '🟡', '🟡', '🟢', '🟢'], 'answer': 'a', 'answer_text': '🟡 黄色',
         'options': [('a', '🟡 黄色'), ('b', '🟢 绿色'), ('c', '🔴 红色')]},
        {'seq': ['🍎', '🍎', '🍊', '🍊', '🍎', '🍎'], 'answer': 'a', 'answer_text': '🍊 橘子',
         'options': [('a', '🍊 橘子'), ('b', '🍎 苹果'), ('c', '🍇 葡萄')]},
    ],
    'ABC': [
        {'seq': ['🔵', '🔴', '🟢', '🔵', '🔴', '🟢'], 'answer': 'a', 'answer_text': '🔵 蓝色',
         'options': [('a', '🔵 蓝色'), ('b', '🔴 红色'), ('c', '🟢 绿色')]},
        {'seq': ['⭐', '🌙', '☀️', '⭐', '🌙', '☀️'], 'answer': 'a', 'answer_text': '⭐ 星星',
         'options': [('a', '⭐ 星星'), ('b', '🌙 月亮'), ('c', '☀️ 太阳')]},
        {'seq': ['🐱', '🐶', '🐰', '🐱', '🐶', '🐰'], 'answer': 'a', 'answer_text': '🐱 小猫',
         'options': [('a', '🐱 小猫'), ('b', '🐶 小狗'), ('c', '🐰 小兔')]},
    ],
    'ABAB': [
        {'seq': ['🔵', '🔴', '🔵', '🔴', '🔵'], 'answer': 'b', 'answer_text': '🔴 红色',
         'options': [('a', '🔵 蓝色'), ('b', '🔴 红色'), ('c', '🟡 黄色')]},
        {'seq': ['🌞', '🌜', '🌞', '🌜', '🌞'], 'answer': 'b', 'answer_text': '🌜 月亮',
         'options': [('a', '🌞 太阳'), ('b', '🌜 月亮'), ('c', '⭐ 星星')]},
        {'seq': ['🍓', '🍇', '🍓', '🍇', '🍓'], 'answer': 'b', 'answer_text': '🍇 葡萄',
         'options': [('a', '🍓 草莓'), ('b', '🍇 葡萄'), ('c', '🍊 橘子')]},
    ],
    'AABC': [
        {'seq': ['🔵', '🔵', '🔴', '🟢', '🔵', '🔵'], 'answer': 'a', 'answer_text': '🔴 红色',
         'options': [('a', '🔴 红色'), ('b', '🔵 蓝色'), ('c', '🟢 绿色')]},
        {'seq': ['🌻', '🌻', '🌹', '🌼', '🌻', '🌻'], 'answer': 'a', 'answer_text': '🌹 玫瑰',
         'options': [('a', '🌹 玫瑰'), ('b', '🌻 向日葵'), ('c', '🌼 雏菊')]},
    ],
    'complex': [
        {'seq': ['🔵', '🔴', '🟢', '🔵', '🔴', '🟢', '🔵'], 'answer': 'a', 'answer_text': '🔴 红色',
         'options': [('a', '🔴 红色'), ('b', '🔵 蓝色'), ('c', '🟢 绿色')]},
        {'seq': ['🐟', '🐠', '🐡', '🐟', '🐠', '🐡', '🐟'], 'answer': 'a', 'answer_text': '🐠 小鱼',
         'options': [('a', '🐠 小鱼'), ('b', '🐟 大鱼'), ('c', '🐡 河豚')]},
    ],
}

# Shape emojis for count questions
SHAPE_EMOJIS = ['⭐', '🔵', '🔺', '💎', '🌟', '🔷', '🔶', '🟣', '🟡', '🔴', '🌸', '🍎', '🐟', '🦋', '🐞']

# ============ Question Generators by Difficulty ============

def generate_week1_2():
    """Week 1-2: 基础口算、比大小、简单规律"""
    b_base = random.randint(6, 10)
    b_sub = random.randint(1, 3)
    b_add = random.randint(1, 3)
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', 'a + b', 5, 9, 3, 9, '10以内'),
        'q2': gen_fill('快速口算', 'a - b', 5, 10, 1, 4, '10以内'),
        'q3': gen_compare('比一比', 'a + b', 'c', 3, 7, 5, 12),
        'q4': gen_q4_rotated(week),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['animal', 'height', 'weight']),
        'q7': gen_fill_blank('括号里填几', ['12 + ( ? ) = 18', '3 + ( ? ) = 10', '( ? ) + 5 = 9', '8 - ( ? ) = 3', '( ? ) - 2 = 6']),
        'q8': gen_q8_rotated(week),
        'q9': gen_word_problem_from_pool('应用题', random.choice(['add_then_sub', 'sub_then_add']), b_base, b_sub, b_add),
        'q10': gen_fill('连加连减', 'a + b - c', 3, 6, 2, 4, 1, 3),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 2, 4, 3, 5),
    }

def generate_week3_4():
    """Week 3-4: 十几加减、简单推理"""
    b_base = random.randint(10, 15)
    b_sub = random.randint(2, 5)
    b_add = random.randint(1, 4)
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', 'a + b', 11, 16, 1, 5, '不进位'),
        'q2': gen_fill('快速口算', 'a - b', 13, 19, 1, 6, '不退位'),
        'q3': gen_compare('比一比', 'a', 'b', 12, 18, c_min=10, c_max=19),
        'q4': gen_q4_rotated(week),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', random.choice([['person', 'fruit'], ['speed', 'vehicle'], ['height', 'person'], ['weight', 'fruit']])),
        'q7': gen_fill_blank('括号里填几', random.sample([
            '10 + ( ? ) = 15', '( ? ) + 6 = 17', '18 - ( ? ) = 12', '( ? ) - 3 = 13',
            '11 + ( ? ) = 16', '( ? ) + 5 = 18', '17 - ( ? ) = 11', '( ? ) - 4 = 12',
            '12 + ( ? ) = 19', '( ? ) + 7 = 16', '19 - ( ? ) = 13', '( ? ) - 2 = 14',
        ], 1)),
        'q8': gen_q8_rotated(week),
        'q9': gen_word_problem_from_pool('应用题', random.choice(['sub_then_add', 'two_step', 'add_then_sub']), b_base, b_sub, b_add),
        'q10': gen_fill('连加连减', 'a + b - c + d', 2, 6, 1, 4, 1, 3, 1, 4),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 3, 5, 4, 6),
    }

def generate_week5_6():
    """Week 5-6: 逆向思维、排队问题"""
    b_base = random.randint(12, 18)
    b_sub = random.randint(3, 7)
    b_add = random.randint(2, 5)
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', 'a - b', 15, 19, 3, 7, '不退位'),
        'q2': gen_fill('快速口算', 'a + b', 12, 17, 1, 4, '不进位'),
        'q3': gen_compare('比一比', 'a - b', 'c', 15, 19, 3, 7, 10),
        'q4': gen_q4_rotated(week),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['height', 'animal', 'stationery']),
        'q7': gen_fill_blank('括号里填几', ['( ? ) - 5 = 10', '16 - ( ? ) = 11', '( ? ) + 4 = 19', '17 - ( ? ) = 14']),
        'q8': gen_q8_rotated(week),
        'q9': gen_word_problem_from_pool('应用题', random.choice(['sub_then_sub', 'two_step']), b_base, b_sub, b_add),
        'q10': gen_fill('连加连减', 'a - b + c + d', 8, 15, 2, 5, 1, 4, 1, 4),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 4, 6, 5, 8),
    }

def generate_week7_8():
    """Week 7-8: 凑十法应用、连加连减"""
    b_base = random.randint(8, 14)
    b_sub = random.randint(2, 5)
    b_add = random.randint(2, 5)
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', 'a + b', 7, 9, 4, 9, '进位'),
        'q2': gen_fill('快速口算', 'a + b', 6, 8, 5, 8, '进位'),
        'q3': gen_compare('比一比', 'a + b', 'c', 8, 9, 4, 6, 14),
        'q4': gen_q4_rotated(week),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['weight', 'count', 'reading']),
        'q7': gen_fill_blank('括号里填几', ['9 + ( ? ) = 15', '( ? ) + 8 = 16', '7 + ( ? ) = 14']),
        'q8': gen_q8_rotated(week),
        'q9': gen_word_problem_from_pool('应用题', random.choice(['two_step', 'three_step']), b_base, b_sub, b_add),
        'q10': gen_fill('连加连减', 'a + b - c - d + e', 5, 9, 2, 6, 1, 3, 1, 3),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 5, 7, 6, 9),
    }

def generate_week9_10():
    """Week 9-10: 破十法、两步应用题"""
    b_base = random.randint(13, 18)
    b_sub = random.randint(3, 7)
    b_add = random.randint(2, 5)
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', 'a - b', 12, 18, 5, 9, '退位'),
        'q2': gen_fill('快速口算', 'a + b', 8, 9, 5, 8, '进位'),
        'q3': gen_compare('比一比', 'a - b', 'c + d', 15, 18, 7, 9, 5, 6),
        'q4': gen_q4_rotated(week),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['age', 'distance', 'fruit']),
        'q7': gen_fill_blank('括号里填几', ['( ? ) + 7 = 14', '16 - ( ? ) = 8', '( ? ) - 9 = 5']),
        'q8': gen_q8_rotated(week),
        'q9': gen_word_problem_from_pool('应用题', random.choice(['sub_then_sub', 'three_step']), b_base, b_sub, b_add),
        'q10': gen_fill('连加连减', 'a - b - c + d', 15, 19, 3, 6, 2, 5, 1, 4),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 5, 8, 7, 10),
    }

def generate_week11_12():
    """Week 11-12: 综合训练、图形推理"""
    b_base = random.randint(10, 18)
    b_sub = random.randint(2, 6)
    b_add = random.randint(2, 5)
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', 'mixed', 5, 19, 3, 9, '混合'),
        'q2': gen_fill('快速口算', 'mixed', 5, 19, 3, 9, '混合'),
        'q3': gen_compare('比一比', 'a + b - c', 'd', 5, 12, 2, 5, 8, 12),
        'q4': gen_q4_rotated(week),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_condition', 'animal', 'person']),
        'q7': gen_fill_blank('括号里填几', ['( ? ) - 8 = 7', '( ? ) + 9 = 18', '20 - ( ? ) = 13']),
        'q8': gen_q8_rotated(week),
        'q9': gen_word_problem_from_pool('应用题', random.choice(['three_step', 'money']), b_base, b_sub, b_add),
        'q10': gen_fill('连加连减', 'a + b - c - d + e', 3, 9, 1, 5, 1, 3, 1, 3, 1, 4),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 6, 10, 8, 12),
    }

def generate_week13_plus():
    """Week 13+: 100以内数感"""
    b_base = random.randint(30, 60)
    b_sub = random.randint(10, 20)
    b_add = random.randint(5, 15)
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', 'a + b', 20, 50, 5, 20, '整十'),
        'q2': gen_fill('快速口算', 'a - b', 30, 80, 10, 30, '整十'),
        'q3': gen_compare('比一比', 'a', 'b', 35, 68, 10, 99),
        'q4': gen_q4_rotated(week),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': gen_fill_blank('括号里填几', ['( ? ) + 20 = 55', '80 - ( ? ) = 50', '( ? ) - 30 = 25']),
        'q8': gen_q8_rotated(week),
        'q9': gen_word_problem_from_pool('应用题', random.choice(['money', 'two_step']), b_base, b_sub, b_add),
        'q10': gen_fill('连加连减', 'a + b - c', 20, 50, 5, 20, 5, 15),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 8, 15, 10, 20),
    }

# ============ Grade-2 Question Factories (weeks 35+) ============

def gen_g2_mul_blank(title='括号里填几', d_min=2, d_max=9, q_min=2, q_max=9):
    """'( ? ) × d = N' or 'd × ( ? ) = N' style blank, with range params."""
    d = random.randint(d_min, d_max)
    q = random.randint(q_min, q_max)
    if random.random() < 0.5:
        return {
            'type': 'fill', 'title': title,
            'equation': f'( ? ) × {d} = {d * q}，括号里应该填几？',
            'answer': q,
        }
    return {
        'type': 'fill', 'title': title,
        'equation': f'{d} × ( ? ) = {d * q}，括号里应该填几？',
        'answer': q,
    }

def gen_g2_same_add(title='同数连加'):
    """同数连加（乘法的前身）: a ＋ a ＋ a。"""
    a = random.randint(2, 5)
    n = random.choice([2, 3])
    terms = ' ＋ '.join([str(a)] * n)
    return {
        'type': 'fill', 'title': title,
        'equation': f'{terms}，等于多少？（想一想：{n} 个 {a} 相加）',
        'answer': a * n,
    }

def gen_g2_div_blank(title='括号里填几', d_min=2, d_max=9, q_min=2, q_max=9):
    """Division blank: total ÷ ( ? ) = q or ( ? ) ÷ d = q, with range params."""
    d = random.randint(d_min, d_max)
    q = random.randint(q_min, q_max)
    if random.random() < 0.5:
        return {
            'type': 'fill', 'title': title,
            'equation': f'{d * q} ÷ ( ? ) = {q}，括号里应该填几？',
            'answer': d,
        }
    return {
        'type': 'fill', 'title': title,
        'equation': f'( ? ) ÷ {d} = {q}，括号里应该填几？',
        'answer': d * q,
    }

def gen_g2_rem_blank(title='括号里填几'):
    """'( ? ) ÷ d = q 余 r' style blank."""
    d = random.randint(3, 9)
    q = random.randint(2, 9)
    r = random.randint(1, d - 1)
    return {
        'type': 'fill', 'title': title,
        'equation': f'( ? ) ÷ {d} = {q} 余 {r}，括号里应该填几？',
        'answer': d * q + r,
    }

def gen_g2_mixed_blank(title='括号里填几'):
    """Mixed-operation blank: ( ? ) × d ± e = total."""
    d = random.randint(2, 9)
    q = random.randint(2, 9)
    e = random.randint(1, 20)
    if random.random() < 0.5:
        return {
            'type': 'fill', 'title': title,
            'equation': f'( ? ) × {d} ＋ {e} = {d * q + e}，括号里应该填几？',
            'answer': q,
        }
    return {
        'type': 'fill', 'title': title,
        'equation': f'( ? ) × {d} － {e} = {d * q - e}，括号里应该填几？',
        'answer': q,
    }

def gen_g2_10000_blank(title='括号里填几'):
    """Within-10000 blank: ( ? ) ± b = total."""
    b = random.randint(1, 9) * 100
    total = random.randint(2, 9) * 1000
    a = total - b
    if random.random() < 0.5 and a > 0:
        return {
            'type': 'fill', 'title': title,
            'equation': f'( ? ) ＋ {b} = {total}，括号里应该填几？',
            'answer': a,
        }
    b2 = random.randint(1, 9) * 100
    return {
        'type': 'fill', 'title': title,
        'equation': f'{total} － ( ? ) = {b2}，括号里应该填几？',
        'answer': total - b2,
    }

CYCLE_COLORS = [('🔴', '红灯'), ('🔵', '蓝灯'), ('🟡', '黄灯'), ('🟢', '绿灯')]

def gen_g2_cycle_problem(title='周期问题'):
    """Cyclic pattern problem (本质是有余数除法): 第n盏灯是什么颜色？"""
    k = random.randint(3, 4)
    period = random.sample(CYCLE_COLORS, k)
    n = random.randint(15, 60)
    rem = n % k
    pos = rem if rem != 0 else k
    target = period[pos - 1]
    emojis = ' '.join(c[0] for c in period)
    scene = f'一串彩灯按 {emojis} 的顺序不断重复排列，一共有几十盏。第 {n} 盏灯是什么颜色？'
    options = [(chr(ord('A') + i), name) for i, (_, name) in enumerate(period)]
    answer_key = [name for _, name in period].index(target[1])
    return {
        'type': 'choice', 'title': title,
        'scene': scene,
        'options': options,
        'answer': chr(ord('A') + answer_key),
        'answer_text': f'每 {k} 盏为一组，{n} ÷ {k} 商 {n // k} 余 {rem if rem else k}，所以第 {n} 盏是每组第 {pos} 盏——{target[1]}',
    }

def gen_g2_times_multiple(title='倍数问题'):
    """Multiplication word problem based on '倍'."""
    pools = [
        ('小猴摘了 {a} 个桃子🍑', '小象摘的是小猴的 {b} 倍', '小象摘了几个桃子？', 'mul'),
        ('姐姐收集了 {a} 张贴纸✨', '妹妹收集的是姐姐的 {b} 倍', '妹妹收集了几张贴纸？', 'mul'),
        ('一辆小汽车能坐 {a} 人🚗', '一辆大巴坐的人数是小汽车的 {b} 倍', '一辆大巴能坐几人？', 'mul'),
        ('小象摘了 {a} 个桃子🍑', '正好是小猴摘的 {b} 倍', '小猴摘了几个桃子？', 'div'),
        ('大巴车坐了 {a} 人🚌', '正好是小汽车的 {b} 倍', '小汽车坐了几人？', 'div'),
    ]
    s1, s2, question, mode = random.choice(pools)
    if mode == 'mul':
        a = random.randint(2, 9)
        b = random.randint(2, 9)
        answer = a * b
    else:
        b = random.randint(2, 9)
        answer = random.randint(2, 9)
        a = answer * b
    return {
        'type': 'fill', 'title': title,
        'scene': f'{s1.format(a=a, b=b)}，{s2.format(a=a, b=b)}。',
        'question': question,
        'answer': answer,
    }

def gen_g2_mul_word(title='乘法应用题', b_min=3, b_max=9, c_min=3, c_max=9):
    """One-step multiplication word problem, with factor range params."""
    pools = [
        ('一箱牛奶有 {b} 盒🥛', '家里买了 {c} 箱', '一共有几盒牛奶？'),
        ('每辆小汽车有 {b} 个轮子🚗', '车库里停着 {c} 辆', '一共有几个轮子？'),
        ('一只螃蟹有 {b} 条腿🦀', '沙滩上有 {c} 只', '一共有几条腿？'),
        ('每束花有 {b} 朵🌹', '花店里扎了 {c} 束', '一共有几朵花？'),
        ('每个小朋友分到 {b} 块饼干🍪', '一共分给了 {c} 个小朋友', '原来有几块饼干？'),
    ]
    s1, s2, question = random.choice(pools)
    b = random.randint(b_min, b_max)
    c = random.randint(c_min, c_max)
    return {
        'type': 'fill', 'title': title,
        'scene': f'{s1.format(b=b, c=c)}，{s2.format(b=b, c=c)}。',
        'question': question,
        'answer': b * c,
    }

def gen_g2_div_word(title='除法应用题'):
    """One-step division word problem (平均分 / 包含除)."""
    d = random.randint(2, 9)
    q = random.randint(2, 9)
    total = d * q
    if random.random() < 0.5:
        scene = f'老师把 {total} 张卡片🃏平均分给 {d} 个小组，每组分到的同样多。'
        question = '每个小组分到几张卡片？'
    else:
        scene = f'商店有 {total} 个气球🎈，每 {d} 个扎成一束。'
        question = '一共能扎成几束？'
    return {
        'type': 'fill', 'title': title,
        'scene': scene,
        'question': question,
        'answer': q,
    }

def gen_g2_remainder_word(title='有余数应用题'):
    """Word problem with remainder: 求商或求余数."""
    d = random.randint(3, 9)
    q = random.randint(2, 9)
    r = random.randint(1, d - 1)
    total = d * q + r
    if random.random() < 0.6:
        scene = f'有 {total} 颗糖果🍬，每 {d} 颗装满一袋，剩下的不够一袋就不装了。'
        question = '最多能装满几袋？'
        answer = q
    else:
        scene = f'把 {total} 颗糖果🍬每 {d} 颗装一袋，装满了整袋后停下来。'
        question = '最后还剩下几颗糖果不够一袋？'
        answer = r
    return {
        'type': 'fill', 'title': title,
        'scene': scene,
        'question': question,
        'answer': answer,
    }

def gen_g2_two_step_word(title='两步应用题'):
    """Two-step word problem: b×c ± a."""
    pools = [
        ('商店里有 {c} 盒饼干🍪，每盒 {b} 块', '卖掉了 {a} 块', '现在还有几块饼干？', -1),
        ('妈妈买了 {c} 盒鸡蛋🥚，每盒 {b} 个', '做蛋糕用掉了 {a} 个', '还剩几个鸡蛋？', -1),
        ('教室里有 {c} 排课桌🪑，每排 {b} 张', '搬走了 {a} 张去打扫', '教室里还有几张课桌？', -1),
        ('果园摘了 {c} 筐苹果🍎，每筐 {b} 个', '分给了小朋友 {a} 个', '还剩几个苹果？', -1),
        ('小明有 {c} 版贴纸✨，每版 {b} 张', '又买来了 {a} 张', '现在一共有几张贴纸？', 1),
        ('图书馆买了 {c} 捆书📚，每捆 {b} 本', '又收到了捐赠的 {a} 本', '现在一共有几本书？', 1),
    ]
    s1, s2, question, mode = random.choice(pools)
    b = random.randint(3, 9)
    c = random.randint(3, 9)
    if mode == -1:
        a = random.randint(1, max(1, b * c - 1))
        answer = b * c - a
    else:
        a = random.randint(5, 40)
        answer = b * c + a
    return {
        'type': 'fill', 'title': title,
        'scene': f'{s1.format(b=b, c=c)}，{s2.format(a=a, b=b, c=c)}。',
        'question': question,
        'answer': answer,
    }

def gen_g2_rem_calc(title='余数口算'):
    """Oral arithmetic: quotient or remainder of a÷b."""
    d = random.randint(3, 9)
    q = random.randint(2, 9)
    r = random.randint(1, d - 1)
    total = d * q + r
    if random.random() < 0.6:
        return {
            'type': 'fill', 'title': title,
            'equation': f'{total} ÷ {d}，商是几？（不管余数）',
            'answer': q,
        }
    return {
        'type': 'fill', 'title': title,
        'equation': f'{total} ÷ {d}，余数是几？（不管商）',
        'answer': r,
    }

def gen_g2_place_value(title='数的组成'):
    """万以内数的组成（数位）."""
    t = random.randint(1, 9)
    h = random.randint(0, 9)
    o = random.randint(0, 9)
    num = t * 1000 + h * 100 + o
    if random.random() < 0.5:
        equation = f'一个数由 {t} 个千、{h} 个百和 {o} 个一组成（十位是 0），这个数是几？'
    else:
        equation = f'一个数，千位上是 {t}，百位上是 {h}，个位上是 {o}，十位上是 0，这个数是几？'
    return {
        'type': 'fill', 'title': title,
        'equation': equation,
        'answer': num,
    }

def gen_g2_compare_big(title='大数比大小'):
    """Compare 4-digit numbers (choice)."""
    nums = random.sample(range(1000, 9999), 3)
    labels = [f'{n:,}'.replace(',', ' ') for n in nums]
    max_idx = nums.index(max(nums))
    options = [(chr(ord('A') + i), l) for i, l in enumerate(labels)]
    return {
        'type': 'choice', 'title': title,
        'scene': '下面三个数，哪一个最大？先比千位，千位相同再依次往下比！',
        'options': options,
        'answer': chr(ord('A') + max_idx),
        'answer_text': f'{max(nums)} 最大：先比千位，再比百位、十位和个位。',
    }

def gen_g2_10000_word(title='万以内应用题'):
    """Within-10000 addition/subtraction word problem."""
    if random.random() < 0.5:
        a = random.randint(1000, 5000)
        b = random.randint(500, 3000)
        scene = f'学校图书馆有 {a} 本书📚，这个月又买来了 {b} 本。'
        question = '现在一共有几本书？'
        answer = a + b
    else:
        a = random.randint(3000, 9999)
        b = random.randint(500, a - 500)
        scene = f'仓库运来了 {a} 箱货物📦，后来运走了 {b} 箱。'
        question = '仓库里还剩几箱货物？'
        answer = a - b
    return {
        'type': 'fill', 'title': title,
        'scene': scene,
        'question': question,
        'answer': answer,
    }

# ============ Grade-2 Tier Generators (weeks 34-40+) ============

def generate_g2_mul_intro():
    """Weeks 34-36: 乘法初识——同数连加与2/3/4的小乘法，每日仅2道乘法内容。"""
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', 'a + b', 20, 60, 5, 30, '复习'),
        'q2': gen_fill('快速口算', 'a - b', 40, 99, 10, 40, '复习'),
        'q3': gen_fill_blank('括号里填几', ['( ? ) + 20 = 55', '80 - ( ? ) = 50', '( ? ) - 30 = 25', '( ? ) + 15 = 45', '60 - ( ? ) = 20', '( ? ) + 25 = 60']),
        'q4': gen_pattern('找规律填数', random.choice(['increasing_step', 'increasing_diff', 'step_10']), 3, 8),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': gen_g2_same_add('同数连加'),
        'q8': gen_q8_rotated(week),
        'q9': gen_word_problem_from_pool('应用题', random.choice(['money', 'two_step']), random.randint(30, 60), random.randint(10, 20), random.randint(5, 15)),
        'q10': gen_g2_mul_blank('乘法初识', 2, 3, 2, 4),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 8, 15, 10, 20),
    }

def generate_g2_mul_easy():
    """Weeks 37-39: 每日4道乘法（2-5口诀），其余保持轻量复习。"""
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', '×', 2, 5, 2, 5, '小口诀'),
        'q2': gen_fill('快速口算', 'a - b', 40, 99, 10, 40, '复习'),
        'q3': gen_g2_mul_blank('括号里填几', 2, 4, 2, 5),
        'q4': gen_pattern('找规律填数', random.choice(['increasing_step', 'increasing_diff', 'step_10', 'mul_step']), 2, 8),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': gen_g2_same_add('同数连加'),
        'q8': gen_q8_rotated(week),
        'q9': gen_g2_mul_word('乘法应用题', 2, 5, 2, 5),
        'q10': gen_fill('连加连减', 'a + b - c', 20, 50, 5, 20, 5, 15),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 8, 15, 10, 20),
    }

def generate_g2_mul_build():
    """Weeks 40-42: 每日5-6道乘法（2-9口诀）+ 乘加乘减 + 倍数问题。"""
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', '×', 3, 9, 3, 9, '口诀'),
        'q2': gen_fill('快速口算', '×', 2, 6, 4, 9, '口诀'),
        'q3': gen_g2_mul_blank('括号里填几'),
        'q4': gen_pattern('找规律填数', random.choice(['mul_step', 'double', 'increasing_diff']), 2, 9),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': gen_g2_mul_blank('括号里填几', 4, 9, 2, 9),
        'q8': gen_g2_times_multiple('倍数问题'),
        'q9': gen_g2_mul_word('乘法应用题'),
        'q10': gen_fill('乘加乘减', random.choice(['a × b + c', 'a × b - c']), 2, 6, 3, 7, 1, 9),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 10, 20, 12, 25),
    }

def generate_g2_mul_div_intro():
    """Weeks 43-45: 除法初识——2-3道除法（平均分，除数2-5）+ 3道乘法复习。"""
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', '÷', 2, 5, 2, 5, '平均分'),
        'q2': gen_fill('快速口算', '×', 2, 6, 2, 6, '口诀'),
        'q3': gen_g2_div_blank('括号里填几', 2, 5, 2, 5),
        'q4': gen_pattern('找规律填数', random.choice(['mul_step', 'double']), 2, 9),
        'q5': gen_q5_rotated(week),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': gen_g2_mul_blank('括号里填几', 2, 6, 2, 6),
        'q8': gen_q8_rotated(week),
        'q9': gen_g2_div_word('除法应用题'),
        'q10': gen_fill('乘加乘减', random.choice(['a × b + c', 'a × b - c']), 2, 6, 3, 7, 1, 9),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 12, 25, 15, 30),
    }

def generate_g2_mul_div():
    """Week 36: 表内乘除混合."""
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', '÷', 2, 9, 2, 9, '想口诀'),
        'q2': gen_fill('快速口算', '×', 6, 9, 4, 9, '大口诀'),
        'q3': gen_g2_div_blank('括号里填几'),
        'q4': gen_pattern('找规律填数', random.choice(['mul_step', 'double', 'increasing_diff', 'fib_like']), 2, 9),
        'q5': gen_g2_cycle_problem('周期问题'),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': gen_g2_div_blank('括号里填几'),
        'q8': gen_g2_times_multiple('倍数问题'),
        'q9': gen_g2_div_word('除法应用题'),
        'q10': gen_fill('乘除混合', 'a × b ÷ c', 2, 6, 2, 6, 2, 4),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 12, 25, 15, 30),
    }

def generate_g2_remainder():
    """Week 37: 有余数的除法."""
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', '÷', 2, 9, 2, 9, '复习'),
        'q2': gen_g2_rem_calc('余数口算'),
        'q3': gen_g2_div_blank('括号里填几'),
        'q4': gen_pattern('找规律填数', random.choice(['double', 'fib_like', 'mul_step']), 2, 9),
        'q5': gen_g2_cycle_problem('周期问题'),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': gen_g2_rem_blank('括号里填几'),
        'q8': gen_g2_cycle_problem('周期问题'),
        'q9': gen_g2_remainder_word('有余数应用题'),
        'q10': gen_fill('乘加乘减', random.choice(['a × b + c', 'a × b - c']), 3, 8, 3, 9, 2, 15),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 12, 25, 15, 30),
    }

def generate_g2_mixed_ops():
    """Week 38: 四则混合运算（先乘除后加减 + 小括号）."""
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('混合运算', '(a + b) × c', 2, 6, 2, 6, 2, 5),
        'q2': gen_fill('混合运算', random.choice(['a × b + c', 'a × b - c']), 3, 8, 3, 9, 3, 20),
        'q3': gen_g2_mixed_blank('括号里填几'),
        'q4': gen_pattern('找规律填数', random.choice(['mul_step', 'double', 'square', 'increasing_diff', 'fib_like']), 2, 9),
        'q5': gen_g2_cycle_problem('周期问题'),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': gen_g2_mixed_blank('括号里填几'),
        'q8': gen_q8_rotated(week),
        'q9': gen_g2_two_step_word('两步应用题'),
        'q10': gen_fill('混合运算', random.choice(['(a - b) × c', 'a ÷ b + c']), 3, 9, 1, 6, 2, 9),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 15, 30, 18, 35),
    }

def generate_g2_10000():
    """Week 39: 万以内数的认识与加减."""
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('快速口算', 'a + b', 200, 900, 100, 900, '整百'),
        'q2': gen_fill('快速口算', 'a - b', 1500, 9999, 200, 999, '万以内'),
        'q3': gen_g2_10000_blank('括号里填几'),
        'q4': gen_g2_place_value('数的组成'),
        'q5': gen_g2_compare_big('大数比大小'),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': gen_g2_10000_blank('括号里填几'),
        'q8': gen_g2_cycle_problem('周期问题'),
        'q9': gen_g2_10000_word('万以内应用题'),
        'q10': gen_fill('加减混合', 'a + b - c', 800, 5000, 300, 2000, 100, 800),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 15, 30, 18, 35),
    }

def generate_g2_mastery():
    """Week 40+: 二年级综合复习（上实风格）."""
    week = get_week_number(date.today())
    return {
        'q1': gen_fill('混合运算', 'a × b ÷ c', 2, 9, 2, 6, 2, 6),
        'q2': gen_fill('混合运算', random.choice(['(a + b) × c', '(a - b) × c']), 2, 9, 2, 8, 2, 9),
        'q3': gen_g2_mixed_blank('括号里填几'),
        'q4': gen_pattern('找规律填数', random.choice(['double', 'square', 'mul_step', 'fib_like']), 2, 9),
        'q5': gen_g2_cycle_problem('周期问题'),
        'q6': gen_logic_chain_from_pool('推理链', ['multi_step', 'weight', 'count']),
        'q7': random.choice([gen_g2_mixed_blank, gen_g2_rem_blank, gen_g2_div_blank])('括号里填几'),
        'q8': gen_g2_times_multiple('倍数问题'),
        'q9': random.choice([gen_g2_two_step_word, gen_g2_remainder_word, gen_g2_10000_word])(
            random.choice(['两步应用题', '有余数应用题', '万以内应用题'])),
        'q10': gen_fill('混合运算', random.choice(['a × b + c', 'a × b - c', 'a ÷ b + c']), 3, 9, 3, 9, 5, 30),
        'q11': gen_q11_rotated(week),
        'q12': gen_q12_varied('思维应用题', 15, 30, 18, 35),
    }

# ============ Question Type Generators ============

def gen_fill(title, op, *args):
    """Generate fill-in-the-blank question.
    Args: title, op, then variable args depending on op type.
    For simple a+b or a-b: a_min, a_max, b_min, b_max, hint=''
    For chained a+b-c: a_min, a_max, b_min, b_max, c_min, c_max
    For chained a+b-c+d: a_min,a_max, b_min,b_max, c_min,c_max, d_min,d_max
    Grade-2 ops (weeks 35+):
      '×': a_min, a_max, b_min, b_max, hint=''
      '÷': q_min, q_max, d_min, d_max, hint=''  (quotient & divisor picked, dividend built)
      'a × b + c' / 'a × b - c': a_min,a_max, b_min,b_max, c_min,c_max
      '(a + b) × c' / '(a - b) × c': a_min,a_max, b_min,b_max, c_min,c_max
      'a × b ÷ c': a_min,a_max, b_min,b_max, c_min,c_max (ensures divisibility)
      'a ÷ b + c': d_min,d_max, q_min,q_max, c_min,c_max
    """
    if op in ('+', '-', 'mixed'):
        a_min, a_max, b_min, b_max = args[0], args[1], args[2], args[3]
        hint = args[4] if len(args) > 4 else ''
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        if op == '-':
            if b >= a: b = a - 1 if a > 1 else 1
            answer = a - b
            equation = f'{a} － {b}'
        elif op == '+':
            answer = a + b
            equation = f'{a} ＋ {b}'
        else:  # mixed
            if random.random() < 0.5:
                answer = a + b
                equation = f'{a} ＋ {b}'
            else:
                if b >= a: b = a - 1 if a > 1 else 1
                answer = a - b
                equation = f'{a} － {b}'
    elif op == 'a + b - c':
        a_min, a_max, b_min, b_max, c_min, c_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        c = random.randint(c_min, c_max)
        answer = a + b - c
        equation = f'{a} ＋ {b} － {c}'
    elif op == 'a + b - c + d':
        a_min, a_max, b_min, b_max, c_min, c_max, d_min, d_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        c = random.randint(c_min, c_max)
        d = random.randint(d_min, d_max)
        answer = a + b - c + d
        equation = f'{a} ＋ {b} － {c} ＋ {d}'
    elif op == 'a - b + c + d':
        a_min, a_max, b_min, b_max, c_min, c_max, d_min, d_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        c = random.randint(c_min, c_max)
        d = random.randint(d_min, d_max)
        answer = a - b + c + d
        equation = f'{a} － {b} ＋ {c} ＋ {d}'
    elif op == 'a - b - c + d':
        a_min, a_max, b_min, b_max, c_min, c_max, d_min, d_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        c = random.randint(c_min, c_max)
        d = random.randint(d_min, d_max)
        answer = a - b - c + d
        equation = f'{a} － {b} － {c} ＋ {d}'
    elif op == 'a + b - c - d + e':
        a_min, a_max, b_min, b_max, c_min, c_max, d_min, d_max, e_min, e_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        c = random.randint(c_min, c_max)
        d = random.randint(d_min, d_max)
        e = random.randint(e_min, e_max)
        answer = a + b - c - d + e
        equation = f'{a} ＋ {b} － {c} － {d} ＋ {e}'
    elif op == 'a + b - c' and len(args) == 6:
        a_min, a_max, b_min, b_max, c_min, c_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        c = random.randint(c_min, c_max)
        answer = a + b - c
        equation = f'{a} ＋ {b} － {c}'
    elif op == '×':
        a_min, a_max, b_min, b_max = args[0], args[1], args[2], args[3]
        hint = args[4] if len(args) > 4 else ''
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        answer = a * b
        equation = f'{a} × {b}'
        if hint:
            equation = f'{a} × {b}（{hint}）'
    elif op == '÷':
        q_min, q_max, d_min, d_max = args[0], args[1], args[2], args[3]
        hint = args[4] if len(args) > 4 else ''
        q = random.randint(q_min, q_max)
        d = random.randint(d_min, d_max)
        a = q * d
        answer = q
        equation = f'{a} ÷ {d}'
        if hint:
            equation = f'{a} ÷ {d}（{hint}）'
    elif op == 'a × b + c':
        a_min, a_max, b_min, b_max, c_min, c_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        c = random.randint(c_min, c_max)
        answer = a * b + c
        equation = f'{a} × {b} ＋ {c}'
    elif op == 'a × b - c':
        a_min, a_max, b_min, b_max, c_min, c_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        c = random.randint(c_min, c_max)
        if a * b <= c:
            c = max(1, a * b - 1)
        answer = a * b - c
        equation = f'{a} × {b} － {c}'
    elif op == '(a + b) × c':
        a_min, a_max, b_min, b_max, c_min, c_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, b_max)
        c = random.randint(c_min, c_max)
        answer = (a + b) * c
        equation = f'( {a} ＋ {b} ) × {c}'
    elif op == '(a - b) × c':
        a_min, a_max, b_min, b_max, c_min, c_max = args
        a = random.randint(a_min, a_max)
        b = random.randint(b_min, min(b_max, a - 1)) if a - 1 >= b_min else b_min
        if b >= a:
            b = max(1, a - 1)
        c = random.randint(c_min, c_max)
        answer = (a - b) * c
        equation = f'( {a} － {b} ) × {c}'
    elif op == 'a × b ÷ c':
        a_min, a_max, b_min, b_max, c_min, c_max = args
        for _ in range(30):
            a = random.randint(a_min, a_max)
            b = random.randint(b_min, b_max)
            c = random.choice([x for x in range(c_min, c_max + 1) if x >= 2])
            if a * b % c == 0:
                break
        else:
            a, b, c = 6, 4, 3
        answer = a * b // c
        equation = f'{a} × {b} ÷ {c}'
    elif op == 'a ÷ b + c':
        d_min, d_max, q_min, q_max, c_min, c_max = args
        d = random.randint(d_min, d_max)
        q = random.randint(q_min, q_max)
        c = random.randint(c_min, c_max)
        answer = q + c
        equation = f'{d * q} ÷ {d} ＋ {c}'
    else:
        a = random.randint(args[0], args[1])
        b = random.randint(args[2], args[3])
        answer = a + b
        equation = f'{a} ＋ {b}'

    return {'type': 'fill', 'title': title, 'equation': equation, 'answer': answer}

def gen_compare(title, left_op, right_label, a_min, a_max, c_min=None, c_max=None, d_min=None, d_max=None, right_val=None):
    """Generate comparison question with guaranteed distinct options."""
    max_attempts = 30
    for attempt in range(max_attempts):
        a = random.randint(a_min, a_max)
        if left_op == 'a + b':
            b = random.randint(c_min or 1, c_max or 5)
            left_val = a + b
            left_str = f'{a} + {b}'
        elif left_op == 'a - b':
            b_max_val = min(a - 1, c_max or 5)
            if b_max_val < (c_min or 1):
                continue  # retry
            b = random.randint(c_min or 1, b_max_val)
            left_val = a - b
            left_str = f'{a} - {b}'
        elif left_op == 'a + b - c':
            b = random.randint(d_min or 2, d_max or 5)
            c = random.randint(1, 3)
            left_val = a + b - c
            left_str = f'{a} + {b} - {c}'
        else:
            left_val = a
            left_str = str(a)

        if right_val is not None:
            right_v = right_val
        else:
            right_v = random.randint(c_min or 5, c_max or 12)

        # Skip if equal - we want clear comparisons most of the time
        if left_val == right_v and attempt < 20:
            continue

        # Build options with guaranteed distinct labels
        if left_val > right_v:
            answer = 'a'
            answer_text = '左边大'
            options = [
                ('a', '左边大'),
                ('b', f'{right_v} 大'),
                ('c', '一样大'),
            ]
        elif left_val < right_v:
            answer = 'b'
            answer_text = f'{right_v} 大'
            options = [
                ('a', f'{left_str} 大'),
                ('b', '右边大'),
                ('c', '一样大'),
            ]
        else:
            # Equal case
            answer = 'c'
            answer_text = '一样大'
            options = [
                ('a', f'{left_str} 大'),
                ('b', f'{right_v} 大'),
                ('c', '一样大'),
            ]

        # Verify options are distinct
        opt_labels = [label for _, label in options]
        if len(opt_labels) == len(set(opt_labels)):
            break
    else:
        # Fallback: force a != b scenario
        left_val = a_max
        right_v = (c_min or 5)
        answer = 'a'
        answer_text = '左边大'
        options = [('a', '左边大'), ('b', f'{right_v} 大'), ('c', '一样大')]

    return {
        'type': 'choice', 'title': title,
        'scene': f'<strong>{left_str}</strong> 和 <strong>{right_v}</strong>，哪个大？',
        'options': options,
        'answer': answer, 'answer_text': answer_text,
    }

def gen_pattern(title, pattern_type, start_min, start_max):
    start = random.randint(start_min, start_max)

    if pattern_type == 'increasing_diff':
        # +2, +3, +4, +5
        seq = [start]
        diff = 2
        for _ in range(3):
            seq.append(seq[-1] + diff)
            diff += 1
        answer = seq[-1] + diff
        explanation = f'规律：依次+2、+3、+4、+{diff}'
    elif pattern_type == 'increasing_step':
        step = random.randint(2, 4)
        seq = [start + i * step for i in range(4)]
        answer = seq[-1] + step
        explanation = f'规律：每次+{step}'
    elif pattern_type == 'decreasing':
        step = random.randint(1, 3)
        seq = [start - i * step for i in range(4)]
        answer = seq[-1] - step
        explanation = f'规律：每次-{step}'
    elif pattern_type == 'double_diff':
        # +2, +4, +6
        seq = [start]
        diff = 2
        for _ in range(3):
            seq.append(seq[-1] + diff)
            diff += 2
        answer = seq[-1] + diff
        explanation = f'规律：依次+2、+4、+6、+{diff}'
    elif pattern_type == 'fib_like':
        # a, b, a+b, a+b+b
        a, b = start, random.randint(start + 1, start + 3)
        seq = [a, b]
        for _ in range(2):
            seq.append(seq[-1] + seq[-2])
        answer = seq[-1] + seq[-2]
        explanation = '规律：前两个数相加等于第三个数'
    elif pattern_type == 'complex':
        step = random.randint(3, 5)
        seq = [start + i * step for i in range(4)]
        answer = seq[-1] + step
        explanation = f'规律：每次+{step}'
    elif pattern_type == 'step_10':
        step = 10
        seq = [start + i * step for i in range(4)]
        answer = seq[-1] + step
        explanation = f'规律：每次+{step}'
    elif pattern_type == 'mul_step':
        # 乘法口诀规律: 3, 6, 9, 12, ? （起点可变，增加变体数）
        step = random.randint(2, 9)
        start_mult = random.randint(1, 3)
        seq = [step * (start_mult + i) for i in range(4)]
        answer = seq[-1] + step
        explanation = f'规律：每次+{step}（就是{step}的口诀）'
    elif pattern_type == 'double':
        # 翻倍规律: 1, 2, 4, 8, ?
        start = max(1, start)
        seq = [start * (2 ** i) for i in range(4)]
        answer = seq[-1] * 2
        explanation = '规律：每次都是前一个数的2倍'
    elif pattern_type == 'square':
        # 平方数: 1, 4, 9, 16, ? （起点可变）
        s = random.randint(1, 5)
        seq = [i * i for i in range(s, s + 4)]
        answer = (s + 4) ** 2
        explanation = '规律：连续的平方数（自己乘自己）'
    else:
        seq = [start, start+1, start+3, start+6]
        answer = start + 10
        explanation = '规律：差值递增'

    return {
        'type': 'fill', 'title': title,
        'equation': '，'.join(str(x) for x in seq) + '，下一个数是几？',
        'answer': answer,
    }

def gen_color_pattern(title, pattern):
    """Select from a pool of color pattern variants."""
    templates = COLOR_PATTERN_TEMPLATES.get(pattern, COLOR_PATTERN_TEMPLATES['ABA'])
    p = random.choice(templates)
    scene = ' '.join(p['seq']) + ' ❓ 接下来是什么？'
    return {
        'type': 'choice', 'title': title,
        'scene': scene,
        'options': p['options'],
        'answer': p['answer'], 'answer_text': p['answer_text'],
    }

def gen_logic_chain(title, chain_type):
    """Legacy: keep for backward compatibility with old code."""
    return gen_logic_chain_from_pool(title)

def gen_logic_chain_from_pool(title, tags=None):
    """Select a logic chain from the pool, optionally filtered by tags."""
    pool = LOGIC_CHAIN_SCENES
    if tags:
        filtered = [c for c in pool if any(t in c.get('tags', []) for t in tags)]
        if filtered:
            pool = filtered
    c = random.choice(pool)
    return {
        'type': 'choice', 'title': title,
        'scene': c['scene'],
        'options': c['options'],
        'answer': c['answer'], 'answer_text': c['answer_text'],
    }

def _parse_fill_answer(equation):
    """Parse an equation like '12 + ( ? ) = 18' to compute the answer."""
    import re
    m = re.search(r'\(\s*\?\s*\)', equation)
    if not m:
        return None
    # Replace ( ? ) with x and solve
    eq = equation.replace('( ? )', 'x').replace('（ ? ）', 'x').replace(' ', '')
    # Simple pattern: A + x = B or x + A = B or A - x = B or x - A = B
    m = re.match(r'(\d+)\+x=(\d+)', eq)
    if m:
        return int(m.group(2)) - int(m.group(1))
    m = re.match(r'x\+(\d+)=(\d+)', eq)
    if m:
        return int(m.group(2)) - int(m.group(1))
    m = re.match(r'(\d+)-x=(\d+)', eq)
    if m:
        return int(m.group(1)) - int(m.group(2))
    m = re.match(r'x-(\d+)=(\d+)', eq)
    if m:
        return int(m.group(1)) + int(m.group(2))
    return None

def gen_fill_blank(title, equation_or_pool, answer=None):
    """Fill-in-the-blank with dynamic equation generation.
    If answer is None, equation_or_pool is a list of equation strings to pick from.
    Otherwise, equation_or_pool is a single equation string and answer is the answer.
    """
    if answer is None:
        eq = random.choice(equation_or_pool)
        ans = _parse_fill_answer(eq)
        if ans is None:
            ans = 0  # fallback
        return {
            'type': 'fill', 'title': title,
            'equation': eq + '，括号里应该填几？',
            'answer': ans,
        }
    return {
        'type': 'fill', 'title': title,
        'equation': str(equation_or_pool) + '，括号里应该填几？',
        'answer': answer,
    }

# Scene contexts for "which is largest" question
WHICH_LARGEST_SCENES = [
    '算一算，下面哪个算式的结果最大？',
    '比一比，哪个算式的答案最大？',
    '想一想，哪个计算的结果最大？',
    '动脑筋，哪个算式得出的数最大？',
    '快来比一比，下面哪个算出来最大？',
]

def gen_which_largest(title, ops, params):
    """Which expression gives the largest result. Ensures unique maximum."""
    max_attempts = 20
    for _ in range(max_attempts):
        results = []
        labels = []
        for op, p in zip(ops, params):
            if op == 'a+b':
                r = p[0] + p[1]
                label = f'{p[0]} + {p[1]}'
            elif op == 'a-b':
                r = p[0] - p[1]
                label = f'{p[0]} - {p[1]}'
            elif op == 'c+d':
                r = p[0] + p[1]
                label = f'{p[0]} + {p[1]}'
            elif op == 'c-d':
                r = p[0] - p[1]
                label = f'{p[0]} - {p[1]}'
            elif op == 'e+f':
                r = p[0] + p[1]
                label = f'{p[0]} + {p[1]}'
            elif op == 'e-f':
                r = p[0] - p[1]
                label = f'{p[0]} - {p[1]}'
            elif op == 'g+h':
                r = p[0] + p[1]
                label = f'{p[0]} + {p[1]}'
            elif op == 'a+b-c':
                r = p[0] + p[1] - p[2]
                label = f'{p[0]} + {p[1]} - {p[2]}'
            elif op == 'd-e+f':
                r = p[0] - p[1] + p[2]
                label = f'{p[0]} - {p[1]} + {p[2]}'
            else:
                r = p[0] + p[1]
                label = f'{p[0]} + {p[1]}'
            results.append(r)
            labels.append(label)

        max_val = max(results)
        max_count = results.count(max_val)
        if max_count == 1:
            break
        # Regenerate random params to avoid tie
        params = [tuple(random.randint(1, 20) for _ in range(len(p))) for p in params]

    max_idx = results.index(max(results))
    answer = chr(ord('a') + max_idx)

    options = [(chr(ord('a') + i), labels[i]) for i in range(len(labels))]
    scene = random.choice(WHICH_LARGEST_SCENES)

    return {
        'type': 'choice', 'title': title,
        'scene': scene,
        'options': options,
        'answer': answer,
    }

def gen_word_problem(title, problem_type, base, sub, add, extra=None):
    """Legacy: keep for backward compatibility."""
    return gen_word_problem_from_pool(title, problem_type, base, sub, add, extra)

def gen_word_problem_from_pool(title, problem_type, base, sub, add, extra=None):
    """Generate word problems from diverse scenario pools."""
    pool = WORD_PROBLEM_SCENES.get(problem_type, WORD_PROBLEM_SCENES['add_then_sub'])
    scene_tpl = random.choice(pool)
    if extra is None:
        extra = random.randint(1, min(add, sub))

    scene = scene_tpl[0].format(base=base, sub=sub, add=add, extra=extra)
    action = scene_tpl[1].format(base=base, sub=sub, add=add, extra=extra)
    action2 = scene_tpl[2].format(base=base, sub=sub, add=add, extra=extra)

    if len(scene_tpl) == 5:
        # 5-element templates (three_step, money): element[3] has {extra}, element[4] is the actual question
        action3 = scene_tpl[3].format(base=base, sub=sub, add=add, extra=extra)
        actual_question = scene_tpl[4]
        question = f'{action3}<br>{actual_question}'
    else:
        question = scene_tpl[3]

    if problem_type in ('add_then_sub', 'two_step'):
        answer = base - sub + add
    elif problem_type == 'sub_then_add':
        answer = base - sub + add
    elif problem_type == 'sub_then_sub':
        answer = base - sub - extra
    elif problem_type == 'three_step':
        answer = base - sub + add - extra
    elif problem_type == 'money':
        answer = base - sub + extra
    else:
        answer = base - sub + add

    full_scene = f'{scene}<br>{action}<br>{action2}'

    return {
        'type': 'fill', 'title': title,
        'scene': full_scene, 'question': question,
        'answer': answer,
    }

def gen_count_shapes(title, count_min, count_max):
    """Count shapes with random emoji selection."""
    shape = random.choice(SHAPE_EMOJIS)
    count = random.randint(count_min, count_max)
    shapes = [shape] * count
    random.shuffle(shapes)

    # Generate options
    options = [count]
    while len(options) < 4:
        opt = count + random.randint(-2, 2)
        if opt > 0 and opt not in options:
            options.append(opt)
    options.sort()
    answer_idx = options.index(count)
    answer = chr(ord('a') + answer_idx)

    opt_labels = [f'{x} 个' for x in options]
    opt_keys = [chr(ord('a') + i) for i in range(len(options))]

    return {
        'type': 'choice', 'title': title,
        'scene': f'数一数，下面一共有多少个 {shape} ？',
        'shapes': shapes,
        'options': list(zip(opt_keys, opt_labels)),
        'answer': answer,
    }

def gen_queue_problem(title, front_min, front_max, back_min, back_max):
    """Legacy: keep for backward compatibility."""
    return gen_queue_problem_from_pool(title, front_min, front_max, back_min, back_max)

def gen_queue_problem_from_pool(title, front_min, front_max, back_min, back_max):
    """Queue problems with diverse scenarios (not always 排队做操)."""
    front = random.randint(front_min, front_max)
    back = random.randint(back_min, back_max)
    answer = front + back + 1

    scene_tpl = random.choice(QUEUE_SCENES)
    context = scene_tpl[0]
    front_desc = scene_tpl[1].format(front=front, back=back)
    back_desc = scene_tpl[2].format(front=front, back=back)
    question = scene_tpl[3]

    return {
        'type': 'fill', 'title': title,
        'scene': f'{context}<br>{front_desc}<br>{back_desc}',
        'question': question,
        'answer': answer,
    }

# ============ HTML Generation ============

def format_date_zh(d):
    return f"{d.year}年{d.month}月{d.day}日 · {WEEKDAY_ZH[d.weekday()]}"

def render_question(q, idx):
    num = idx + 1
    qid = f'q{num}'

    if q['type'] == 'dual_fill':
        # Number decomposition: two input fields
        scene = q.get('scene', '')
        question = q.get('question', '')
        title = q.get('title', '')
        target = q.get('target_num', '')

        # Combine scene and question into one clean display
        display_parts = []
        if scene:
            display_parts.append(scene)
        if question:
            display_parts.append(question)
        scene_html = f'<div class="quest-scene">{"<br>".join(display_parts)}</div>'

        content = scene_html

        input_html = (
            f'<span class="quest-math">(___) ＋ (___) = {target}</span>\n'
            f'      </div>\n'
            f'      <div class="quest-row">\n'
            f'        <span class="quest-math">第一个数：</span>\n'
            f'        <input type="number" class="answer-input dual-a" id="{qid}a" data-target="{target}" '
            f'min="1" max="99" inputmode="numeric" autocomplete="off" '
            f'oninput="checkDual(this)" onblur="checkDual(this)">\n'
            f'        <span class="quest-math" style="margin-left:16px;">第二个数：</span>\n'
            f'        <input type="number" class="answer-input dual-b" id="{qid}b" data-target="{target}" '
            f'min="1" max="99" inputmode="numeric" autocomplete="off" '
            f'oninput="checkDual(this)" onblur="checkDual(this)">'
        )

        return f'''    <!-- Q{num} -->
    <div class="quest-card" id="{qid}-card">
      <div class="quest-header"><span class="quest-num">{num}</span><span style="font-weight:700;">{q['title']}</span></div>
{content}
      <div class="quest-row">
        {input_html}
      </div>
      <div class="feedback" id="{qid}-fb"></div>
    </div>'''

    if q['type'] == 'fill':
        equation = q.get('equation', '')
        scene = q.get('scene', '')
        question = q.get('question', '')
        title = q.get('title', '')

        # Build scene HTML
        scene_html = ''
        if scene:
            # Queue problems and word problems get scene-box styling
            if '排队' in title or '🍎' in scene or '🐦' in scene or '🍬' in scene or '🌸' in scene or '🍓' in scene or '💰' in scene:
                scene_html = f'<div class="scene-box">{scene}</div>'
            else:
                scene_html = f'<div class="quest-scene">{scene}</div>'

        # Build content based on question type
        if '下一个数' in str(equation):
            # Pattern questions
            content = f'<div class="quest-scene">{equation}</div>'
        elif q.get('scene') and ('：' in str(q.get('equation', '')) or '填几' in str(q.get('equation', ''))):
            content = f'<div class="scene-box">{scene}</div>\n      <div class="quest-scene">{question}</div>'
        elif '排队' in title:
            # Queue problems: show scene + question
            content = f'{scene_html}\n      <div class="quest-scene">{question}</div>'
        elif question:
            # Word problems with explicit question (e.g., Q12 alternatives)
            content = f'{scene_html}\n      <div class="quest-scene">{question}</div>'
        elif equation:
            # Regular math problems
            content = f'<div class="quest-row">\n        <span class="quest-math">{equation}</span>\n      </div>'
            if question:
                content += f'\n      <div class="quest-scene">{question}</div>'
        else:
            # Fallback
            content = scene_html

        # Determine input type: text answer (emoji) vs numeric
        is_text = q.get('is_text_answer', False)
        if is_text:
            input_html = (
                f'<input type="text" class="answer-input" id="{qid}" data-answer="{q["answer"]}" '
                f'autocomplete="off" oninput="checkSingle(this)" onblur="checkSingle(this)">'
            )
        else:
            # Size the max attribute to the expected answer (万以内 answers > 99)
            try:
                ans_val = int(q['answer'])
            except (ValueError, TypeError):
                ans_val = 99
            if ans_val > 999:
                max_val = 99999
            elif ans_val > 99:
                max_val = 999
            else:
                max_val = 99
            input_html = (
                f'<input type="number" class="answer-input" id="{qid}" data-answer="{q["answer"]}" '
                f'min="0" max="{max_val}" inputmode="numeric" autocomplete="off" '
                f'oninput="checkSingle(this)" onblur="checkSingle(this)">'
            )

        return f'''    <!-- Q{num} -->
    <div class="quest-card" id="{qid}-card">
      <div class="quest-header"><span class="quest-num">{num}</span><span style="font-weight:700;">{q['title']}</span></div>
{content}
      <div class="quest-row">
        <span class="quest-math">答案是：</span>
        {input_html}
      </div>
      <div class="feedback" id="{qid}-fb"></div>
    </div>'''

    else:  # choice
        scene = q.get('scene', '')
        shapes = q.get('shapes', [])
        options_html = ''

        if shapes:
            grid_items = ''.join(f'<div class="shape-item">{s}</div>' for s in shapes)
            scene_html = f'<div class="quest-scene">{scene}</div>\n      <div class="shape-grid">\n        {grid_items}\n      </div>'
        else:
            scene_html = f'<div class="quest-scene">{scene}</div>'

        opt_items = ''
        for key, label in q['options']:
            opt_id = f'{qid}-{key}'
            opt_items += f'<div class="option-card"><input type="radio" name="{qid}" id="{opt_id}" value="{key}"><label for="{opt_id}">{label}</label></div>\n        '

        return f'''    <!-- Q{num} -->
    <div class="quest-card" id="{qid}-card">
      <div class="quest-header"><span class="quest-num">{num}</span><span style="font-weight:700;">{q['title']}</span></div>
{scene_html}
      <div class="options-group" id="{qid}-options">
        {opt_items.strip()}
      </div>
      <div class="feedback" id="{qid}-fb"></div>
    </div>'''

def generate_explanations(questions):
    """Generate explanation text for each question."""
    explanations = {}
    for qid, q in questions.items():
        num = qid.replace('q', '')
        if q['type'] == 'dual_fill':
            target = q['target_num']
            explanations[qid] = {
                'ok': f'两个数相加等于{target}，拆分正确！🎉',
                'fix': f'两个数相加必须等于{target}。',
            }
        elif q['type'] == 'fill':
            ans = q['answer']
            eq = q.get('equation', '')
            title = q.get('title', '')
            scene = q.get('scene', '')
            question = q.get('question', '')
            if '下一个数' in str(eq):
                explanations[qid] = {
                    'ok': f'{ans}！规律找得很准！🎉',
                    'fix': f'仔细观察数列的规律，下一个数是{ans}。',
                }
            elif '括号' in str(eq) and ('×' in str(eq) or '÷' in str(eq)):
                explanations[qid] = {
                    'ok': f'括号里填{ans}，完全正确！🎉',
                    'fix': f'想口诀或用连加检查：{eq}，答案是{ans}。',
                }
            elif '括号' in str(eq):
                explanations[qid] = {
                    'ok': f'括号里填{ans}，完全正确！🎉',
                    'fix': f'用逆运算：{eq}，答案是{ans}。',
                }
            elif '连加' in title or '连减' in title:
                explanations[qid] = {
                    'ok': f'{ans}，从左到右计算正确！🎉',
                    'fix': f'从左到右一步步算，答案是{ans}。',
                }
            elif '排队' in title:
                explanations[qid] = {
                    'ok': f'{ans}人，排队问题理解到位！🎉',
                    'fix': f'前面的人 + 后面的人 + 自己 = 总人数，答案是{ans}。',
                }
            elif '思维应用题' in title:
                explanations[qid] = {
                    'ok': f'答案是{ans}，完全正确！🎉',
                    'fix': f'仔细阅读题目，一步步计算，答案是{ans}。',
                }
            elif '数字拆分' in title:
                explanations[qid] = {
                    'ok': f'{ans}，拆分正确！🎉',
                    'fix': f'{ans}可以拆分成两个数相加，答案是{ans}。',
                }
            elif '等量代换' in title:
                explanations[qid] = {
                    'ok': f'{ans}，代换正确！🎉',
                    'fix': f'一步步代换，答案是{ans}。',
                }
            elif '判断对错' in title:
                explanations[qid] = {
                    'ok': f'判断正确！🎉',
                    'fix': q.get('answer_text', f'正确答案请重新计算。'),
                }
            elif '方位判断' in title:
                explanations[qid] = {
                    'ok': f'答案是{ans}，位置判断正确！🎉',
                    'fix': f'仔细数一数位置，答案是{ans}。',
                }
            elif scene and question:
                explanations[qid] = {
                    'ok': f'答案是{ans}，完全正确！🎉',
                    'fix': f'仔细阅读题目，答案是{ans}。',
                }
            else:
                explanations[qid] = {
                    'ok': f'答对了！太棒了！🎉',
                    'fix': f'正确答案是{ans}。',
                }
        else:
            explanations[qid] = {
                'ok': f'选择正确！{q.get("answer_text", "")}🎉',
                'fix': f'正确答案是：{q.get("answer_text", "")}',
            }
        # Special handling for "which largest" questions
        if q.get('title') == '哪个结果最大':
            correct_label = ''
            for key, label in q.get('options', []):
                if key == q.get('answer'):
                    correct_label = label
                    break
            explanations[qid] = {
                'ok': f'选择正确！{correct_label} 结果最大🎉',
                'fix': f'分别计算三个算式，{correct_label} 的结果最大。',
            }
        # Special handling for count shape questions
        if q.get('title') == '数图形':
            ans = q.get('answer', '')
            explanations[qid] = {
                'ok': f'数对了！一共{ans}个🎉',
                'fix': f'仔细数一数，一共有{ans}个。可以用"划掉法"避免重复。',
            }
        # Special handling for new types
        if q.get('title') == '找不同':
            explanations[qid] = {
                'ok': f'找对了！{q.get("answer_text", "")}🎉',
                'fix': f'正确答案是{q.get("answer_text", "")}，注意分类标准。',
            }
        if q.get('title') == '比大小排序':
            explanations[qid] = {
                'ok': f'排序正确！{q.get("answer_text", "")}🎉',
                'fix': f'正确答案是{q.get("answer_text", "")}，按大小顺序排列。',
            }
    return explanations

def generate_thinking_html(date_obj, theme, questions):
    """Generate complete thinking training HTML."""
    date_str = format_date_zh(date_obj)
    total = len(questions)
    explanations = generate_explanations(questions)

    # Group questions by section
    sections = [
        ('⚡', '脑力热身', '3分钟', ['q1', 'q2', 'q3']),
        ('🧩', '思维训练 A：逻辑推理', '5分钟', ['q4', 'q5', 'q6']),
        ('🔢', '思维训练 B：数感与计算', '5分钟', ['q7', 'q8', 'q9', 'q10']),
        ('👁️', '思维训练 C：空间与观察', '4分钟', ['q11', 'q12']),
    ]

    # Render all questions
    q_htmls = {}
    for qid, q in questions.items():
        idx = int(qid.replace('q', '')) - 1
        q_htmls[qid] = render_question(q, idx)

    # Build sections HTML
    sections_html = ''
    for i, (icon, title, time, qids) in enumerate(sections):
        section_questions = '\n\n'.join(q_htmls[qid] for qid in qids)
        divider = '\n  <div class="divider">🏰🧩🏰</div>\n\n' if i < len(sections) - 1 else ''

        sections_html += f'''  <!-- {title} -->
  <div class="card">
    <h2><span class="icon">{icon}</span> {title} <span class="section-time">⏱ {time}</span></h2>

{section_questions}
  </div>
{divider}'''

    # Answers JSON for JS
    answers_json = {}
    accept_answers_json = {}
    dual_targets = {}
    for qid, q in questions.items():
        if q['type'] == 'dual_fill':
            answers_json[qid] = f"{q['answer_a']}+{q['answer_b']}"
            dual_targets[qid] = q['target_num']
        else:
            answers_json[qid] = str(q['answer'])
            if 'accept_answers' in q:
                accept_answers_json[qid] = [str(x) for x in q['accept_answers']]

    explanations_json = {}
    for qid, exp in explanations.items():
        explanations_json[qid] = exp

    # Coach notes
    week = get_week_number(date_obj)
    coach_notes = {
        'week1_2': '⚡ 热身（Q1-Q3）：帮助孩子快速进入数学状态，建立信心。🧩 找规律（Q4-Q6）：引导孩子说出"每次多几"或"循环规律"。🔢 计算（Q7-Q10）：Q7逆运算培养方程意识，Q9应用题训练两步运算。👁️ 空间观察（Q11-Q12）：教孩子用"划掉法"数图形，排队问题核心公式：前面+后面+自己=总人数。',
        'g2_mul_intro': '⚡ 本周刚接触乘法：乘法就是"几个几相加"。同数连加题（Q7）让孩子先动手加一加，再对照 Q10 的小乘法题感受"乘法是连加的快捷方式"。其余题目都是熟悉的加减与思维题，每天只有2道乘法内容，帮孩子平稳过渡。家长可以用生活场景演示（每盘3个饺子，4盘一共几个）。',
        'g2_mul_easy': '⚡ 本周练 2-5 的口诀，每天4道乘法内容。口诀记不牢时鼓励用连加验证（5×3 就是 5+5+5），不要催促背诵速度。🧩 找规律继续巩固。🔢 乘法应用题（Q9）引导孩子说出"每份几、有几份"再列式。',
        'g2_mul_build': '⚡ 口诀扩展到 2-9，每天5-6道乘法内容。乘加乘减（Q10）必须先算乘法。倍数问题（Q8）：3倍就是3个那么多，用乘法算。口诀不熟的大数（7、8、9）可以退回连加验证。',
        'g2_mul_div_intro': '⚡ 本周引入除法：除法就是"平均分"。Q1 和 Q9 都是小除数（2-5），可以让孩子动手分一分实物再列式。除法和乘法是一家人：12÷3=4 因为 3×4=12。',
        'g2_mul_div': '⚡ 乘除互逆：除法想口诀（36÷6想"六几三十六"）。🧩 周期问题让孩子自己列除法算式。🔢 乘除混合从左往右算。逆运算填空是方程思想的启蒙，鼓励孩子先说思路再填数。',
        'g2_remainder': '⚡ 有余数除法核心口诀：余数一定比除数小！🧩 周期问题本质就是余数：第n个 = n ÷ 每组个数 看余数。🔢 填空题"( ? )÷5=4余3"要倒推：4×5+3。应用题先判断求商还是求余数。',
        'g2_mixed_ops': '⚡ 运算顺序是本周核心：先乘除后加减，有括号先算括号。🧩 两步应用题让孩子说"先算什么、再算什么"。🔢 混合填空鼓励用逆推。空间题继续训练有序观察。',
        'g2_10000': '⚡ 万以内数：数位顺序（个十百千）是基础，先比千位再往下比。🧩 数的组成题让孩子在纸上写数位表。🔢 整百整千加减可以"先看成几个百/几个千"。应用题注意进位退位。',
        'g2_mastery': '⚡ 本周为二年级综合：题型混编，先读题判断考什么（倍数？余数？两步？）。🧩 周期问题、找规律（翻倍/平方数）是上实常考类型，鼓励孩子说出规律再作答。🔢 混合运算先看运算顺序再动笔。',
        'default': '⚡ 热身：帮助孩子快速进入状态。🧩 逻辑推理：鼓励孩子画图理解。🔢 数感计算：注意运算顺序，从左到右。👁️ 空间观察：教孩子有序计数，避免遗漏或重复。',
    }

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>🧠 思维训练营 · 每日冲刺</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}

  :root {{
    --bg: #FFF8F0;
    --card: #FFFFFF;
    --primary: #FF6B6B;
    --accent: #4ECDC4;
    --gold: #FFD93D;
    --purple: #A78BFA;
    --blue: #60A5FA;
    --green: #34D399;
    --orange: #FB923C;
    --text: #2D3436;
    --text-light: #636E72;
    --success: #00B894;
    --success-bg: #E8FFF5;
    --error: #E17055;
    --error-bg: #FFF3ED;
    --radius: 16px;
    --shadow: 0 4px 20px rgba(0,0,0,0.08);
  }}

  body {{
    font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
    background: var(--bg); color: var(--text); line-height: 1.6; min-height: 100vh;
  }}
  .container {{ max-width: 960px; margin: 0 auto; padding: 16px; }}

  /* 计分板 */
  .scoreboard {{
    position: sticky; top: 12px; z-index: 100;
    background: rgba(255,255,255,0.97); backdrop-filter: blur(12px);
    border-radius: var(--radius); padding: 14px 22px; margin-bottom: 20px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.12);
    display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px;
  }}
  .scoreboard .score {{ font-size: 18px; font-weight: 800; color: var(--text); }}
  .scoreboard .score .correct {{ color: var(--success); }}
  .scoreboard .status {{ font-size: 13px; color: var(--text-light); }}
  .progress-mini {{
    flex: 1; min-width: 120px; height: 8px; background: #E8E8E8; border-radius: 4px; overflow: hidden; margin: 0 16px;
  }}
  .progress-mini-fill {{ height: 100%; background: linear-gradient(90deg, var(--green), var(--accent)); border-radius: 4px; transition: width 0.4s ease; width: 0%; }}

  .header {{
    background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 50%, #FFD93D 100%);
    border-radius: var(--radius); padding: 28px 24px; text-align: center; color: white;
    margin-bottom: 20px; box-shadow: 0 8px 32px rgba(255,107,107,0.3);
  }}
  .header h1 {{ font-size: 1.7em; font-weight: 800; text-shadow: 0 2px 8px rgba(0,0,0,0.15); }}
  .header .subtitle {{ font-size: 1em; opacity: 0.95; margin-top: 6px; }}
  .header .date-badge {{ display: inline-block; background: rgba(255,255,255,0.25); backdrop-filter: blur(4px); padding: 4px 14px; border-radius: 20px; font-size: 0.85em; margin-top: 10px; }}

  /* 卡片 */
  .card {{
    background: var(--card); border-radius: 20px; padding: 22px 20px; margin-bottom: 20px; box-shadow: var(--shadow);
  }}
  .card h2 {{ font-size: 1.2em; font-weight: 800; margin-bottom: 14px; display: flex; align-items: center; gap: 8px; }}
  .card h2 .icon {{ font-size: 24px; }}
  .section-time {{ margin-left: auto; font-size: 0.75em; background: rgba(0,0,0,0.06); padding: 3px 10px; border-radius: 12px; font-weight: 500; }}

  .intro-text {{ font-size: 15px; color: #555; line-height: 1.8; margin-bottom: 12px; }}

  /* 题目卡片 */
  .quest-card {{
    background: #F8F9FA; border-radius: 14px; padding: 16px; margin-bottom: 14px;
    border-left: 5px solid #B0BEC5; transition: border-color 0.3s, background 0.3s;
  }}
  .quest-card.correct {{ background: var(--success-bg); border-left-color: var(--success); }}
  .quest-card.wrong {{ background: var(--error-bg); border-left-color: var(--error); }}
  .quest-card.checked {{ pointer-events: none; }}

  .quest-header {{ display: flex; align-items: center; gap: 10px; margin-bottom: 10px; }}
  .quest-num {{
    display: inline-flex; align-items: center; justify-content: center;
    background: var(--purple); color: #fff; width: 32px; height: 32px;
    border-radius: 50%; font-size: 14px; font-weight: 800; flex-shrink: 0;
  }}
  .quest-card.correct .quest-num {{ background: var(--success); }}
  .quest-card.wrong .quest-num {{ background: var(--error); }}

  .quest-scene {{ font-size: 15px; color: #555; line-height: 1.7; margin-bottom: 12px; }}

  .quest-row {{
    display: flex; align-items: center; gap: 12px; flex-wrap: wrap;
  }}
  .quest-math {{ font-size: 18px; font-weight: 700; color: var(--text); letter-spacing: 1px; }}

  .answer-input {{
    width: 70px; height: 44px; font-size: 20px; font-weight: 700; text-align: center;
    border: 3px solid #E0E0E0; border-radius: 12px; outline: none;
    transition: border-color 0.3s, background 0.3s; background: #FAFAFA;
    -webkit-appearance: none; appearance: none;
  }}
  .answer-input:focus {{ border-color: var(--accent); background: white; box-shadow: 0 0 0 3px rgba(78,205,196,0.15); }}
  .answer-input.correct-input {{ border-color: var(--success); background: #E8FFF5; color: #0A6B55; }}
  .answer-input.wrong-input {{ border-color: var(--error); background: #FFF3ED; color: #C0392B; }}
  .answer-input:disabled {{ opacity: 0.85; }}

  .feedback {{
    display: none; margin-top: 10px; font-size: 14px; font-weight: 600; line-height: 1.6;
  }}
  .feedback.show {{ display: block; }}
  .feedback.correct-fb {{ color: #0A6B55; }}
  .feedback.wrong-fb {{ color: #C0392B; }}

  /* 选项卡片 */
  .options-group {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }}
  .option-card {{ flex: 1; min-width: 80px; position: relative; }}
  .option-card input[type="radio"] {{ display: none; }}
  .option-card label {{
    display: flex; align-items: center; justify-content: center;
    padding: 12px 14px; border: 3px solid #E0E0E0; border-radius: 12px;
    cursor: pointer; font-size: 15px; font-weight: 600; transition: all 0.25s;
    background: #FAFAFA; min-height: 46px; text-align: center;
  }}
  .option-card label:hover {{ border-color: var(--accent); background: #F0FFFE; }}
  .option-card input[type="radio"]:checked + label {{
    border-color: var(--accent); background: linear-gradient(135deg, #E8FFF5, #F0FFFE);
    color: var(--accent); box-shadow: 0 2px 10px rgba(78,205,196,0.2);
  }}
  .quest-card.checked .option-card label {{ cursor: default; pointer-events: none; }}
  .quest-card.checked .option-card input[type="radio"] {{ pointer-events: none; }}

  /* 场景插图 */
  .scene-box {{
    background: #FFF9E6; border-radius: 12px; padding: 14px; margin: 10px 0;
    text-align: center; font-size: 1.2em; line-height: 1.8;
  }}
  .shape-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px; max-width: 240px; margin: 10px auto; }}
  .shape-item {{ font-size: 1.8em; text-align: center; padding: 4px; border-radius: 8px; background: #F0F0F0; }}

  /* 成就 */
  .achievement-card {{
    background: linear-gradient(135deg, #fff8e1, #ffecb3);
    border: 3px solid #ffc107; text-align: center; padding: 26px 18px;
    margin-top: 20px;
  }}
  .medal {{ font-size: 56px; display: block; margin-bottom: 10px; }}
  .achievement-card h2 {{ color: #e65100; justify-content: center; font-size: 20px; }}
  .achievement-card .cheer {{ font-size: 16px; color: #bf360c; line-height: 2; margin-top: 8px; }}

  .coach-notes {{
    background: #F0F0F0; border-radius: var(--radius); padding: 20px 24px;
    margin-top: 24px; border-left: 5px solid var(--purple);
  }}
  .coach-notes h3 {{ font-size: 1em; color: var(--purple); margin-bottom: 10px; display: flex; align-items: center; gap: 8px; }}
  .coach-notes li {{ font-size: 13px; color: var(--text-light); line-height: 1.8; margin-bottom: 6px; }}

  .divider {{ text-align: center; margin: 24px 0; font-size: 22px; letter-spacing: 10px; opacity: 0.5; }}

  /* 烟花 */
  .confetti-container {{ position: fixed; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; z-index: 9999; overflow: hidden; }}
  .confetti {{ position: absolute; top: -10px; opacity: 0; animation: confetti-fall 3s ease-out forwards; }}
  @keyframes confetti-fall {{ 0%{{opacity:1;transform:translateY(0) rotate(0deg)}} 100%{{opacity:0;transform:translateY(100vh) rotate(720deg)}} }}

  .retry-btn {{
    display: inline-flex; align-items: center; gap: 8px;
    background: linear-gradient(135deg, #6366f1, #8b5cf6); color: #fff; border: none;
    border-radius: 16px; padding: 12px 36px; font-size: 17px; font-weight: 700;
    cursor: pointer; box-shadow: 0 4px 15px rgba(99,102,241,0.3); transition: transform 0.2s;
  }}
  .retry-btn:hover {{ transform: scale(1.05); }}

  /* 响应式 */
  @media (max-width: 600px) {{
    .container {{ padding: 10px; }}
    .header h1 {{ font-size: 1.3em; }}
    .card {{ padding: 16px 12px; }}
    .quest-math {{ font-size: 16px; }}
    .answer-input {{ width: 60px; height: 42px; font-size: 18px; }}
    .options-group {{ flex-direction: column; }}
    .option-card {{ min-width: 100%; }}
    .shape-grid {{ grid-template-columns: repeat(4, 1fr); max-width: 200px; }}
    .shape-item {{ font-size: 1.5em; }}
  }}
  @media (min-width: 601px) and (max-width: 1024px) {{ .container {{ max-width: 720px; }} }}
  @media (min-width: 1025px) {{ .container {{ max-width: 960px; }} }}
</style>
</head>
<body>
<div class="container">

  <!-- 计分板 -->
  <div class="scoreboard">
    <div class="score"><span class="correct" id="correctCount">0</span> / <span id="totalCount">{total}</span> 正确</div>
    <div class="progress-mini"><div class="progress-mini-fill" id="progressFill"></div></div>
    <div class="status" id="scoreStatus">{theme['emoji']} 开始思维训练吧！加油 💪</div>
  </div>

  <!-- 标题 -->
  <div class="header">
    <h1>🧠 思维训练营 · 每日冲刺</h1>
    <div class="subtitle">今日主题：{theme['emoji']} <strong>{theme['name']}大冒险</strong></div>
    <div class="date-badge">📅 {date_str}</div>
  </div>

{sections_html}

  <div class="divider">🏆🏆🏆</div>

  <!-- 成就 -->
  <div class="card achievement-card" id="achievement" style="display:none;">
    <span class="medal" id="medal">🏆</span>
    <h2 id="achieveTitle">🎉 恭喜！🎉</h2>
    <div class="cheer" id="achieveText"></div>
  </div>

  <div style="text-align:center;margin-top:18px;">
    <button class="retry-btn" onclick="retry()">🔄 再试一次</button>
  </div>

  <!-- 教练笔记 -->
  <div class="coach-notes">
    <h3>📝 教练笔记（家长参考）</h3>
    <p style="font-size:13px;color:var(--text-light);line-height:1.8;">{coach_notes.get(get_difficulty(week), coach_notes['default'])}</p>
  </div>

  <div style="text-align:center;font-size:13px;color:var(--text-light);padding:24px 0;">🧠 思维训练营 · 每日冲刺 &nbsp;|&nbsp; 坚持每天练，思维更灵活！💪</div>
</div>

<!-- 烟花容器 -->
<div class="confetti-container" id="confettiContainer"></div>

<script>
// ===== 音效 =====
const AudioCtx = window.AudioContext || window.webkitAudioContext;
let audioCtx;
function getAudioCtx() {{ if (!audioCtx) audioCtx = new AudioCtx(); return audioCtx; }}

function playCorrect() {{
  try {{
    const ctx = getAudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain); gain.connect(ctx.destination);
    osc.type = 'sine';
    const t = ctx.currentTime;
    osc.frequency.setValueAtTime(523.25, t);
    osc.frequency.setValueAtTime(659.25, t + 0.1);
    osc.frequency.setValueAtTime(783.99, t + 0.2);
    gain.gain.setValueAtTime(0.3, t);
    gain.gain.exponentialRampToValueAtTime(0.001, t + 0.5);
    osc.start(t); osc.stop(t + 0.5);
  }} catch(e) {{}}
}}

function playWrong() {{
  try {{
    const ctx = getAudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.connect(gain); gain.connect(ctx.destination);
    osc.type = 'sawtooth';
    const t = ctx.currentTime;
    osc.frequency.setValueAtTime(300, t);
    osc.frequency.linearRampToValueAtTime(150, t + 0.4);
    gain.gain.setValueAtTime(0.15, t);
    gain.gain.exponentialRampToValueAtTime(0.001, t + 0.45);
    osc.start(t); osc.stop(t + 0.45);
  }} catch(e) {{}}
}}

// 单题即时检查（输入框专用）
function checkSingle(input) {{
  const val = input.value.trim();
  if (val === '') {{
    input.className = 'answer-input';
    const card = input.closest('.quest-card');
    if (card) {{
      card.className = 'quest-card';
      const fb = card.querySelector('.feedback');
      if (fb) {{ fb.className = 'feedback'; fb.textContent = ''; }}
    }}
    return;
  }}
  const qId = input.id;
  const expected = answers[qId];
  const isCorrect = isAnswerCorrect(qId, val);

  const card = input.closest('.quest-card');
  const fb = card ? card.querySelector('.feedback') : null;

  if (isCorrect) {{
    input.className = 'answer-input correct-input';
    if (card) card.className = 'quest-card correct';
    if (fb) {{
      fb.className = 'feedback show correct-fb';
      const data = explanations[qId];
      fb.textContent = '✅ ' + (data ? data.ok : '答对了！太棒了！🌟');
    }}
    playCorrect();
  }} else {{
    input.className = 'answer-input wrong-input';
    if (card) card.className = 'quest-card wrong';
    if (fb) {{
      fb.className = 'feedback show wrong-fb';
      const data = explanations[qId];
      fb.innerHTML = '❌ 不对哦<br>💡 正确答案：' + (data ? data.fix : expected);
    }}
    playWrong();
  }}

  // Update scoreboard
  document.getElementById('correctCount').textContent =
    Array.from(document.querySelectorAll('.answer-input.correct-input')).length;
}}

// 双空检查（数字拆分题）
const dualChecked = {{}};
function checkDual(input) {{
  const card = input.closest('.quest-card');
  if (!card) return;
  const qId = card.id.replace('-card', '');
  const target = parseInt(input.dataset.target);
  const inputA = card.querySelector('.dual-a');
  const inputB = card.querySelector('.dual-b');
  const valA = inputA ? inputA.value.trim() : '';
  const valB = inputB ? inputB.value.trim() : '';
  const fb = card.querySelector('.feedback');

  // Only check when both fields have values
  if (valA === '' || valB === '') {{
    inputA.className = 'answer-input dual-a';
    inputB.className = 'answer-input dual-b';
    card.className = 'quest-card';
    if (fb) {{ fb.className = 'feedback'; fb.textContent = ''; }}
    return;
  }}

  if (dualChecked[qId]) return;

  const numA = parseInt(valA);
  const numB = parseInt(valB);
  const correct = (numA + numB === target && numA > 0 && numB > 0);
  dualChecked[qId] = true;

  if (correct) {{
    correctCount++;
    playCorrect();
    card.className = 'quest-card correct checked';
    card.querySelector('.quest-num').textContent = '✅';
    if (fb) {{
      fb.className = 'feedback show correct-fb';
      fb.textContent = '✅ ' + numA + ' + ' + numB + ' = ' + target + '，拆分正确！🎉';
    }}
    inputA.className = 'answer-input dual-a correct-input';
    inputB.className = 'answer-input dual-b correct-input';
    inputA.disabled = true;
    inputB.disabled = true;
  }} else {{
    playWrong();
    card.className = 'quest-card wrong checked';
    card.querySelector('.quest-num').textContent = '❌';
    if (fb) {{
      fb.className = 'feedback show wrong-fb';
      fb.innerHTML = '❌ ' + numA + ' + ' + numB + ' = ' + (numA+numB) + '，不等于 ' + target + '<br>💡 两个数相加必须等于 ' + target + '，再试试！';
    }}
    inputA.className = 'answer-input dual-a wrong-input';
    inputB.className = 'answer-input dual-b wrong-input';
  }}

  checked.add(qId);
  document.getElementById('correctCount').textContent = correctCount;
  document.getElementById('progressFill').style.width = (checked.size / TOTAL * 100) + '%';

  const s = document.getElementById('scoreStatus');
  if (checked.size === TOTAL) {{
    if (correctCount === TOTAL) s.textContent = '🎊 全部答对！太厉害了！';
    else if (correctCount >= 9) s.textContent = '🧠 思维大师！';
    else if (correctCount >= 7) s.textContent = '⭐ 思维精英！';
    else if (correctCount >= 5) s.textContent = '🌟 思维新秀！';
    else s.textContent = '💪 继续加油！';
  }} else {{
    s.textContent = '已完成 ' + checked.size + '/' + TOTAL + ' · 答对 ' + correctCount + ' 题';
  }}

  if (checked.size === TOTAL) {{
    setTimeout(() => showAchievement(), 600);
  }}
}}

// ===== 答案 =====
const TOTAL = {total};
let correctCount = 0;
const checked = new Set();

const answers = {json.dumps(answers_json)};

const acceptAnswers = {json.dumps(accept_answers_json)};

const dualTargets = {json.dumps(dual_targets)};

const explanations = {json.dumps(explanations_json, ensure_ascii=False)};

function getInputValue(qId) {{
  const input = document.getElementById(qId);
  if (input) return input.value.trim();
  const radios = document.querySelectorAll(`input[name="${{qId}}"]:checked`);
  return radios.length > 0 ? radios[0].value : '';
}}

function isAnswerCorrect(qId, userAnswer) {{
  if (acceptAnswers[qId] && acceptAnswers[qId].length > 0) {{
    return acceptAnswers[qId].includes(String(userAnswer));
  }}
  return String(userAnswer) === String(answers[qId]);
}}

function checkAnswer(qId) {{
  if (checked.has(qId)) return;

  const userAnswer = getInputValue(qId);
  if (!userAnswer) return;

  checked.add(qId);
  const correct = isAnswerCorrect(qId, userAnswer);
  const card = document.getElementById(qId + '-card');
  const fb = document.getElementById(qId + '-fb');
  const data = explanations[qId];

  if (correct) {{
    correctCount++;
    playCorrect();
    card.className = 'quest-card correct checked';
    card.querySelector('.quest-num').textContent = '✅';
    fb.className = 'feedback show correct-fb';
    fb.textContent = '✅ ' + data.ok;

    const input = document.getElementById(qId);
    if (input) input.className = 'answer-input correct-input';

    card.querySelectorAll('input[type="radio"]').forEach(r => {{ r.disabled = true; }});
    card.querySelectorAll('.option-card label').forEach(l => {{
      l.style.borderColor = '#E0E0E0';
      l.style.opacity = '0.6';
    }});
    const correctRadio = card.querySelector(`input[value="${{answers[qId]}}"]`);
    if (correctRadio) {{
      correctRadio.nextElementSibling.style.borderColor = 'var(--success)';
      correctRadio.nextElementSibling.style.background = '#E8FFF5';
      correctRadio.nextElementSibling.style.opacity = '1';
    }}
  }} else {{
    playWrong();
    card.className = 'quest-card wrong checked';
    card.querySelector('.quest-num').textContent = '❌';
    fb.className = 'feedback show wrong-fb';
    fb.innerHTML = '❌ 答错了<br>💡 正确答案：' + data.fix;

    const input = document.getElementById(qId);
    if (input) input.className = 'answer-input wrong-input';
    card.querySelectorAll('input[type="radio"]').forEach(r => {{ r.disabled = true; }});
    card.querySelectorAll('.option-card label').forEach(l => {{
      l.style.borderColor = '#E0E0E0';
      l.style.opacity = '0.6';
    }});
    const correctRadio = card.querySelector(`input[value="${{answers[qId]}}"]`);
    if (correctRadio) {{
      correctRadio.nextElementSibling.style.borderColor = 'var(--error)';
      correctRadio.nextElementSibling.style.background = '#FFF3ED';
      correctRadio.nextElementSibling.style.opacity = '1';
    }}
  }}

  // 更新计分板
  document.getElementById('correctCount').textContent = correctCount;
  document.getElementById('progressFill').style.width = (checked.size / TOTAL * 100) + '%';

  const s = document.getElementById('scoreStatus');
  if (checked.size === TOTAL) {{
    if (correctCount === TOTAL) s.textContent = '🎊 全部答对！太厉害了！';
    else if (correctCount >= 9) s.textContent = '🧠 思维大师！';
    else if (correctCount >= 7) s.textContent = '⭐ 思维精英！';
    else if (correctCount >= 5) s.textContent = '🌟 思维新秀！';
    else s.textContent = '💪 继续加油！';
  }} else {{
    s.textContent = '已完成 ' + checked.size + '/' + TOTAL + ' · 答对 ' + correctCount + ' 题';
  }}

  // 全部做完
  if (checked.size === TOTAL) {{
    setTimeout(() => showAchievement(), 600);
  }}

  // 自动聚焦下一题
  const qNum = parseInt(qId.replace('q', ''));
  if (qNum < TOTAL) {{
    const nextId = 'q' + (qNum + 1);
    const nextInput = document.getElementById(nextId);
    const nextOptions = document.querySelector(`input[name="${{nextId}}"]`);
    if (nextInput && !checked.has(nextId)) {{
      setTimeout(() => nextInput.focus(), 300);
    }} else if (nextOptions && !checked.has(nextId)) {{
      setTimeout(() => {{
        const nextCard = document.getElementById(nextId + '-card');
        if (nextCard) nextCard.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
      }}, 300);
    }}
  }}
}}

function showAchievement() {{
  const ach = document.getElementById('achievement');
  ach.style.display = 'block';
  let medal, title, text;
  if (correctCount === TOTAL) {{
    medal = '👑'; title = '🎊 满分通关！思维王者！🎊';
    text = '你真是超级聪明的小天才！今天的思维训练完全被你征服了！<br>坚持每天练习，你的思维会越来越厉害！🧠✨';
    launchConfetti();
  }} else if (correctCount >= 9) {{
    medal = '🧠'; title = '🥇 思维大师！';
    text = '答对了 ' + correctCount + '/' + TOTAL + ' 题，非常优秀！再检查一下就能满分了！';
  }} else if (correctCount >= 7) {{
    medal = '⭐'; title = '🥈 思维精英！';
    text = '答对了 ' + correctCount + '/' + TOTAL + ' 题，表现不错！有些小陷阱要注意哦！';
  }} else if (correctCount >= 5) {{
    medal = '🌟'; title = '🥉 思维新秀！';
    text = '答对了 ' + correctCount + '/' + TOTAL + ' 题，继续加油！多练习就能更厉害！';
  }} else {{
    medal = '💪'; title = '💪 潜力无限！';
    text = '答对了 ' + correctCount + '/' + TOTAL + ' 题，不要气馁！每天进步一点点，你会越来越棒的！';
  }}
  document.getElementById('medal').textContent = medal;
  document.getElementById('achieveTitle').textContent = title;
  document.getElementById('achieveText').innerHTML = text;
  ach.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
}}

function retry() {{
  checked.clear();
  for (const key in dualChecked) delete dualChecked[key];
  correctCount = 0;
  document.getElementById('correctCount').textContent = '0';
  document.getElementById('progressFill').style.width = '0%';
  document.getElementById('scoreStatus').textContent = '🧠 重新挑战吧！加油 💪';
  document.getElementById('achievement').style.display = 'none';

  for (let i = 1; i <= TOTAL; i++) {{
    const qId = 'q' + i;
    const card = document.getElementById(qId + '-card');
    const fb = document.getElementById(qId + '-fb');
    card.className = 'quest-card';
    card.querySelector('.quest-num').textContent = i;
    fb.className = 'feedback';
    fb.innerHTML = '';

    const input = document.getElementById(qId);
    if (input) {{
      input.value = '';
      input.disabled = false;
      input.className = 'answer-input';
    }}
    // Reset dual inputs
    card.querySelectorAll('.dual-a, .dual-b').forEach(inp => {{
      inp.value = '';
      inp.disabled = false;
      inp.className = inp.className.includes('dual-b') ? 'answer-input dual-b' : 'answer-input dual-a';
    }});
    card.querySelectorAll('input[type="radio"]').forEach(r => {{
      r.checked = false;
      r.disabled = false;
    }});
    card.querySelectorAll('.option-card label').forEach(l => {{
      l.style.borderColor = '#E0E0E0';
      l.style.background = '#FAFAFA';
      l.style.opacity = '1';
    }});
  }}
  window.scrollTo({{ top: 0, behavior: 'smooth' }});
  setTimeout(() => {{
    const firstInput = document.getElementById('q1');
    if (firstInput) firstInput.focus();
  }}, 500);
}}

function launchConfetti() {{
  const container = document.getElementById('confettiContainer');
  container.innerHTML = '';
  const colors = ['#FF6B6B','#FFD93D','#4ECDC4','#A78BFA','#60A5FA','#34D399','#FB923C','#F472B6'];
  for (let i = 0; i < 80; i++) {{
    const c = document.createElement('div');
    c.className = 'confetti';
    c.style.left = Math.random() * 100 + '%';
    c.style.animationDelay = Math.random() * 2 + 's';
    c.style.animationDuration = (2 + Math.random() * 2) + 's';
    c.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
    c.style.borderRadius = Math.random() > 0.5 ? '50%' : '2px';
    c.style.width = (6 + Math.random() * 8) + 'px';
    c.style.height = (6 + Math.random() * 8) + 'px';
    container.appendChild(c);
  }}
  setTimeout(() => container.innerHTML = '', 5000);
}}

// 绑定事件
document.querySelectorAll('.answer-input:not(.dual-a):not(.dual-b)').forEach(input => {{
  input.addEventListener('keydown', function(e) {{
    if (e.key === 'Enter') {{ e.preventDefault(); checkAnswer(this.id); }}
  }});
  input.addEventListener('blur', function() {{
    if (this.value !== '' && !checked.has(this.id)) checkAnswer(this.id);
  }});
}});

document.querySelectorAll('.option-card input[type="radio"]').forEach(radio => {{
  radio.addEventListener('change', function() {{
    checkAnswer(this.name);
  }});
}});
</script>
</body>
</html>"""

    return html


def main():
    target_date = date.today()
    output_dir = None

    args = sys.argv[1:]
    i = 0
    while i < len(args):
        if args[i] == '--output-dir' and i + 1 < len(args):
            output_dir = args[i + 1]
            i += 2
        else:
            try:
                target_date = date.fromisoformat(args[i])
            except ValueError:
                print(f"Invalid date: {args[i]}. Use YYYY-MM-DD format.")
                sys.exit(1)
            i += 1

    if output_dir is None:
        output_dir = os.path.dirname(os.path.abspath(__file__))

    week = get_week_number(target_date)
    day_in_week = get_day_in_week(target_date)
    difficulty = get_difficulty(week, day_in_week)

    # Get theme - weekends use Friday
    weekday = target_date.weekday()
    if weekday > 4:
        weekday = 4
    theme = THEMES[weekday]

    # Load question history for deduplication
    history = load_history()
    if 'thinking' not in history.get('used_questions', {}):
        history.setdefault('used_questions', {})['thinking'] = {}

    # Generate questions with retry on validation failures
    generators = {
        'week1_2': generate_week1_2,
        'week3_4': generate_week3_4,
        'week5_6': generate_week5_6,
        'week7_8': generate_week7_8,
        'week9_10': generate_week9_10,
        'week11_12': generate_week11_12,
        'week13_plus': generate_week13_plus,
        'g2_mul_intro': generate_g2_mul_intro,
        'g2_mul_easy': generate_g2_mul_easy,
        'g2_mul_build': generate_g2_mul_build,
        'g2_mul_div_intro': generate_g2_mul_div_intro,
        'g2_mul_div': generate_g2_mul_div,
        'g2_remainder': generate_g2_remainder,
        'g2_mixed_ops': generate_g2_mixed_ops,
        'g2_10000': generate_g2_10000,
        'g2_mastery': generate_g2_mastery,
    }

    gen_func = generators.get(difficulty, generate_week1_2)
    used_hashes = history['used_questions']['thinking']
    max_retries = 80
    questions = None
    validation_issues = []

    for attempt in range(max_retries):
        # Spread seeds widely across retry space to get genuinely different questions
        seed_val = date_based_seed(target_date) + attempt * 13597 + (attempt ** 2) * 31
        random.seed(seed_val)
        questions = gen_func()

        # Run validation expert
        is_valid, validation_issues = validate_thinking_questions(questions, history)
        
        # Block on BOTH critical math issues AND duplicates
        # Duplicates ARE critical - we must not repeat questions from previous days
        critical_issues = [i for i in validation_issues if any(
            keyword in i for keyword in ['答案错误', '答案不唯一', '选项有重复', '答案不能为负数', '与历史题目重复']
        )]
        
        if not critical_issues:
            break
        
        # If critical issues exist, retry
        if attempt < max_retries - 1:
            first_issue = critical_issues[0] if critical_issues else validation_issues[0]
            print(f"   ⚠️  关键校验失败，重试 ({attempt+1}/{max_retries}): {first_issue}")

    if not is_valid:
        print(f"   ⚠️  校验未完全通过，生成最佳可用结果:")
        for issue in validation_issues:
            print(f"      - {issue}")

    # Record new questions in history
    for qid, q in questions.items():
        h = hash_question(q)
        used_hashes[h] = {'date': target_date.isoformat(), 'qid': qid}

    history['used_questions']['thinking'] = used_hashes
    history['last_date'] = target_date.isoformat()
    save_history(history)

    # Generate HTML
    html = generate_thinking_html(target_date, theme, questions)

    # Write file
    filename = f"{target_date.isoformat()}-math-thinking.html"
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"✅ Generated: {filepath}")
    print(f"   Theme: {theme['emoji']} {theme['name']}")
    print(f"   Difficulty: {difficulty}")
    print(f"   Week: {week}")
    print(f"   Questions: {len(questions)} (4 sections)")
    print(f"   Week: {week}, Day in week: {day_in_week + 1}")

    # Print validation report
    print_validation_report(filename, is_valid, validation_issues)

    abs_path = os.path.abspath(filepath)
    file_url = f"file://{abs_path}"
    github_url = f"https://solomonhe-hgx.github.io/math-magic/{filename}"
    print(f"\n📎 Local: {file_url}")
    print(f"🌐 GitHub Pages: {github_url}")


if __name__ == '__main__':
    main()
