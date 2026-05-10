import asyncio
import sys
from core.llm import ChatEngine
from core.tts import TTSEngine
from core.stt import STTEngine
from config import LLM_MODEL

class VirtualCompanion:
    def __init__(self):
        print("--- 虚拟亲人陪伴系统 启动中 ---")
        self.llm = ChatEngine()
        self.tts = TTSEngine()
        # STT 加载较慢，提示用户
        print("正在初始化语音系统，请稍候...")
        self.stt = STTEngine()
        print("--- 系统就绪 ---")

    async def run(self):
        print("\n[系统已就绪]")
        print("操作指引：")
        print("1. 输入 'v' 并回车开始 3秒 语音录入")
        print("2. 直接输入文字进行对话")
        print("3. 输入 'q' 退出")

        while True:
            user_input = input("\n您想对小明说点什么？: ").strip()

            if user_input.lower() == 'q':
                break
            
            if user_input.lower() == 'v':
                # 录音模式
                audio_file = self.stt.record_audio(duration=4)
                text = self.stt.transcribe(audio_file)
                if not text:
                    print("小明没听清，您能再说一遍吗？")
                    continue
                print(f"您说: {text}")
                user_input = text
            
            # 获取 LLM 回复
            print("小明正在思考...")
            response = self.llm.chat(user_input)
            print(f"小明: {response}")

            # 语音播放
            await self.tts.generate_and_play(response)

if __name__ == "__main__":
    app = VirtualCompanion()
    try:
        asyncio.run(app.run())
    except KeyboardInterrupt:
        print("\n系统已关闭。")
        sys.exit(0)
