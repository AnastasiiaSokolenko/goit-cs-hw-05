import asyncio
import aiofiles.os
import aiofiles.ospath
import argparse
import logging
import shutil
import os
from pathlib import Path

# === Налаштування логування ===
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()]
)

# === Парсинг аргументів ===
parser = argparse.ArgumentParser(description="Асинхронне сортування файлів за розширеннями")
parser.add_argument("source", type=str, help="Шлях до вихідної папки")
parser.add_argument("output", type=str, help="Шлях до цільової папки")
args = parser.parse_args()

source_dir = Path(args.source).resolve()
output_dir = Path(args.output).resolve()

# === Перевірка на вкладеність ===
if source_dir in output_dir.parents or output_dir == source_dir:
    logging.error("Цільова папка не повинна бути вихідною або її підпапкою.")
    exit(1)

# === Генерація унікальної назви файлу ===
async def get_unique_filename(dst_path: Path) -> Path:
    if not await aiofiles.ospath.exists(dst_path):
        return dst_path

    stem = dst_path.stem
    suffix = dst_path.suffix
    parent = dst_path.parent
    counter = 1

    while True:
        new_name = f"{stem}_copy{counter}{suffix}"
        new_path = parent / new_name
        if not await aiofiles.ospath.exists(new_path):
            return new_path
        counter += 1

# === Копіювання одного файлу ===
async def copy_file(file_path: Path, output_dir: Path):
    try:
        ext = file_path.suffix[1:] or "no_extension"
        dest_folder = output_dir / ext
        await aiofiles.os.makedirs(dest_folder, exist_ok=True)

        destination_path = dest_folder / file_path.name
        destination_path = await get_unique_filename(destination_path)

        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, shutil.copy2, file_path, destination_path)

        logging.info(f"Скопійовано: {file_path} → {destination_path}")
    except Exception as e:
        logging.error(f"Помилка копіювання {file_path}: {e}")

# === Рекурсивне читання директорій ===
async def read_folder(folder: Path, output_dir: Path):
    loop = asyncio.get_event_loop()
    entries = await loop.run_in_executor(None, lambda: list(os.scandir(folder)))
    
    tasks = []

    for entry in entries:
        # Ігноруємо приховані файли та папки
        if entry.name.startswith('.'):
            continue
        
        entry_path = Path(entry.path)

        if entry.is_dir():
            if output_dir in entry_path.parents or entry_path == output_dir:
                continue
            tasks.append(read_folder(entry_path, output_dir))
        elif entry.is_file():
            tasks.append(copy_file(entry_path, output_dir))

    await asyncio.gather(*tasks)

# === Головний блок ===
def main():
    try:
        asyncio.run(read_folder(source_dir, output_dir))
        logging.info("Сортування завершено.")
    except Exception as e:
        logging.error(f"Загальна помилка: {e}")


if __name__ == "__main__":
    main()
