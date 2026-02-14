import cv2
import mss
import numpy as np
import config
import keyboard
import os
import time

# Создаем папку для новых данных
if not os.path.exists("new_data"): 
    os.makedirs("new_data")

print("[*] AEGIS DATA COLLECTOR")
print("[*] Инструкция:")
print("    1. Открой Blackjack на 1win.")
print("    2. Нажимай ПРОБЕЛ, когда видишь карты на синем столе.")
print("    3. Сделай 20-30 разных снимков.")
print("    4. Нажми ESC, когда закончишь.")

count = 0
with mss.mss() as sct:
    while True:
        if keyboard.is_pressed('space'):
            # Захватываем ровно ту зону, которую мы настроили (ROI)
            img = np.array(sct.grab(config.CARD_ZONE_ROI))
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            
            filename = f"new_data/table_{int(time.time())}_{count}.jpg"
            cv2.imwrite(filename, img)
            
            print(f"[+] Сохранен снимок {count}: {filename}")
            count += 1
            time.sleep(0.4) # Пауза, чтобы не наделать дублей
            
        if keyboard.is_pressed('esc'):
            print(f"[*] Сбор завершен. Всего снимков: {count}")
            break
        
        time.sleep(0.01) # Чтобы не грузить процессор
