import torch
import functools
import cv2
from ultralytics import YOLO
import os

# --- 1. МОНКИ-ПАТЧ (БЕЗОПАСНОСТЬ) ---
original_load = torch.load
@functools.wraps(original_load)
def patched_load(*args, **kwargs):
    kwargs['weights_only'] = False
    return original_load(*args, **kwargs)
torch.load = patched_load
# ------------------------------------

def run_debug():
    # 2. Путь к модели (проверь, что файл ТАМ есть)
    model_path = r'runs\detect\aegis_v4_finetuned\weights\best.pt'
    
    if not os.path.exists(model_path):
        print(f"[-] ОШИБКА: Файл модели не найден по пути: {model_path}")
        return

    print("[*] Загрузка модели...")
    model = YOLO(model_path)

    # 3. Путь к скриншоту
    img_path = 'test_table.png' # Убедись, что сделал скриншот и сохранил под этим именем
    if not os.path.exists(img_path):
        print(f"[-] ОШИБКА: Скриншот {img_path} не найден в папке проекта!")
        return

    frame = cv2.imread(img_path)

    # 4. Запуск детекции с ОЧЕНЬ низким порогом (0.1)
    # Мы хотим увидеть даже "неуверенные" результаты
    print("[*] Анализ изображения...")
    results = model.predict(source=frame, conf=0.1, device='cpu') # 'cpu' или 0 для GPU

    # 5. Отрисовка
    annotated_frame = results[0].plot()

    # 6. Сохранение и показ
    output_path = 'debug_result_test.png'
    cv2.imwrite(output_path, annotated_frame)
    
    print(f"[+] ГОТОВО! Проверь файл {output_path}")
    print(f"[*] Найдено объектов: {len(results[0].boxes)}")
    
    # Мы НЕ вызываем cv2.imshow, так как в консоли это может вызвать фриз
    # cv2.imshow("Debug Vision", cv2.resize(annotated_frame, (1280, 720)))
    # cv2.waitKey(0)
    # cv2.destroyAllWindows()

if __name__ == "__main__":
    run_debug()
