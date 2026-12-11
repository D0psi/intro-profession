"""История покупок, подготовка промпта и рекомендация."""

import os
import ssl
from pathlib import Path

import certifi

from loginom import DEMO_MODE, LoginomError, fetch_rows

GIGA_KEY = os.getenv("GIGA_KEY", "").strip()
SYSTEM_PROMPT = (
    "Ты помощник покупателя в продуктовом онлайн-магазине. "
    "Пиши по-русски, обращайся на «вы», уложись в 5–6 предложений. "
    "Опирайся на переданный список покупок. "
    "Чётко отделяй наблюдения по истории от идей, что можно попробовать. "
    "Не делай выводов о здоровье, доходе и составе семьи клиента."
)


def get_user_history(user_id: int) -> list[dict]:
    rows = fetch_rows("GetUserHistory", user_id)
    required_fields = {"product_name", "aisle", "department", "department_rus", "order_count"}
    if len(rows) > 10 or any(not required_fields.issubset(row) for row in rows):
        raise LoginomError("Loginom вернул данные в неожиданном формате.")
    return rows


def build_products_text(rows: list[dict]) -> str:
    lines = []
    for number, row in enumerate(rows, start=1):
        lines.append(
            f"{number}. {row['product_name']} — отдел: {row['department_rus']}, "
            f"категория: {row['aisle']}, заказов: {row['order_count']}"
        )
    return "\n".join(lines)


def ask_gigachat(user_id: int, products_text: str) -> tuple[str, str]:
    user_prompt = (
        f"Чаще всего клиент {user_id} покупает следующие товары:\n\n"
        f"{products_text}\n\n"
        "Назовите одну закономерность со ссылкой на конкретные товары "
        "и предложите 1–2 подходящих дополнения к следующей корзине."
    )
    if DEMO_MODE:
        return user_prompt, (
            "Начните следующий заказ с проверки запасов товаров из первых строк списка. "
            "Если хотите попробовать что-то новое, добавьте один продукт из того же отдела."
        )

    if not GIGA_KEY:
        raise RuntimeError("Укажите ключ GigaChat в переменной GIGA_KEY.")

    from langchain_core.messages import HumanMessage, SystemMessage
    from langchain_gigachat.chat_models import GigaChat

    ca_bundle_file = os.getenv("GIGACHAT_CA_BUNDLE_FILE") or None
    ssl_context = None
    if ca_bundle_file is None:
        ssl_context = ssl.create_default_context(cafile=certifi.where())
        ssl_context.load_verify_locations(Path(__file__).with_name("russian_trusted_root_ca.pem"))

    llm = GigaChat(
        credentials=GIGA_KEY,
        model="GigaChat-2",
        scope=os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS"),
        ca_bundle_file=ca_bundle_file,
        ssl_context=ssl_context,
        verify_ssl_certs=True,
        temperature=0.3,
        max_tokens=500,
        timeout=30,
    )
    message = llm.invoke([SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=user_prompt)])
    answer = message.content
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("GigaChat вернул пустой или нетекстовый ответ.")
    return user_prompt, answer.strip()
