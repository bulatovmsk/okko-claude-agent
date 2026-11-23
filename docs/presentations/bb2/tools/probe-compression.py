"""Подбор способа сжатия для градиентных фонов ББ-кита.

Квантование по палитре даёт бандинг на мягких градиентах, поэтому сравниваем
24-битные PNG в пониженном разрешении и JPEG. Запуск:
    python3 docs/presentations/bb2/tools/probe-compression.py
"""

import io
from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def size_of(image: Image.Image, fmt: str, **kwargs) -> int:
    buf = io.BytesIO()
    image.save(buf, fmt, **kwargs)
    return buf.tell()


def main() -> None:
    for name in ("bg-blue-a.png", "bg-blue-b.png"):
        source = ASSETS / f"{name}.dup"
        image = Image.open(source).convert("RGB")
        print(f"\n{name} исходник {source.stat().st_size // 1024} КБ")
        for scale in (1.0, 0.75, 0.5, 0.375, 0.25):
            w, h = round(1920 * scale), round(1080 * scale)
            small = image.resize((w, h), Image.LANCZOS)
            print(
                f"  {w}x{h}: png={size_of(small, 'PNG', optimize=True) // 1024} КБ"
                f"  jpg82={size_of(small, 'JPEG', quality=82) // 1024} КБ"
                f"  jpg70={size_of(small, 'JPEG', quality=70) // 1024} КБ"
            )


if __name__ == "__main__":
    main()
