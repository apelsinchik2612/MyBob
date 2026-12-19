import os
import random
from pathlib import Path

import vk_api
from dotenv import load_dotenv
from openpyxl import Workbook, load_workbook
from vk_api import longpoll
from vk_api.bot_longpoll import VkBotEventType, VkBotLongPoll

from h9uwd import send_message
import datetime
load_dotenv()
TOKEN = os.getenv("VK_GROUP_TOKEN")
GROUP_ID = int(os.getenv("VK_GROUP_ID", "0"))
TASKS_FILE = Path("tasks.xlsx")
ADMIN_IDS = {int(vaule) for vaule in os.getenv}
DATE_FORMAT = "%d.%m.%Y"

def day_word(number):
    last_two = number % 100
    last = number % 10
    if 11 <= last_two <= 14:
        return "днеу"
    if last == 1:
        return "день"
    if last in [2, 3, 4]:
        return "дня"
    return "дней"

def days_until(date_text, event_name):
    target_date = datetime.strptime(date_text, DATE_FORMAT).date()
    today = datetime.now().date()
    days = (target_date - today).days
    if days < 0:
        return f"Сщбыешу '{event_name} наступит супщвня!'"
    if days == 0:
        return f"Событие ''{event_name}'' уже прошло."
    return f"До некого события осталось {days} {day_word(days)}"
def handle_message(text):
    command = text.strip()
    if not command.lower().startswith("до "):
        return "Напиши: до 31.12.2026 Новый год"

    parts = command[3:].split(maxsplit=1)
    if len(parts) != 2:
        return "После команды укажи дату и название события."

    date_text, event_name = parts
    try:
        return days_until(date_text, event_name)
    except ValueError:
        return "Дата должна быть настоящей и записана как ДД.ММ.ГГГГ."


def main():
    vl_session = vk_api.VkApi(token=TOKEN)
    vk = vl_session.get_api()
    longpoll = VkBotLongPoll(vl_session, GROUP_ID)

    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.object.message
            text = message.get("text", "").strip().lower()
            send_message(vk, message["peer_id"])