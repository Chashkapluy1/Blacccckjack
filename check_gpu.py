import torch
print(f"CUDA доступна: {torch.cuda.is_available()}")
print(f"Используется GPU: {torch.cuda.get_device_name(0)}")
