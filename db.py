import sqlite3
import os
import random
import os
import json
import vk_api
from dotenv import load_dotenv
from vk_api.bot_longpoll import VkBotEventType, VkBotLongPoll
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
load_dotenv()
TOKEN = os.getenv("VK_TOKEN")
GROUP_ID = int(os.getenv("VK_GROUP_ID", "0"))
DB_PATH = "bot.db"

def send_mess(vk, peer_id, text, keyboard=None):
    params = {
        "peer_id": peer_id,
        "message": text,
        "random_id": random.randint(1, 2_147_483_647)
    }
    if keyboard:

        if isinstance(keyboard, str):
            params["keyboard"] = keyboard

        else:
            params["keyboard"] = keyboard.get_keyboard()

    vk.messages.send(**params)
def main_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button("Добавить заметку", color=VkKeyboardColor.PRIMARY, payload={"command": "add_note"})
    keyboard.add_button("Мои заметки", color=VkKeyboardColor.SECONDARY, payload={"command": "list_notes"})
    keyboard.add_line()
    keyboard.add_button("Удалить заметку", color=VkKeyboardColor.NEGATIVE, payload={"command": "del_note"})
    return keyboard
def init_db():
    with sqlite3.connect(DB_PATH) as connexion:
        connexion.execute(
            '''CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, user_id INTEGER, text TEXT)'''
        )
def add_note(user_id, text):
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("INSERT INTO notes (user_id, text) VALUES (?, ?)", (user_id, text))
def list_notes(user_id):
    with sqlite3.connect(DB_PATH) as connection:
        rows = connection.execute("SELECT text FROM notes WHERE user_id = ? ORDER BY id DESC LIMIT 5", (user_id,)).fetchall()
    return "\n".join(f"{index + 1}. {row[0]}" for index, row in enumerate(rows)) or "Заметок пока нет."
def main():
    if not TOKEN or not GROUP_ID:
        raise RuntimeError("Токен и айди группы не заполнены в файле '.env'!")

    init_db()
    vk_session = vk_api.VkApi(token=TOKEN)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, GROUP_ID)

    print("Ботяра работает!")

    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.object.message
            text = message.get("text", "").strip()
            if text.lower().startswith("заметка"):
                add_note(message["from_id"], text[8:])
                answer = "заметка сохранена"
            elif text.lower() == "мои заметки":
                answer = list_notes(message["from_id"])
            else:
                answer = "команды: заметка купить тетрадь, мои заметки"
            send_mess(vk, message["from_id"], answer)
        peer_id = message["peer_id"]
        user_id = message.get("from_id")
if __name__ == "__main__":
    main()