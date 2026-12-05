# AppMonitor

AppMonitor состоит из серверной части на FastAPI и клиентской части на React/Vite. Ниже описаны установка и сборка на чистой Windows-системе.

## 1. Установите инструменты

Потребуются:

- Git: [git-scm.com/download/win](https://git-scm.com/download/win)
- Python 3.14: [python.org/downloads/windows](https://www.python.org/downloads/windows/). При установке включите Python Launcher и добавление Python в PATH.
- Node.js LTS версии 22.12 или новее вместе с npm: [nodejs.org/en/download](https://nodejs.org/en/download)

После установки откройте новое окно PowerShell и проверьте команды:

```powershell
git --version
py -3.14 --version
node --version
npm --version
```

Если какая-либо команда не распознана, проверьте параметры PATH установщика и откройте новое окно PowerShell.

## 2. Получите проект

```powershell
git clone https://github.com/egorgresilov-lgtm/MIKE.git
Set-Location MIKE
```

Если проект уже скачан, перейдите в его корневую папку. Все приведённые ниже команды запуска серверной части выполняются именно из корня проекта.

## 3. Установите зависимости

Создайте виртуальное окружение Python и установите зависимости серверной части:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Установите зависимости клиентской части:

```powershell
Set-Location web
npm ci
Set-Location ..
```

`npm ci` устанавливает версии из `web/package-lock.json`.

## 4. Настройте приложение

Создайте локальный файл конфигурации:

```powershell
Copy-Item .env.example .env
notepad .env
```

В `.env` задайте пароль первого администратора длиной не менее 12 символов:

```dotenv
ADMIN_USERNAME=admin
ADMIN_PASSWORD=вставьте-свой-длинный-пароль
```

Для рабочей среды задайте также постоянный `SECRET_KEY` длиной не менее 32 символов. Сгенерировать ключ можно командой:

```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```

Скопируйте результат в `.env` как `SECRET_KEY=...`. Локально ключ можно не задавать: приложение создаст `.secret_key` один раз и будет повторно использовать его. Файлы `.env` и `.secret_key` исключены из Git, не публикуйте их.

SQLite-база `monitoring.db` создаётся автоматически при первом запуске backend. Первый администратор создаётся только если задан `ADMIN_PASSWORD` и пользователь с таким именем ещё отсутствует.

## 5. Запустите приложение

Откройте два окна PowerShell.

В первом, из корневой папки проекта, запустите серверную часть:

```powershell
.\.venv\Scripts\python.exe run.py
```

Серверная часть будет доступна по адресу [http://127.0.0.1:8000](http://127.0.0.1:8000). Проверка состояния: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health), документация API: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

Во втором окне запустите клиентскую часть:

```powershell
Set-Location web
npm run dev -- --host 127.0.0.1
```

Откройте [http://127.0.0.1:3000](http://127.0.0.1:3000) и войдите под `ADMIN_USERNAME` и `ADMIN_PASSWORD` из `.env`. Не закрывайте окна PowerShell, пока используете приложение.

## 6. Соберите клиентскую часть

Из папки `web` выполните:

```powershell
npm run build
```

Готовые статические файлы появятся в `web/dist`. Команда собирает только клиентскую часть и сама не публикует приложение. Для рабочей среды разместите `web/dist` на статическом веб-сервере и настройте проксирование запросов `/api` к серверной части. Прокси в `web/vite.config.js` используется при локальной разработке.

Проверка уязвимостей npm-пакетов из папки `web`:

```powershell
npm audit
```

## 7. Запустите тесты

Из корневой папки проекта:

```powershell
.\.venv\Scripts\python.exe -W error::ResourceWarning -m unittest discover -s tests -v
```

Полный набор включает модульные проверки безопасности, функциональный сценарий и проверки запущенных сервисов. Для тестов развёртывания должны работать серверная часть на порту 8000 и клиентская часть на порту 3000.

Функциональный тест использует временную SQLite-базу и может запускаться отдельно, без серверов:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_functional.py -v
```

Подробное описание наборов и переменных `BACKEND_URL`/`FRONTEND_URL` находится в [tests/README.md](tests/README.md).

## 8. Нагрузочный тест

При запущенных серверной и клиентской частях выполните из корня проекта:

```powershell
.\.venv\Scripts\python.exe tests\load_test.py --requests 200 --concurrency 20
```

Скрипт отправляет запросы только к серверному маршруту `/health` и корневой странице клиентской части, затем выводит количество ответов и ошибок, запросы в секунду и задержки p50/p95/максимум. Адреса можно задать параметрами `--backend` и `--frontend`. Это базовая проверка под умеренной нагрузкой, не стресс-тест и не оценка предельной производительности.
