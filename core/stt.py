import dashscope
from dashscope.audio.asr import Recognition
import sounddevice as sd
from scipy.io.wavfile import write
import os
import config

class STTEngine:
    def __init__(self, model_name="base"):
        # 切换到 API 模式，不再需要加载本地 Whisper 模型
        print("语音识别系统：已切换至在线 API 模式")
        dashscope.api_key = config.DASHSCOPE_API_KEY
        self.sample_rate = 16000
        self.temp_file = "temp_record.wav"

    def record_audio(self, duration=4):
        print(f"正在录制您的声音 ({duration}秒)...")
        recording = sd.rec(int(duration * self.sample_rate), samplerate=self.sample_rate, channels=1)
        sd.wait()
        write(self.temp_file, self.sample_rate, (recording * 32767).astype('int16'))
        return self.temp_file

    def transcribe(self, file_path=None):
        if file_path is None:
            file_path = self.temp_file
        
        if not os.path.exists(file_path):
            return ""

        print("正在识别语音...")
        try:
            recognition = Recognition(model='paraformer-realtime-v1', 
                                    format='wav', 
                                    sample_rate=16000)
            result = recognition.call(file_path)
            
            if result.status_code == 200:
                # 提取识别出的文字
                text = ""
                if hasattr(result, 'output') and 'sentence' in result.output:
                    text = result.output['sentence']['text']
                elif 'sentences' in result.output:
                    text = "".join([s['text'] for s in result.output['sentences']])
                
                print(f"识别结果: {text}")
                return text
            else:
                print(f"识别失败: {result.message}")
                return ""
        except Exception as e:
            print(f"识别出错: {str(e)}")
            return ""
        finally:
            try:
                os.remove(file_path)
            except:
                pass

# 测试代码
if __name__ == "__main__":
    stt = STTEngine()
    file = stt.record_audio(3)
    text = stt.transcribe(file)
    print(f"识别结果: {text}")
