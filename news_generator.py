import asyncio
import json
import random
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Set
import aiohttp
from aiohttp import web
import weakref

# Списки для генерации случайных новостей
COUNTRIES = [
    "US", "CN", "RU", "GB", "FR", "DE", "JP", "IN", "BR", "CA",
    "AU", "IT", "ES", "KR", "MX", "ID", "TR", "SA", "AR", "EG",
    "NG", "ZA", "SE", "NO", "FI", "DK", "NL", "BE", "CH", "AT",
    "PL", "UA", "CZ", "GR", "PT", "IL", "AE", "SG", "MY", "TH",
    "VN", "PH", "PK", "BD", "IR", "IQ", "SY", "YE", "AF", "LY"
]

CATEGORIES = ["conflict", "disaster", "politics", "economy", "health", "culture", "other"]

# Шаблоны заголовков по категориям
NEWS_TEMPLATES = {
    "conflict": [
        "Military tensions escalate in {location}",
        "Protests erupt in {location} over government policies",
        "Border conflict reported near {location}",
        "Security forces deployed to {location}",
        "Civil unrest continues in {location}",
        "Armed groups clash in {location}"
    ],
    "disaster": [
        "Earthquake magnitude {magnitude} strikes {location}",
        "Flooding affects thousands in {location}",
        "Wildfire spreads across {location}",
        "Hurricane approaching {location}",
        "Tornado warning issued for {location}",
        "Severe drought impacts {location}"
    ],
    "politics": [
        "Elections scheduled in {location}",
        "New government formed in {location}",
        "Political summit begins in {location}",
        "Diplomatic talks between {location} and partners",
        "Policy reforms announced in {location}",
        "Constitutional changes proposed in {location}"
    ],
    "economy": [
        "Stock market surge in {location}",
        "Economic growth reported in {location}",
        "Trade deal signed with {location}",
        "Currency fluctuations affect {location}",
        "Major investment announced in {location}",
        "Unemployment rate changes in {location}"
    ],
    "health": [
        "Health emergency declared in {location}",
        "New vaccine rollout in {location}",
        "Disease outbreak reported in {location}",
        "Medical breakthrough announced in {location}",
        "Healthcare reforms in {location}",
        "Pandemic measures updated in {location}"
    ],
    "culture": [
        "International festival begins in {location}",
        "Sports championship held in {location}",
        "Cultural heritage site discovered in {location}",
        "Art exhibition opens in {location}",
        "Music festival attracts thousands to {location}",
        "Film premiere scheduled in {location}"
    ],
    "other": [
        "Technology conference in {location}",
        "Space mission launched from {location}",
        "Scientific discovery made in {location}",
        "Infrastructure project completed in {location}",
        "Environmental initiative in {location}",
        "Educational reforms in {location}"
    ]
}

# Мапинг стран на локации для более реалистичных названий
COUNTRY_LOCATIONS = {
    "US": ["Washington", "New York", "California", "Texas", "Florida"],
    "CN": ["Beijing", "Shanghai", "Guangzhou", "Shenzhen", "Hong Kong"],
    "RU": ["Moscow", "St. Petersburg", "Siberia", "Vladivostok", "Kazan"],
    "GB": ["London", "Manchester", "Edinburgh", "Birmingham", "Glasgow"],
    "FR": ["Paris", "Lyon", "Marseille", "Toulouse", "Nice"],
    "DE": ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne"],
    "JP": ["Tokyo", "Osaka", "Kyoto", "Yokohama", "Nagoya"],
    "IN": ["New Delhi", "Mumbai", "Bangalore", "Chennai", "Kolkata"],
    "BR": ["Brasília", "São Paulo", "Rio de Janeiro", "Salvador", "Fortaleza"],
    "CA": ["Ottawa", "Toronto", "Vancouver", "Montreal", "Calgary"]
}


class NewsGenerator:
    """Генератор случайных новостей"""

    def __init__(self):
        self.news_counter = 0

    def generate_news(self) -> Dict:
        """Генерирует одну случайную новость"""
        self.news_counter += 1

        # Выбираем случайную страну и категорию
        country = random.choice(COUNTRIES)
        category = random.choice(CATEGORIES)

        # Генерируем заголовок
        template = random.choice(NEWS_TEMPLATES[category])
        location = self._get_location(country)

        title = template.format(
            location=location,
            magnitude=round(random.uniform(4.0, 8.5), 1)
        )

        # Генерируем confidence (для важных категорий выше)
        if category in ["conflict", "disaster", "health"]:
            confidence = round(random.uniform(0.7, 0.95), 2)
        else:
            confidence = round(random.uniform(0.5, 0.85), 2)

        # Генерируем время публикации (в пределах последних 30 минут)
        time_offset = random.randint(0, 1800)  # до 30 минут назад
        published_at = datetime.utcnow() - timedelta(seconds=time_offset)

        return {
            "id": str(uuid.uuid4()),
            "title": title,
            "country_iso2": country,
            "category": category,
            "confidence": confidence,
            "published_at": published_at.strftime("%Y-%m-%dT%H:%M:%SZ")
        }

    def _get_location(self, country: str) -> str:
        """Возвращает локацию для страны"""
        if country in COUNTRY_LOCATIONS:
            return random.choice(COUNTRY_LOCATIONS[country])
        return country


class NewsStreamServer:
    """WebSocket сервер для стриминга новостей"""

    def __init__(self, port: int = 8080):
        self.port = port
        self.app = web.Application()
        self.generator = NewsGenerator()
        self._websockets: Set[weakref.ref] = set()
        self.setup_routes()

    def setup_routes(self):
        """Настройка маршрутов"""
        self.app.router.add_get('/', self.index)
        self.app.router.add_get('/ws', self.websocket_handler)
        self.app.router.add_get('/health', self.health_check)
        self.app.router.add_get('/test', self.test_page)

    async def index(self, request):
        """Главная страница с информацией о сервисе"""
        info = {
            "service": "News Generator Mock Server",
            "version": "1.0.0",
            "endpoints": {
                "websocket": "/ws",
                "test_page": "/test",
                "health": "/health"
            },
            "description": "Connect to /ws for real-time news stream"
        }
        return web.json_response(info)

    async def health_check(self, request):
        """Health check endpoint для Railway"""
        return web.json_response({"status": "healthy"})

    async def test_page(self, request):
        """Тестовая HTML страница для проверки WebSocket"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>News Stream Test</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 1200px;
                    margin: 0 auto;
                    padding: 20px;
                    background: #1a1a1a;
                    color: #e0e0e0;
                }
                h1 { color: #4CAF50; }
                .status {
                    padding: 10px;
                    margin: 10px 0;
                    border-radius: 5px;
                    font-weight: bold;
                }
                .connected { background: #2e7d32; }
                .disconnected { background: #c62828; }
                .news-container {
                    max-height: 600px;
                    overflow-y: auto;
                    border: 1px solid #444;
                    padding: 10px;
                    margin-top: 20px;
                    background: #2a2a2a;
                    border-radius: 5px;
                }
                .news-item {
                    padding: 10px;
                    margin: 5px 0;
                    background: #333;
                    border-radius: 5px;
                    border-left: 4px solid;
                    transition: all 0.3s;
                }
                .news-item:hover { background: #404040; }
                .conflict { border-color: #f44336; }
                .disaster { border-color: #ff9800; }
                .politics { border-color: #3f51b5; }
                .economy { border-color: #4caf50; }
                .health { border-color: #9c27b0; }
                .culture { border-color: #00bcd4; }
                .other { border-color: #607d8b; }
                .country { 
                    display: inline-block;
                    background: #555;
                    padding: 2px 8px;
                    border-radius: 3px;
                    margin-right: 10px;
                    font-weight: bold;
                }
                .confidence {
                    float: right;
                    color: #888;
                    font-size: 0.9em;
                }
                .time {
                    color: #666;
                    font-size: 0.85em;
                    margin-top: 5px;
                }
                button {
                    background: #4CAF50;
                    color: white;
                    border: none;
                    padding: 10px 20px;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                    margin: 5px;
                }
                button:hover { background: #45a049; }
                button:disabled { background: #666; cursor: not-allowed; }
                .stats {
                    background: #2a2a2a;
                    padding: 10px;
                    border-radius: 5px;
                    margin: 10px 0;
                }
            </style>
        </head>
        <body>
            <h1>🌍 News Generator Test Interface</h1>
            <div id="status" class="status disconnected">Disconnected</div>

            <div class="stats">
                <span>Total News: <strong id="count">0</strong></span> | 
                <span>Connection Time: <strong id="uptime">0s</strong></span>
            </div>

            <button onclick="connect()">Connect</button>
            <button onclick="disconnect()">Disconnect</button>
            <button onclick="clearNews()">Clear</button>

            <div class="news-container" id="news"></div>

            <script>
                let ws = null;
                let newsCount = 0;
                let startTime = null;
                let uptimeInterval = null;

                function connect() {
                    if (ws) return;

                    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
                    ws = new WebSocket(`${protocol}//${window.location.host}/ws`);

                    ws.onopen = () => {
                        document.getElementById('status').className = 'status connected';
                        document.getElementById('status').textContent = 'Connected';
                        startTime = Date.now();
                        uptimeInterval = setInterval(updateUptime, 1000);
                    };

                    ws.onmessage = (event) => {
                        const news = JSON.parse(event.data);
                        displayNews(news);
                        newsCount++;
                        document.getElementById('count').textContent = newsCount;
                    };

                    ws.onclose = () => {
                        document.getElementById('status').className = 'status disconnected';
                        document.getElementById('status').textContent = 'Disconnected';
                        ws = null;
                        clearInterval(uptimeInterval);
                    };

                    ws.onerror = (error) => {
                        console.error('WebSocket error:', error);
                    };
                }

                function disconnect() {
                    if (ws) {
                        ws.close();
                    }
                }

                function clearNews() {
                    document.getElementById('news').innerHTML = '';
                    newsCount = 0;
                    document.getElementById('count').textContent = '0';
                }

                function updateUptime() {
                    if (startTime) {
                        const seconds = Math.floor((Date.now() - startTime) / 1000);
                        document.getElementById('uptime').textContent = `${seconds}s`;
                    }
                }

                function displayNews(news) {
                    const container = document.getElementById('news');
                    const item = document.createElement('div');
                    item.className = `news-item ${news.category}`;

                    const time = new Date(news.published_at).toLocaleTimeString();

                    item.innerHTML = `
                        <div>
                            <span class="country">${news.country_iso2}</span>
                            <strong>${news.title}</strong>
                            <span class="confidence">${(news.confidence * 100).toFixed(0)}%</span>
                        </div>
                        <div class="time">${time} • ${news.category}</div>
                    `;

                    container.insertBefore(item, container.firstChild);

                    // Ограничиваем количество отображаемых новостей
                    while (container.children.length > 50) {
                        container.removeChild(container.lastChild);
                    }
                }

                // Автоматическое подключение при загрузке
                window.onload = () => {
                    connect();
                };
            </script>
        </body>
        </html>
        """
        return web.Response(text=html, content_type='text/html')

    async def websocket_handler(self, request):
        """WebSocket handler для стриминга новостей"""
        ws = web.WebSocketResponse()
        await ws.prepare(request)

        ws_ref = weakref.ref(ws)
        self._websockets.add(ws_ref)

        try:
            # Отправляем новости каждые 5 секунд
            async for _ in self.news_stream(ws):
                pass
        except Exception as e:
            print(f"WebSocket error: {e}")
        finally:
            self._websockets.discard(ws_ref)
            await ws.close()

        return ws

    async def news_stream(self, ws):
        """Генератор потока новостей"""
        try:
            while not ws.closed:
                # Генерируем новость
                news = self.generator.generate_news()

                # Отправляем клиенту
                await ws.send_json(news)

                # Логируем
                print(f"Sent news: {news['category']} - {news['country_iso2']} - {news['title'][:50]}...")

                # Ждем 5 секунд
                await asyncio.sleep(5)

                yield news
        except ConnectionResetError:
            print("Client disconnected")

    def run(self):
        """Запуск сервера"""
        print(f"Starting News Generator Server on port {self.port}")
        print(f"WebSocket endpoint: ws://localhost:{self.port}/ws")
        print(f"Test interface: http://localhost:{self.port}/test")
        web.run_app(self.app, port=self.port)


if __name__ == "__main__":
    import os

    port = int(os.environ.get("PORT", 8080))
    server = NewsStreamServer(port=port)
    server.run()