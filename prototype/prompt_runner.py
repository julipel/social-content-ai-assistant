from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI


ROOT_DIR = Path(__file__).resolve().parents[1]
PROMPTS_DIR = ROOT_DIR / "prompts"
KNOWLEDGE_DIR = ROOT_DIR / "knowledge"
OUTPUT_FILE = ROOT_DIR / "prototype" / "sample_outputs.md"

VALID_FORMATS = {"ideas", "draft", "hashtags", "cta", "adapt"}
VALID_TONES = {"expert", "friendly", "premium", "casual", "sales-light"}


def read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def load_knowledge() -> dict[str, pd.DataFrame]:
    return {
        "topics": pd.read_csv(KNOWLEDGE_DIR / "content_topics.csv"),
        "hashtags": pd.read_csv(KNOWLEDGE_DIR / "hashtags.csv"),
        "cta": pd.read_csv(KNOWLEDGE_DIR / "cta_bank.csv"),
        "hooks": pd.read_csv(KNOWLEDGE_DIR / "hooks.csv"),
    }


def ask_user_input() -> dict[str, str]:
    print("Введите параметры генерации.")
    niche = input("niche (beauty/food/services/education): ").strip()
    platform = input("platform (Instagram/Telegram/VK): ").strip()
    goal = input("goal (engagement/leads/sales/trust/awareness): ").strip()
    topic = input("topic: ").strip()
    output_format = input("format (ideas/draft/hashtags/cta/adapt): ").strip()
    tone = input("tone (expert/friendly/premium/casual/sales-light) [по умолчанию friendly]: ").strip()

    if not tone:
        tone = "friendly"

    if output_format not in VALID_FORMATS:
        print("Неизвестный format, используем draft.")
        output_format = "draft"

    if tone not in VALID_TONES:
        print("Неизвестный tone, используем friendly.")
        tone = "friendly"

    return {
        "niche": niche,
        "platform": platform,
        "goal": goal,
        "topic": topic,
        "format": output_format,
        "tone": tone,
    }


def _safe_filter(df: pd.DataFrame, **conditions: str) -> pd.DataFrame:
    filtered = df.copy()
    for column, value in conditions.items():
        if column in filtered.columns and value:
            filtered = filtered[filtered[column].astype(str).str.lower() == value.lower()]
    return filtered


def build_context(user_data: dict[str, str], data: dict[str, pd.DataFrame]) -> str:
    topics = _safe_filter(
        data["topics"],
        niche=user_data["niche"],
        platform=user_data["platform"],
        tone=user_data["tone"],
        goal=user_data["goal"],
    )
    hashtags = _safe_filter(
        data["hashtags"],
        niche=user_data["niche"],
        platform=user_data["platform"],
    )
    cta = _safe_filter(
        data["cta"],
        goal=user_data["goal"],
        tone=user_data["tone"],
        platform=user_data["platform"],
    )
    hooks = _safe_filter(
        data["hooks"],
        platform=user_data["platform"],
        tone=user_data["tone"],
    )

    # Если данных мало, мягко расширяем выбор, чтобы прототип не "пустовал".
    if topics.empty:
        topics = _safe_filter(data["topics"], niche=user_data["niche"])
    if hashtags.empty:
        hashtags = _safe_filter(data["hashtags"], niche=user_data["niche"])
    if cta.empty:
        cta = _safe_filter(data["cta"], goal=user_data["goal"])
    if hooks.empty:
        hooks = _safe_filter(data["hooks"], platform=user_data["platform"])

    def rows_or_note(df: pd.DataFrame, columns: list[str], max_rows: int = 5) -> list[dict]:
        if df.empty:
            return [{"note": "данные не найдены, используй общую экспертную логику"}]
        return df[columns].head(max_rows).to_dict(orient="records")

    context_payload = {
        "topics": rows_or_note(
            topics,
            ["niche", "rubric", "topic", "platform", "tone", "goal", "format_hint"],
        ),
        "hashtags": rows_or_note(
            hashtags,
            ["niche", "platform", "category", "hashtag"],
            max_rows=12,
        ),
        "cta": rows_or_note(cta, ["goal", "tone", "platform", "cta"]),
        "hooks": rows_or_note(hooks, ["type", "platform", "tone", "text"]),
    }
    return json.dumps(context_payload, ensure_ascii=False, indent=2)


def build_user_message(user_data: dict[str, str], knowledge_context: str) -> str:
    return (
        "Сформируй результат строго по параметрам.\n\n"
        f"niche: {user_data['niche']}\n"
        f"platform: {user_data['platform']}\n"
        f"goal: {user_data['goal']}\n"
        f"topic: {user_data['topic']}\n"
        f"format: {user_data['format']}\n"
        f"tone: {user_data['tone']}\n\n"
        "Используй эти данные knowledge base:\n"
        f"{knowledge_context}\n\n"
        "Следуй правилам 'не выдумывай'. Если нужны внешние подтверждения, явно пиши 'требует проверки'."
    )


def save_output(user_data: dict[str, str], model_name: str, result_text: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    block = (
        f"\n## Запуск {timestamp}\n"
        f"- model: {model_name}\n"
        f"- niche: {user_data['niche']}\n"
        f"- platform: {user_data['platform']}\n"
        f"- goal: {user_data['goal']}\n"
        f"- topic: {user_data['topic']}\n"
        f"- format: {user_data['format']}\n"
        f"- tone: {user_data['tone']}\n\n"
        f"{result_text}\n"
    )
    if not OUTPUT_FILE.exists():
        OUTPUT_FILE.write_text("# Примеры результатов prototype\n", encoding="utf-8")
    with OUTPUT_FILE.open("a", encoding="utf-8") as file:
        file.write(block)


def main() -> None:
    load_dotenv(ROOT_DIR / ".env")
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("OPENAI_API_KEY не найден. Создайте .env на основе .env.example.")
        return

    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    system_prompt = read_text_file(PROMPTS_DIR / "system_prompt.md")
    knowledge = load_knowledge()
    user_data = ask_user_input()
    knowledge_context = build_context(user_data, knowledge)
    user_message = build_user_message(user_data, knowledge_context)

    client = OpenAI(api_key=api_key)
    response = client.chat.completions.create(
        model=model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        temperature=0.7,
    )

    result_text = response.choices[0].message.content or ""
    print("\n=== Результат ===\n")
    print(result_text)
    save_output(user_data, model_name, result_text)
    print(f"\nРезультат сохранен в: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
