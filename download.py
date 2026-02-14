from roboflow import Roboflow
import os

# Используем твой ключ из скриншота
rf = Roboflow(api_key="fKrs2PfrsScImMFoq9Cy")

# Подключаемся к проекту
project = rf.workspace().project("playing-cards-ow27d")

# ВАЖНО: Мы обращаемся к .model, а не просто к версии
# Это заставляет Roboflow искать именно файл весов (.pt)
version = project.version(4)
model = version.model

# Скачиваем веса
model.download("pt")

print("Проверь папку проекта. Должна появиться папка с весами!")