"""Генерация финальных фонов ББ-кита из экспорта Figma.

Фирменные фоны собраны из наслоёных blend-градиентов, поэтому их нельзя точно
повторить в CSS — только растром. Прозрачность фонам не нужна (все они
full-bleed), а градиенты мягкие, поэтому JPEG без заметных артефактов весит
в десятки раз меньше PNG.

Исходники лежат рядом с ассетами как ``bg-*.orig.png`` (экспорт слоя BG).
Запуск:  python3 docs/presentations/bb2/tools/build-assets.py
"""

from pathlib import Path

from PIL import Image

ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Экспортируем при 0.75 от холста 1920x1080: детали в фоне нет, а шум dither
# на этом масштабе уже усреднён самим Figma.
QUALITY = 90


def main() -> None:
    for source in sorted(ASSETS.glob("bg-*.orig.png")):
        target = source.with_suffix("").with_suffix(".jpg")
        image = Image.open(source).convert("RGB")
        image.save(target, "JPEG", quality=QUALITY, optimize=True, progressive=True)
        print(
            f"{target.name}: {image.size[0]}x{image.size[1]} "
            f"{source.stat().st_size // 1024} КБ -> {target.stat().st_size // 1024} КБ"
        )


if __name__ == "__main__":
    main()
