"""Cau hinh duong dan goc kho ma cho pytest khi chay truc tiep `pytest -q`."""

from __future__ import annotations

from pathlib import Path
import sys


def pytest_configure() -> None:
    """Them thu muc goc kho ma vao sys.path truoc khi thu thap kiem thu.

    Tham so:
        Khong co tham so bo sung.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le nghiep vu.
    """
    thu_muc_goc = str(Path(__file__).resolve().parent.parent)
    if thu_muc_goc not in sys.path:
        sys.path.insert(0, thu_muc_goc)
