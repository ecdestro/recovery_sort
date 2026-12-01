import mimetypes
from pathlib import Path
from PIL import Image, ExifTags

def inspect_file(path_str: str) -> None:
    p = Path(path_str)
    print(f"Path object : {p!r}")
    print(f"Exists      : {p.exists()} | Is file: {p.is_file()} | Is symlink: {p.is_symlink()}")
    print(f"name (repr) : {p.name!r}")
    print(f"stem        : {p.stem!r}")
    print(f"suffix      : {p.suffix!r}")
    print(f"suffixes    : {p.suffixes!r}")

    if p.exists():
        st = p.stat()
        print(f"size bytes  : {st.st_size}")
        print(f"mode (octal): {st.st_mode}")
        print(f"mtime       : {st.st_mtime}")

        mime_type, encoding = mimetypes.guess_type(p.name)
        print(f"mimetypes   : type={mime_type!r}, encoding={encoding!r}")

        try:
            with open(p, "rb") as f:
                header = f.read(16)
            print(f"first 16 B  : {header!r}")
        except Exception as exc:
            print(f"header error: {exc}")

        try:
            with Image.open(p) as img:
                # print(f"PIL format  : {img.format!r}, size={img.size}, mode={img.mode!r}")
                # print(f"PIL info    : {img.info!r}")
                exif = img.getexif()
                tags = {ExifTags.TAGS.get(k, k): v for k, v in exif.items()}
                print("DateTimeOriginal:", tags.get("DateTimeOriginal") or tags.get("DateTime"))
                print("Model:", tags.get("Model"))
                print(f"EXIF count  : {len(exif)}")
                for tag_id, val in exif.items():
                    print(f"    tag {tag_id}: {val!r}")
        except Exception as exc:
            print(f"PIL error   : {exc}")

if __name__ == "__main__":
    inspect_file("path_to_image.jpg")

