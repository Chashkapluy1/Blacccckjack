from ultralytics import YOLO
import torch
import functools

# --- ПАТЧ ДЛЯ СОВМЕСТИМОСТИ TORCH ---
original_load = torch.load
@functools.wraps(original_load)
def patched_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load
# ------------------------------------

def train_model():
    print("🚀 Запуск дообучения модели (Fine-Tuning) для 1win...")
    
    # Загружаем нашу текущую лучшую модель как базовую
    model = YOLO("best.pt")
    
    # Запускаем тренировку на размеченном датасете
    results = model.train(
        data="dataset_collector/data.yaml",
        epochs=50,             # 50 эпох должно хватить для адаптации
        imgsz=1280,            # Тот же размер, что и при детекции
        batch=4,               # Маленький батч, чтобы не спалить видеокарту
        device=0 if torch.cuda.is_available() else 'cpu',
        name="aegis_v5_1win",  # Имя папки с результатами
        pretrained=True
    )
    
    print("✅ Дообучение завершено!")
    print("Новые веса сохранены в: runs/detect/aegis_v5_1win/weights/best.pt")
    print("Скопируй этот файл в корень проекта, заменив старый best.pt")

if __name__ == "__main__":
    train_model()
