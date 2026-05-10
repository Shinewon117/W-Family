import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from PIL import Image, ImageTk
import asyncio
import threading
import os
from core.llm import ChatEngine
from core.tts import TTSEngine
from core.stt import STTEngine
import config

class VirtualCompanionGUI:
    def __init__(self, root):
        self.root = root
        self.root.title(config.GUI_TITLE)
        self.root.geometry("780x520") # 整体缩小至约 2/3
        self.root.configure(bg="#F0F2F5")

        # 初始化引擎
        self.llm = ChatEngine()
        self.tts = TTSEngine(voice=config.TTS_VOICE)
        self.stt = STTEngine(model_name=config.WHISPER_MODEL)

        self.input_mode = "voice" 
        self.colors = {
            "primary": "#4CAF50",
            "secondary": "#2196F3",
            "bg_card": "#FFFFFF",
            "text_user": "#2196F3",
            "text_bot": "#4CAF50",
            "status": "#99AAB5"
        }

        self.setup_ui()
        self.on_ai_changed() # 初始同步加载的配置
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.run_async_loop, daemon=True).start()

    def run_async_loop(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    def setup_ui(self):
        # 增加系统菜单栏
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)
        
        # 1. 形象预设菜单
        self.preset_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="形象预设", menu=self.preset_menu)
        self.preset_menu.add_command(label="用户信息设置", command=self.show_user_preset_dialog)
        self.preset_menu.add_command(label="管理成员形象", command=self.show_ai_preset_dialog)
        
        # 方言子菜单
        self.dialect_sub_menu = tk.Menu(self.preset_menu, tearoff=0)
        self.preset_menu.add_cascade(label="方言选择", menu=self.dialect_sub_menu)
        for d_name in config.DIALECT_MAP.keys():
            self.dialect_sub_menu.add_command(
                label=d_name, 
                command=lambda name=d_name: self.update_dialect_from_menu(name)
            )

        # 现代配色方案
        self.colors = {
            "bg_left": "#F7F9FC",
            "bg_right": "#FFFFFF",
            "primary": "#4CAF50",
            "secondary": "#2196F3",
            "danger": "#F44336",
            "text_main": "#2C3E50",
            "text_light": "#7F8C8D",
            "bg_card": "#FFFFFF",
            "status": "#99AAB5",      # 补全缺失的键
            "text_user": "#2196F3",    # 补全缺失的键
            "text_bot": "#4CAF50"      # 补全缺失的键
        }

        # 整体采用左右分栏
        self.left_panel = tk.Frame(self.root, bg=self.colors["bg_left"], width=400)
        self.left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.left_panel.pack_propagate(False)

        self.right_panel = tk.Frame(self.root, bg=self.colors["bg_right"], width=380)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.right_panel.pack_propagate(False)

        # 1. 左侧功能区卡片
        self.left_card = tk.Frame(self.left_panel, bg=self.colors["bg_card"], bd=0, highlightthickness=1, highlightbackground="#E1E4E8")
        self.left_card.place(x=20, y=20, width=360, height=480)

        # 1.1 照片切换区域 (左右滑动感)
        self.avatar_frame = tk.Frame(self.left_card, bg="#F9FAFB")
        self.avatar_frame.pack(pady=10, padx=10, fill=tk.X)

        self.prev_btn = tk.Button(self.avatar_frame, text="<", command=self.prev_ai, font=("Arial", 18, "bold"), bg="#F9FAFB", bd=0, cursor="hand2")
        self.prev_btn.pack(side=tk.LEFT, padx=5)

        self.avatar_canvas = tk.Canvas(self.avatar_frame, bg="#F9FAFB", highlightthickness=0, height=260, width=280)
        self.avatar_canvas.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.next_btn = tk.Button(self.avatar_frame, text=">", command=self.next_ai, font=("Arial", 18, "bold"), bg="#F9FAFB", bd=0, cursor="hand2")
        self.next_btn.pack(side=tk.LEFT, padx=5)

        self.load_avatar()

        # 1.2 动态控制区 (语音和打字共存)
        self.control_area = tk.Frame(self.left_card, bg=self.colors["bg_card"])
        self.control_area.pack(pady=5, fill=tk.BOTH, expand=True)

        # --- 新布局：方言选择框上移一行 ---
        self.dialect_row = tk.Frame(self.control_area, bg=self.colors["bg_card"])
        self.dialect_row.pack(pady=5, fill=tk.X, padx=15)
        
        tk.Label(self.dialect_row, text="方言:", font=("Microsoft YaHei", 10), bg=self.colors["bg_card"], fg="#666").pack(side=tk.LEFT)
        current_ai = config.AI_PRESETS[config.CURRENT_AI_INDEX]
        self.dialect_var = tk.StringVar(value=current_ai.get("preferred_dialect", config.DIALECT))
        self.dialect_menu = ttk.Combobox(self.dialect_row, textvariable=self.dialect_var, values=list(config.DIALECT_MAP.keys()), width=15, state="readonly")
        self.dialect_menu.pack(side=tk.LEFT, padx=5)
        self.dialect_menu.bind("<<ComboboxSelected>>", self.change_dialect)

        # --- 新布局：话筒按钮与文字输入框同一行 ---
        self.input_row = tk.Frame(self.control_area, bg=self.colors["bg_card"])
        self.input_row.pack(pady=10, fill=tk.X, padx=15)

        # 话筒小按钮 (图标化)
        self.speak_btn = tk.Button(
            self.input_row, 
            text="🎤", 
            command=self.start_voice_interaction,
            font=("Microsoft YaHei", 16, "bold"),
            bg=self.colors["primary"],
            fg="white",
            relief=tk.FLAT,
            width=3,
            cursor="hand2"
        )
        self.speak_btn.pack(side=tk.LEFT, padx=(0, 5))

        # 文字输入框
        self.text_entry = tk.Entry(
            self.input_row, 
            font=("Microsoft YaHei", 14), 
            bd=1, 
            relief=tk.SOLID,
            highlightthickness=1,
            highlightbackground="#E1E4E8"
        )
        self.text_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=3)
        self.text_entry.bind("<Return>", lambda e: self.send_text_interaction())
        
        self.send_btn = tk.Button(
            self.input_row, 
            text="发送", 
            command=self.send_text_interaction, 
            font=("Microsoft YaHei", 10, "bold"), 
            bg=self.colors["secondary"], 
            fg="white", 
            relief=tk.FLAT,
            padx=10,
            pady=5,
            cursor="hand2"
        )
        self.send_btn.pack(side=tk.RIGHT, padx=(5, 0))

        # 状态标签 (移动到底部)
        self.status_label = tk.Label(self.left_card, text="准备就绪", font=("Microsoft YaHei", 9), fg=self.colors["status"], bg=self.colors["bg_card"])
        self.status_label.pack(side=tk.BOTTOM, pady=5)

        # 2. 右侧对话区卡片 (缩小一半宽度)
        self.right_card = tk.Frame(self.root, bg=self.colors["bg_card"], bd=0, highlightthickness=1, highlightbackground="#E1E4E8")
        self.right_card.place(x=400, y=20, width=360, height=480)

        self.chat_title = tk.Label(self.right_card, text="对话记录", font=("Microsoft YaHei", 10, "bold"), bg=self.colors["bg_card"], fg="#333")
        self.chat_title.pack(pady=5)

        self.chat_history = scrolledtext.ScrolledText(
            self.right_card, 
            font=("Microsoft YaHei", 12), 
            wrap=tk.WORD, 
            bg="#FFFFFF", 
            bd=0, 
            padx=15, 
            pady=5
        )
        self.chat_history.pack(fill=tk.BOTH, expand=True)
        self.chat_history.config(state=tk.DISABLED)

    def load_avatar(self):
        current_ai = config.AI_PRESETS[config.CURRENT_AI_INDEX]
        avatar_path = current_ai["avatar"]
        
        # 清空画布
        self.avatar_canvas.delete("all")
        
        if os.path.exists(avatar_path):
            try:
                img = Image.open(avatar_path)
                w_target = 280
                h_target = int(img.height * (w_target / img.width))
                if h_target > 260: h_target = 260
                
                img = img.resize((w_target, h_target), Image.Resampling.LANCZOS)
                self.avatar_img = ImageTk.PhotoImage(img)
                self.avatar_canvas.create_image(140, 130, image=self.avatar_img, anchor=tk.CENTER)
            except Exception as e:
                self.avatar_canvas.create_text(140, 130, text=f"加载失败\n{str(e)}", font=("Microsoft YaHei", 10), fill="#f44336")
        else:
            self.avatar_canvas.create_text(140, 130, text=f"[未找到照片]\n{current_ai['name']}", font=("Microsoft YaHei", 12), fill="#999")

    def prev_ai(self):
        config.CURRENT_AI_INDEX = (config.CURRENT_AI_INDEX - 1) % len(config.AI_PRESETS)
        self.on_ai_changed()

    def next_ai(self):
        config.CURRENT_AI_INDEX = (config.CURRENT_AI_INDEX + 1) % len(config.AI_PRESETS)
        self.on_ai_changed()

    def on_ai_changed(self):
        current_ai = config.AI_PRESETS[config.CURRENT_AI_INDEX]
        self.load_avatar()
        # 同步更新方言和 Prompt
        self.dialect_var.set(current_ai["preferred_dialect"])
        self.apply_dialect(current_ai["preferred_dialect"])
        self.set_status(f"已切换到: {current_ai['name']} ({current_ai['relation']})")
        config.save_settings()

    def show_user_preset_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("用户信息设置")
        dialog.geometry("400x350")
        dialog.configure(bg="#F7F9FC")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="👴 用户信息设置", font=("Microsoft YaHei", 12, "bold"), bg="#F7F9FC").pack(pady=20)
        
        fields = [
            ("性别", ["男", "女"], config.USER_INFO["gender"]),
            ("年龄", None, config.USER_INFO["age"]),
            ("文化程度", ["幼儿园", "学前期", "文盲", "小学", "初中", "高中", "大学"], config.USER_INFO["education"])
        ]
        
        entries = {}
        for label, vals, current in fields:
            f = tk.Frame(dialog, bg="#F7F9FC")
            f.pack(fill=tk.X, padx=50, pady=10)
            tk.Label(f, text=f"{label}:", bg="#F7F9FC").pack(side=tk.LEFT)
            if vals:
                var = tk.StringVar(value=current)
                ttk.Combobox(f, textvariable=var, values=vals, width=15).pack(side=tk.RIGHT)
                entries[label] = var
            else:
                entry = tk.Entry(f, width=17)
                entry.insert(0, current)
                entry.pack(side=tk.RIGHT)
                entries[label] = entry

        def save():
            config.USER_INFO["gender"] = entries["性别"].get()
            config.USER_INFO["age"] = entries["年龄"].get()
            config.USER_INFO["education"] = entries["文化程度"].get()
            self.apply_dialect(self.dialect_var.get())
            config.save_settings()
            dialog.destroy()
            self.set_status("用户信息已更新")

        tk.Button(dialog, text="保存", command=save, bg=self.colors["primary"], fg="white", padx=30).pack(pady=20)

    def show_ai_preset_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("成员形象管理")
        dialog.geometry("600x700")
        dialog.configure(bg="#F7F9FC")
        dialog.transient(self.root)
        dialog.grab_set()

        tk.Label(dialog, text="👦 成员形象管理", font=("Microsoft YaHei", 14, "bold"), bg="#F7F9FC").pack(pady=15)

        # 1. 列表框区域
        list_frame = tk.Frame(dialog, bg="#F7F9FC")
        list_frame.pack(fill=tk.BOTH, expand=True, padx=30)
        
        self.ai_listbox = tk.Listbox(list_frame, font=("Microsoft YaHei", 11), height=6, exportselection=False)
        self.ai_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.ai_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.ai_listbox.yview)

        # 2. 编辑区域 (LabelFrame)
        edit_frame = tk.LabelFrame(dialog, text="形象编辑/新增", bg="#F7F9FC", padx=15, pady=10, font=("Microsoft YaHei", 10, "bold"))
        edit_frame.pack(fill=tk.X, padx=30, pady=15)

        # 字段定义
        fields_config = [
            ("姓名", "name", "entry", None),
            ("年龄", "age", "entry", None),
            ("性别", "gender", "combo", ["男", "女"]),
            ("关系", "relation", "entry", None),
            ("文化程度", "education", "combo", ["幼儿园", "学前期", "文盲", "小学", "初中", "高中", "大学", "研究生"]),
            ("职业", "job", "entry", None),
            ("偏好方言", "preferred_dialect", "combo", list(config.DIALECT_MAP.keys()))
        ]

        vars_dict = {}
        for i, (label, key, type_, vals) in enumerate(fields_config):
            row = i // 2
            col = (i % 2) * 2
            tk.Label(edit_frame, text=f"{label}:", bg="#F7F9FC").grid(row=row, column=col, sticky=tk.W, pady=5)
            
            if type_ == "entry":
                var = tk.StringVar()
                entry = tk.Entry(edit_frame, textvariable=var, width=15)
                entry.grid(row=row, column=col+1, padx=5, pady=5)
                vars_dict[key] = var
            else:
                var = tk.StringVar()
                combo = ttk.Combobox(edit_frame, textvariable=var, values=vals, width=13, state="readonly")
                combo.grid(row=row, column=col+1, padx=5, pady=5)
                vars_dict[key] = var

        def refresh_list():
            self.ai_listbox.delete(0, tk.END)
            for ai in config.AI_PRESETS:
                self.ai_listbox.insert(tk.END, f"{ai['name']} ({ai['relation']} - {ai['age']}岁)")

        def on_list_select(event):
            selection = self.ai_listbox.curselection()
            if selection:
                index = selection[0]
                ai = config.AI_PRESETS[index]
                for key, var in vars_dict.items():
                    var.set(ai.get(key, ""))

        self.ai_listbox.bind("<<ListboxSelect>>", on_list_select)

        def save_edit():
            selection = self.ai_listbox.curselection()
            if not selection:
                tk.messagebox.showwarning("提示", "请先在列表中选择一个要修改的形象")
                return
            
            index = selection[0]
            # 更新 config 数据
            for key, var in vars_dict.items():
                config.AI_PRESETS[index][key] = var.get()
            
            # 刷新列表显示
            refresh_list()
            # 保持选中状态
            self.ai_listbox.selection_set(index)
            
            # 如果修改的是当前正在使用的 AI，立即同步主界面
            if index == config.CURRENT_AI_INDEX:
                self.on_ai_changed()
            else:
                config.save_settings()
            
            tk.messagebox.showinfo("成功", f"形象【{config.AI_PRESETS[index]['name']}】的信息已成功保存！")
            self.set_status(f"形象 {config.AI_PRESETS[index]['name']} 已更新")

        def add_new():
            new_ai = {"id": len(config.AI_PRESETS), "avatar": "assets/avatar.jpg"}
            for key, var in vars_dict.items():
                new_ai[key] = var.get() or ("新形象" if key == "name" else "")
            config.AI_PRESETS.append(new_ai)
            refresh_list()
            config.save_settings()
            self.set_status("已新增形象")

        def delete_ai():
            selection = self.ai_listbox.curselection()
            if selection:
                index = selection[0]
                if len(config.AI_PRESETS) > 1:
                    config.AI_PRESETS.pop(index)
                    config.CURRENT_AI_INDEX = 0
                    refresh_list()
                    self.on_ai_changed()
                    config.save_settings()
                    self.set_status("形象已删除")
                else:
                    self.set_status("至少保留一个形象")

        # 按钮组
        btn_frame = tk.Frame(dialog, bg="#F7F9FC")
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="保存修改", command=save_edit, bg=self.colors["secondary"], fg="white", padx=15).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="新增形象", command=add_new, bg=self.colors["primary"], fg="white", padx=15).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="删除选中", command=delete_ai, bg=self.colors["danger"], fg="white", padx=15).pack(side=tk.LEFT, padx=10)

        refresh_list()
        tk.Button(dialog, text="完成", command=dialog.destroy, bg="#99AAB5", fg="white", padx=50, pady=5).pack(pady=20)

    def change_dialect(self, event):
        new_dialect = self.dialect_var.get()
        self.apply_dialect(new_dialect)

    def update_dialect_from_menu(self, new_dialect):
        self.dialect_var.set(new_dialect)
        self.apply_dialect(new_dialect)

    def apply_dialect(self, new_dialect):
        new_voice = config.DIALECT_MAP[new_dialect]
        
        # 更新 TTS 引擎
        self.tts.voice = new_voice
        # 使用最新的预设信息重新生成 Prompt
        self.llm.system_prompt = config.get_persona_prompt(new_dialect, config.USER_INFO)
        self.llm.reset()
        
        self.set_status(f"已切换至 {new_dialect}")
        print(f"方言已切换: {new_dialect}, 音色: {new_voice}")

    def append_history(self, role, text):
        self.chat_history.config(state=tk.NORMAL)
        if role == "老人":
            self.chat_history.insert(tk.END, f"👴 我: \n{text}\n\n", "user")
        else:
            self.chat_history.insert(tk.END, f"👦 小明: \n{text}\n\n", "bot")
        
        self.chat_history.tag_config("user", foreground=self.colors["text_user"], spacing1=10)
        self.chat_history.tag_config("bot", foreground=self.colors["text_bot"], spacing1=10)
        self.chat_history.see(tk.END)
        self.chat_history.config(state=tk.DISABLED)

    def set_status(self, text):
        self.status_label.config(text=text)
        self.root.update_idletasks()

    def start_voice_interaction(self):
        self.speak_btn.config(state=tk.DISABLED, text="⌛", bg="#FF9800")
        self.set_status("正在听您说话...")
        threading.Thread(target=self._voice_process).start()

    def _voice_process(self):
        audio_file = self.stt.record_audio(duration=4)
        text = self.stt.transcribe(audio_file)
        if text.strip():
            self.root.after(0, lambda: self.append_history("老人", text))
            self.process_llm_response(text)
        else:
            self.root.after(0, lambda: self.set_status("没听清，请再试一次"))
            self.root.after(0, lambda: self.speak_btn.config(state=tk.NORMAL, text="🎤", bg=self.colors["primary"]))

    def send_text_interaction(self):
        text = self.text_entry.get().strip()
        if text:
            self.text_entry.delete(0, tk.END)
            self.append_history("老人", text)
            threading.Thread(target=lambda: self.process_llm_response(text)).start()

    def process_llm_response(self, text):
        self.root.after(0, lambda: self.set_status("小明正在思考..."))
        response = self.llm.chat(text)
        self.root.after(0, lambda: self.append_history("小明", response))
        asyncio.run_coroutine_threadsafe(self.tts.generate_and_play(response), self.loop)
        self.root.after(0, lambda: self.speak_btn.config(state=tk.NORMAL, text="🎤", bg=self.colors["primary"]))
        self.root.after(0, lambda: self.set_status("准备就绪"))

if __name__ == "__main__":
    root = tk.Tk()
    app = VirtualCompanionGUI(root)
    root.mainloop()
