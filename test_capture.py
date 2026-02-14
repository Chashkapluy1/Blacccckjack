import mss
import cv2
import numpy as np
import config

print(f"[*] Делаю снимок по координатам: {config.CARD_ZONE_ROI}")

with mss.mss() as sct:
    # mss.grab expects a dict with top, left, width, height
    img = np.array(sct.grab(config.CARD_ZONE_ROI))
    # mss returns BGRA, convert to BGR? Usually okay for saving but good practice
    # cv2.imwrite saves fine either way, but let's be consistent
    
    cv2.imwrite("final_roi_check.jpg", img)

print("[OK] Снимок сохранен в final_roi_check.jpg. Проверь его!")
