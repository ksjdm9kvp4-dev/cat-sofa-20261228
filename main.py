"""Copy the entry image to the output directory."""

import shutil
import struct
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)


def png_dimensions(path: Path) -> tuple[int, int]:
    """Read width/height from the PNG IHDR chunk without extra deps."""
    header = path.read_bytes()[:24]
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError(f"Not a PNG file: {path}")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main() -> None:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        raise FileNotFoundError(f"Missing entry image: {source}")
    size = png_dimensions(source)
    if size != EXPECTED_SIZE:
        raise ValueError(f"Expected {EXPECTED_SIZE}, got {size}")

    destination = None
    for output_dir in (Path("/output"), Path(__file__).resolve().parent / "output"):
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            candidate = output_dir / "entry.png"
            shutil.copyfile(source, candidate)
            destination = candidate
            break
        except OSError:
            continue
    if destination is None:
        raise OSError("Could not write entry.png to /output or ./output")

    if png_dimensions(destination) != EXPECTED_SIZE:
        raise ValueError("Copied output has unexpected dimensions")
    print(f"Wrote {destination} ({destination.stat().st_size} bytes, {size[0]}x{size[1]})")


if __name__ == "__main__":
    main()
