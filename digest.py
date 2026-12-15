import os
import feedparser
import requests
from google import genai

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

RSS_FEEDS = [
    "https://techcrunch.com/category/artificial-intelligence/feed/",
    "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml",
    "https://hnrss.org/newest?q=AI+OR+LLM&points=50"
]

def get_latest_news(limit_per_feed=5):
    articles = []
    for url in RSS_FEEDS:
        feed = feedparser.parse(url)
        for entry in feed.entries[:limit_per_feed]:
            title = entry.get("title", "")
            summary = entry.get("summary", "")[:300]
            link = entry.get("link", "")
            articles.append(f"- {title} ({link}): {summary}")
    return "\n".join(articles)

def generate_morning_digest(news_text):
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    prompt = f"""
Ты мой персональный утренний ИИ-ассистент и наставник по вайбкодингу (быстрой разработке полезных микро-инструментов с помощью ИИ).

Вот свежие новости об ИИ за последние сутки:
{news_text}

Сделай утреннюю сводку:
1. Выбери 4 самые интересные и практичные новости об ИИ, новых инструментах или крутых кейсах. Кратко и живо перескажи суть каждой на русском языке и добавь ссылку на источник.
2. Придумай 2 конкретные идеи для вайбкодинга на сегодня (мини-сервис, скрипт, расширение для браузера, телеграм-бот или автоматизация), которые реально облегчают повседневную жизнь, учёбу или рутину. Для каждой идеи напиши:
   - В чём суть и какую задачу решает
   - Что использовать (чтобы собрать за 1-2 часа)
   - Готовый промпт, который я могу сразу скопировать в нейросеть и начать делать.

Оформи ответ красиво для Telegram с помощью HTML-тегов: <b>жирный</b>, <i>курсив</i>, <a href="ссылка">текст ссылки</a>, <code>код</code>. Не используй символы Markdown вроде ** или #, чтобы не сломать разметку.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    for i in range(0, len(text), 4000):
        chunk = text[i:i+4000]
        payload = {
            "chat_id": CHAT_ID,
            "text": chunk,
            "parse_mode": "HTML",
            "disable_web_page_preview": True
        }
        resp = requests.post(url, json=payload)
        if not resp.ok:
            payload.pop("parse_mode")
            requests.post(url, json=payload)

if __name__ == "__main__":
    news = get_latest_news()
    digest = generate_morning_digest(news)
    send_telegram_message(digest)
