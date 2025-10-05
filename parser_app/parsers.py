import asyncio
import aiohttp
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from database import Trip, SessionLocal
import time
from datetime import datetime
import re
import json
import requests
import threading
import multiprocessing

# Общая функция парсинга
def parse_content(html):
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.string

    departure_location_element = soup.find("div", class_="tags")
    departure_location = departure_location_element.find("a", class_="tag has-icon-location").text.strip() if departure_location_element else "Unknown"

    date_option = soup.select_one("option[selected='selected']")
    if date_option:
        date_text = date_option.text.strip()
        if " — " in date_text and " " in date_text:
            start_day, end_month_year = date_text.split(" — ", maxsplit=1)
            end_day, month_year = end_month_year.split(" ", maxsplit=1)
            month_name, year = month_year.rsplit(maxsplit=1)
            months = {
                "января": 1, "февраля": 2, "марта": 3, "апреля": 4, "мая": 5, "июня": 6,
                "июля": 7, "августа": 8, "сентября": 9, "октября": 10, "ноября": 11, "декабря": 12
            }
            month = months.get(month_name.lower())
            start_date_str = f"{start_day} — {month} {year}"
            end_date_str = f"{end_day} {month} {year}"
            start_date = datetime.strptime(start_date_str, "%d — %m %Y")
            end_date = datetime.strptime(end_date_str, "%d %m %Y")
        else:
            print("Date format not as expected.")
            start_date, end_date = None, None
    else:
        start_date, end_date = None, None

    duration_element = soup.select_one("p.heading:-soup-contains('Длительность') + p.title i.icon-duration")
    duration_text = duration_element.find_next_sibling(text=True).strip() if duration_element else None
    duration = int(duration_text) if duration_text and duration_text.isdigit() else None

    details_block = soup.find("div", class_="block mt-6")
    details = details_block.find("div").text.strip() if details_block else None

    # Парсинг по словам
    word_count = {}
    if details:
        words = re.findall(r'\w+', details.lower())
        for word in words:
            if word in word_count:
                word_count[word] += 1
            else:
                word_count[word] = 1

    return {
        "title": title,
        "departure_location": departure_location,
        "start_date": start_date,
        "end_date": end_date,
        "duration": duration,
        "details": json.dumps(word_count)
    }

# Асинхронный парсинг
async def async_parse_and_save(url):
    start_time = time.time()

    async with aiohttp.ClientSession() as session:
        async with session.get(url) as response:
            html = await response.text()

    data = parse_content(html)

    db = SessionLocal()
    db.add(Trip(**data))
    db.commit()
    db.close()

    end_time = time.time()
    execution_time = end_time - start_time
    print(f"Async execution time for {url}: {execution_time} seconds")

# Синхронный парсинг
def sync_parse_and_save(url):
    start_time = time.time()

    response = requests.get(url)
    data = parse_content(response.content)

    db = SessionLocal()
    db.add(Trip(**data))
    db.commit()
    db.close()

    end_time = time.time()
    execution_time = end_time - start_time
    print(f"Sync execution time for {url}: {execution_time} seconds")

# Парсинг с использованием потоков
def threaded_parse_and_save(url):
    thread = threading.Thread(target=sync_parse_and_save, args=(url,))
    thread.start()
    thread.join()

# Парсинг с использованием процессов
def process_parse_and_save(url):
    process = multiprocessing.Process(target=sync_parse_and_save, args=(url,))
    process.start()
    process.join()

# Обертка для FastAPI
def parse_data(url: str, method: str):
    if method == "async":
        asyncio.run(async_parse_and_save(url))
    elif method == "thread":
        threaded_parse_and_save(url)
    elif method == "process":
        process_parse_and_save(url)
    else:
        sync_parse_and_save(url)
    return {"message": "Parsing completed", "url": url}
