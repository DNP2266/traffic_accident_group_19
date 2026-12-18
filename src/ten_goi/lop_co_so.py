"""
Cac lop co so, giao dien va ngoai le dung chung cho goi du lieu.
"""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd




class LoiDuAnError(Exception):
    """Ngoai le co so cua du an."""


class TepKhongTonTaiError(LoiDuAnError):
    """Tep du lieu khong ton tai."""


class DuLieuRongError(LoiDuAnError):
    """Du lieu khong co ban ghi."""


class LoiNapDuLieuError(LoiDuAnError):
    """Loi trong qua trinh nap du lieu."""


class ThieuCotError(LoiDuAnError):
    """Du lieu thieu cot bat buoc."""


class GiaTriThieuToanBoError(LoiDuAnError):
    """Cot chi chua gia tri thieu."""


class LoiLamSachError(LoiDuAnError):
    """Loi trong qua trinh lam sach."""


class LoiPhanTichError(LoiDuAnError):
    """Loi trong qua trinh phan tich."""




class BoNapDuLieu(ABC):
    """Lop co so cho cac bo nap du lieu."""

    def __init__(self, duong_dan: str | Path):
        self._duong_dan = Path(duong_dan)

        if not self._duong_dan.is_file():
            raise TepKhongTonTaiError(
                f"Khong tim thay tep: {self._duong_dan}"
            )

    @property
    def duong_dan(self) -> Path:
        return self._duong_dan

    @staticmethod
    def ho_tro(duong_dan: str | Path) -> bool:
        return Path(duong_dan).is_file()

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Nap du lieu tu nguon cu the."""
        pass

    def __call__(self) -> pd.DataFrame:
        return self.nap()

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self._duong_dan})"



class BuocLamSach(ABC):

    @property
    @abstractmethod
    def ten_buoc(self) -> str:
        pass

    @abstractmethod
    def ap_dung(self, du_lieu: pd.DataFrame) -> pd.DataFrame:
        pass


class XuLyDuLieu(ABC):

    @abstractmethod
    def thuc_hien(self, du_lieu: pd.DataFrame):
        pass


class LamSachDuLieu(XuLyDuLieu):

    @abstractmethod
    def lam_sach(self, du_lieu: pd.DataFrame):
        pass

    def thuc_hien(self, du_lieu: pd.DataFrame):
        return self.lam_sach(du_lieu)


class PhanTichDuLieu(XuLyDuLieu):

    @abstractmethod
    def phan_tich(self, du_lieu: pd.DataFrame):
        pass

    def thuc_hien(self, du_lieu: pd.DataFrame):
        return self.phan_tich(du_lieu)
