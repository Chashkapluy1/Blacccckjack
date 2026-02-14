# config.py
# AEGIS DOMINATOR V4.2 — FINAL TITAN CONFIGURATION

# --- КООРДИНАТЫ ЗАХВАТА (ROI) ---
CARD_ZONE_ROI = {
    'top': 530,    # Немного ниже, чтобы отсечь лишнее сверху
    'left': 0,     
    'width': 1920, 
    'height': 501  # Чуть выше, чтобы захватить весь стол
}

# --- ПАРАМЕТРЫ НЕЙРОСЕТИ ---
YOLO_MODEL_PATH = "runs/detect/aegis_v4_finetuned/weights/best.pt" 
CONFIDENCE_THRESHOLD = 0.18 # ОПТИМАЛЬНЫЙ ПОРОГ (чуть ниже 0.21)
STABILITY_FRAMES = 1        # Фильтр стабильности пока выключен
FORCE_GPU = True

# --- ГЕОМЕТРИЯ СТОЛА ---
DEALER_Y_THRESHOLD = 0.35 # Увеличиваем, чтобы карты игроков не считались дилерскими
NUM_SEATS = 7
DEFAULT_TARGET_SEAT = 4 # Твое центральное место (Chashkapluy)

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