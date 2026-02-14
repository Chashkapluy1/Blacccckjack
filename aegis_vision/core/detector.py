import cv2
import numpy as np
import torch
import functools
from ultralytics import YOLO
from typing import List, Dict
import config

# --- ПАТЧ ДЛЯ СОВМЕСТИМОСТИ TORCH 2.7+ ---
original_load = torch.load
@functools.wraps(original_load)
def patched_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load
# ---------------------------------------

class CardDetector:
    CLASSES = [
        '10C', '10D', '10H', '10S', '2C', '2D', '2H', '2S', '3C', '3D', '3H', '3S',
        '4C', '4D', '4H', '4S', '5C', '5D', '5H', '5S', '6C', '6D', '6H', '6S',
        '7C', '7D', '7H', '7S', '8C', '8D', '8H', '8S', '9C', '9D', '9H', '9S',
        'AC', 'AD', 'AH', 'AS', 'JC', 'JD', 'JH', 'JS', 'KC', 'KD', 'KH', 'KS',
        'QC', 'QD', 'QH', 'QS'
    ]

    def __init__(self, model_path: str = config.YOLO_MODEL_PATH):
        # Автоматический выбор детектора (CUDA если доступно)
        self.device = 0 if torch.cuda.is_available() and config.FORCE_GPU else 'cpu'
        print(f"[Detector] Система: {'GPU (CUDA)' if self.device == 0 else 'CPU'}")
        self.model = YOLO(model_path, task='detect')
        self.appearance_count: Dict[str, int] = {}

    def detect(self, frame: np.ndarray) -> List[Dict]:
        """
        Метод детекции с цифровым зумом (1280px) и агрессивным разделением объектов (IOU=0.3).
        """
        if frame is None: return []

        results = self.model.predict(
            source=frame,
            conf=config.CONFIDENCE_THRESHOLD, # Берём динамический порог из конфига (0.12)
            iou=0.3,            # Разрешаем небольшое перекрытие
            imgsz=1280,         # Цифровой зум х2
            device=self.device,
            agnostic_nms=True,
            half=False,         # Оставляем FP32 для точности на 1650 Ti
            verbose=False
        )[0]
        
        raw_detections = []
        for box in results.boxes:
            coords = box.xyxy[0].tolist() # [x1, y1, x2, y2]
            w = coords[2] - coords[0]
            h = coords[3] - coords[1]
            
            # Фильтр на гигантские рамки (защита от склейки всей руки в один бокс)
            if w > (frame.shape[1] * 0.20): 
                continue 

            cls_id = int(box.cls[0])
            label = self.CLASSES[cls_id] if cls_id < len(self.CLASSES) else "UNK"
            
            # Парсинг номинала
            rank = '10' if label.startswith('10') else label[0]
            suit = label[-1]

            # Определение Seat ID (сектор от 1 до 7)
            center_x = (coords[0] + coords[2]) / 2
            normalized_x = center_x / frame.shape[1]
            seat_id = int(normalized_x * 7) + 1
            seat_id = max(1, min(7, seat_id))

            # Определение Дилер/Игрок
            center_y = (coords[1] + coords[3]) / 2
            normalized_y = center_y / frame.shape[0]
            owner = "dealer" if normalized_y < config.DEALER_Y_THRESHOLD else "player"

            if owner == "dealer": 
                seat_id = 0

            raw_detections.append({
                'rank': rank, 'suit': suit, 'owner': owner,
                'seat_id': seat_id, 'label': label, 'box': coords
            })

        return self._filter_stable_cards(raw_detections)

    def _filter_stable_cards(self, detections: List[Dict]) -> List[Dict]:
        if not detections: return []
        stable_detections = []
        new_appearance_count = {}
        
        for det in detections:
            # Ключ для трекинга стабильности
            pos_key = f"{det['label']}_{det['owner']}_{det['seat_id']}"
            count = self.appearance_count.get(pos_key, 0) + 1
            new_appearance_count[pos_key] = count
            
            if count >= config.STABILITY_FRAMES:
                stable_detections.append(det)
        
        self.appearance_count = new_appearance_count
        return stable_detections
