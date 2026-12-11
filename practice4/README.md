# Практическая работа 4 — аналитический веб-сервис Instacart

Flask проверяет идентификатор клиента через `CheckUserId` и хранит его в сессии. По кнопке «Запустить анализ» приложение вызывает `GetUserHistory`, показывает до десяти частых покупок и передаёт их в GigaChat. Маршрут `POST /api/history` возвращает тот же результат в JSON для текущей сессии.

## Запуск на компьютере

Из корня репозитория откройте папку `practice4`. На Windows её содержимое можно скопировать в `C:\webapp`, как в задании. Нужен Python 3.11 или новее.

```bash
cd practice4
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

В PowerShell вместо `source` и `cp` можно выполнить `& .\.venv\Scripts\Activate.ps1` и `Copy-Item .env.example .env`.

1. В `.env.example` уже указан адрес опубликованного сервиса. Скопируйте его в `.env` по команде выше. Для проверки на локальной учебной базе установите `INSTACART_DEMO=1`.
2. Выполните `python app.py` и откройте [http://127.0.0.1:8000](http://127.0.0.1:8000).
3. Проверьте, что истории клиентов `1` и `2` различаются, а вход для `999999` отклоняется. В демо-режиме клиент `3` показывает состояние пустой истории.

Для запроса рекомендации укажите `GIGA_KEY` и оставьте `INSTACART_DEMO=0`. История покупок доступна сразу после подключения к Loginom. Для проверки из Python используйте [ноутбук rest_api_demo.ipynb](rest_api_demo.ipynb). Для открытия в Jupyter или VS Code установите `ipykernel` в то же окружение.

## Сервис Loginom

Оба метода опубликованы и доступны по адресу пакета `https://edu.loginom.dev/lgi/rest/instacart_ws_popov`. [Схемы запросов и ответов](https://edu.loginom.dev/lgi/rest/instacart_ws_popov/help)

| Метод | Вход | Строки в `DataSet.Rows` |
| --- | --- | --- |
| `CheckUserId` | `Variables.user_id`, целое | Одна строка с `user_id` или пустой список |
| `GetUserHistory` | `Variables.user_id`, целое | До 10 строк с `product_name`, `aisle`, `department`, `department_rus`, `order_count` |

Рабочий пакет лежит в `/ICT05/instacart_ws_popov.lgp` на [учебном сервере Loginom](https://edu.loginom.dev/app/). Подключение использует путь `../datasets/instacart_db.sqlite`. В подмодели истории SQL сортирует товары по частоте, а узел «Первые 10» ограничивает число строк.

Файл [instacart_ws_popov.lgp](loginom/instacart_ws_popov.lgp) в репозитории — исходная заготовка. В рабочем пакете два SQL-узла перенастроены и пересохранены на сервере. При восстановлении из заготовки выберите в каждом узле режим «SQL запрос» и вставьте [GetUserHistory.sql](loginom/GetUserHistory.sql) и [CheckUserId.sql](loginom/CheckUserId.sql).

Запрос для браузерного приложения и ноутбука одинаковый.

```json
{"Variables": {"user_id": 1}}
```

## Публикация в Amvera

[Открыть развёрнутое приложение Instacart](https://instacart-popov-d0psi.msk1.amvera.tech/)

Загрузите в корень проекта Amvera содержимое папки `practice4` с [amvera.yml](amvera.yml). Для запуска нужны `app.py`, `business-rules.py`, `loginom.py`, `requirements.txt`, `russian_trusted_root_ca.pem` и папка `templates`. Папка `loginom` нужна для проверки на учебной SQLite-базе, а для рабочего режима полная база находится на стороне Loginom.

При загрузке отдельных файлов через интерфейс Amvera можно положить `templates/index.html` в корень репозитория как `index.html`. Flask найдёт шаблон в корне, если папки `templates` нет.

Укажите в «Переменных и секретах» значения `LOGINOM_URL`, `HOST=0.0.0.0`, `INSTACART_DEMO=0` и `SESSION_COOKIE_SECURE=1`. Для рекомендаций добавьте `GIGA_KEY` как секрет. Чтобы сессии сохранялись после перезапуска, задайте случайный `SECRET_KEY` как секрет. Ключ можно сгенерировать командой `python -c "import secrets; print(secrets.token_hex(32))"`. Сам файл `.env` держите локально.

В конфигурации укажите скрипт `app.py`, порт 8000 и путь постоянного хранилища `/data`. Клиент GigaChat добавляет корневой сертификат Минцифры из репозитория в свой TLS-контекст. Можно указать собственный набор доверенных сертификатов в `GIGACHAT_CA_BUNDLE_FILE`. [Источник сертификата](https://gu-st.ru/content/lending/russian_trusted_root_ca_pem.crt) · [Документация GigaChat](https://developers.sber.ru/docs/ru/gigachat/certificates)

После сборки и запуска добавьте внешний домен в разделе «Домены». Откройте его и проверьте вход, историю и рекомендацию. В задании указана проверка **17 декабря 2026 года**.

## Прогон проверок

Живой `CheckUserId` вернул одну строку для `1` и пустой список для `999999`. Живой `GetUserHistory` вернул по 10 строк для клиентов `1` и `2` с разными товарами на первом месте. Приложение в Amvera загрузило оба списка через опубликованный REST API, а для `999999` отклонило вход. Для клиента `2` облачное приложение получило ответ от GigaChat и предложило орехи, сухофрукты и другие вкусы греческого йогурта.
