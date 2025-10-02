# 🌍 News Generator Mock Server

Сервер-заглушка для генерации случайных новостей и тестирования глобуса с лампочками.

## 🚀 Быстрый старт

### Локальный запуск

```bash
# Клонируйте файлы в папку
mkdir news-generator && cd news-generator

# Создайте виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установите зависимости
pip install -r requirements.txt

# Запустите сервер
python news_generator.py
```

Сервер запустится на `http://localhost:8080`

## 📦 Деплой на Railway

### Способ 1: Через GitHub (рекомендуется)

1. **Создайте репозиторий на GitHub**
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/news-generator.git
   git push -u origin main
   ```

2. **Деплой на Railway**
   - Зайдите на [railway.app](https://railway.app)
   - Нажмите "New Project"
   - Выберите "Deploy from GitHub repo"
   - Выберите ваш репозиторий
   - Railway автоматически обнаружит Dockerfile и запустит деплой

### Способ 2: Через Railway CLI

1. **Установите Railway CLI**
   ```bash
   npm install -g @railway/cli
   # или
   brew install railway  # Mac
   ```

2. **Залогиньтесь**
   ```bash
   railway login
   ```

3. **Создайте проект и задеплойте**
   ```bash
   railway init
   railway up
   ```

### Способ 3: Прямой деплой через Dashboard

1. Зайдите на [railway.app](https://railway.app)
2. Создайте новый проект
3. Выберите "Empty Project"
4. В настройках проекта добавьте сервис
5. Загрузите файлы через UI или подключите GitHub

## 🔗 Подключение к серверу

После деплоя Railway предоставит URL вида:
```
https://your-app-name.up.railway.app
```

### Endpoints:

- **WebSocket**: `wss://your-app-name.up.railway.app/ws`
- **Тестовая страница**: `https://your-app-name.up.railway.app/test`
- **Health check**: `https://your-app-name.up.railway.app/health`
- **Информация**: `https://your-app-name.up.railway.app/`

## 💻 Примеры подключения для инженера

### JavaScript/Browser
```javascript
const ws = new WebSocket('wss://your-app-name.up.railway.app/ws');

ws.onmessage = (event) => {
    const news = JSON.parse(event.data);
    console.log('Новость:', news);
    // Управление лампочками
    controlLights(news.country_iso2, news.category, news.confidence);
};
```

### Python
```python
import websocket
import json

def on_message(ws, message):
    news = json.loads(message)
    print(f"Страна: {news['country_iso2']}, Категория: {news['category']}")
    # Здесь код управления железом

ws = websocket.WebSocketApp("wss://your-app-name.up.railway.app/ws",
                            on_message=on_message)
ws.run_forever()
```

### Arduino/ESP32
```cpp
#include <WebSocketsClient.h>
#include <ArduinoJson.h>

WebSocketsClient webSocket;

void setup() {
    webSocket.begin("your-app-name.up.railway.app", 443, "/ws", "wss");
    webSocket.onEvent(webSocketEvent);
}

void webSocketEvent(WStype_t type, uint8_t * payload, size_t length) {
    if(type == WStype_TEXT) {
        StaticJsonDocument<512> doc;
        deserializeJson(doc, payload);
        
        const char* country = doc["country_iso2"];
        const char* category = doc["category"];
        float confidence = doc["confidence"];
        
        // Управление лампочками
        setCountryLight(country, category, confidence);
    }
}
```

### Node.js
```javascript
const WebSocket = require('ws');

const ws = new WebSocket('wss://your-app-name.up.railway.app/ws');

ws.on('message', (data) => {
    const news = JSON.parse(data);
    console.log(`${news.country_iso2}: ${news.title}`);
    
    // Интеграция с GPIO для Raspberry Pi
    // gpio.write(countryToPin[news.country_iso2], true);
});
```

## 📊 Формат данных

Каждая новость приходит в формате:
```json
{
    "id": "uuid-string",
    "title": "Заголовок новости",
    "country_iso2": "US",
    "category": "conflict",
    "confidence": 0.85,
    "published_at": "2025-10-01T12:34:56Z"
}
```

### Категории:
- `conflict` - конфликты, войны, протесты
- `disaster` - природные катастрофы
- `politics` - политические события
- `economy` - экономические новости
- `health` - здравоохранение, эпидемии
- `culture` - культура, спорт
- `other` - прочее

### Коды стран:
ISO 3166-1 alpha-2 (двухбуквенные коды)
- US - США
- CN - Китай
- RU - Россия
- GB - Великобритания
- FR - Франция
- DE - Германия
- И другие...

## 🛠️ Настройка

### Переменные окружения

Railway автоматически устанавливает `PORT`. Дополнительные переменные не требуются.

### Изменение частоты генерации

В файле `news_generator.py`, строка ~210:
```python
await asyncio.sleep(5)  # Изменить на нужное количество секунд
```

### Добавление стран

Отредактируйте список `COUNTRIES` в начале файла.

### Настройка категорий и шаблонов

Измените словарь `NEWS_TEMPLATES` для своих шаблонов новостей.

## 📈 Мониторинг

Railway предоставляет:
- Логи в реальном времени
- Метрики использования
- Автоматический рестарт при падении

## 🔧 Troubleshooting

### WebSocket не подключается
- Проверьте, что используете `wss://` для HTTPS
- Убедитесь, что сервер запущен (проверьте /health)

### Нет новостей
- Проверьте логи в Railway Dashboard
- Откройте тестовую страницу /test

### Ошибка деплоя
- Убедитесь, что все файлы загружены
- Проверьте логи сборки в Railway

## 📝 Следующие шаги

После тестирования с заглушкой:

1. **Замените генератор на реальное API**
   - Подключите MediaStack или другой источник
   - Добавьте фильтрацию и обработку LLM

2. **Добавьте персистентность**
   - База данных для истории
   - Кеширование новостей

3. **Расширьте протокол**
   - Добавьте управляющие команды
   - Реализуйте двустороннюю связь

4. **Масштабирование**
   - Redis для pub/sub
   - Несколько инстансов

## 💡 Полезные команды

```bash
# Тест WebSocket локально
npm install -g wscat
wscat -c ws://localhost:8080/ws

# Мониторинг Railway
railway logs

# Статус деплоя
railway status

# Переменные окружения
railway variables
```

## 📞 Поддержка

Если есть вопросы по интеграции с железом - пишите!

---

**Готово к тестированию вашего глобуса! 🌍✨**