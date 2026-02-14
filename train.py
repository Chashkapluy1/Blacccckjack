import torch
import functools
from ultralytics import YOLO

# --- МОНКИ-ПАТЧ (обязателен для загрузки твоего best.pt) ---
original_load = torch.load
@functools.wraps(original_load)
def patched_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load
# ------------------------------

def finetune_blackjack():
    # 1. ЗАГРУЖАЕМ ТВОЙ ЛУЧШИЙ ФАЙЛ (а не пустую модель)
    # Это позволит сохранить знания о 24к старых картах
    model = YOLO('best.pt') 

    # 2. ЗАПУСКАЕМ ДООБУЧЕНИЕ
    model.train(
        data='D:/Dev/Blasckjack/YOLO8/data.yaml', # Путь к ОБНОВЛЕННОМУ конфигу
        epochs=10,           # Достаточно 10-15 эпох для адаптации
        imgsz=640,           
        batch=16,            
        device=0,            # Твоя GTX 1650 Ti
        amp=False,           # Оставляем False для стабильности 1650
        lr0=0.0001,          # Снижаем скорость обучения, чтобы не "сломать" старые знания
        name='aegis_v4_finetuned',
        exist_ok=True
    )

if __name__ == '__main__':
    finetune_blackjack()
