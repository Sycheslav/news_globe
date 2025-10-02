"""
Примеры подключения к серверу новостей для инженера
"""

import asyncio
import json
import websocket
import threading
from datetime import datetime


# ============================================
# Вариант 1: Простой синхронный клиент
# ============================================

def simple_client(server_url="ws://localhost:8080/ws"):
    """Простейший клиент для получения новостей"""

    def on_message(ws, message):
        news = json.loads(message)
        print(f"\n📰 Новая новость:")
        print(f"  Страна: {news['country_iso2']}")
        print(f"  Категория: {news['category']}")
        print(f"  Заголовок: {news['title']}")
        print(f"  Уверенность: {news['confidence'] * 100:.0f}%")
        print(f"  Время: {news['published_at']}")

    def on_error(ws, error):
        print(f"❌ Ошибка: {error}")

    def on_close(ws, close_status_code, close_msg):
        print("📴 Соединение закрыто")

    def on_open(ws):
        print("✅ Подключено к серверу новостей")

    # Создаем WebSocket соединение
    ws = websocket.WebSocketApp(server_url,
                                on_open=on_open,
                                on_message=on_message,
                                on_error=on_error,
                                on_close=on_close)

    # Запускаем в бесконечном цикле
    ws.run_forever()


# ============================================
# Вариант 2: Асинхронный клиент с обработкой
# ============================================

import aiohttp


class NewsStreamClient:
    """Клиент для обработки потока новостей"""

    def __init__(self, server_url="ws://localhost:8080/ws"):
        self.server_url = server_url
        self.stats = {
            "total": 0,
            "by_category": {},
            "by_country": {}
        }

    async def connect(self):
        """Подключение к серверу и обработка новостей"""
        async with aiohttp.ClientSession() as session:
            try:
                async with session.ws_connect(self.server_url) as ws:
                    print(f"✅ Подключено к {self.server_url}")

                    async for msg in ws:
                        if msg.type == aiohttp.WSMsgType.TEXT:
                            news = json.loads(msg.data)
                            await self.process_news(news)
                        elif msg.type == aiohttp.WSMsgType.ERROR:
                            print(f'❌ Ошибка: {ws.exception()}')
            except Exception as e:
                print(f"❌ Ошибка подключения: {e}")

    async def process_news(self, news):
        """Обработка полученной новости"""
        # Обновляем статистику
        self.stats["total"] += 1

        category = news["category"]
        country = news["country_iso2"]

        self.stats["by_category"][category] = self.stats["by_category"].get(category, 0) + 1
        self.stats["by_country"][country] = self.stats["by_country"].get(country, 0) + 1

        # Выводим информацию
        print(f"\n📰 [{self.stats['total']}] {news['title']}")
        print(f"   📍 {country} | 🏷️ {category} | 📊 {news['confidence'] * 100:.0f}%")

        # Здесь можно добавить логику для управления лампочками
        await self.control_lights(news)

    async def control_lights(self, news):
        """Заглушка для управления лампочками на глобусе"""
        # Определяем цвет по категории
        colors = {
            "conflict": "RED",
            "disaster": "ORANGE",
            "politics": "BLUE",
            "economy": "GREEN",
            "health": "PURPLE",
            "culture": "CYAN",
            "other": "WHITE"
        }

        color = colors.get(news["category"], "WHITE")
        intensity = int(news["confidence"] * 100)

        # TODO: Здесь будет реальный код управления железом
        print(f"   💡 Зажигаем {color} лампочку для {news['country_iso2']} (яркость: {intensity}%)")

        # Пример команды для Arduino/Raspberry Pi
        command = {
            "action": "light_on",
            "country": news["country_iso2"],
            "color": color,
            "intensity": intensity,
            "duration": 3000  # мс
        }
        # await self.send_to_hardware(command)

    def print_stats(self):
        """Вывод статистики"""
        print("\n📊 Статистика:")
        print(f"Всего новостей: {self.stats['total']}")
        print("По категориям:")
        for cat, count in sorted(self.stats["by_category"].items()):
            print(f"  - {cat}: {count}")
        print("Топ-5 стран:")
        for country, count in sorted(self.stats["by_country"].items(),
                                     key=lambda x: x[1], reverse=True)[:5]:
            print(f"  - {country}: {count}")


# ============================================
# Вариант 3: Клиент с фильтрацией
# ============================================

class FilteredNewsClient:
    """Клиент с возможностью фильтрации новостей"""

    def __init__(self, server_url, categories=None, countries=None, min_confidence=0.5):
        self.server_url = server_url
        self.categories = categories or []
        self.countries = countries or []
        self.min_confidence = min_confidence

    async def connect(self):
        async with aiohttp.ClientSession() as session:
            async with session.ws_connect(self.server_url) as ws:
                print(f"✅ Подключено с фильтрами:")
                if self.categories:
                    print(f"   Категории: {', '.join(self.categories)}")
                if self.countries:
                    print(f"   Страны: {', '.join(self.countries)}")
                print(f"   Мин. уверенность: {self.min_confidence * 100:.0f}%")

                async for msg in ws:
                    if msg.type == aiohttp.WSMsgType.TEXT:
                        news = json.loads(msg.data)

                        # Фильтруем
                        if self.should_process(news):
                            await self.process_news(news)

    def should_process(self, news):
        """Проверяем, проходит ли новость фильтры"""
        if self.categories and news["category"] not in self.categories:
            return False
        if self.countries and news["country_iso2"] not in self.countries:
            return False
        if news["confidence"] < self.min_confidence:
            return False
        return True

    async def process_news(self, news):
        """Обработка отфильтрованной новости"""
        print(f"\n🔥 ВАЖНО: {news['title']}")
        print(f"   {news['country_iso2']} | {news['category']} | {news['confidence'] * 100:.0f}%")


# ============================================
# Примеры использования
# ============================================

def example_simple():
    """Пример 1: Простое подключение"""
    print("Запуск простого клиента...")
    # Для Railway используйте URL вашего деплоя
    # simple_client("wss://your-app.up.railway.app/ws")
    simple_client("ws://localhost:8080/ws")


async def example_with_processing():
    """Пример 2: Клиент с обработкой"""
    client = NewsStreamClient("ws://localhost:8080/ws")

    # Запускаем в отдельной задаче вывод статистики
    async def print_stats_periodically():
        while True:
            await asyncio.sleep(30)
            client.print_stats()

    # Запускаем обе задачи
    await asyncio.gather(
        client.connect(),
        print_stats_periodically()
    )


async def example_filtered():
    """Пример 3: Только важные новости о конфликтах и катастрофах"""
    client = FilteredNewsClient(
        server_url="ws://localhost:8080/ws",
        categories=["conflict", "disaster", "health"],
        countries=["US", "CN", "RU", "GB", "FR", "DE"],
        min_confidence=0.7
    )
    await client.connect()


# ============================================
# Запуск примеров
# ============================================

if __name__ == "__main__":
    print("Выберите пример:")
    print("1 - Простой клиент")
    print("2 - Клиент со статистикой")
    print("3 - Клиент с фильтрацией")

    choice = input("Ваш выбор (1-3): ").strip()

    if choice == "1":
        example_simple()
    elif choice == "2":
        asyncio.run(example_with_processing())
    elif choice == "3":
        asyncio.run(example_filtered())
    else:
        print("Неверный выбор")