import cv2
import torch
import functools

# Патч Torch для Windows/JIT issues
original_load = torch.load
torch.load = lambda *args, **kwargs: original_load(*args, weights_only=False, **kwargs)

from ultralytics import YOLO

print("[*] Загружаю Титана...")
model = YOLO("best.pt")

# Используем снимок, который только что сделал test_capture.py
img_path = "final_roi_check.jpg"
img = cv2.imread(img_path)

if img is None:
    print(f"[!] Ошибка: Не найден файл '{img_path}'. Сохрани скриншот стола под этим именем!")
else:
    print("[*] Анализирую изображение...")
    # Используем настройки из конфига (hardcoded 0.20 as requested for test)
    results = model.predict(img, conf=0.20, imgsz=1280, iou=0.3) 

    found = 0
    for r in results:
        for box in r.boxes:
            found += 1
            cls_id = int(box.cls[0])
            label = r.names[cls_id]
            conf = float(box.conf[0])
            print(f" -> НАЙДЕНО: {label} (Уверенность: {conf*100:.1f}%)")

            # Рисуем рамку на картинке для наглядности
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            cv2.rectangle(img, (int(x1), int(y1)), (int(x2), int(y2)), (0,255,0), 2)
            cv2.putText(img, f"{label} {conf:.2f}", (int(x1), int(y1)-5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    cv2.imwrite("final_detection_result.jpg", img)
    print(f"\n[ИТОГ] Найдено карт: {found}. Результат сохранен в 'final_detection_result.jpg'")
