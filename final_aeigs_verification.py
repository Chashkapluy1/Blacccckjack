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
config.CONFIDENCE_THRESHOLD = 0.15 # Очень низкий для отладки

from aegis_vision.core.detector import CardDetector
from aegis_vision.core.shoe_manager import ShoeManager
from aegis_vision.analytics.risk_evaluator import RiskEvaluator

def run_final_verification():
    print("[*] ЗАПУСК ФИНАЛЬНОЙ ПРОВЕРКИ AEGIS TITAN V5.0")
    
    model_path = r'runs\detect\aegis_v4_finetuned\weights\best.pt'
    img_path = 'test_table.png'
    
    if not os.path.exists(model_path):
        print(f"[-] ОШИБКА: Модель не найдена: {model_path}")
        return
    if not os.path.exists(img_path):
        print(f"[-] ОШИБКА: Скриншот не найден: {img_path}")
        return

    try:
        print("[*] Загрузка компонентов...")
        detector = CardDetector(model_path)
        shoe = ShoeManager(8) 
        img = cv2.imread(img_path)
        print(f"[*] Скриншот загружен: {img.shape}")

        # Обрезка по ROI из config.py
        roi = config.CARD_ZONE_ROI
        crop_img = img[roi['top']:roi['top']+roi['height'], roi['left']:roi['left']+roi['width']]
        print(f"[*] ROI (Capture Area): {crop_img.shape} (Top: {roi['top']})")
        
        # Сохраним кроп для визуальной проверки
        cv2.imwrite("debug_final_roi_check.png", crop_img)
        print("[*] Кроп ROI сохранен в debug_final_roi_check.png")

        # Детекция
        cards = detector.detect(crop_img)
        
        print(f"\n--- ОБНАРУЖЕННЫЕ КАРТЫ ({len(cards)}) ---")
        
        for c in cards:
            # Вычисляем счет Hi-Lo
            label = c['label']
            rank = c['rank']
            print(f"[{c['owner'].upper()}] Карта: {label:3} | Сектор: {c['seat_id']} | Conf: ??")
            shoe.add_card(rank)

        # Статистика
        stats = shoe.get_stats()
        print(f"\n--- АНАЛИТИКА ПОТОКА ---")
        print(f"Running Count: {stats['running_count']}")
        print(f"True Count:    {stats['true_count']:.2f}")
        
        # Анализ для нашего места (по умолчанию 4)
        target_seat = config.DEFAULT_TARGET_SEAT
        my_cards = [c for c in cards if c['owner'] == 'player' and c['seat_id'] == target_seat]
        
        def _val(rank: str) -> int:
            if rank in ['J', 'Q', 'K']: return 10
            if rank == 'A': return 11
            try: return int(rank)
            except: return 0

        p_total = sum([_val(c['rank']) for c in my_cards])
        print(f"\n--- РЕЙТИНГ МЕСТА {target_seat} ---")
        print(f"Твои очки: {p_total}")
        
        dealer_cards = [c for c in cards if c['owner'] == 'dealer']
        if dealer_cards:
            d_up = dealer_cards[0]['rank']
            print(f"Открытая карта дилера: {dealer_cards[0]['label']}")
            if p_total > 0:
                advice = RiskEvaluator.get_action(p_total, d_up, stats["true_count"])
                print(f"РЕКОМЕНДАЦИЯ: {advice.upper()}")
        else:
            print("[!] Дилер не обнаружен или карта скрыта.")

    except Exception as e:
        print("\n[!!!] КРИТИЧЕСКАЯ ОШИБКА ПРОВЕРКИ:")
        traceback.print_exc()

if __name__ == "__main__":
    run_final_verification()
