from __future__ import annotations

import gzip
import json
import re
import shutil
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True)
class DownloadedImage:
    image: str
    platform: str
    archive: str
    bytes_written: int


def normalize_image_name(image: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", image.strip())
    cleaned = cleaned.strip("._-")
    return cleaned or "image"


def normalize_platform_name(platform: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", platform.strip())
    cleaned = cleaned.strip("._-")
    return cleaned or "platform"


def archive_name_for(image: str, platform: str) -> str:
    return f"{normalize_image_name(image)}__{normalize_platform_name(platform)}.tar.gz"


def ensure_docker_available() -> None:
    try:
        subprocess.run(["docker", "--version"], check=True, capture_output=True, text=True)
    except FileNotFoundError as exc:
        raise RuntimeError("docker CLI was not found on PATH") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError(f"docker CLI is not working: {exc.stderr or exc.stdout}") from exc


def pull_image(image: str, platform: str) -> None:
    subprocess.run(["docker", "pull", "--platform", platform, image], check=True)


def save_image(image: str, destination: Path) -> int:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with subprocess.Popen(["docker", "save", image], stdout=subprocess.PIPE) as proc:
        if proc.stdout is None:
            raise RuntimeError("docker save did not provide stdout")
        with gzip.open(destination, "wb") as output:
            shutil.copyfileobj(proc.stdout, output)
        return_code = proc.wait()
        if return_code != 0:
            raise subprocess.CalledProcessError(return_code, proc.args)
    return destination.stat().st_size


def download_image(image: str, platform: str, output_dir: Path) -> DownloadedImage:
    pull_image(image, platform)
    archive = output_dir / archive_name_for(image, platform)
    bytes_written = save_image(image, archive)
    return DownloadedImage(
        image=image,
        platform=platform,
        archive=archive.name,
        bytes_written=bytes_written,
    )


def write_manifest(items: list[DownloadedImage], output_dir: Path) -> Path:
    manifest_path = output_dir / "manifest.json"
    payload = {
        "images": [asdict(item) for item in items],
    }
    manifest_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return manifest_path
