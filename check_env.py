import sys
import os
import importlib.util

def check_package(package_name):
    spec = importlib.util.find_spec(package_name)
    if spec is None:
        return False
    return True

def main():
    print("--- 虚拟亲人系统 运行环境检查 ---")
    
    # 1. 检查 Python 版本
    print(f"[1] Python 版本: {sys.version.split()[0]}")

    # 2. 检查依赖项
    packages = [
        "dashscope", "edge_tts", "whisper", "pygame", 
        "dotenv", "sounddevice", "scipy", "numpy", "PIL"
    ]
    
    all_ok = True
    print("\n[2] 检查核心依赖库:")
    for pkg in packages:
        status = "已安装" if check_package(pkg) else "未安装 (请运行 pip install -r requirements.txt)"
        print(f"  - {pkg:15}: {status}")
        if "未安装" in status:
            all_ok = False

    # 3. 检查 API Key
    print("\n[3] 检查 API Key 配置:")
    from dotenv import load_dotenv
    load_dotenv()
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key or api_key == "your_api_key_here":
        print("  - DASHSCOPE_API_KEY: 未配置 (请在 .env 文件中设置)")
        all_ok = False
    else:
        print("  - DASHSCOPE_API_KEY: 已配置")

    # 4. 检查资源文件
    print("\n[4] 检查资源文件:")
    avatar_path = "assets/avatar.jpg"
    if os.path.exists(avatar_path):
        print(f"  - 形象照 (avatar.jpg): 已找到")
    else:
        print(f"  - 形象照 (avatar.jpg): 未找到 (将显示默认占位符)")

    print("\n" + "="*30)
    if all_ok:
        print("结论: 您的环境已准备就绪！")
        print("请运行: python app_gui.py")
    else:
        print("结论: 环境尚不完整，请根据上方提示进行修复。")
    print("="*30)

if __name__ == "__main__":
    main()
