from __future__ import annotations

import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from docker_image_downloader.cli import parse_items, parse_list
from docker_image_downloader.downloader import archive_name_for, normalize_image_name, normalize_platform_name


class DownloaderTests(unittest.TestCase):
    def test_parse_images_supports_commas_spaces_and_newlines(self) -> None:
        self.assertEqual(
            parse_items("hello-world, alpine:3.20\nbusybox  ubuntu:24.04"),
            ["hello-world", "alpine:3.20", "busybox", "ubuntu:24.04"],
        )

    def test_parse_list_combines_cli_values(self) -> None:
        self.assertEqual(parse_list(["hello-world", "alpine:3.20, busybox"]), ["hello-world", "alpine:3.20", "busybox"])

    def test_normalize_image_name_keeps_safe_characters(self) -> None:
        self.assertEqual(normalize_image_name("ghcr.io/org/app:1.2.3"), "ghcr.io_org_app_1.2.3")

    def test_normalize_platform_name_keeps_safe_characters(self) -> None:
        self.assertEqual(normalize_platform_name("linux/arm64"), "linux_arm64")

    def test_archive_name_for_uses_gz_suffix(self) -> None:
        self.assertEqual(archive_name_for("hello-world", "linux/amd64"), "hello-world__linux_amd64.tar.gz")
