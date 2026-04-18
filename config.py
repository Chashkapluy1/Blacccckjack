# config.py
# AEGIS DOMINATOR V4.2 — FINAL TITAN CONFIGURATION

# --- АВТО-ПРИВЯЗКА К ОКНУ (AUTO-HOOKING) ---
AUTO_HOOK_WINDOW_TITLE = "1win" # Ищет любое окно, содержащее это слово (было "Chrome")
# Отступ сверху (чтобы отсечь вкладки браузера и верхнюю панель трансляции с балансом)
TOP_CROP_PERCENT = 0.50 # Обрезаем верхнюю ПОЛОВИНУ окна, чтобы не захватывать видео с дилером (там мелкие карты)

# --- ПАРАМЕТРЫ НЕЙРОСЕТИ ---
YOLO_MODEL_PATH = "best.pt" 
CONFIDENCE_THRESHOLD = 0.18 # ОПТИМАЛЬНЫЙ ПОРОГ (чуть ниже 0.21)
STABILITY_FRAMES = 3        # Требуем 3 кадра подряд для подтверждения карты
FORCE_GPU = True

# --- ГЕОМЕТРИЯ СТОЛА ---
DEALER_Y_THRESHOLD = 0.45 # Карты дилера находятся в верхней половине цифрового стола
NUM_SEATS = 7
DEFAULT_TARGET_SEAT = 4 # Твое центральное место (Chashkapluy)

# --- ПРАВИЛА КАЗИНО (GAME RULES) ---
GAME_RULES = {
    "H17": False, # Выключено = S17 (Дилер 'Stand' на Soft 17). Включено = Дилер 'Hit' на Soft 17
    "DAS": True,  # Разрешено удваивать после сплита (Double After Split)
    "SURRENDER": False # Разрешена ли поздняя сдача (Late Surrender)
}

# --- МАТЕМАТИКА И АУДИТ ---
NUM_DECKS = 8
PENETRATION_THRESHOLD = 1.5 # Предупреждение (!!!), если в колоде мало карт
HI_LO_VALUES = {
    '2': 1, '3': 1, '4': 1, '5': 1, '6': 1,  # Low
    '7': 0, '8': 0, '9': 0,                 # Neutral
    '10': -1, 'J': -1, 'Q': -1, 'K': -1, 'A': -1 # High
}

# --- АНТИ-ФРОД И ЗАЩИТА (HUMANIZATION) ---
# Задержка перед показом совета (имитирует раздумья человека)
ADVICE_DELAY_MIN = 0.8  
ADVICE_DELAY_MAX = 2.2  

# Дрожание HUD на 1-2 пикселя (защита от скриншот-детекторов казино)
HUD_JITTER_ENABLED = True
HUD_JITTER_PIXELS = 2

# Частота обновления интерфейса
HUD_REFRESH_RATE = 30

# Порог входа для Снайпера (Wonging)
ENTRY_THRESHOLD = 2.0