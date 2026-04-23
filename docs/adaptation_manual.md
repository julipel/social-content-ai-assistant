# Manual по адаптации проекта

## Как добавить новую нишу
1. Добавьте строки в `knowledge/content_topics.csv` с нужным `niche`.
2. Добавьте хештеги в `knowledge/hashtags.csv` для нужных платформ.
3. Проверьте, что есть CTA для целей этой ниши в `knowledge/cta_bank.csv`.
4. Добавьте релевантные хуки в `knowledge/hooks.csv`.
5. Обновите `knowledge/niches_guide.md` с особенностями контента новой ниши.

## Как добавить новую платформу
1. Добавьте правила в `prompts/platform_rules.md`.
2. Добавьте данные новой платформы в каждый CSV (`content_topics`, `hashtags`, `cta_bank`, `hooks`).
3. Обновите `docs/user_guide.md`, чтобы пользователь видел новый вариант `platform`.
4. Протестируйте `format` = `adapt` на новой платформе.

## Как добавить новый tone
1. Добавьте preset в `prompts/tone_presets.md`.
2. Убедитесь, что новый `tone` встречается в CSV (минимум 2-3 записи в `content_topics`, `cta_bank`, `hooks`).
3. Обновите примеры в `examples/`.
4. Протестируйте, что `prompt_runner.py` принимает новый `tone` без ошибок.

## Как обновлять CSV корректно
- Не меняйте названия колонок:
  - `content_topics.csv`: `niche,rubric,topic,platform,tone,goal,format_hint`
  - `hashtags.csv`: `niche,platform,category,hashtag`
  - `cta_bank.csv`: `goal,tone,platform,cta`
  - `hooks.csv`: `type,platform,tone,text`
- Используйте единые значения `platform` и `tone` по всем файлам.
- Для новых данных сразу проверяйте фильтрацию по `niche/platform/goal/tone`.

## Как тестировать качество после изменений
1. Прогоните 5 форматов: `ideas`, `draft`, `hashtags`, `cta`, `adapt`.
2. Проверьте все платформы: `Instagram`, `Telegram`, `VK`.
3. Проверьте минимум 3 тона: `friendly`, `expert`, `sales-light`.
4. Убедитесь, что при спорных фактах есть метка **требует проверки**.
5. Сравните ответы с `docs/test_cases.md`.
