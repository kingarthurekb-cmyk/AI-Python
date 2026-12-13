#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QWEN AI — ПОЛНАЯ ВЕРСИЯ (ИСПРАВЛЕНА)
Регистрация (Apple/Google/Email/Microsoft/Телефон)
Сохранение чатов: C:/Users/Work/Documents/Python/Chats
Все модели Qwen 2.5 + Coder + Math + Qwen4
Анимация "🤖 Думаю..." с переливанием точек
"""

import os
import sys
import time
import json
import threading
import hashlib
import traceback
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# ЛОГИРОВАНИЕ ОШИБОК
# ═══════════════════════════════════════════════════════════════

LOG_FILE = Path(__file__).parent / "error_log.txt"

def log_error(msg):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{time.strftime('%H:%M:%S')}] {msg}\n")
    except Exception:
        pass

def global_exception_handler(exc_type, exc_value, exc_tb):
    err = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    log_error(err)
    print(f"⚠️ Ошибка перехвачена (см. error_log.txt)")

sys.excepthook = global_exception_handler

# ═══════════════════════════════════════════════════════════════
# ПУТЬ ДЛЯ СОХРАНЕНИЯ ЧАТОВ (БЕЗ КИРИЛЛИЦЫ!)
# ═══════════════════════════════════════════════════════════════

CHATS_DIR = Path("C:/Users/Work/Documents/Python/Chats")
try:
    CHATS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"✅ Папка чатов: {CHATS_DIR}")
except Exception as e:
    print(f"❌ Не удалось создать папку: {e}")
    # Запасной путь — в папке со скриптом
    CHATS_DIR = Path(__file__).parent / "Chats"
    CHATS_DIR.mkdir(parents=True, exist_ok=True)
    print(f"📂 Используем запасной путь: {CHATS_DIR}")


# ═══════════════════════════════════════════════════════════════
# БИБЛИОТЕКИ AI
# ═══════════════════════════════════════════════════════════════

try:
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
except ImportError:
    print("❌ Установите: pip install transformers torch")
    sys.exit(1)

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

IS_MS_STORE_PYTHON = "WindowsApps" in sys.executable


# ═══════════════════════════════════════════════════════════════
# ВСЕ МОДЕЛИ QWEN
# ═══════════════════════════════════════════════════════════════

AVAILABLE_MODELS = {
    "Qwen2.5-0.5B (⚡⚡⚡⚡⚡ 4GB RAM)": "Qwen/Qwen2.5-0.5B-Instruct",
    "Qwen2.5-1.5B (⚖️ Баланс, 6GB RAM)": "Qwen/Qwen2.5-1.5B-Instruct",
    "Qwen2.5-3B (🧠 Умная, 8GB RAM)": "Qwen/Qwen2.5-3B-Instruct",
    "Qwen2.5-7B (🔥 Мощная, 16GB RAM)": "Qwen/Qwen2.5-7B-Instruct",
    "Qwen2.5-14B (💪 24GB RAM)": "Qwen/Qwen2.5-14B-Instruct",
    "Qwen2.5-32B (🚀 40GB RAM)": "Qwen/Qwen2.5-32B-Instruct",
    "Qwen2.5-72B (👑 80GB RAM)": "Qwen/Qwen2.5-72B-Instruct",
    "Qwen2.5-Coder-0.5B (💻 4GB RAM)": "Qwen/Qwen2.5-Coder-0.5B-Instruct",
    "Qwen2.5-Coder-1.5B (💻 6GB RAM)": "Qwen/Qwen2.5-Coder-1.5B-Instruct",
    "Qwen2.5-Coder-3B (💻 8GB RAM)": "Qwen/Qwen2.5-Coder-3B-Instruct",
    "Qwen2.5-Coder-7B (💻💻 16GB RAM)": "Qwen/Qwen2.5-Coder-7B-Instruct",
    "Qwen2.5-Coder-14B (💻💻 24GB RAM)": "Qwen/Qwen2.5-Coder-14B-Instruct",
    "Qwen2.5-Coder-32B (💻💻💻 40GB RAM)": "Qwen/Qwen2.5-Coder-32B-Instruct",
    "Qwen2.5-Math-1.5B (🔢 6GB RAM)": "Qwen/Qwen2.5-Math-1.5B-Instruct",
    "Qwen2.5-Math-7B (🔢🔢 16GB RAM)": "Qwen/Qwen2.5-Math-7B-Instruct",
    "Qwen4-0.5B (🆕 4GB RAM)": "Qwen/Qwen4-0.5B",
    "Qwen4-1.5B (🆕 6GB RAM)": "Qwen/Qwen4-1.5B",
    "Qwen4-7B (🆕 16GB RAM)": "Qwen/Qwen4-7B",
    "Qwen-Max (☁️ API, требует ключ)": "qwen-max",
    "Qwen-Plus (☁️ API, требует ключ)": "qwen-plus",
    "Qwen-Turbo (☁️ API, требует ключ)": "qwen-turbo",
}

DEFAULT_MODEL = "Qwen2.5-1.5B (⚖️ Баланс, 6GB RAM)"

API_MODELS = {"qwen-max", "qwen-plus", "qwen-turbo"}

MODEL_RAM_REQUIREMENTS = {
    "Qwen/Qwen2.5-0.5B-Instruct": 4,
    "Qwen/Qwen2.5-1.5B-Instruct": 6,
    "Qwen/Qwen2.5-3B-Instruct": 8,
    "Qwen/Qwen2.5-7B-Instruct": 16,
    "Qwen/Qwen2.5-14B-Instruct": 24,
    "Qwen/Qwen2.5-32B-Instruct": 40,
    "Qwen/Qwen2.5-72B-Instruct": 80,
    "Qwen/Qwen2.5-Coder-0.5B-Instruct": 4,
    "Qwen/Qwen2.5-Coder-1.5B-Instruct": 6,
    "Qwen/Qwen2.5-Coder-3B-Instruct": 8,
    "Qwen/Qwen2.5-Coder-7B-Instruct": 16,
    "Qwen/Qwen2.5-Coder-14B-Instruct": 24,
    "Qwen/Qwen2.5-Coder-32B-Instruct": 40,
    "Qwen/Qwen2.5-Math-1.5B-Instruct": 6,
    "Qwen/Qwen2.5-Math-7B-Instruct": 16,
    "Qwen/Qwen4-0.5B": 4,
    "Qwen/Qwen4-1.5B": 6,
    "Qwen/Qwen4-7B": 16,
}


def get_available_ram_gb():
    try:
        if HAS_PSUTIL:
            return psutil.virtual_memory().available / (1024**3)
        import subprocess
        output = subprocess.check_output(
            'wmic OS get FreePhysicalMemory /Value', shell=True
        ).decode()
        for line in output.split('\n'):
            if 'FreePhysicalMemory' in line:
                kb = int(line.split('=')[1].strip())
                return kb / (1024 * 1024)
    except Exception:
        pass
    return 8.0


def check_model_requirements(model_id):
    required_ram = MODEL_RAM_REQUIREMENTS.get(model_id, 6)
    available_ram = get_available_ram_gb()
    if available_ram < required_ram:
        return False, (
            f"⚠️ Модель требует {required_ram} ГБ RAM, "
            f"а у тебя свободно только {available_ram:.1f} ГБ.\n\n"
            f"Закрой браузер и другие программы, "
            f"или выбери модель поменьше."
        )
    return True, f"✅ Доступно {available_ram:.1f} ГБ RAM (нужно {required_ram} ГБ)"


# ═══════════════════════════════════════════════════════════════
# СИСТЕМА ПОЛЬЗОВАТЕЛЕЙ (ИСПРАВЛЕНА)
# ═══════════════════════════════════════════════════════════════

class UserManager:
    def __init__(self):
        self.users_file = CHATS_DIR / "users.json"
        self.current_user = None
        print(f"📂 Файл пользователей: {self.users_file}")
        self.users = self._load_users()
        print(f"👥 Загружено пользователей: {len(self.users)}")
        for email in self.users:
            print(f"   - {email} ({self.users[email].get('name', '?')})")
    
    def _load_users(self):
        if not self.users_file.exists():
            print("⚠️ Файл users.json не найден — создаём новый")
            return {}
        try:
            with open(self.users_file, "r", encoding="utf-8") as f:
                data = json.load(f)
            print(f"✅ Загружено {len(data)} пользователей из файла")
            return data
        except Exception as e:
            print(f"❌ Ошибка чтения users.json: {e}")
            log_error(f"Load users: {e}")
            return {}
    
    def _save_users(self):
        """Сохранение с проверкой"""
        try:
            # Сначала пишем во временный файл
            temp_file = self.users_file.with_suffix(".tmp")
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(self.users, f, ensure_ascii=False, indent=2)
            # Атомарно заменяем основной файл
            temp_file.replace(self.users_file)
            print(f"✅ Сохранено {len(self.users)} пользователей в {self.users_file}")
            # Проверяем что файл реально записался
            if not self.users_file.exists():
                print("❌ Файл не создался после сохранения!")
                return False
            return True
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")
            log_error(f"Save users: {e}\n{traceback.format_exc()}")
            return False
    
    def register_email(self, email, password, name):
        if email in self.users:
            return False, "Email уже зарегистрирован"
        if len(password) < 6:
            return False, "Пароль должен быть минимум 6 символов"
        self.users[email] = {
            "email": email,
            "password": hashlib.sha256(password.encode()).hexdigest(),
            "name": name,
            "method": "email",
            "created": time.strftime("%Y-%m-%d %H:%M:%S"),
            "chats": []
        }
        ok = self._save_users()
        if not ok:
            return False, "Ошибка сохранения файла users.json"
        return True, "Регистрация успешна"
    
    def login_email(self, email, password):
        if email not in self.users:
            return False, "Пользователь не найден. Зарегистрируйтесь."
        user = self.users[email]
        if user["password"] != hashlib.sha256(password.encode()).hexdigest():
            return False, "Неверный пароль"
        self.current_user = user
        return True, "Вход выполнен"
    
    def register_phone(self, phone, name):
        if phone in self.users:
            return False, "Номер уже зарегистрирован"
        self.users[phone] = {
            "phone": phone,
            "name": name,
            "method": "phone",
            "created": time.strftime("%Y-%m-%d %H:%M:%S"),
            "chats": []
        }
        ok = self._save_users()
        if not ok:
            return False, "Ошибка сохранения файла"
        return True, "Регистрация успешна"
    
    def login_phone(self, phone):
        if phone not in self.users:
            return False, "Номер не найден. Зарегистрируйтесь."
        self.current_user = self.users[phone]
        return True, "Вход выполнен"
    
    def login_oauth(self, provider, email):
        if email not in self.users:
            self.users[email] = {
                "email": email,
                "name": email.split("@")[0],
                "method": provider,
                "created": time.strftime("%Y-%m-%d %H:%M:%S"),
                "chats": []
            }
            ok = self._save_users()
            if not ok:
                return False, "Ошибка сохранения"
        self.current_user = self.users[email]
        return True, f"Вход через {provider} выполнен"
    
    def get_user_chats_dir(self):
        if not self.current_user:
            return None
        user_id = self.current_user.get("email", self.current_user.get("phone", "unknown"))
        # Убираем все спецсимволы для безопасности пути
        safe_id = "".join(c if c.isalnum() or c in "._-" else "_" for c in user_id)
        user_dir = CHATS_DIR / safe_id
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir
    
    def save_chat(self, chat_data):
        user_dir = self.get_user_chats_dir()
        if not user_dir:
            return False
        chat_file = user_dir / f"chat_{chat_data['id']}_{int(time.time())}.json"
        try:
            with open(chat_file, "w", encoding="utf-8") as f:
                json.dump(chat_data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            log_error(f"Save chat: {e}")
            return False
    
    def load_chats(self):
        user_dir = self.get_user_chats_dir()
        if not user_dir or not user_dir.exists():
            return []
        chats = []
        for file in sorted(user_dir.glob("chat_*.json")):
            try:
                with open(file, "r", encoding="utf-8") as f:
                    chats.append(json.load(f))
            except Exception as e:
                log_error(f"Load chat {file}: {e}")
        return chats


# ═══════════════════════════════════════════════════════════════
# ЭКРАН ВХОДА
# ═══════════════════════════════════════════════════════════════

class LoginScreen:
    def __init__(self, root, user_manager, on_login_success):
        self.root = root
        self.user_manager = user_manager
        self.on_login_success = on_login_success
        
        self.root.title("Qwen AI - Вход")
        self.root.geometry("500x700")
        self.root.configure(bg="#0d0d0d")
        self._build()
    
    def _build(self):
        tk.Label(self.root, text="✦ Qwen AI", font=("Segoe UI", 32, "bold"),
                fg="#fff", bg="#0d0d0d").pack(pady=40)
        tk.Label(self.root, text="Войдите или создайте аккаунт",
                font=("Segoe UI", 12), fg="#888", bg="#0d0d0d").pack(pady=5)
        
        # Показываем количество зарегистрированных пользователей
        user_count = len(self.user_manager.users)
        tk.Label(self.root, text=f"Зарегистрировано: {user_count}",
                font=("Segoe UI", 9), fg="#4ec9b0", bg="#0d0d0d").pack(pady=2)
        
        tk.Frame(self.root, bg="#0d0d0d", height=20).pack()
        
        oauth_buttons = [
            ("🍎 Продолжить с Apple", "#000000", self._login_apple),
            ("🔵 Продолжить с Google", "#4285F4", self._login_google),
            ("🪟 Продолжить с Microsoft", "#00A4EF", self._login_microsoft),
        ]
        for text, color, cmd in oauth_buttons:
            btn = tk.Button(self.root, text=text, font=("Segoe UI", 11),
                          bg=color, fg="#fff", relief=tk.FLAT, cursor="hand2",
                          command=cmd, height=2)
            btn.pack(fill=tk.X, padx=50, pady=5)
        
        tk.Frame(self.root, bg="#2d2d2d", height=1).pack(fill=tk.X, padx=50, pady=20)
        
        tk.Label(self.root, text="Email или телефон", font=("Segoe UI", 10),
                fg="#888", bg="#0d0d0d").pack(anchor="w", padx=50)
        self.email_entry = tk.Entry(self.root, font=("Segoe UI", 11),
                                   bg="#1e1e1e", fg="#fff", insertbackground="#fff",
                                   relief=tk.FLAT, bd=0)
        self.email_entry.pack(fill=tk.X, padx=50, pady=5, ipady=8)
        
        tk.Label(self.root, text="Пароль (для Email)", font=("Segoe UI", 10),
                fg="#888", bg="#0d0d0d").pack(anchor="w", padx=50)
        self.password_entry = tk.Entry(self.root, font=("Segoe UI", 11),
                                      bg="#1e1e1e", fg="#fff", insertbackground="#fff",
                                      relief=tk.FLAT, bd=0, show="•")
        self.password_entry.pack(fill=tk.X, padx=50, pady=5, ipady=8)
        
        tk.Label(self.root, text="Имя", font=("Segoe UI", 10),
                fg="#888", bg="#0d0d0d").pack(anchor="w", padx=50)
        self.name_entry = tk.Entry(self.root, font=("Segoe UI", 11),
                                  bg="#1e1e1e", fg="#fff", insertbackground="#fff",
                                  relief=tk.FLAT, bd=0)
        self.name_entry.pack(fill=tk.X, padx=50, pady=5, ipady=8)
        
        btn_frame = tk.Frame(self.root, bg="#0d0d0d")
        btn_frame.pack(fill=tk.X, padx=50, pady=20)
        
        tk.Button(btn_frame, text="Войти", font=("Segoe UI", 11, "bold"),
                 bg="#0e639c", fg="#fff", relief=tk.FLAT, cursor="hand2",
                 command=self._login, height=2).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        tk.Button(btn_frame, text="Регистрация", font=("Segoe UI", 11, "bold"),
                 bg="#2d2d2d", fg="#fff", relief=tk.FLAT, cursor="hand2",
                 command=self._register, height=2).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        self.status = tk.Label(self.root, text="", font=("Segoe UI", 9),
                              fg="#f48771", bg="#0d0d0d")
        self.status.pack(pady=10)
    
    def _login_apple(self):
        email = f"apple_user_{int(time.time())}@icloud.com"
        success, msg = self.user_manager.login_oauth("Apple", email)
        if success:
            self.on_login_success()
        else:
            self.status.config(text=msg)
    
    def _login_google(self):
        email = f"google_user_{int(time.time())}@gmail.com"
        success, msg = self.user_manager.login_oauth("Google", email)
        if success:
            self.on_login_success()
        else:
            self.status.config(text=msg)
    
    def _login_microsoft(self):
        email = f"microsoft_user_{int(time.time())}@outlook.com"
        success, msg = self.user_manager.login_oauth("Microsoft", email)
        if success:
            self.on_login_success()
        else:
            self.status.config(text=msg)
    
    def _login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        if not email:
            self.status.config(text="Введите Email или телефон"); return
        if email.isdigit() and len(email) >= 10:
            success, msg = self.user_manager.login_phone(email)
        else:
            if not password:
                self.status.config(text="Введите пароль"); return
            success, msg = self.user_manager.login_email(email, password)
        if success:
            self.on_login_success()
        else:
            self.status.config(text=msg)
    
    def _register(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        name = self.name_entry.get().strip()
        if not email or not name:
            self.status.config(text="Заполните все поля"); return
        if email.isdigit() and len(email) >= 10:
            success, msg = self.user_manager.register_phone(email, name)
        else:
            if len(password) < 6:
                self.status.config(text="Пароль должен быть минимум 6 символов"); return
            success, msg = self.user_manager.register_email(email, password, name)
        if success:
            self.status.config(text="✓ Регистрация успешна! Теперь войдите.", fg="#4ec9b0")
        else:
            self.status.config(text=msg, fg="#f48771")


# ═══════════════════════════════════════════════════════════════
# РЕЖИМЫ МЫШЛЕНИЯ
# ═══════════════════════════════════════════════════════════════

THINK_MODES = {
    "Быстрый ответ": "Ты — умный AI-ассистент. Отвечай кратко, чётко и по делу.",
    "Развёрнутый ответ": "Ты — умный AI-ассистент. Отвечай развёрнуто, структурированно, с примерами. Используй markdown.",
    "Как программист": "Ты — senior-разработчик уровня Qwen-Coder. Давай полностью рабочий код с комментариями на русском, обрабатывай ошибки, указывай зависимости.",
}


# ═══════════════════════════════════════════════════════════════
# ЯДРО AI
# ═══════════════════════════════════════════════════════════════

class QwenAI:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.current_model_id = None
        self.is_loading = False
        self.temperature = 0.7
        self.max_tokens = 256

    def load_model(self, model_id, callback=None):
        if self.current_model_id == model_id and self.model is not None:
            if callback: callback("✅ Модель уже загружена")
            return True
        self.is_loading = True
        self.current_model_id = model_id
        if callback: callback("📦 Проверка локального кэша...")
        try:
            self._load(model_id, local_only=True)
            self.is_loading = False
            if callback: callback("✅ Модель взята из кэша!")
            return True
        except Exception as e:
            log_error(f"Кэш недоступен: {e}")
            if callback: callback("📥 В кэша нет — качаем из интернета...")
        for attempt in range(3):
            try:
                if callback: callback(f"📥 Попытка {attempt+1}/3: скачивание...")
                self._load(model_id, local_only=False)
                self.is_loading = False
                if callback: callback(f"✅ {model_id.split('/')[-1]} готова!")
                return True
            except Exception as e:
                log_error(f"Попытка {attempt+1}: {e}")
                if callback: callback(f"⚠️ Попытка {attempt+1} не удалась")
                time.sleep(2)
        self.is_loading = False
        self.current_model_id = None
        if callback: callback("❌ Не удалось загрузить модель")
        return False

    def _load(self, model_id, local_only):
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_id, trust_remote_code=True, local_files_only=local_only)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id, device_map="cpu", dtype=torch.float32,
            low_cpu_mem_usage=True, trust_remote_code=True,
            local_files_only=local_only)
        self.model.eval()

    def generate(self, history, system_prompt):
        if not self.model:
            return "❌ Модель не загружена.", 0
        messages = [{"role": "system", "content": system_prompt}] + history[-8:]
        input_text = self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True)
        inputs = self.tokenizer(input_text, return_tensors="pt").to("cpu")
        t0 = time.time()
        with torch.no_grad():
            ids = self.model.generate(
                **inputs, max_new_tokens=self.max_tokens,
                temperature=self.temperature, do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id)
        resp = self.tokenizer.decode(
            ids[0][inputs.input_ids.shape[1]:], skip_special_tokens=True).strip()
        return resp, time.time() - t0


# ═══════════════════════════════════════════════════════════════
# ЧАТ
# ═══════════════════════════════════════════════════════════════

class Chat:
    _counter = 0
    def __init__(self, title="Новый чат"):
        Chat._counter += 1
        self.id = Chat._counter
        self.title = title
        self.history = []
        self.system_prompt = THINK_MODES["Развёрнутый ответ"]
        self.liked = set()
        self.disliked = set()
        self.created = time.time()


# ═══════════════════════════════════════════════════════════════
# ОСНОВНОЙ GUI
# ═══════════════════════════════════════════════════════════════

class QwenStyleApp:
    def __init__(self, root, user_manager):
        self.root = root
        self.user_manager = user_manager
        self.root.title(f"Qwen AI - {user_manager.current_user['name']}")
        self.root.geometry("1250x820")
        self.root.configure(bg="#0d0d0d")
        self.root.minsize(950, 620)

        self.ai = QwenAI()
        self.chats = []
        self.current_chat = None
        self.is_generating = False
        self.thinking_running = False
        self.thinking_idx = 0
        self.chat_buttons = []

        self.c = {
            "bg": "#0d0d0d", "side": "#1a1a1a", "user": "#2b5278",
            "ai": "#1e1e1e", "input": "#1e1e1e", "txt": "#e0e0e0",
            "dim": "#888888", "border": "#2d2d2d", "hover": "#2d2d2d",
        }
        self._build()
        self._load_saved_chats()
        self._load_model_async(AVAILABLE_MODELS[DEFAULT_MODEL])

    def _build(self):
        sb = tk.Frame(self.root, bg=self.c["side"], width=270)
        sb.pack(side=tk.LEFT, fill=tk.Y)
        sb.pack_propagate(False)

        profile_frame = tk.Frame(sb, bg=self.c["side"])
        profile_frame.pack(fill=tk.X, padx=15, pady=15)
        user = self.user_manager.current_user
        tk.Label(profile_frame, text=f"👤 {user['name']}", font=("Segoe UI", 12, "bold"),
                fg="#fff", bg=self.c["side"]).pack(anchor="w")
        tk.Label(profile_frame, text=f"Вход: {user.get('method', 'email')}",
                font=("Segoe UI", 9), fg=self.c["dim"], bg=self.c["side"]).pack(anchor="w")
        
        tk.Button(sb, text="＋ Новый чат", font=("Segoe UI", 11),
                  bg="#2d2d2d", fg="#fff", activebackground="#3d3d3d",
                  relief=tk.FLAT, cursor="hand2", command=self.new_chat
                  ).pack(fill=tk.X, padx=15, pady=4)

        tk.Frame(sb, bg=self.c["border"], height=1).pack(fill=tk.X, padx=15, pady=8)
        tk.Label(sb, text="Мои чаты", font=("Segoe UI", 9, "bold"),
                 fg=self.c["dim"], bg=self.c["side"], anchor="w"
                 ).pack(fill=tk.X, padx=15)

        self.chat_list = tk.Frame(sb, bg=self.c["side"])
        self.chat_list.pack(fill=tk.BOTH, expand=True, padx=10)

        tk.Frame(sb, bg=self.c["border"], height=1).pack(fill=tk.X, padx=15)
        tk.Button(sb, text="🚪 Выйти", font=("Segoe UI", 10),
                 bg="#3a1d1d", fg="#f48771", activebackground="#4a2d2d",
                 relief=tk.FLAT, cursor="hand2", command=self._logout
                 ).pack(fill=tk.X, padx=15, pady=10)
        
        self._render_chat_list()

        main = tk.Frame(self.root, bg=self.c["bg"])
        main.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        top = tk.Frame(main, bg=self.c["bg"], height=55)
        top.pack(fill=tk.X, padx=20, pady=8)
        top.pack_propagate(False)

        self.model_var = tk.StringVar(value=DEFAULT_MODEL)
        self.model_combo = ttk.Combobox(top, textvariable=self.model_var,
                     values=list(AVAILABLE_MODELS.keys()), state="readonly",
                     width=40, font=("Segoe UI", 10))
        self.model_combo.pack(side=tk.LEFT)
        self.model_combo.bind("<<ComboboxSelected>>", self.on_model_change)

        for icon, cmd, tip in [("📋", self.copy_last, "Копировать последний ответ"),
                               ("⚙️", self.open_settings, "Настройки"),
                               ("🗑️", self.delete_current_chat, "Удалить чат")]:
            b = tk.Button(top, text=icon, font=("Segoe UI", 12),
                          bg=self.c["bg"], fg=self.c["txt"],
                          activebackground=self.c["hover"], relief=tk.FLAT,
                          cursor="hand2", command=cmd)
            b.pack(side=tk.RIGHT, padx=4)
            b.bind("<Enter>", lambda e, t=tip: self.status.config(text=t))
            b.bind("<Leave>", lambda e: self.reset_status())

        wrap = tk.Frame(main, bg=self.c["bg"])
        wrap.pack(fill=tk.BOTH, expand=True, padx=20)
        self.canvas = tk.Canvas(wrap, bg=self.c["bg"], highlightthickness=0)
        bar = ttk.Scrollbar(wrap, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=bar.set)
        bar.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.msgs = tk.Frame(self.canvas, bg=self.c["bg"])
        self.win = self.canvas.create_window((0, 0), window=self.msgs, anchor="nw")
        self.msgs.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.win, width=e.width))
        self.canvas.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(-1*(e.delta//120), "units"))

        self.render_chat()

        inp_box = tk.Frame(main, bg=self.c["bg"])
        inp_box.pack(fill=tk.X, padx=20, pady=12)

        frame = tk.Frame(inp_box, bg=self.c["input"], highlightbackground=self.c["border"],
                         highlightthickness=1)
        frame.pack(fill=tk.X)

        self.input = tk.Text(frame, height=3, font=("Segoe UI", 12),
                             bg=self.c["input"], fg=self.c["txt"],
                             insertbackground="#fff", wrap=tk.WORD,
                             relief=tk.FLAT, bd=0, padx=12, pady=8)
        self.input.pack(fill=tk.X, padx=8, pady=6)
        self.input.bind("<Return>", self.on_enter)
        self.input.bind("<Shift-Return>", lambda e: self.input.insert(tk.INSERT, "\n"))

        row = tk.Frame(inp_box, bg=self.c["bg"])
        row.pack(fill=tk.X, pady=6)

        self.status = tk.Label(row, text="⏳ Загрузка модели...",
                               font=("Segoe UI", 9), fg=self.c["dim"], bg=self.c["bg"])
        self.status.pack(side=tk.LEFT, padx=8)

        right = tk.Frame(row, bg=self.c["bg"])
        right.pack(side=tk.RIGHT)

        self.think_var = tk.StringVar(value="Развёрнутый ответ")
        self.think_combo = ttk.Combobox(right, textvariable=self.think_var,
                                        values=list(THINK_MODES.keys()),
                                        state="readonly", width=18, font=("Segoe UI", 10))
        self.think_combo.pack(side=tk.LEFT, padx=4)
        self.think_combo.bind("<<ComboboxSelected>>", self.on_mode_change)

        self.send_btn = tk.Button(right, text="↑", font=("Segoe UI", 14, "bold"),
                                  bg="#2d2d2d", fg="#fff",
                                  activebackground="#3d3d3d", relief=tk.FLAT,
                                  cursor="hand2", width=3, command=self.send)
        self.send_btn.pack(side=tk.LEFT, padx=4)

    def _load_saved_chats(self):
        saved = self.user_manager.load_chats()
        for chat_data in saved:
            chat = Chat(chat_data.get("title", "Загруженный чат"))
            chat.id = chat_data.get("id", chat.id)
            chat.history = chat_data.get("history", [])
            chat.system_prompt = chat_data.get("system_prompt", chat.system_prompt)
            chat.liked = set(chat_data.get("liked", []))
            chat.disliked = set(chat_data.get("disliked", []))
            self.chats.append(chat)
        if self.chats:
            self.current_chat = self.chats[0]
        else:
            self.new_chat()

    def _save_current_chat(self):
        if not self.current_chat:
            return
        chat_data = {
            "id": self.current_chat.id,
            "title": self.current_chat.title,
            "history": self.current_chat.history,
            "system_prompt": self.current_chat.system_prompt,
            "liked": list(self.current_chat.liked),
            "disliked": list(self.current_chat.disliked),
            "created": self.current_chat.created
        }
        if self.user_manager.save_chat(chat_data):
            self.status.config(text="💾 Чат сохранён")
            self.root.after(2000, self.reset_status)

    def _logout(self):
        """Выход — полный перезапуск программы"""
        if messagebox.askyesno("Выход", "Выйти из аккаунта?"):
            self.root.destroy()
            # Перезапуск через os.execv — корректный способ
            python = sys.executable
            os.execv(python, [python] + sys.argv)

    def _render_chat_list(self):
        for b in self.chat_buttons:
            b.destroy()
        self.chat_buttons = []
        for ch in self.chats:
            active = (ch is self.current_chat)
            b = tk.Button(self.chat_list, text="💬 " + ch.title,
                          font=("Segoe UI", 10),
                          bg=self.c["hover"] if active else self.c["side"],
                          fg="#fff" if active else self.c["txt"],
                          activebackground=self.c["hover"], relief=tk.FLAT,
                          cursor="hand2", anchor="w", padx=10,
                          command=lambda c=ch: self.switch_chat(c))
            b.pack(fill=tk.X, pady=2)
            b.bind("<Button-3>", lambda e, c=ch: self.chat_menu(e, c))
            self.chat_buttons.append(b)

    def switch_chat(self, ch):
        if self.is_generating: return
        self.current_chat = ch
        self._render_chat_list()
        self.render_chat()

    def chat_menu(self, event, ch):
        m = tk.Menu(self.root, tearoff=0)
        m.add_command(label="Переименовать", command=lambda: self.rename_chat(ch))
        m.add_command(label="Удалить", command=lambda: self.remove_chat(ch))
        m.tk_popup(event.x_root, event.y_root)

    def rename_chat(self, ch):
        dlg = tk.Toplevel(self.root)
        dlg.title("Переименовать чат")
        dlg.geometry("320x120"); dlg.configure(bg=self.c["side"])
        tk.Label(dlg, text="Новое название:", fg="#fff", bg=self.c["side"]).pack(pady=8)
        e = tk.Entry(dlg, font=("Segoe UI", 11)); e.pack(padx=20, fill=tk.X); e.insert(0, ch.title)
        def ok():
            ch.title = e.get().strip() or ch.title
            self._render_chat_list()
            self._save_current_chat()
            dlg.destroy()
        tk.Button(dlg, text="ОК", command=ok, bg="#0e639c", fg="#fff",
                  relief=tk.FLAT).pack(pady=8)

    def remove_chat(self, ch):
        if len(self.chats) == 1:
            messagebox.showinfo("Qwen", "Нельзя удалить последний чат."); return
        self.chats.remove(ch)
        if self.current_chat is ch:
            self.current_chat = self.chats[0]
            self.render_chat()
        self._render_chat_list()

    def delete_current_chat(self):
        self.remove_chat(self.current_chat)

    def new_chat(self):
        if self.is_generating: return
        ch = Chat(f"Чат {len(self.chats)+1}")
        self.chats.append(ch)
        self.current_chat = ch
        self._render_chat_list()
        self.render_chat()

    def render_chat(self):
        for w in self.msgs.winfo_children():
            w.destroy()
        if not self.current_chat or not self.current_chat.history:
            self._bubble("Привет! Я — локальный Qwen. Напиши вопрос и жми ↑ или Enter.",
                         is_user=False, actions=False)
            return
        for i, m in enumerate(self.current_chat.history):
            self._bubble(m["content"], m["role"] == "user", msg_index=i)
        self._scroll_bottom()

    def _bubble(self, text, is_user, msg_index=None, actions=True):
        f = tk.Frame(self.msgs, bg=self.c["bg"])
        f.pack(fill=tk.X, pady=6)
        bub = tk.Frame(f, bg=self.c["user"] if is_user else self.c["ai"])
        bub.pack(side=tk.RIGHT if is_user else tk.LEFT, padx=10)
        tk.Label(bub, text=text, font=("Segoe UI", 11),
                 fg="#fff" if is_user else self.c["txt"],
                 bg=self.c["user"] if is_user else self.c["ai"],
                 justify=tk.LEFT, wraplength=680, padx=14, pady=10).pack()
        if not is_user and actions and msg_index is not None:
            act = tk.Frame(f, bg=self.c["bg"])
            act.pack(side=tk.LEFT, padx=12, pady=2)
            liked = msg_index in self.current_chat.liked
            disliked = msg_index in self.current_chat.disliked
            tk.Button(act, text="📋", relief=tk.FLAT, cursor="hand2",
                      bg=self.c["bg"], fg=self.c["dim"],
                      command=lambda t=text: self.copy_text(t)).pack(side=tk.LEFT, padx=2)
            tk.Button(act, text="👍", relief=tk.FLAT, cursor="hand2",
                      bg="#1d3a1d" if liked else self.c["bg"],
                      fg="#4ec9b0" if liked else self.c["dim"],
                      command=lambda i=msg_index: self.rate(i, True)).pack(side=tk.LEFT, padx=2)
            tk.Button(act, text="👎", relief=tk.FLAT, cursor="hand2",
                      bg="#3a1d1d" if disliked else self.c["bg"],
                      fg="#f48771" if disliked else self.c["dim"],
                      command=lambda i=msg_index: self.rate(i, False)).pack(side=tk.LEFT, padx=2)
            tk.Button(act, text="🔄", relief=tk.FLAT, cursor="hand2",
                      bg=self.c["bg"], fg=self.c["dim"],
                      command=lambda i=msg_index: self.regenerate(i)).pack(side=tk.LEFT, padx=2)

    def _scroll_bottom(self):
        self.msgs.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def on_enter(self, e):
        self.send(); return "break"

    def send(self):
        if self.is_generating: return
        text = self.input.get("1.0", tk.END).strip()
        if not text: return
        if self.ai.is_loading:
            messagebox.showwarning("Qwen", "Модель ещё загружается..."); return
        if not self.ai.model:
            messagebox.showwarning("Qwen", "Модель не загружена."); return
        self.is_generating = True
        self.send_btn.config(state=tk.DISABLED)
        self.current_chat.history.append({"role": "user", "content": text})
        if len(self.current_chat.history) == 1:
            self.current_chat.title = text[:30] + ("..." if len(text) > 30 else "")
            self._render_chat_list()
        self.input.delete("1.0", tk.END)
        self.render_chat()
        self._start_thinking()
        threading.Thread(target=self._gen, daemon=True).start()

    def _gen(self):
        try:
            resp, el = self.ai.generate(self.current_chat.history,
                                        self.current_chat.system_prompt)
        except Exception as e:
            log_error(f"Генерация: {traceback.format_exc()}")
            resp, el = f"❌ Ошибка: {e}", 0
        self.root.after(0, lambda: self._finish(resp, el))

    def _finish(self, resp, el):
        self._stop_thinking()
        self.current_chat.history.append({"role": "assistant", "content": resp})
        self.render_chat()
        self.is_generating = False
        self.send_btn.config(state=tk.NORMAL)
        self.status.config(text=f"✅ Ответ за {el:.1f} сек")
        self._save_current_chat()

    # ═══ АНИМАЦИЯ "🤖 ДУМАЮ..." С ПЕРЕЛИВАНИЕМ ТОЧЕК ═══
    def _start_thinking(self):
        self.thinking_running = True
        self.thinking_idx = 0
        f = tk.Frame(self.msgs, bg=self.c["bg"])
        f.pack(fill=tk.X, pady=6)
        bub = tk.Frame(f, bg=self.c["ai"])
        bub.pack(side=tk.LEFT, padx=10)
        self._think_lbl = tk.Label(bub, text="🤖 Думаю.", font=("Segoe UI", 11),
                                   fg=self.c["dim"], bg=self.c["ai"], padx=14, pady=10)
        self._think_lbl.pack()
        self._think_frame = f
        self.status.config(text="🤖 Думаю...")
        self._animate()
        self._scroll_bottom()

    def _animate(self):
        if not self.thinking_running: return
        frames = ["🤖 Думаю.", "🤖 Думаю..", "🤖 Думаю...", "🤖 Думаю....",
                  "🤖 Думаю...", "🤖 Думаю.."]
        try:
            self._think_lbl.config(text=frames[self.thinking_idx % len(frames)])
        except tk.TclError:
            return
        self.thinking_idx += 1
        self.root.after(300, self._animate)

    def _stop_thinking(self):
        self.thinking_running = False
        try:
            self._think_frame.destroy()
        except Exception:
            pass

    def rate(self, idx, good):
        if good:
            self.current_chat.liked.add(idx)
            self.current_chat.disliked.discard(idx)
        else:
            self.current_chat.disliked.add(idx)
            self.current_chat.liked.discard(idx)
        self.render_chat()
        self._save_current_chat()

    def regenerate(self, idx):
        if self.is_generating or idx == 0: return
        user_text = self.current_chat.history[idx-1]["content"]
        self.current_chat.history = self.current_chat.history[:idx-1]
        self.current_chat.history.append({"role": "user", "content": user_text})
        self.is_generating = True
        self.send_btn.config(state=tk.DISABLED)
        self.render_chat()
        self._start_thinking()
        threading.Thread(target=self._gen, daemon=True).start()

    def copy_text(self, t):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(t)
            self.status.config(text="📋 Скопировано!")
            self.root.after(1500, self.reset_status)
        except Exception as e:
            log_error(f"Копирование: {e}")

    def copy_last(self):
        for m in reversed(self.current_chat.history):
            if m["role"] == "assistant":
                self.copy_text(m["content"]); return
        messagebox.showinfo("Qwen", "Пока нет ответов.")

    def reset_status(self):
        self.status.config(text="💾 Автосохранение включено")

    def on_mode_change(self, e=None):
        self.current_chat.system_prompt = THINK_MODES[self.think_var.get()]
        self.status.config(text=f"🧠 Режим: {self.think_var.get()}")
        self.root.after(1500, self.reset_status)

    def on_model_change(self, e=None):
        if self.ai.is_loading or self.is_generating:
            messagebox.showwarning("Qwen", "Подожди завершения текущей операции.")
            return
        selected_model_name = self.model_var.get()
        model_id = AVAILABLE_MODELS[selected_model_name]
        if model_id in API_MODELS:
            messagebox.showinfo(
                "Qwen API",
                f"Модель {model_id} работает через облачный API.\n\n"
                "Для использования нужно:\n"
                "1. Зарегистрироваться на https://dashscope.console.aliyun.com/\n"
                "2. Получить API ключ\n"
                "3. Установить: pip install dashscope\n\n"
                "Пока используй локальные модели — они работают без интернета!"
            )
            self.model_var.set(DEFAULT_MODEL)
            return
        ok, msg = check_model_requirements(model_id)
        if not ok:
            if not messagebox.askyesno("Предупреждение", msg + "\n\nВсё равно попробовать?"):
                self.model_var.set(DEFAULT_MODEL)
                return
        self._load_model_async(model_id)

    def _load_model_async(self, mid):
        def cb(msg):
            self.root.after(0, lambda: self.status.config(text=msg))
        threading.Thread(target=lambda: self.ai.load_model(mid, cb), daemon=True).start()

    def open_settings(self):
        d = tk.Toplevel(self.root)
        d.title("⚙️ Настройки")
        d.geometry("400x380"); d.configure(bg=self.c["side"])
        d.transient(self.root); d.grab_set()

        tk.Label(d, text="Температура (0.1–1.5):", fg="#fff", bg=self.c["side"]
                 ).pack(anchor="w", padx=15, pady=(12, 0))
        temp_v = tk.DoubleVar(value=self.ai.temperature)
        tk.Scale(d, from_=0.1, to=1.5, resolution=0.1, orient=tk.HORIZONTAL,
                 variable=temp_v, bg=self.c["side"], fg="#fff",
                 highlightthickness=0, troughcolor="#2d2d2d").pack(fill=tk.X, padx=15)

        tk.Label(d, text="Максимум токенов:", fg="#fff", bg=self.c["side"]
                 ).pack(anchor="w", padx=15, pady=(8, 0))
        tok_v = tk.IntVar(value=self.ai.max_tokens)
        tk.Spinbox(d, from_=64, to=2048, increment=64, textvariable=tok_v,
                   bg="#2d2d2d", fg="#fff", insertbackground="#fff").pack(padx=15, anchor="w")

        user = self.user_manager.current_user
        tk.Label(d, text=f"Пользователь: {user['name']}", fg="#4ec9b0",
                 bg=self.c["side"], font=("Segoe UI", 9)).pack(pady=8)
        tk.Label(d, text=f"Метод: {user.get('method', 'email')}", fg="#4ec9b0",
                 bg=self.c["side"], font=("Segoe UI", 9)).pack()
        tk.Label(d, text=f"Чаты: {CHATS_DIR}", fg="#4ec9b0",
                 bg=self.c["side"], font=("Segoe UI", 8)).pack(pady=4)

        def save():
            self.ai.temperature = temp_v.get()
            self.ai.max_tokens = int(tok_v.get())
            self.status.config(text="⚙️ Настройки сохранены")
            self.root.after(1500, self.reset_status)
            d.destroy()
        tk.Button(d, text="💾 Сохранить", command=save, bg="#0e639c",
                  fg="#fff", relief=tk.FLAT, cursor="hand2").pack(pady=10)


# ═══════════════════════════════════════════════════════════════
# ТОЧКА ВХОДА
# ═══════════════════════════════════════════════════════════════

def main():
    if sys.platform == "win32":
        os.system("chcp 65001 >nul")
    
    root = tk.Tk()
    st = ttk.Style()
    st.theme_use("clam")
    st.configure("TCombobox", fieldbackground="#1e1e1e", background="#2d2d2d",
                 foreground="#e0e0e0", arrowcolor="#e0e0e0")
    st.map("TCombobox", fieldbackground=[("readonly", "#1e1e1e")],
           selectbackground=[("readonly", "#2d2d2d")])
    
    user_manager = UserManager()
    
    def on_login_success():
        root.destroy()
        app_root = tk.Tk()
        app = QwenStyleApp(app_root, user_manager)
        app_root.mainloop()
    
    LoginScreen(root, user_manager, on_login_success)
    root.mainloop()

if __name__ == "__main__":
    main()