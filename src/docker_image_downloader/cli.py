from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .downloader import download_image, ensure_docker_available, write_manifest


def parse_images(raw: str) -> list[str]:
    items: list[str] = []
    for chunk in raw.replace(",", "\n").splitlines():
        chunk = chunk.strip()
        if not chunk:
            continue
        items.extend(part for part in chunk.split() if part)
    return items


def read_images_file(path: Path) -> list[str]:
    return parse_images(path.read_text(encoding="utf-8"))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Pull Docker images and save them as archives.")
    parser.add_argument("images", nargs="*", help="Docker image names to download")
    parser.add_argument("--images-file", type=Path, help="Read image names from a text file")
    parser.add_argument("--output-dir", type=Path, default=Path("downloads"), help="Directory for output archives")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    images = list(args.images)
    if args.images_file is not None:
        images.extend(read_images_file(args.images_file))

    if not images:
        parser.error("provide at least one image name or --images-file")

    ensure_docker_available()
    output_dir: Path = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for image in images:
        result = download_image(image, output_dir)
        results.append(result)
        print(f"{result.image} -> {result.archive} ({result.bytes_written} bytes)")

    manifest_path = write_manifest(results, output_dir)
    print(f"manifest -> {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

