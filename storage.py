import json
import os
from datetime import datetime

DATA_FILE = "conversations.json"

_data = {}


def load_data():
    global _data
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                _data = json.load(f)
        except json.JSONDecodeError:
            print(f"Предупреждение: Файл {DATA_FILE} поврежден. Создан новый пустой словарь.")
            _data = {}
    else:
        _data = {}


def save_data():
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(_data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Ошибка при сохранении файла данных: {e}")


def get_user(user_id: str) -> dict:
    user_id = str(user_id)
    if user_id not in _data:
        _data[user_id] = {
            "conversation_id": "",
            "stats": {
                "messages_sent": 0,
                "dify_requests": 0
            },
            "history": []
        }
    return _data[user_id]


def add_to_history(user_id: str, role: str, text: str):
    user = get_user(user_id)
    current_time = datetime.now().strftime("%H:%M")

    user["history"].append({
        "role": role,
        "text": text,
        "time": current_time
    })

    if len(user["history"]) > 50:
        user["history"] = user["history"][-50:]

    save_data()


def increment_stat(user_id: str, stat_name: str):
    user = get_user(user_id)
    if "stats" not in user:
        user["stats"] = {"messages_sent": 0, "dify_requests": 0}
    user["stats"][stat_name] = user["stats"].get(stat_name, 0) + 1
    save_data()


def clear_user_history(user_id: str):
    user = get_user(user_id)
    user["history"] = []
    save_data()


def reset_user_conversation(user_id: str):
    user = get_user(user_id)
    user["conversation_id"] = ""
    save_data()


def update_conversation_id(user_id: str, conversation_id: str):
    user = get_user(user_id)
    user["conversation_id"] = conversation_id
    save_data()

def save_registration_data(user_id: str, name: str, phone: str):
    user = get_user(user_id)
    user["is_registered"] = True
    user["reg_data"] = {
        "name": name,
        "phone": phone
    }
    save_data()