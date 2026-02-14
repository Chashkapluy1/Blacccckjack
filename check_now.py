import cv2
import torch
import numpy as np
import mss
import config
import os
from ultralytics import YOLO

# Патч
original_load = torch.load
torch.load = lambda *args, **kwargs: original_load(*args, weights_only=False, **kwargs)

model = YOLO("best.pt")

with mss.mss() as sct:
    print("[*] РЕНТГЕН V6.0:imgsiz=1280 | iou=0.25")
    while True:
        img = np.array(sct.grab(config.CARD_ZONE_ROI))
        frame = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

        # ЗАПУСК С ВЫСОКИМ РАЗРЕШЕНИЕМ
        results = model.predict(
            source=frame, 
            conf=0.10,    # Видим даже слабые сигналы
            imgsz=1280,   # КРИТИЧНО для мелких карт
            iou=0.25, 
            device=0, 
            verbose=False
        )[0]
        
        annotated_frame = results.plot()
        cv2.imshow("AEGIS TITAN X-RAY", annotated_frame)
        if cv2.waitKey(1) & 0xFF == ord('q'): break

cv2.destroyAllWindows()
