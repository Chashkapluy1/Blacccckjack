import torch
import functools
import cv2
from ultralytics import YOLO
import os
import sys
import numpy as np
import traceback

# --- 1. МОНКИ-ПАТЧ (БЕЗОПАСНОСТЬ) ---
original_load = torch.load
@functools.wraps(original_load)
def patched_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load
# ------------------------------------

# Добавляем путь к проекту в sys.path
sys.path.append(os.getcwd())

import config
# ПРИНУДИТЕЛЬНЫЕ НАСТРОЙКИ ДЛЯ ТЕСТА
config.STABILITY_FRAMES = 1
config.CONFIDENCE_THRESHOLD = 0.1

from aegis_vision.core.detector import CardDetector
from aegis_vision.core.shoe_manager import ShoeManager
from aegis_vision.analytics.risk_evaluator import RiskEvaluator

def run_static_test():
    print("[*] ЗАПУСК ФИНАЛЬНОГО ТЕСТА: AEGIS TITAN V5.0")
    
    model_path = r'runs\detect\aegis_v4_finetuned\weights\best.pt'
    img_path = 'test_table.png'
    
    if not os.path.exists(model_path):
        print(f"[-] ОШИБКА: Модель не найдена: {model_path}")
        return
    if not os.path.exists(img_path):
        print(f"[-] ОШИБКА: Скриншот не найден: {img_path}")
        return

    try:
        print("[*] Инициализация систем...")
        detector = CardDetector(model_path)
        shoe = ShoeManager(8) 
        img = cv2.imread(img_path)
        print(f"[*] Кадр загружен: {img.shape}")

        # Обрезка по ROI (как в реальной игре)
        roi = config.CARD_ZONE_ROI
        crop_img = img[roi['top']:roi['top']+roi['height'], roi['left']:roi['left']+roi['width']]
        print(f"[*] Область анализа (ROI): {crop_img.shape}")
        
        # Детекция
        cards = detector.detect(crop_img)
        
        print(f"\n--- РЕЗУЛЬТАТЫ СКАНЕРА ---")
        print(f"Найдено карт: {len(cards)}")
        
        for c in cards:
            print(f"Карта: {c['label']} | Сектор: {c['seat_id']} | Владелец: {c['owner']}")
            shoe.add_card(c['rank'])

        # Аналитика
        stats = shoe.get_stats()
        print(f"\n--- МАТЕМАТИКА ---")
        print(f"Истинный счет (ИС): {stats['true_count']:.2f}")
        print(f"Текущий счет (ТС): {stats['running_count']}")
        
        def _val(rank: str) -> int:
            if rank in ['J', 'Q', 'K']: return 10
            if rank == 'A': return 11
            try: return int(rank)
            except: return 0

        # Советы по секторам
        for seat in range(0, 8):
            owner = "dealer" if seat == 0 else "player"
            seat_cards = [c for c in cards if c['owner'] == owner and (c['seat_id'] == seat or (seat == 0 and c['owner'] == 'dealer'))]
            if not seat_cards: continue
            
            p_total = sum([_val(c['rank']) for c in seat_cards])
            print(f"\n[Сектор {seat} ({owner})]: {p_total} очков")
            
            if owner == "player":
                dealer_cards = [c for c in cards if c['owner'] == 'dealer']
                d_up = dealer_cards[0]['rank'] if dealer_cards else "2"
                advice = RiskEvaluator.get_action(p_total, d_up, stats["true_count"])
                print(f"СОВЕТ: {advice.upper()}")

    except Exception as e:
        traceback.print_exc()

if __name__ == "__main__":
    run_static_test()
