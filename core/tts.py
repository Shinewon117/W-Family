import asyncio
import edge_tts
import pygame
import os
from config import TTS_VOICE

class TTSEngine:
    def __init__(self, voice=None):
        self.voice = voice if voice else TTS_VOICE
        self.output_file = "temp_voice.mp3"
        pygame.mixer.init()

    async def generate_and_play(self, text):
        # 移除表情描述文字，避免 TTS 读出 (例如 "(笑)")
        import re
        clean_text = re.sub(r'\(.*?\)', '', text)
        clean_text = re.sub(r'（.*?）', '', clean_text)
        
        communicate = edge_tts.Communicate(clean_text, self.voice)
        await communicate.save(self.output_file)
        
        self.play_audio()

    def play_audio(self):
        pygame.mixer.music.load(self.output_file)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)
        
        pygame.mixer.music.unload()
        try:
            os.remove(self.output_file)
        except:
            pass

# 测试代码
if __name__ == "__main__":
    tts = TTSEngine()
    asyncio.run(tts.generate_and_play("奶奶，我是小明，今天过得怎么样呀？"))
