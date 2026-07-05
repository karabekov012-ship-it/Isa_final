import sys
import requests
from config import API_KEY, API_URL


def log_error_to_terminal(error_msg: str):
    print(f"\033[91m[DIFY API ERROR] {error_msg}\033[0m", file=sys.stderr)


def send_message_to_dify(query: str, user_id: str, conversation_id: str = "") -> tuple[str, str]:
    url = f"{API_URL}/chat-messages"

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "inputs": {},
        "query": query,
        "response_mode": "blocking",
        "user": str(user_id)
    }

    if conversation_id:
        payload["conversation_id"] = conversation_id

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=30)

        if response.status_code == 401:
            err = "Ошибка авторизации: Неверный API KEY в настройках Dify."
            log_error_to_terminal(err)
            return f"❌ {err}", conversation_id

        elif response.status_code == 404:
            err = "Ошибка: Неверный URL-адрес запроса к API Dify."
            log_error_to_terminal(err)
            return f"❌ {err}", conversation_id

        elif response.status_code >= 500:
            err = f"Ошибка сервера Dify (Код {response.status_code})."
            log_error_to_terminal(err)
            return f"❌ {err} Попробуйте позже.", conversation_id

        response.raise_for_status()
        data = response.json()

        answer = data.get("answer", "⚠️ Получен пустой ответ от AI.")
        new_conv_id = data.get("conversation_id", conversation_id)

        return answer, new_conv_id

    except requests.exceptions.ConnectionError as e:
        err_msg = f"Отсутствует подключение к интернету: {e}"
        log_error_to_terminal(err_msg)
        return "❌ Отсутствует подключение к интернету. Проверьте сеть.", conversation_id

    except requests.exceptions.Timeout as e:
        err_msg = f"Превышено время ожидания ответа от сервера Dify: {e}"
        log_error_to_terminal(err_msg)
        return "❌ Превышено время ожидания ответа от сервера Dify.", conversation_id

    except requests.exceptions.HTTPError as http_err:
        err_msg = f"Ошибка HTTP API: {http_err} | Ответ сервера: {response.text}"
        log_error_to_terminal(err_msg)
        return f"❌ Ошибка API: {http_err}", conversation_id

    except Exception as e:
        err_msg = f"Произошла неизвестная ошибка: {str(e)}"
        log_error_to_terminal(err_msg)
        return f"❌ Произошла неизвестная ошибка: {str(e)}", conversation_id