import json
import os
from datetime import datetime

class MemoryManager:
    def __init__(self, file_path="memory.json"):
        self.file_path = file_path
        self.data = self.load_memory()

    def load_memory(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "profile": {},      # 老人信息
            "events": [],       # 重要事件日志
            "relationships": {} # 亲友图谱
        }

    def save_memory(self):
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def add_event(self, content):
        event = {
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "content": content
        }
        self.data["events"].append(event)
        # 仅保留最近的 50 条记录
        if len(self.data["events"]) > 50:
            self.data["events"] = self.data["events"][-50:]
        self.save_memory()

    def get_recent_events(self, count=5):
        return self.data["events"][-count:]

    def update_relationship(self, name, relation):
        self.data["relationships"][name] = relation
        self.save_memory()
