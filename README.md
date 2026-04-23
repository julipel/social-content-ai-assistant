# AI Social Content Assistant

AI-решение для генерации контента в соцсетях под бизнес-задачи.  
Проект можно использовать как портфолио-кейс, учебный MVP для защиты и основу коммерческой услуги для клиентов.

## Что решает
- ускоряет контент-планирование и подготовку постов;
- убирает творческий блок у команды;
- снижает стоимость контент-продакшена;
- стандартизирует tone of voice бренда;
- помогает малому бизнесу выпускать контент даже без штатного маркетолога.

## Для кого
- эксперты и личные бренды;
- салоны красоты и beauty-бизнес;
- кафе и рестораны;
- локальный бизнес услуг;
- агентства контент-маркетинга;
- онлайн-школы и образовательные проекты.

## Возможности
- генерация идей постов (`ideas`);
- написание черновиков (`draft`);
- подбор CTA (`cta`);
- подбор хештегов (`hashtags`);
- адаптация текста под платформы (`adapt`);
- работа с tone presets: `expert`, `friendly`, `premium`, `casual`, `sales-light`;
- безопасный режим "не выдумывай" с пометкой **требует проверки**.

Обязательные поля формы:
`niche`, `platform`, `goal`, `topic`, `format`, `tone`.

Платформенные правила:
- Instagram — короче и эмоциональнее;
- Telegram — глубже и разговорнее;
- VK — нейтральнее и прямее.

## Tech Stack
- OpenAI API
- Python
- CSV / Google Sheets
- Prompt Engineering
- n8n (optional)

## Структура проекта
```text
social-content-ai-assistant/
├── README.md
├── requirements.txt
├── .env.example
├── prompts/
├── knowledge/
├── docs/
├── examples/
├── prototype/
└── n8n/
```

## Быстрый старт
1. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
2. Создайте `.env` в корне проекта на основе `.env.example`:
   ```env
   OPENAI_API_KEY=your_real_key
   OPENAI_MODEL=gpt-4o-mini
   ```
3. Запустите прототип:
   ```bash
   python prototype/prompt_runner.py
   ```
4. Проверьте сохраненный результат в `prototype/sample_outputs.md`.

## Примеры
- Кейсы по нишам: `examples/beauty_example.md`, `examples/food_example.md`, `examples/services_example.md`.
- Демо-входы: `prototype/sample_inputs.json`.
- Тест-кейсы: `docs/test_cases.md`.

## Как масштабировать
1. Добавить Telegram-бота поверх текущих промптов и knowledge.
2. Вынести knowledge в Google Sheets как "контент-CMS".
3. Поддержать multi-user сценарий для агентств.
4. Добавить аналитику качества контента и performance scoring.
5. Подключить интеграции автопостинга.

Подробный план: `docs/roadmap.md`.

## Коммерческое применение
Проект можно упаковать как услугу внедрения за 2-5 дней:
- настройка под нишу клиента;
- кастомизация tone of voice;
- запуск через ChatGPT / Telegram / n8n / Google Sheets;
- обучение команды и контроль качества контента.

Документы для продаж и внедрения:
- `docs/business_value.md`
- `docs/use_cases.md`
- `docs/roi_model.md`
- `docs/client_pitch.md`
- `docs/pricing.md`
- `docs/deployment.md`
- `docs/freelance_offer.md`

## License
Проект распространяется по лицензии MIT. См. `LICENSE`.
