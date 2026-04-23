# n8n mini demo

## Цель демо
Показать, как AI Social Content Assistant можно встроить в автоматизацию без сложной инфраструктуры.

## Сценарий 1: Webhook flow
1. **Webhook** принимает JSON:
   - `niche`, `platform`, `goal`, `topic`, `format`, `tone`.
2. **Set / Function** нормализует поля (обрезка пробелов, `tone=friendly` если пусто).
3. **Google Sheets (Read Rows)** читает строки из таблиц knowledge:
   - topics,
   - hashtags,
   - cta,
   - hooks.
4. **Function** фильтрует строки по `niche/platform/goal/tone`.
5. **OpenAI** получает:
   - system prompt,
   - user payload,
   - собранный knowledge context.
6. **Google Docs или Google Sheets (Write)** сохраняет результат генерации.

## Сценарий 2: Telegram flow
1. **Telegram Trigger** получает сообщение (например JSON в тексте или формат "ключ: значение").
2. **Function** парсит поля: `niche`, `platform`, `goal`, `topic`, `format`, `tone`.
3. **Google Sheets (Read Rows)** берет релевантные знания.
4. **OpenAI** формирует ответ.
5. **Telegram (Send Message)** отправляет итог пользователю.
6. Опционально: **Google Sheets Append** логирует вход и ответ.

## Поля ввода
Обязательные:
- `niche`
- `platform`
- `goal`
- `topic`
- `format`
- `tone` (если пусто, ставим `friendly`)

## Как показать на защите
1. Отправить тестовый запрос (Webhook или Telegram).
2. Показать, как n8n тянет строки из Google Sheets.
3. Открыть node с запросом в OpenAI и продемонстрировать prompt.
4. Показать финальный результат в Telegram или Google Docs/Sheets.
5. Отдельно показать кейс с пометкой **требует проверки**.
