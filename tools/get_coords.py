import pyautogui
import time
import sys

def pick_coordinates():
    print("--- Утилита калибровки зон для 1win ---")
    print("У тебя будет 5 секунд, чтобы переключиться на окно с игрой.")
    time.sleep(5)
    
    try:
        while True:
            x, y = pyautogui.position()
            position_str = f"X: {str(x).rjust(4)} Y: {str(y).rjust(4)}"
            print(position_str, end="")
            print("\b" * len(position_str), end="", flush=True)
    except KeyboardInterrupt:
        print(f"\nПоследние координаты: {pyautogui.position()}")
        print("Запиши эти цифры для настройки зон в config.py")

if __name__ == "__main__":
    pick_coordinates()
