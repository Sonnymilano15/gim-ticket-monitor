
import os
import time
import hashlib
import requests
from bs4 import BeautifulSoup

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

URL = "https://tickets.shm.ru/event/8D2196DC8063714C0257D60E03D7BDE1CF2AD47A/2027-01-13/10:00"

INTERVAL = 60
previous_hash = None

def send_message(message):
    api = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    response = requests.post(
        api,
        data={"chat_id": CHAT_ID, "text": message},
        timeout=20
    )
    response.raise_for_status()

def check_site():
    global previous_hash

    response = requests.get(
        URL,
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=25
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    page_text = " ".join(soup.stripped_strings)
    page_hash = hashlib.sha256(
        page_text.encode("utf-8")
    ).hexdigest()

    if previous_hash is None:
        previous_hash = page_hash
        print("Начальное состояние сохранено")
        return

    if page_hash != previous_hash:
        previous_hash = page_hash
        send_message(
            "⚠️ Изменилось содержимое страницы билетов ГИМ!\n\n"
            "Проверь доступность билетов:\n" + URL
        )
        print("Обнаружено изменение страницы")
    else:
        print("Изменений нет") we

def main():
    send_message(
        "🤖 Бот мониторинга ГИМ запущен!\n"
        "Проверка страницы каждые 60 секунд."
    )

    while True:
        try:
            check_site()
        except Exception as error:
            print("Ошибка проверки:", error)

        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()
