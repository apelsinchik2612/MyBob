import os
import random
from tkinter.messagebox import QUESTION
import json
import vk_api
from dotenv import load_dotenv
from vk_api.bot_longpoll import VkBotEventType, VkBotLongPoll
from vk_api.keyboard import VkKeyboard, VkKeyboardColor

load_dotenv()
TOKEN = os.getenv("VK_TOKEN")
GROUP_ID = int(os.getenv("VK_GROUP_ID", "0"))
PHOTO_ATTACHMENT = os.getenv("VK_PHOTO_ATTACHMENT", "photo-241772435_456239020%2Fc9e873ac62b18b9636").strip()
VIDEO_ATTACHMENT = os.getenv("VK_VIDEO_ATTACHMENT", "").strip()
def send_message(vk, peer_id, text, attachment=None, keyboard=None):
    params = {"peer_id": peer_id, "message": text, "random_id": random.randint(1, 2_147_483_647)}
    if attachment:
        params["attachment"] = attachment
    if keyboard:

        if isinstance(keyboard, str):
            params["keyboard"] = keyboard

        else:
            params["keyboard"] = keyboard.get_keyboard()
    vk.messages.send(**params)

def keybord():
    keyborrd = VkKeyboard(one_time=True)
    keyborrd.add_button("ФОТо", color=VkKeyboardColor.NEUTRAL, payload={"command": "photo"})
    keyborrd.add_button("ВИДеО", color=VkKeyboardColor.SECONDARY, payload={"command": "video"})
    return keyborrd

def main():
    if not TOKEN or not GROUP_ID:
        raise RuntimeError("Токен и айди группы не заполнены в файле '.env'!")

    vk_session = vk_api.VkApi(token=TOKEN)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, GROUP_ID)

    print("Ботяра работает!")
    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.object.message
            text = message.get("text", "").strip().lower()
            peer_id = message["peer_id"]
            user_id = message.get("from_id")

            payload_data = None
            if "payload" in message:
                try:
                    payload_data = json.loads(message["payload"])
                except json.JSONDecodeError:
                    pass

            if payload_data is not None:
                stats = game_sessions.get(peer_id)


            if text == "старт":
                send_message(vk, peer_id, text="выбери че те надо", keyboard=keybord())
                if command == "photo":
                    send_message(vk, message["peer_id"], "Вот фото.", attachment=PHOTO_ATTACHMENT)
            else:
                send_message(vk, message["peer_id"], "Команды: старт")
if __name__ == "__main__":
    main()