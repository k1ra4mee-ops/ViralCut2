# ClipForge Studio (форк ViralCut2)

Локальная студия нарезки видео и стримов в короткие клипы (Shorts / Reels / TikTok) на базе FFmpeg и Whisper. Работает на вашем ПК через десктоп, браузер, консоль (CLI/CMD) или автономного ИИ-агента.

## Скачать

- **Windows 10/11 (x64):** [последний релиз v2.2.0](https://github.com/Milyka/ViralCut2/releases/latest)
- Распакуйте архив и запустите `ClipForgeStudio.exe` (FFmpeg, Whisper Small и шрифты уже внутри).

## Что внутри

- **8 форматов:** `9:16`, `4:5`, `1:1`, `16:9`, `3:4`, `2:3`, `4:3`, `21:9`, скорость `0.8×–1.5×`, громкость `-14 LUFS`.
- **Авто-раскладка стримов (YouTube / Twitch):** автопоиск рамки вебки сверху (`34–48%`) + основной контент снизу (`cover` или `blur`).
- **Слой игры (3 группы):** `1. Шарики` (встроенный генератор физики Кольца / Спираль / Растущий со звуком), `2. Видео`, `3. Мои` (загрузка своих игр).
- **Шаблоны с обменом:** 8 готовых шаблонов, создание своих, обмен кодом `KRLZ1:...` или `.json`.
- **Субтитры и редактор:** стили `classic / plate / neon / shadow / minimal`, анимация `Word-Pop`, звуковая волна, горячие клавиши (`Пробел`, `I`, `O`).
- **Полный CLI/CMD и автономный ИИ-агент:** управление всеми функциями и разрешениями без открытия окна.

## Запуск из исходников

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-desktop.txt
```

- **Десктоп-приложение:**
```bash
python desktop/main.py
```

- **Веб-версия (браузер `http://127.0.0.1:8765`):**
```bash
python -m viralcut serve --port 8765
```

## Инструкция по командам (CLI / CMD)

На Windows используйте `krlzcut.cmd` (или `python -m viralcut` на любой ОС). Добавьте `--json` к любой команде для вывода в JSON (удобно для скриптов и ИИ).

### Проверка системы
```bash
krlzcut.cmd status
```

### Нарезка видео или стрима
```bash
# Нарезка по ссылке с авто-вебкой стримера сверху (9:16)
krlzcut.cmd cut "https://youtu.be/VIDEO_ID" --aspect 9:16 --stream-split --count 5 --out-dir .\exports

# Нарезка локального файла по готовому шаблону
krlzcut.cmd cut "C:\video\stream.mp4" --template tpl_streamer_react --speed 1.1 --out-dir .\exports

# Нарезка со Слоем игры из группы «Шарики» и вырезкой пауз
krlzcut.cmd cut "https://youtu.be/VIDEO_ID" --game-pool balls --game-split 55/45 --cut-pauses --count 8

# Равномерная нарезка через FFmpeg без Whisper (любое из 8 разрешений)
krlzcut.cmd cut "C:\video\raw.mp4" --mode even --aspect 4:5 --target-dur 30 --no-subtitles
```

### Авто-раскладка стрима и управление проектами / клипами
```bash
krlzcut.cmd projects list
krlzcut.cmd projects show <PROJECT_ID>
krlzcut.cmd projects detect-cam <PROJECT_ID> --split-ratio 0.38 --content-fit cover
krlzcut.cmd projects export <PROJECT_ID> --dir .\exports

krlzcut.cmd clips list <PROJECT_ID>
krlzcut.cmd clips edit <CLIP_ID> --aspect 9:16 --stream-split --speed 1.1 --accent yellow
```

### Генератор «Шарики» и Слой игры (3 группы)
```bash
# Сгенерировать видео «Шарики» в группу «1. Шарики»
krlzcut.cmd balls generate --mode rings --palette neon_cyber --duration 25 --rings 12 --balls 1

# Сгенерировать «Спираль Соты» в отдельный MP4-файл
krlzcut.cmd balls generate --mode spiral --palette emerald_ice --duration 30 --out .\spiral.mp4

# Библиотека Слоя игры (balls / video / custom)
krlzcut.cmd games list --group balls
krlzcut.cmd games add "C:\games\my_parkour.mp4" --group custom --tags "minecraft,parkour"
```

### Шаблоны (создание, обмен кодом `KRLZ1` и импорт)
```bash
krlzcut.cmd templates list
krlzcut.cmd templates create "Мой стрим" --aspect 9:16 --stream-split --category Стримы
krlzcut.cmd templates share tpl_streamer_react
krlzcut.cmd templates export tpl_streamer_react --out .\my_tpl.json
krlzcut.cmd templates import "KRLZ1:..."
krlzcut.cmd templates apply tpl_streamer_react --project <PROJECT_ID> --rerender
```

### Настройки и автономный ИИ-агент из CMD
```bash
krlzcut.cmd settings get
krlzcut.cmd settings set --encoder auto --power 80 --cpu-limit 85

# Выполнить задачу на естественном языке через подключённого ИИ-агента
krlzcut.cmd agent "Примени шаблон tpl_streamer_react к проекту <PROJECT_ID>, поставь 9:16 и перерендери клипы" --project <PROJECT_ID>
```

## Сборка `.exe` для Windows

```bash
pip install pyinstaller
pyinstaller ViralCut.spec --noconfirm --clean
```

Готовая сборка появится в `dist/ClipForgeStudio/ClipForgeStudio.exe`.

## Лицензия

MIT
