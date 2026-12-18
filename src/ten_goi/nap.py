"""Cac bo nap du lieu CSV / Excel, dung chung giao dien trong lop_co_so."""

import logging
from abc import abstractmethod
from pathlib import Path

import pandas as pd

from .lop_co_so import (
    BoNapDuLieu,
    DuLieuRongError,
    LoiNapDuLieuError,
    TepKhongTonTaiError,
)

nhat_ky = logging.getLogger(__name__)

MA_HOA_MAC_DINH = ("utf-8-sig", "latin1")


class BoNapTep(BoNapDuLieu):
    """Lop co so cho cac bo nap doc tu mot tep tren dia."""

    def __init__(self, duong_dan: str | Path):
        self._duong_dan = Path(duong_dan)

        if not self._duong_dan.is_file():
            raise TepKhongTonTaiError(f"Khong tim thay tep: {self._duong_dan}")

    @property
    def duong_dan(self) -> Path:
        """Duong dan den tep du lieu."""
        return self._duong_dan

    @staticmethod
    def ho_tro(duong_dan: str | Path) -> bool:
        """Kiem tra tep co ton tai hay khong."""
        return Path(duong_dan).is_file()

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc du lieu tu nguon cu the (giao dien BoNapDuLieu)."""
        ...

    def nap(self) -> pd.DataFrame:
        """Doc du lieu va kiem tra bang khong rong."""
        df = self.doc()
        if df.empty:
            raise DuLieuRongError(f"Tep khong co du lieu: {self._duong_dan}")
        return df

    def __call__(self) -> pd.DataFrame:
        """Cho phep goi doi tuong nhu mot ham."""
        return self.nap()

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self._duong_dan})"


class NapCSV(BoNapTep):
    """Doc du lieu tu tep CSV, thu lan luot cac ma hoa."""

    def __init__(self, duong_dan: str | Path, ma_hoa=MA_HOA_MAC_DINH):
        super().__init__(duong_dan)
        self._ma_hoa = tuple(ma_hoa)

    def doc(self) -> pd.DataFrame:
        loi_cuoi: Exception | None = None
        for ma_hoa in self._ma_hoa:
            try:
                df = pd.read_csv(self.duong_dan, encoding=ma_hoa, low_memory=False)
                nhat_ky.info("Doc %s bang ma hoa %s", self.duong_dan, ma_hoa)
                return df
            except UnicodeDecodeError as loi:
                nhat_ky.warning("Ma hoa %s that bai voi %s", ma_hoa, self.duong_dan)
                loi_cuoi = loi
            except Exception as loi:
                raise LoiNapDuLieuError(
                    f"Loi doc tep CSV {self.duong_dan}: {loi}"
                ) from loi
        raise LoiNapDuLieuError(
            f"Khong doc duoc {self.duong_dan} voi cac ma hoa {self._ma_hoa}: {loi_cuoi}"
        ) from loi_cuoi


class NapExcel(BoNapTep):
    """Doc du lieu tu tep Excel."""

    def doc(self) -> pd.DataFrame:
        try:
            return pd.read_excel(self.duong_dan)
        except Exception as loi:
            raise LoiNapDuLieuError(
                f"Loi doc tep Excel {self.duong_dan}: {loi}"
            ) from loi


def nap_du_lieu(duong_dan: str | Path, ma_hoa=MA_HOA_MAC_DINH) -> pd.DataFrame:
    """Nap du lieu tu tep CSV hoac Excel."""
    duong_dan = Path(duong_dan)
    dinh_dang = duong_dan.suffix.lower()

    if dinh_dang == ".csv":
        bo_nap = NapCSV(duong_dan, ma_hoa)
    elif dinh_dang in (".xlsx", ".xls"):
        bo_nap = NapExcel(duong_dan)
    else:
        raise LoiNapDuLieuError(f"Dinh dang tep khong duoc ho tro: {dinh_dang}")

    return bo_nap()


def nap_theo_cau_hinh(cau_hinh) -> dict[str, pd.DataFrame]:
    """Nap 2 nguon (tai_nan, phuong_tien) theo DocCauHinh.

    Tra ve {"tai_nan": DataFrame, "phuong_tien": DataFrame}.
    """
    ma_hoa = cau_hinh.lay("nap", "ma_hoa_thu_tu", mac_dinh=MA_HOA_MAC_DINH)
    ket_qua = {}
    for ten in ("tai_nan", "phuong_tien"):
        duong_dan = cau_hinh.duong_dan("du_lieu", ten)
        ket_qua[ten] = nap_du_lieu(duong_dan, ma_hoa)
        nhat_ky.info("Nap %s: %d dong, %d cot", ten, *ket_qua[ten].shape)
    return ket_qua
