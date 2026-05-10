# 虚拟亲人陪伴系统 (W-Family) - Ollama 本地版

这是一个为老人设计的“虚拟亲人陪伴系统”，旨在提供情感慰藉与极简的交互体验。本版本已切换回 **Ollama 本地模型模式**，无需 API Key，隐私性更强。

## 核心特性
- **完全本地化**：对话使用 Ollama 运行，无需联网 API，保护老人隐私。
- **极简 GUI**：超大字体、大按钮，专为老人视力与操作习惯设计。
- **虚拟形象**：支持加载真人照片（如孙子、孙女的照片）。
- **方言支持**：支持通过配置切换不同的方言口音。

## 快速开始

### 1. 准备 Ollama 环境
1. 确保您的 Ollama 已经安装并正在后台运行（任务栏可见小羊驼图标）。
2. 在终端运行以下命令下载模型：
   ```bash
   ollama pull qwen2:1.5b
   ```

### 2. 安装依赖
```bash
pip install ollama Pillow edge-tts openai-whisper pygame python-dotenv sounddevice scipy numpy
```

### 3. 运行系统
```bash
python app_gui.py
```

## 声音克隆（高级功能建议）
当前系统默认使用 Edge-TTS 的预设音色。如果您希望使用完全一致的亲人声音：
1. **采样**：录制亲人 1-5 分钟的清晰语音。
2. **克隆**：建议使用开源项目 [GPT-SoVITS](https://github.com/RVC-Boss/GPT-SoVITS) 或 [Fish Speech](https://github.com/fishaudio/fish-speech) 进行训练。
3. **集成**：训练完成后，开启 API 服务，修改 `core/tts.py` 中的请求逻辑即可接入。

## 操作说明
1. **点击说话**：点击巨大的绿色按钮，系统会开始录音 4 秒。
2. **自动回复**：录音结束后，小明会自动思考并用语音回答，同时在界面显示文字。
3. **文本输入**：底部保留了文本输入框，方便调试或在不方便说话时使用。
