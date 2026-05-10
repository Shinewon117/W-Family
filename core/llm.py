import ollama
from config import LLM_MODEL, PERSONA_PROMPT
from core.memory import MemoryManager

class ChatEngine:
    def __init__(self):
        self.model = LLM_MODEL
        self.memory = MemoryManager()
        self.system_prompt = PERSONA_PROMPT
        self.update_system_prompt()

    def update_system_prompt(self):
        # 将记忆融入系统提示词
        recent_events = self.memory.get_recent_events(3)
        memory_str = "\n".join([f"- {e['time']}: {e['content']}" for e in recent_events])
        
        full_prompt = self.system_prompt
        if memory_str:
            full_prompt += f"\n\n你记得的最近几件事：\n{memory_str}\n请在合适的时候自然地提起这些事，让老人感到被关心。"
            
        self.messages = [
            {"role": "system", "content": full_prompt}
        ]

    def chat(self, user_input):
        self.messages.append({"role": "user", "content": user_input})
        
        # 记录到记忆中
        self.memory.add_event(f"老人说: {user_input}")
        
        try:
            # 使用 Ollama 本地接口
            response = ollama.chat(model=self.model, messages=self.messages)
            assistant_message = response['message']['content']
            
            self.messages.append({"role": "assistant", "content": assistant_message})
            self.memory.add_event(f"小明说: {assistant_message}")
            
            # 保持上下文长度
            if len(self.messages) > 11:
                self.messages = [self.messages[0]] + self.messages[-10:]
                
            return assistant_message
        except Exception as e:
            if "not found" in str(e).lower():
                return f"哎呀，孙子找不到大脑了（请在终端运行: ollama pull {self.model}）"
            return f"哎呀，孙子刚才走神了，您再说一遍？（错误: {str(e)}）"

    def reset(self):
        self.update_system_prompt()
