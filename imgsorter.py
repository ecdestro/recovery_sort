from datetime import datetime
from pathlib import Path
import shutil
from PIL import ExifTags, Image

# Reverse map EXIF tag IDs to tag names, e.g., 36867 -> "DateTimeOriginal"
EXIF_TAG_NAMES = {v: k for k, v in ExifTags.TAGS.items()}
DATE_TAGS = ("DateTimeOriginal", "DateTimeDigitized", "DateTime")
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".heic"}
MISC_FOLDER_NAME = "misc"


def _extract_raw_date(exif) -> str | None:
    sources = []
    if ExifTags.IFD.Exif in exif:
        sources.append(exif.get_ifd(ExifTags.IFD.Exif))
    sources.append(exif)

    for mapping in sources:
        for tag_name in DATE_TAGS:
            tag_id = EXIF_TAG_NAMES.get(tag_name)
            raw_value = mapping.get(tag_id) if tag_id else None
            if isinstance(raw_value, str) and raw_value.strip():
                return raw_value.strip()
    return None


def get_image_date(image_path: Path) -> datetime:
    try:
        with Image.open(image_path) as img:
            exif = img.getexif()
            if exif:
                raw_value = _extract_raw_date(exif)
                if raw_value:
                    # Standard EXIF format: "YYYY:MM:DD HH:MM:SS"
                    cleaned = raw_value.replace(":", "-", 2)
                    try:
                        return datetime.fromisoformat(cleaned)
                    except ValueError:
                        print(f"ValueError parsing date {raw_value!r} in {image_path.name}")
    except Exception as exc:
        print(f"Exception reading {image_path.name}: {exc}")

    # Fallback if EXIF is missing or unreadable
    return datetime.fromtimestamp(image_path.stat().st_mtime)


def resolve_destination(dest_dir: Path, filename: str) -> Path:
    target = dest_dir / filename
    if not target.exists():
        return target

    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    while True:
        candidate = dest_dir / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def sort_archive_batch(
    source_dir: Path,
    dest_dir: Path,
    copy_files: bool = True,
    recursive: bool = False,
):
    print("Sort images into dest_dir/YYYY/MM/DD and other files into dest_dir/misc.")
    iterator = source_dir.rglob("*") if recursive else source_dir.iterdir()
    checked = 0
    processed = 0
    misc_count = 0

    for file_path in iterator:
        if not file_path.is_file():
            continue

        if dest_dir in file_path.parents:
            continue

        checked += 1
        ext = file_path.suffix.strip().lower()

        if ext in IMAGE_EXTENSIONS:
            dt = get_image_date(file_path)
            target_folder = (
                dest_dir / f"{dt.year:04d}" / f"{dt.month:02d}" / f"{dt.day:02d}"
            )
        else:
            target_folder = dest_dir / MISC_FOLDER_NAME
            misc_count += 1

        target_folder.mkdir(parents=True, exist_ok=True)
        destination = resolve_destination(target_folder, file_path.name)

        if copy_files:
            shutil.copy2(file_path, destination)
            action = "Copied"
        else:
            shutil.move(str(file_path), str(destination))
            action = "Moved"

        processed += 1
        print(f"{action}: {file_path.name} -> {destination.relative_to(dest_dir)}")

    print(
        f"Done. Checked {checked} files, processed {processed} "
        f"({misc_count} sent to {MISC_FOLDER_NAME})."
    )


if __name__ == "__main__":
    SOURCE_FOLDER = Path("./unsorted_photos")
    OUTPUT_FOLDER = Path("./sorted_photos")

    sort_archive_batch(
        source_dir=SOURCE_FOLDER,
        dest_dir=OUTPUT_FOLDER,
        copy_files=True,
        recursive=False,
    )
