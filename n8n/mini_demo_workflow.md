# n8n Mini Demo Workflow

## Вариант A: Webhook -> OpenAI -> Google Docs/Sheets

### Узлы
1. **Webhook**
2. **Set / Parse fields**
3. **Google Sheets (Read Rows)**
4. **Function: Build knowledge context**
5. **OpenAI Chat**
6. **Google Docs или Google Sheets (Write result)**

### Входные поля
- `niche`
- `platform`
- `goal`
- `topic`
- `format`
- `tone` (если пусто -> `friendly`)

### Как искать данные в таблице
- Из листа `content_topics` фильтр: `niche`, `platform`, `goal`, `tone`.
- Из листа `hashtags` фильтр: `niche`, `platform`.
- Из листа `cta_bank` фильтр: `goal`, `platform`, `tone`.
- Из листа `hooks` фильтр: `platform`, `tone`.

### Формирование knowledge context
В узле Function собрать JSON:
```json
{
  "topics": [],
  "hashtags": [],
  "cta": [],
  "hooks": []
}
```
Если блок пустой, добавить запись `{"note": "данные не найдены, используй общую логику"}`.

### Что уходит на выход
- Сгенерированный текст по `format`.
- Метаданные запроса (дата, `niche`, `platform`, `goal`, `tone`).

### Что показать на демо
- HTTP-запрос в Webhook с полями формы.
- Фильтрацию строк в Google Sheets.
- Готовый ответ в Google Docs или новой строке Google Sheets.

---

## Вариант B: Telegram Trigger -> OpenAI -> Telegram Reply

### Узлы
1. **Telegram Trigger**
2. **Function: Parse message**
3. **Google Sheets (Read Rows)**
4. **Function: Build knowledge context**
5. **OpenAI Chat**
6. **Telegram (Send Message)**
7. *(опционально)* **Google Sheets Append (logging)**

### Входные поля
Пользователь присылает сообщение в формате:
```text
niche: services
platform: VK
goal: leads
topic: первая консультация
format: cta
tone: sales-light
```

### Как искать данные в таблице
Те же фильтры, что в варианте A:
- topics: `niche/platform/goal/tone`
- hashtags: `niche/platform`
- cta: `goal/platform/tone`
- hooks: `platform/tone`

### Формирование knowledge context
Собрать компактный JSON из найденных строк и передать вместе с system prompt в OpenAI.
В промпте явно указать правило: при спорных фактах использовать пометку **требует проверки**.

### Что уходит на выход
- Сообщение с результатом в Telegram.
- (Опционально) строка в Google Sheets с запросом и ответом для отчетности.

### Что показать на демо
- Отправку команды в Telegram.
- Автоматический ответ с адаптацией под платформу.
- Логирование результата в таблицу (если включено).

### Реализация
Готовый импортируемый workflow — `n8n/telegram_bot_workflow.json`, инструкция по настройке — `n8n/telegram_bot_setup.md`.
