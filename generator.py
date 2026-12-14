```python
import random
from dataclasses import dataclass


@dataclass
class GenerationConfig:
    array_enabled: bool = True
    arr_len: int = 5
    arr_min: int = 1
    arr_max: int = 100
    string_enabled: bool = True
    str_min: int = 5
    str_max: int = 10


def validate_config(config: GenerationConfig) -> None:
    if config.array_enabled:
        if config.arr_len < 0:
            raise ValueError("Длина массива не может быть отрицательной.")
        if config.arr_min > config.arr_max:
            raise ValueError("Минимальное значение массива не может быть больше максимального.")

    if config.string_enabled:
        if config.str_min < 0 or config.str_max < 0:
            raise ValueError("Длина строки не может быть отрицательной.")
        if config.str_min > config.str_max:
            raise ValueError("Минимальная длина строки не может быть больше максимальной.")


def generate_input(config: GenerationConfig) -> str:
    validate_config(config)
    lines = []

    if config.array_enabled:
        n = config.arr_len
        arr = [random.randint(config.arr_min, config.arr_max) for _ in range(n)]
        lines.append(str(n))
        lines.append(" ".join(map(str, arr)))

    if config.string_enabled:
        length = random.randint(config.str_min, config.str_max)
        s = "".join(random.choices("abcdefghijklmnopqrstuvwxyz", k=length))
        lines.append(s)

    return "\n".join(lines)