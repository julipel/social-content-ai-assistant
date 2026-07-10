# Настройка и запуск Telegram-бота в n8n (Вариант B)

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

`Parse Message`, `Build Knowledge Context` и `Format Reply` — точное повторение логики `prototype/prompt_runner.py` (парсинг полей, `_safe_filter` с fallback, `rows_or_note`, системный промпт), перенесённое в Code-узлы n8n.

Бот различает три ситуации на входе:
- `/start` или `/help` → `Send Welcome Message` — дружелюбное приветствие с форматом сообщения и списком допустимых `format`/`tone`;
- сообщение без обязательных полей → `Send Help Message` — та же подсказка, но как реакция на ошибку;
- корректное сообщение → основной сценарий генерации контента.

`Read Knowledge Base` забирает все 4 листа (`content_topics`, `hashtags`, `cta_bank`, `hooks`) **одним** запросом через Google Sheets API `values:batchGet`, а не четырьмя отдельными узлами Google Sheets — экономит квоту `Read requests per minute per user` (по умолчанию 60/мин).

---

## 1. Подготовка

### 1.1 Telegram-бот
1. Напишите [@BotFather](https://t.me/BotFather), выполните `/newbot`, получите токен.
2. В n8n создайте credential **Telegram API** → вставьте токен.
3. Настройте меню команд бота — в @BotFather выполните `/setcommands`, выберите бота и отправьте:
   ```text
   start - Как пользоваться ботом
   help - Формат сообщения и примеры
   ```
   У пользователя появится кнопка "Меню" (значок `/` рядом с полем ввода) с этими подсказками. Сами команды `/start` и `/help` уже обрабатываются в workflow узлом `Is Command?` → `Send Welcome Message`.

### 1.2 OpenAI
1. Получите API-ключ на platform.openai.com.
2. В n8n создайте credential **OpenAi API** → вставьте ключ.

### 1.3 Google Sheets — knowledge base
Создайте одну Google-таблицу с листами, повторяющими файлы из `knowledge/`. **Названия листов должны совпадать один в один** (с точностью до регистра и пробелов) с тем, что прописано в workflow:

| Лист            | Колонки (первая строка = заголовки)                              | Источник |
|-----------------|--------------------------------------------------------------------|----------|
| `content_topics`| `niche, rubric, topic, platform, tone, goal, format_hint`         | `knowledge/content_topics.csv` |
| `hashtags`      | `niche, platform, category, hashtag`                               | `knowledge/hashtags.csv` |
| `cta_bank`      | `goal, tone, platform, cta`                                        | `knowledge/cta_bank.csv` |
| `hooks`         | `type, platform, tone, text`                                       | `knowledge/hooks.csv` |
| `logs`          | `timestamp, chatId, niche, platform, goal, topic, format, tone, result` | создать пустым, только заголовки |

Проще всего: импортировать каждый CSV из `knowledge/` в Google Sheets как отдельный лист (File → Import → Insert as new sheet) и переименовать лист под точное имя из таблицы выше.

В n8n создайте credential **Google Sheets OAuth2 API** и авторизуйте доступ к этой таблице.

Найдите **ID таблицы** — это часть ссылки на неё между `/d/` и `/edit`:
`https://docs.google.com/spreadsheets/d/`**`1AbCDefGhIjKLmnoPQRstuVWxyz`**`/edit`

---

## 2. Импорт и настройка workflow
1. В n8n: **Workflows → Import from File** → выберите `n8n/telegram_bot_workflow.json`.
2. В узле **`Read Knowledge Base`**:
   - выберите свой credential Google Sheets (тип **Google Sheets OAuth2 API**, здесь он используется как generic-credential для HTTP-запроса);
   - в поле `URL` замените **только** сегмент `REPLACE_WITH_YOUR_GOOGLE_SHEET_ID` на ID вашей таблицы; остальную часть URL (`.../values:batchGet?ranges=...`) не трогайте;
   - `Send Query Parameters` должен быть выключен — вся query-строка уже зашита в URL.
3. В узле **`Log to Google Sheets`**:
   - выберите свой credential Google Sheets;
   - в поле `Document` выберите вашу таблицу (или вставьте тот же ID);
   - проверьте, что `Sheet Name` = `logs`.
4. В узлах `Telegram Trigger`, `Send Welcome Message`, `Send Help Message`, `Send Telegram Reply` выберите ваш Telegram credential.
5. В узле `Call OpenAI` выберите ваш OpenAI credential. Модель по умолчанию берётся из переменной окружения `OPENAI_MODEL` (fallback `gpt-4o-mini`) — при необходимости замените на конкретное имя модели прямо в `jsonBody`.

> Названия узлов и типы полей могут немного отличаться в зависимости от версии n8n — если после импорта узел показывает предупреждение, откройте его и выберите нужный `Document`/`Sheet`/credential вручную.

---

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
Обязательные поля: `niche`, `platform`, `goal`, `topic` — без них бот ответит подсказкой (`Send Help Message`). Поля `format` и `tone` необязательны: при отсутствии/ошибке подставляются `draft` и `friendly` — как и в CLI-прототипе.

---

## 4. Запуск и тест
1. Активируйте workflow (переключатель **Active** в правом верхнем углу).
2. Напишите боту `/start` — должно прийти приветствие с примером формата.
3. Отправьте сообщение в формате из раздела 3.
4. Проверьте:
   - ответ пришёл в чат и оформлен под выбранный `format`;
   - в блоке "Проверка" видно, как учтены `platform`/`tone`;
   - в листе `logs` появилась новая строка с параметрами запроса и результатом.
5. Если что-то пошло не так — см. раздел 5 ниже. В n8n откройте **Executions** и посмотрите, на каком узле упало выполнение и с каким сообщением об ошибке.

---

## 5. Частые ошибки

### 429 `RESOURCE_EXHAUSTED` (Google Sheets quota)
Лимит Google Sheets API — 60 read-запросов в минуту на пользователя, общий для всех ваших workflow/скриптов на этом Google-аккаунте.
1. Подождите ~1 минуту — лимит скользящий и сбрасывается сам.
2. В узлах `Read Knowledge Base` и `Log to Google Sheets` включите **Settings → Retry On Fail** (2-3 попытки, задержка 5-10 сек).
3. При постоянной многопользовательской нагрузке запросите увеличение квоты: Google Cloud Console → APIs & Services → Sheets API → Quotas.

### 404 `Requested entity was not found`
В узле `Read Knowledge Base` или `Log to Google Sheets` остался плейсхолдер `REPLACE_WITH_YOUR_GOOGLE_SHEET_ID` (или вставлен неверный ID) — Google Sheets не может найти такую таблицу. Вставьте реальный ID (раздел 1.3 / 2.2).

### 400 `Unable to parse range: <имя листа>`
Две возможные причины:
- в URL узла `Read Knowledge Base` включены `Query Parameters` вместе с зашитой в URL query-строкой — из-за этого до Google доходит только один `ranges` вместо четырёх. Отключите `Send Query Parameters` (раздел 2.2);
- имя листа в Google-таблице не совпадает буквально с тем, что в URL (`content_topics`, `hashtags`, `cta_bank`, `hooks`) — проверьте точное написание вкладок (регистр, пробелы, опечатки).

### `Sheet with ID logs not found` (или другое имя листа) от `Log to Google Sheets`
Формулировка n8n вводит в заблуждение — слово "ID" в тексте ошибки появляется даже когда используется поиск по имени. Обычно причина одна из двух:
1. Поле **Sheet** узла настроено в режиме `By ID` вместо `By Name`/`From list`, и в него введено текстовое имя `logs` вместо числового ID листа. Откройте поле Sheet → переключите на **From list** и выберите `logs` из выпадающего списка (самый надёжный способ), либо на **By Name** и впишите `logs` вручную.
2. Поле **Document** указывает не на ту таблицу, где реально создана вкладка `logs` (например, открыта другая копия таблицы). Сверьте ID в Document с ID таблицы, где вы создавали листы.

### Бот молчит / не отвечает
- workflow не активирован (переключатель **Active**);
- у Telegram credential не тот токен или бот заблокирован пользователем;
- проверьте вкладку **Executions** в n8n — если выполнения вообще не появляются, значит не сработал webhook Telegram Trigger (переактивируйте workflow, чтобы n8n перерегистрировал webhook в Telegram).

---

## 6. Что дальше
- Мультитенантность: продублировать workflow под каждого клиента с отдельной таблицей knowledge base и своим ботом (см. `docs/telegram_bot_concept.md`).
- Автопостинг: следующий шаг из `docs/roadmap.md` (V6) — добавить узлы публикации после `Format Reply`.
