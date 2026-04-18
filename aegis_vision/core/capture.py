import mss
import numpy as np
import cv2
import threading
import time
from typing import Optional, Dict
import win32gui

import config

class ScreenCapturer:
    """
    AEGIS DOMINATOR V5.0: Модуль захвата с авто-привязкой к окну (Auto-Hooking).
    """
    def __init__(self, fps_limit: int = 60):
        self.fps_limit = fps_limit
        self.frame: Optional[np.ndarray] = None
        self.is_running = False
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None
        self.frame_delay = 1.0 / fps_limit
        self.current_roi = {"top": 0, "left": 0, "width": 1920, "height": 1080}
        self.window_hwnd = None

    def start(self):
        if self.is_running:
            return
        self.is_running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()

    def stop(self):
        self.is_running = False
        if self._thread:
            self._thread.join()

    def _find_window(self):
        """Ищет окно по подстроке в заголовке и обновляет ROI."""
        def callback(hwnd, windows):
            if win32gui.IsWindowVisible(hwnd):
                title = win32gui.GetWindowText(hwnd)
                if config.AUTO_HOOK_WINDOW_TITLE.lower() in title.lower():
                    windows.append(hwnd)
            return True

        windows = []
        win32gui.EnumWindows(callback, windows)
        
        if windows:
            self.window_hwnd = windows[0]
            rect = win32gui.GetWindowRect(self.window_hwnd)
            x, y, x1, y1 = rect
            w = x1 - x
            h = y1 - y
            
            # Применяем отступ сверху (Crop)
            crop_y = int(h * config.TOP_CROP_PERCENT)
            
            self.current_roi = {
                "top": y + crop_y,
                "left": x,
                "width": w,
                "height": h - crop_y
            }
        else:
            self.window_hwnd = None # Если окно закрыли, берем весь экран по дефолту (можно сбросить на 1920x1080)

    def _capture_loop(self):
        """
        Основной цикл захвата. 
        Объект mss инициализируется ВНУТРИ потока.
        """
        print(f"[Capture] Поток захвата запущен. Ожидание окна: {config.AUTO_HOOK_WINDOW_TITLE}")
        
        with mss.mss() as sct:
            # Для дефолтного захвата всего экрана, если окно не найдено
            monitor = sct.monitors[1] 
            
            while self.is_running:
                loop_start = time.time()
                
                # Ищем окно каждые пару кадров, чтобы не грузить систему слишком сильно вызовами WinAPI
                if int(loop_start * 10) % 5 == 0: 
                    self._find_window()
                
                try:
                    # Захват кадра
                    if self.window_hwnd and self.current_roi["width"] > 0 and self.current_roi["height"] > 0:
                        img = sct.grab(self.current_roi)
                    else:
                        img = sct.grab(monitor)
                    
                    # Быстрая конвертация (BGR для OpenCV)
                    frame = np.array(img)[:, :, :3]
                    
                    # Безопасно обновляем текущий кадр для других модулей
                    with self._lock:
                        self.frame = frame
                        
                except Exception as e:
                    # print(f"[Capture Error] Ошибка захвата: {e}") # Отключаем спам при свернутом окне
                    time.sleep(0.1) 
                
                # Поддержание стабильного FPS захвата
                elapsed = time.time() - loop_start
                wait = self.frame_delay - elapsed
                if wait > 0:
                    time.sleep(wait)

    def get_frame(self) -> Optional[np.ndarray]:
        """
        Возвращает копию последнего захваченного кадра.
        """
        with self._lock:
            if self.frame is not None:
                return self.frame.copy()
            return None

if __name__ == "__main__":
    # Тестовый запуск модуля
    print("[Test] Запуск авто-захвата...")
    capturer = ScreenCapturer()
    capturer.start()
    
    try:
        while True:
            frame = capturer.get_frame()
            if frame is not None:
                # Рисуем сетку секторов для проверки
                h, w = frame.shape[:2]
                for i in range(1, 7):
                    x = int(w * (i / 7))
                    cv2.line(frame, (x, 0), (x, h), (0, 255, 0), 1)
                
                cv2.imshow("Aegis Capture Debug", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        capturer.stop()
        cv2.destroyAllWindows()
