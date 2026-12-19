import json
import urllib.request
import xml.etree.ElementTree as ET
import vk_api
from dotenv import load_dotenv
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
import os
import random
import urllib.request
from html.parser import HTMLParser

QUOTES_URL = "http://quotes.toscrape.com/"
TOKEN = os.getenv("VK_TOKEN")
GROUP_ID = int(os.getenv("VK_GROUP_ID", 0))
JOBS_URL = "https://jobicy.com/api/v2/remote-jobs"
JOBS_CHAHE = {}
CBR_URL = "https://www.cbr.ru/scripts/XML_daily.asp"
class QuoteParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.quotes = []
        self.current_text = ""
        self.reading_text = False
        self.reading_author = False
    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "span" and attributes.get("class") == "text":
            self.reading_text = True
        elif tag == "small" and attributes.get("class") == "author":
            self.reading_author = True

    def handle_data(self, data):
        clean_data = data.strip()
        if not clean_data:
            return
        if self.reading_text:
            self.current_text = clean_data
        elif self.reading_author and self.current_text:
            self.quotes.append(f"{self.current_text}\n- {clean_data}")
            self.current_text = ""

    def handle_endtag(self, tag):
        if tag == "span":
            self.reading_text = False
        elif tag == "small":
            self.reading_author = False

    def load_quotes(limit=3):
        request = urllib.request.Request(
            QUOTES_URL,
            headers={"User-Agent": "school-vk-bot/1.0"},
        )
        with urllib.request.urlopen(request, timeout=10) as response:
            html_text = response.read().decode("utf-8")

        parser = QuoteParser()
        parser.feed(html_text)
        return parser.quotes[:limit]
def load_quotes(limit=3):
    req = urllib.request.Request(
        QUOTES_URL,
        headers={"User-Agent": "school-vk-bot/1.0"}
    )
    with urllib.request.urlopen(req, timeout=10) as response:
        html_text = response.read().decode("utf-8")

    parser = QuoteParser()
    parser.feed(html_text)
    return parser.quotes[:limit]
load_dotenv()


def send_message(vk, peer_id, text, keyboard=None):
    vk.messages.send(
        peer_id=peer_id,
        message=text[:3500],
        random_id=random.randint(1, 2_147_483_647),
        keyboard=keyboard
    )

def get_jobs_keyboard():
    keyboard = VkKeyboard(one_time=False)
    payload = json.dumps({"command": "search_jobs", "tag": "python"})
    keyboard.add_button("Вакансии Python", color=VkKeyboardColor.PRIMARY, payload=payload)
    return keyboard.get_keyboard()


def get_command(message):
    payload = message.get("payload")
    if payload:
        return json.loads(payload).get("cmd", "")
    return message.get("text", "").strip().lower()

def main():
    if not TOKEN or not GROUP_ID:
        raise RuntimeError("заполните VK_GROUP_TOKEN и VK_GROUP_ID в .env")

    vk_session = vk_api.VkApi(token=TOKEN)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, GROUP_ID)

    for event in longpoll.listen():
        if event.type == VkBotEventType.MESSAGE_NEW:
            message = event.object.message
            text = message.get("text", "").strip()
    print("Бот запущен")

    for event in longpoll.listen():
        if event.type != VkBotEventType.MESSAGE_NEW:
            continue

        message = event.object.message
        peer_id = message["peer_id"]

        command = get_command(message)
        text = message.get("text", "").strip().lower()

        if text == "цитаты":
            try:
                quotes = load_quotes()
                answer = "\n\n".join(quotes) or "На странице не найдены цитаты."
            except Exception as error:
                answer = f"Не получилось прочитать сайт: {error}"
        else:
            answer = "Напиши: цитаты"

if __name__ == "__main__":
    main()
