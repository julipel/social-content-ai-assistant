# Настройка Telegram-бота в n8n (Вариант B)

Готовый workflow: `n8n/telegram_bot_workflow.json`.
Реализует сценарий из `n8n/mini_demo_workflow.md`: **Telegram Trigger → Google Sheets → OpenAI → Telegram Reply**, без написания отдельного сервиса — всё собрано визуально в n8n.

## Схема workflow

```
Telegram Trigger
      │
Parse Message (Code)
      │
Is Command? (IF, /start или /help)
   │ true                │ false
   ▼                      ▼
Send Welcome        Has Required Fields? (IF)
Message                │ true              │ false
                        ▼                    ▼
                  Read Knowledge     Send Help Message
                  Base (HTTP
                  batchGet)
                     │
                  Build Knowledge Context (Code)
                     │
                  Call OpenAI (HTTP Request)
                     │
                  Format Reply (Code)
                     │            │
                  Send Telegram   Log to Google Sheets
                  Reply
```

`Parse Message`, `Build Knowledge Context` и `Format Reply` — это точное повторение логики `prototype/prompt_runner.py` (парсинг полей, `_safe_filter` с fallback, `rows_or_note`, системный промпт), перенесённое в Code-узлы n8n.

Бот различает три ситуации на входе:
- `/start` или `/help` → `Send Welcome Message` — дружелюбное приветствие с форматом сообщения и списком допустимых `format`/`tone`;
- сообщение без обязательных полей → `Send Help Message` — та же подсказка, но как реакция на ошибку;
- корректное сообщение → основной сценарий генерации контента.

`Read Knowledge Base` забирает все 4 листа (`content_topics`, `hashtags`, `cta_bank`, `hooks`) **одним** запросом через Google Sheets API `values:batchGet`, а не четырьмя отдельными узлами Google Sheets. Это сделано специально: у Google Sheets API квота по умолчанию — **60 read-запросов в минуту на пользователя**, и при 4 запросах на каждое сообщение боту она выжигается уже на 15 сообщениях в минуту (ошибка `429 RESOURCE_EXHAUSTED`). Один `batchGet` на сообщение снижает расход квоты в 4 раза.

## 1. Подготовка

### 1.1 Telegram-бот
1. Напишите [@BotFather](https://t.me/BotFather), выполните `/newbot`, получите токен.
2. В n8n создайте credential **Telegram API** → вставьте токен.
3. Настройте меню команд бота — в @BotFather выполните `/setcommands`, выберите бота и отправьте:
   ```text
   start - Как пользоваться ботом
   help - Формат сообщения и примеры
   ```
   После этого у пользователя появится кнопка "Меню" (значок `/` рядом с полем ввода) с этими подсказками. Сами команды `/start` и `/help` уже обрабатываются в workflow узлом `Is Command?` → `Send Welcome Message`.

### 1.2 OpenAI
1. Получите API-ключ на platform.openai.com.
2. В n8n создайте credential **OpenAi API** → вставьте ключ.

### 1.3 Google Sheets — knowledge base
Создайте одну Google-таблицу с листами, повторяющими файлы из `knowledge/`:

| Лист            | Колонки (первая строка = заголовки)                              | Источник |
|-----------------|--------------------------------------------------------------------|----------|
| `content_topics`| `niche, rubric, topic, platform, tone, goal, format_hint`         | `knowledge/content_topics.csv` |
| `hashtags`      | `niche, platform, category, hashtag`                               | `knowledge/hashtags.csv` |
| `cta_bank`      | `goal, tone, platform, cta`                                        | `knowledge/cta_bank.csv` |
| `hooks`         | `type, platform, tone, text`                                       | `knowledge/hooks.csv` |
| `logs`          | `timestamp, chatId, niche, platform, goal, topic, format, tone, result` | создать пустым, только заголовки |

Проще всего: импортировать каждый CSV из `knowledge/` в Google Sheets как отдельный лист (File → Import → Insert as new sheet).

В n8n создайте credential **Google Sheets OAuth2 API** и авторизуйте доступ к этой таблице.

## 2. Импорт workflow
1. В n8n: **Workflows → Import from File** → выберите `n8n/telegram_bot_workflow.json`.
2. В узле `Read Knowledge Base`:
   - выберите свой credential Google Sheets (тип **Google Sheets OAuth2 API**, используется здесь как generic-credential для HTTP-запроса);
   - в поле `URL` замените **только** сегмент `REPLACE_WITH_YOUR_GOOGLE_SHEET_ID` на ID вашей таблицы (это часть ссылки на таблицу между `/d/` и `/edit`, например `1AbCDefGhIjKLmnoPQRstuVWxyz`) — остальную часть URL (`.../values:batchGet?ranges=...`) не трогайте.
3. В узле `Log to Google Sheets`:
   - выберите свой credential Google Sheets;
   - в поле `Document` выберите вашу таблицу (замените тот же плейсхолдер);
   - проверьте, что `Sheet Name` = `logs`.
4. В узлах `Telegram Trigger`, `Send Welcome Message`, `Send Help Message` и `Send Telegram Reply` выберите ваш Telegram credential.
5. В узле `Call OpenAI` выберите ваш OpenAI credential. Модель по умолчанию берётся из переменной окружения `OPENAI_MODEL` (fallback `gpt-4o-mini`) — при необходимости замените на конкретное имя модели прямо в `jsonBody`.

> Названия узлов и типы полей могут немного отличаться в зависимости от версии n8n (особенно Google Sheets node) — если после импорта узел показывает предупреждение, откройте его и выберите нужный `Document`/`Sheet`/credential вручную.

## 3. Формат сообщения пользователю
Бот ожидает сообщение в формате:
```text
niche: services
platform: VK
goal: leads
topic: первая консультация
format: cta
tone: sales-light
```
Если обязательные поля (`niche`, `platform`, `goal`, `topic`) не заполнены — бот ответит подсказкой с примером формата (`Send Help Message`). Поля `format` и `tone` необязательны: при отсутствии/ошибке подставляются `draft` и `friendly` — как и в CLI-прототипе.

## 4. Тест
1. Активируйте workflow (переключатель **Active**).
2. Напишите боту сообщение в указанном формате.
3. Проверьте:
   - ответ пришёл в чат и оформлен под выбранный `format`;
   - в блоке "Проверка" видно, как учтены `platform`/`tone`;
   - в листе `logs` появилась новая строка с параметрами запроса и результатом.

## 5. Если снова видите ошибку 429 (Google Sheets quota)
Текущий workflow уже делает всего 1 read-запрос к Google Sheets на сообщение (см. `Read Knowledge Base`), но лимит в 60 запросов/мин на пользователя общий для всех ваших workflow и скриптов, использующих этот же Google-аккаунт/проект. Если квота всё равно исчерпывается (много тестов подряд, несколько ботов на одном аккаунте):
1. Подождите ~1 минуту — лимит скользящий и сбрасывается сам.
2. В узлах `Read Knowledge Base` и `Log to Google Sheets` включите **Settings → Retry On Fail** (2-3 попытки, задержка 5-10 сек) — сглаживает кратковременные всплески.
3. При постоянной многопользовательской нагрузке запросите увеличение квоты в Google Cloud Console → APIs & Services → Sheets API → Quotas (ссылка есть прямо в тексте ошибки 429).

## 6. Ошибка 404 "Requested entity was not found" от Google Sheets
Значит в узле `Read Knowledge Base` (или `Log to Google Sheets`) остался плейсхолдер `REPLACE_WITH_YOUR_GOOGLE_SHEET_ID` — Google Sheets API пытается найти таблицу с ID `REPLACE_WITH_YOUR_GOOGLE_SHEET_ID`, которой не существует. Откройте узел и вставьте реальный ID таблицы (см. шаг 2.2 выше).

## 7. Что дальше
- Мультитенантность: продублировать workflow под каждого клиента с отдельной таблицей knowledge base и своим ботом (см. `docs/telegram_bot_concept.md`).
- Автопостинг: следующий шаг из `docs/roadmap.md` (V6) — добавить узлы публикации после `Format Reply`.
