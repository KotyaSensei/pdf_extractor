# Инструкция по сборке .exe

## Требования

- Python 3.8 или выше
- Windows 10/11

## Шаг 1: Установка зависимостей

```bash
# Создание виртуального окружения (рекомендуется)
python -m venv venv
venv\Scripts\activate

# Установка зависимостей
pip install -r requirements.txt
```

## Шаг 2: Проверка работы

```bash
python main.py
```

Убедитесь, что приложение запускается корректно.

## Шаг 3: Сборка .exe

### Вариант A: Один файл (рекомендуется)

```bash
pyinstaller --onefile --windowed --name "PDF_Extractor" main.py
```

**Параметры:**
- `--onefile` — один .exe файл
- `--windowed` — без консольного окна
- `--name` — имя приложения

### Вариант B: Папка с файлами (быстрее запуск)

```bash
pyinstaller --windowed --name "PDF_Extractor" main.py
```

## Шаг 4: Поиск .exe

После сборки:
- **Вариант A**: `dist/PDF_Extractor.exe` — один переносимый файл
- **Вариант B**: `dist/PDF_Extractor/PDF_Extractor.exe` — папка с файлами

## Шаг 5: Распространение

Копируйте `.exe` файл (или папку) в любое место. Python не требуется.

## Возможные проблемы

### Ошибка: "No module named 'fitz'"

```bash
pip install --upgrade PyMuPDF
pyinstaller --onefile --windowed --name "PDF_Extractor" --hidden-import fitz main.py
```

### Большой размер .exe (~50 МБ)

Это нормально: PyMuPDF включает нативные библиотеки.

### Антивирус блокирует .exe

Добавьте в исключения или подпишите цифровой подписью.

### Ошибка DPI на Windows

В `main.py` уже есть обработка DPI. Если проблемы — обновите драйверы видеокарты.
