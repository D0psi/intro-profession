import importlib.util
import os
import re
from pathlib import Path
from secrets import token_hex

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from loginom import DEMO_MODE, LOGINOM_URL, LoginomError, check_user_id

template_dir = Path(__file__).resolve().with_name("templates")
default_templates = "templates" if template_dir.is_dir() else "."
app = Flask(__name__, template_folder=os.getenv("FLASK_TEMPLATE_FOLDER", default_templates))
app.secret_key = os.getenv("SECRET_KEY") or token_hex(32)
app.config.update(
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("SESSION_COOKIE_SECURE") == "1",
)

rules_path = Path(__file__).resolve().with_name("business-rules.py")
spec = importlib.util.spec_from_file_location("business_rules", rules_path)
rules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rules)


def show_page(status=200, **values):
    return render_template(
        "index.html",
        user_id=session.get("user_id"),
        demo_mode=DEMO_MODE,
        loginom_configured=bool(LOGINOM_URL),
        **values,
    ), status


def history_result(user_id):
    rows = rules.get_user_history(user_id)
    result = {
        "user_id": user_id,
        "products": rows,
        "prompt_text": None,
        "recommendation": None,
        "demo_mode": DEMO_MODE,
    }
    if rows:
        try:
            result["prompt_text"], result["recommendation"] = rules.ask_gigachat(
                user_id, rules.build_products_text(rows)
            )
        except Exception as exc:
            cause = exc
            while cause.__cause__ is not None:
                cause = cause.__cause__
            app.logger.warning(
                "Ошибка GigaChat (%s, причина: %s, HTTP: %s)",
                type(exc).__name__,
                type(cause).__name__,
                getattr(exc, "status_code", None),
            )
            result["recommendation_error"] = (
                "Рекомендация сейчас недоступна. История покупок загружена."
            )
    return result


@app.get("/")
def index():
    return show_page()


@app.post("/login")
def login():
    session.clear()
    user_id = request.form.get("user_id", "").strip()
    if not re.fullmatch(r"[0-9]{1,10}", user_id) or not 1 <= int(user_id) <= 2_147_483_647:
        return show_page(400, error="Введите положительное целое число в поле user_id.")

    user_id = int(user_id)
    try:
        exists = check_user_id(user_id)
    except LoginomError as exc:
        return show_page(502, error=str(exc))

    if not exists:
        return show_page(404, error=f"Клиент с user_id {user_id} не найден.")
    session["user_id"] = user_id
    return redirect(url_for("index"), code=303)


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"), code=303)


@app.post("/history")
def history():
    user_id = session.get("user_id")
    if user_id is None:
        return show_page(403, error="Сначала войдите по user_id.")

    try:
        result = history_result(user_id)
    except LoginomError as exc:
        return show_page(502, error=str(exc))

    del result["user_id"], result["demo_mode"]
    return show_page(history_loaded=True, **result)


@app.post("/api/history")
def api_history():
    user_id = session.get("user_id")
    if user_id is None:
        return jsonify(error="Сначала войдите по user_id."), 403

    try:
        return jsonify(history_result(user_id))
    except LoginomError as exc:
        return jsonify(error=str(exc)), 502


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
    )
