# Physical AI · Яндекс Практикум

**[Учебник с нуля · все главы, примеры и задания с разборами](COURSE.md)**

Конспекты, решения и эксперименты по разделам курса Physical AI Яндекс Практикума. Курс посвящён тому, как робот получает данные о мире, выбирает действие и учится по результатам движения. Здесь собран путь от настройки Python и Docker до управления роботами в симуляции и анализа ошибок.

Материалы подготовлены с помощью Codex. Конспекты, задачи с разборами и материалы экспериментов доступны в обычном клоне. Чтобы их изучить, достаточно файлов в этой папке. Для первого запуска кода потребуются зависимости, перечисленные ниже.

[Итоговый проект UR5e](07_final/project/README.md) · [Маршрут по материалам](PROGRESS.md) · [Отчёт о кубике](04_architecture/04_practice/REPORT.md) · [Данные девяти запусков](03_intro/05_practice/recorded/README.md) · [Оформление проекта](04_architecture/04_practice/SUBMISSION.md)

## Почему награда росла, а куб оставался на столе

В задаче PandaPickCube манипулятор Franka Panda должен поднять куб и перенести его к цели. В первом запуске награда за приближение росла, но пальцы оставались открытыми. В другом запуске они закрывались ещё в воздухе. Это видно, если совместить три измерения на одной шкале времени.

[![Раскрытие пальцев, высота куба и расстояние до цели для трёх вариантов обучения](04_architecture/04_practice/extension/stages.png)](04_architecture/04_practice/extension/README.md)

Для обучения захвату были сгенерированы примеры движений. После имитационного обучения политика уже умела переносить куб. Затем два запуска PPO проверили, сохранится ли навык при изменении награды. Успех засчитывался, если в конце эпизода куб оказался ближе 5 см к цели.

| Политика | Старты 42–51 | Старты 2000–2099 | Видео |
|---|---:|---:|---|
| PPO с нуля, 256 сред | 0/10 | не проверяли | [Первый запуск](03_intro/05_practice/recorded/my_first_run/exp1_indomain.mp4) |
| Имитационное обучение | 10/10 | 98/100 | [После демонстраций](04_architecture/04_practice/extension/imitated.mp4) |
| Имитация и PPO, обычная награда | 10/10 | 98/100 | [Десять переносов](04_architecture/04_practice/extension/warm_default.mp4) |
| Имитация и PPO, повышенная премия за отсутствие касаний пола | 10/10 | 98/100 | [Изменённая награда](04_architecture/04_practice/extension/warm_floor.mp4) |

На тех же десяти стартах со [смещением куба](04_architecture/04_practice/extension/shift_half.mp4) или [шумом наблюдений](04_architecture/04_practice/extension/noise_half.mp4) результат падал до 5/10. Условия и пороги приведены в [разборе захвата](04_architecture/04_practice/extension/README.md). На физическом роботе модель не проверялась.

## Конспекты по программе

| Раздел | Темы по порядку |
|---|---|
| 01. Добро пожаловать! | [Маршрут и метод работы](01_welcome/theory.md) |
| 02. Подготовительный модуль | [Диагностика](02_preparation/01_diagnostics/theory.md) · [CLI и IDE](02_preparation/02_cli_ide/theory.md) · [Docker](02_preparation/03_docker/theory.md) · [ООП](02_preparation/04_oop/theory.md) · [Git](02_preparation/05_git/theory.md) |
| 03. Введение в Physical AI | [Определение и архитектура](03_intro/01_definition/theory.md) · [Нейросети и масштаб](03_intro/02_foundations/theory.md) · [Применение](03_intro/03_applications/theory.md) · [Обучение](03_intro/04_learning/theory.md) · [Практика 1](03_intro/05_practice/theory.md) |
| 04. Архитектура решений | [Классический пайплайн](04_architecture/01_classical/theory.md) · [Системная оценка](04_architecture/02_evaluation/theory.md) · [Пайплайн Physical AI](04_architecture/03_pipeline/theory.md) · [Практика 2](04_architecture/04_practice/theory.md) |
| 05. Компоненты Physical AI | [Edge и Cloud](05_components/01_system/guide.md) · [Карта](05_components/02_map/guide.md) · [Визуальная политика](05_components/03_practice/guide.md) · [Эксперименты](05_components/03_practice/README.md) |
| 06. Проблемы, тестирование и масштабирование | [Тестирование](06_testing/01_testing/guide.md) · [ML и данные](06_testing/02_ml/guide.md) · [Инженерные ограничения](06_testing/03_engineering/guide.md) · [Команды и экономика](06_testing/04_system/guide.md) · [Практика 4](06_testing/05_practice/README.md) |
| 07. Итоговый проект | [Обучение эксперта, демонстрации, BC, устойчивость и самопроверка](07_final/01_project/guide.md) |
| 08. Отправка на ревью | [Самостоятельная памятка](08_review/01_checklist/guide.md) по доступному уроку самопроверки. Обе страницы отправки были закрыты |
| 09. Использование ИИ в разработке | [Введение](09_ai/01_intro/guide.md) · [Учёба](09_ai/02_learning/guide.md) · [Разработка](09_ai/03_code/guide.md) · [Заключение](09_ai/04_feedback/guide.md) · [Запуск примеров](09_ai/README.md) |
| 10. Вебинары | [Организационная страница и упражнение](10_webinars/01_orientation/guide.md) |

В [итоговом проекте](07_final/project/README.md) робот UR5e учится ставить чашку на тарелку. В [видео сравнения](07_final/project/runs/videos/camera.mp4) видно, как новая модель ждёт касания, прежде чем раскрыть пальцы. В [отчёте](07_final/project/REPORT.md) разобраны все этапы, от обучения PPO и сбора 240 демонстраций до проверки контактов. Для этого раздела понадобится отдельное окружение с Python 3.12 по [инструкции](07_final/project/REPRODUCE.md).

![Одна сцена через 6,60 секунды до и после доработки](07_final/project/runs/videos/camera_660.png)

Организационный урок вебинаров описан в пределах доступного текста, без содержания внешних видеозаписей.

Теория изложена своими словами. Чтобы восстановить решение самостоятельно, сначала откройте условие, сформулируйте наблюдаемый критерий успеха и предскажите результат. Затем сравните с разбором и проверьте кодом.

| Что попробовать | Условие | Разбор и проверки |
|---|---|---|
| Найти две ошибки в игре | [Задание](02_preparation/02_cli_ide/task.md) | [От симптома к тесту](02_preparation/02_cli_ide/solution.md) |
| Запустить Taski | [Задание](02_preparation/03_docker/task.md) | [Сборка и диагностика](02_preparation/03_docker/solution.md) |
| Реализовать классы сотрудников | [Задание](02_preparation/04_oop/task.md) | [Пять решений](02_preparation/04_oop/solution.md) |
| Проверить git push без аккаунта | [Задание](02_preparation/05_git/task.md) | [Индекс и удалённый репозиторий](02_preparation/05_git/solution.md) |
| Проверить один шаг градиентного спуска | [Теория](03_intro/04_learning/theory.md) | [Код](03_intro/04_learning/gradient.py) |
| Обучить PandaPickCube и проверить устойчивость | [Задание](03_intro/05_practice/task.md) | [Симуляция](03_intro/05_practice/solution.md) · [Таблица и видео](03_intro/05_practice/results.md) |
| Проверить влияние веса награды | [Задание](04_architecture/04_practice/task.md) | [Параметры](04_architecture/04_practice/parameters.md) · [Гипотеза](04_architecture/04_practice/hypothesis.md) · [Решение](04_architecture/04_practice/solution.md) · [Результаты](04_architecture/04_practice/REPORT.md) |

## Как запустить

### Задания по Python

В корне проекта выполните команды с установленными Python 3.14 и uv. Установка зависимостей создаст локальную `.venv`.

```bash
uv sync --frozen --no-python-downloads
.venv/bin/python 02_preparation/02_cli_ide/test_examples.py
.venv/bin/python 02_preparation/04_oop/test_vacation.py
.venv/bin/python 03_intro/04_learning/gradient.py
```

### Симуляция и проверка результатов

Для симулятора используется отдельное окружение с Python 3.12. Запуски проверялись на Apple Silicon с CPU. Код [запуска PPO](03_intro/05_practice/upstream/train.py) и [проверки модели](03_intro/05_practice/upstream/inference.py) находится здесь же. Для первой установки нужны uv, Git и сеть, чтобы получить пакеты и ресурсы Franka Panda из MuJoCo Menagerie. В Docker-практике при первой сборке загружаются образы и зависимости. Команды ниже запускаются из корня репозитория.

```bash
export UV_PYTHON_DOWNLOADS=never
bash 03_intro/05_practice/setup.sh
bash 03_intro/05_practice/run.sh -m pytest -q tests
03_intro/05_practice/.venv/bin/python 03_intro/05_practice/summarize.py
bash 04_architecture/04_practice/extension/run.sh verify.py
```

Скрипт `summarize.py` пересчитывает [сводку первой практики](03_intro/05_practice/overview.csv) и проверяет 13 видео. Скрипт `verify.py` повторяет контрольный эпизод и проверяет ещё восемь роликов. Для этого достаточно весов в [extension](04_architecture/04_practice/extension/). Для записи новых видео требуется графическая сессия.

### Как восстановить все запуски

[Справочник по данным](03_intro/05_practice/recorded/README.md) объясняет содержимое 57 контрольных точек PPO, девяти журналов TensorBoard и таблиц экспериментов. Для восстановления всех серий запустите `python3 03_intro/05_practice/restore.py` без аргументов. Чтобы проверить, как менялась ширина захвата, можно восстановить три базовые серии и повторно снять траектории. Последняя команда пересоздаёт `stages.csv`, поэтому работайте в отдельной копии.

```bash
.venv/bin/python 03_intro/05_practice/restore.py my_first_run baseline_full floor_strong
bash 04_architecture/04_practice/extension/run.sh trace.py
```

Для обучения с нуля оставьте рабочие каталоги запусков пустыми. Инструкции приведены для [первой практики](03_intro/05_practice/solution.md), [сравнения наград](04_architecture/04_practice/solution.md) и [обучения по демонстрациям](04_architecture/04_practice/extension/README.md). [Проверка комплекта](check_materials.py) запускается командой `python3 check_materials.py` из корня без установки пакетов.
