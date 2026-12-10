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

1. Для запуска на учебных данных установите `INSTACART_DEMO=1` в `.env`.
2. Выполните `python app.py` и откройте [http://127.0.0.1:8000](http://127.0.0.1:8000).
3. Проверьте два разных списка для клиентов `1` и `2`, пустую историю для `3` и отказ во входе для `999999`.

Для запуска с внешними сервисами установите `INSTACART_DEMO=0`, укажите `LOGINOM_URL` и `GIGA_KEY`. Для учебных проверок из Python используйте [ноутбук rest_api_demo.ipynb](rest_api_demo.ipynb). Для открытия в Jupyter или VS Code установите `ipykernel` в то же окружение.

## Настройка публикации в Loginom

[Пакет instacart_ws_popov.lgp](loginom/instacart_ws_popov.lgp) собран на основе учебного пакета. В нём сохранён модуль «Датасет» и добавлен модуль «Методы Instacart» с двумя подмоделями. На учебном сервере ещё предстоит проверить открытие пакета и настроить публикацию.

| Метод | Вход | Строки в `DataSet.Rows` |
| --- | --- | --- |
| `CheckUserId` | `Variables.user_id`, целое | Одна строка с `user_id` или пустой список |
| `GetUserHistory` | `Variables.user_id`, целое | До 10 строк с `product_name`, `aisle`, `department`, `department_rus`, `order_count` |

1. Загрузите пакет на [учебный сервер Loginom](https://edu.loginom.dev/app/) и откройте его. В модуле «Датасет» укажите в подключении `Instacart` путь к `instacart_db.sqlite` из общей папки `datasets` на сервере.
2. Активируйте методы для `user_id=1`. Если нужен повторный выбор типа запроса, откройте узел «SQL-запрос», выберите «SQL-запрос» и используйте [GetUserHistory.sql](loginom/GetUserHistory.sql) и [CheckUserId.sql](loginom/CheckUserId.sql). В подмодели истории используется фильтр первых 10 строк, поэтому `LIMIT 10` можно убрать из её SQL.
3. Проверьте имена опубликованных подмоделей и порты `Variables` и `DataSet`. Сохраните пакет и добавьте его в раздел «Веб-сервисы» с уникальным именем.
4. Найдите адрес пакета в [справке REST](https://edu.loginom.dev/lgi/rest/help) и сохраните его в `LOGINOM_URL`. Укажите адрес до имени метода. Проверьте ноутбук на `1` и `999999` в режиме внешних сервисов.

Запрос для браузерного приложения и ноутбука одинаковый.

```json
{"Variables": {"user_id": 1}}
```

## Публикация в Amvera

Загрузите в корень проекта Amvera содержимое папки `practice4` с [amvera.yml](amvera.yml). Для запуска нужны `app.py`, `business-rules.py`, `loginom.py`, `requirements.txt` и папка `templates`. Папка `loginom` нужна для проверки на учебной SQLite-базе, а для рабочего режима полная база находится на стороне Loginom.

Укажите в «Переменных и секретах» значения `LOGINOM_URL`, `GIGA_KEY`, случайный `SECRET_KEY`, `INSTACART_DEMO=0` и `SESSION_COOKIE_SECURE=1`. Сам файл `.env` держите локально. Для генерации случайного ключа можно выполнить `python -c "import secrets; print(secrets.token_hex(32))"`.

В конфигурации используйте порт 8000 и включите `russianTrustedCa`. Если библиотеке GigaChat понадобится явный путь к доверенному хранилищу контейнера, задайте `GIGACHAT_CA_BUNDLE_FILE=/etc/ssl/certs/ca-certificates.crt`. Для локального запуска путь можно задать по [документации GigaChat](https://developers.sber.ru/docs/ru/gigachat/certificates). [Документация Amvera по сертификатам](https://docs.amvera.ru/general/FAQ/mincifri-cert.html)

После сборки и запуска добавьте внешний домен в разделе «Домены». Откройте его и проверьте вход, историю и рекомендацию. В задании указана проверка **17 декабря 2026 года**.

## Прогон проверок

В учебном режиме клиент `1` получил 10 строк, а клиент `2` — 5 строк с другим ассортиментом. Для `3` история пуста, для `999999` вход вернул 404. Публичный учебный метод преподавателя `GetUserHistory` отдельно проверен запросами с `user_id=1` (10 строк) и `user_id=999999` (пустой список). Публикация собственного пакета, запрос к GigaChat с настоящим ключом и запуск в Amvera требуют доступа к соответствующим кабинетам.
