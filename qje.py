import os
import random
import urllib.request
from html.parser import HTMLParser

QUOTES_URL = "http://quotes.toscrape.com/"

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