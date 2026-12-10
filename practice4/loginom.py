"""Доступ к двум методам Loginom и локальным учебным данным."""

import os
import sqlite3
from contextlib import closing
from pathlib import Path

import requests
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

LOGINOM_URL = os.getenv("LOGINOM_URL", "").rstrip("/")
DEMO_MODE = os.getenv("INSTACART_DEMO") == "1"
SQL_DIR = BASE_DIR / "loginom"


class LoginomError(Exception):
    pass


def fetch_rows(method: str, user_id: int) -> list[dict]:
    if DEMO_MODE:
        with closing(sqlite3.connect(":memory:")) as db:
            db.row_factory = sqlite3.Row
            db.executescript((SQL_DIR / "demo_data.sql").read_text(encoding="utf-8"))
            query = (SQL_DIR / f"{method}.sql").read_text(encoding="utf-8")
            return [dict(row) for row in db.execute(query, {"user_id": user_id})]

    if not LOGINOM_URL:
        raise LoginomError("Укажите адрес пакета Loginom в переменной LOGINOM_URL.")

    try:
        response = requests.post(
            f"{LOGINOM_URL}/{method}",
            json={"Variables": {"user_id": user_id}},
            timeout=30,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        raise LoginomError("Loginom не ответил на запрос. Попробуйте позже.") from exc

    try:
        rows = response.json()["DataSet"]["Rows"]
        if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
            raise TypeError("Ожидался список строк Loginom")
    except (ValueError, KeyError, TypeError) as exc:
        raise LoginomError("Loginom вернул данные в неожиданном формате.") from exc

    return rows


def check_user_id(user_id: int) -> bool:
    rows = fetch_rows("CheckUserId", user_id)
    if not rows:
        return False

    if len(rows) != 1 or rows[0].get("user_id") != user_id:
        raise LoginomError("Loginom вернул неожиданный результат проверки клиента.")
    return True
