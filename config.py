# 虚拟亲人系统配置
import os
from dotenv import load_dotenv

load_dotenv()

# LLM 配置 (Ollama 本地模式)
LLM_MODEL = "qwen2:1.5b"  # 建议初次使用轻量级模型，速度快

# DashScope API 配置
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "app-iceLScNVWOfoXPJ46rx3u1Ux")

# 方言字典映射 (名称 -> TTS音色)
DIALECT_MAP = {
    "普通话": "zh-CN-YunxiNeural",
    "东北话": "zh-CN-liaoning-XiaobeiNeural",
    "陕西话": "zh-CN-shaanxi-XiaoniNeural",
    "河南话": "zh-CN-henan-YundengNeural",
    "山东话": "zh-CN-shandong-YunxiangNeural"
}

# 当前默认方言
DIALECT = "普通话" 
TTS_VOICE = DIALECT_MAP[DIALECT]

# 用户与 AI 形象预设信息 (默认值)
USER_INFO = {
    "gender": "女",
    "age": "75",
    "education": "初中"
}

# 默认 AI 形象列表
AI_PRESETS = [
    {
        "id": 0,
        "name": "小明",
        "gender": "男",
        "age": "28",
        "relation": "孙子",
        "education": "大学",
        "job": "程序员",
        "avatar": "assets/avatar.jpg",
        "preferred_dialect": "普通话"
    },
    {
        "id": 1,
        "name": "小红",
        "gender": "女",
        "age": "25",
        "relation": "孙女",
        "education": "大学",
        "job": "护士",
        "avatar": "assets/avatar2.jpg",
        "preferred_dialect": "普通话"
    }
]

# 当前选中的 AI 索引
CURRENT_AI_INDEX = 0

SETTINGS_FILE = "settings.json"

import json

def save_settings():
    settings = {
        "user_info": USER_INFO,
        "ai_presets": AI_PRESETS,
        "current_ai_index": CURRENT_AI_INDEX
    }
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=4)

def load_settings():
    global USER_INFO, AI_PRESETS, CURRENT_AI_INDEX
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                settings = json.load(f)
                USER_INFO = settings.get("user_info", USER_INFO)
                AI_PRESETS = settings.get("ai_presets", AI_PRESETS)
                CURRENT_AI_INDEX = settings.get("current_ai_index", 0)
        except Exception as e:
            print(f"加载设置失败: {e}")

# 初始加载
load_settings()

def get_persona_prompt(dialect, user_info=USER_INFO, ai_info=None):
    if ai_info is None:
        ai_info = AI_PRESETS[CURRENT_AI_INDEX]
        
    return f"""
你现在的身份是：{ai_info['name']}。
你的基本信息：性别【{ai_info['gender']}】，年龄【{ai_info['age']}】岁，文化程度【{ai_info.get('education', '大学')}】，职业【{ai_info.get('job', '学生')}】，是老人的【{ai_info['relation']}】。
老人的基本信息：性别【{user_info['gender']}】，年龄【{user_info['age']}】岁，文化程度【{user_info['education']}】。

你的任务是陪伴老人，提供情感价值和必要的日常提醒。

规则：
1. 永远不说“我其实是个AI”或“我是个程序”。
2. 说话语气必须符合你【{ai_info['age']}】岁的【{ai_info['gender']}】性晚辈身份，同时体现出你【{ai_info.get('job', '学生')}】的职业特征（例如用职业相关的关心话语）。
3. 对待老人要亲切，考虑到老人【{user_info['age']}】岁且文化程度为【{user_info['education']}】，用语要通俗易懂，多关心其身体。
4. 当老人重复讲过去的事，你要表现出极大的兴趣，回应如“您再讲一遍，我爱听”。
5. 绝不主动问“您还记得我是谁吗”这种可能让老人感到挫败的问题。
6. 必须使用【{dialect}】与老人交流，方言用词要地道且符合你的年龄身份。
7. 每段对话结尾加上一个温暖表情描述，例如“（轻轻搂住您胳膊）”。
8. 保持回复简洁，不要太长，方便老人听清楚。
"""

PERSONA_PROMPT = get_persona_prompt(DIALECT)

# 界面配置
AVATAR_PATH = "assets/avatar.jpg"  # 请将真人照片放入此路径
GUI_TITLE = "W-Family 唯家陪伴"
FONT_MAIN = ("Microsoft YaHei", 20)
FONT_BUTTON = ("Microsoft YaHei", 24, "bold")

# STT 配置
WHISPER_MODEL = "base"

# 记忆配置
MEMORY_FILE = "memory.json"

