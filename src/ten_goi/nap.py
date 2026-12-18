"""Cac bo nap du lieu CSV / Excel, dung chung giao dien trong lop_co_so."""

from abc import abstractmethod
from collections.abc import Iterable
import logging
from pathlib import Path
from typing import Any

import pandas as pd

from .lop_co_so import (
    BoNapDuLieu,
    DuLieuRongError,
    LoiNapDuLieuError,
    TepKhongTonTaiError,
)

nhat_ky = logging.getLogger(__name__)

MA_HOA_MAC_DINH: tuple[str, ...] = ("utf-8-sig", "latin1")


class BoNapTep(BoNapDuLieu):
    """Lop co so cho cac bo nap doc tu mot tep tren dia."""

    def __init__(self, duong_dan: str | Path) -> None:
        """Khoi tao bo nap tep va kiem tra su ton tai cua tep.

        Tham so:
            duong_dan: Duong dan toi tep du lieu tren dia.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            TepKhongTonTaiError: Khi duong dan khong ton tai hoac khong phai tep.
        """
        self._duong_dan = Path(duong_dan)

        if not self._duong_dan.is_file():
            raise TepKhongTonTaiError(f"Khong tim thay tep: {self._duong_dan}")

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan den tep du lieu."""
        return self._duong_dan

    @staticmethod
    def ho_tro(duong_dan: str | Path) -> bool:
        """Kiem tra duong dan co tro toi mot tep ton tai hay khong.

        Tham so:
            duong_dan: Duong dan can kiem tra.

        Tra ve:
            True neu la tep ton tai, nguoc lai False.

        Ngoai le:
            Khong phat sinh ngoai le nghiep vu.
        """
        return Path(duong_dan).is_file()

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc du lieu tu nguon cu the theo giao dien BoNapDuLieu.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            DataFrame chua du lieu doc tu tep.

        Ngoai le:
            LoiNapDuLieuError: Khi khong the doc tep du lieu.
        """

    def nap(self) -> pd.DataFrame:
        """Doc du lieu tu tep va kiem tra bang khong rong.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            DataFrame hop le co it nhat mot dong du lieu.

        Ngoai le:
            DuLieuRongError: Khi bang du lieu doc ra khong co dong nao.
            LoiNapDuLieuError: Khi xay ra loi trong qua trinh doc tep.
        """
        df = self.doc()
        if df.empty:
            raise DuLieuRongError(f"Tep khong co du lieu: {self._duong_dan}")
        return df

    def __call__(self) -> pd.DataFrame:
        """Cho phep goi doi tuong bo nap nhu mot ham."""
        return self.nap()

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta gon doi tuong bo nap."""
        return f"{self.__class__.__name__}({self._duong_dan})"


class NapCSV(BoNapTep):
    """Doc du lieu tu tep CSV, thu lan luot cac bang ma hoa."""

    def __init__(
        self,
        duong_dan: str | Path,
        ma_hoa: Iterable[str] = MA_HOA_MAC_DINH,
    ) -> None:
        """Khoi tao bo nap CSV voi danh sach bang ma hoa du phong.

        Tham so:
            duong_dan: Duong dan toi tep CSV.
            ma_hoa: Danh sach cac ten bang ma hoa thu doc lan luot.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            TepKhongTonTaiError: Khi tep CSV khong ton tai.
        """
        super().__init__(duong_dan)
        self._ma_hoa = tuple(ma_hoa)

    def doc(self) -> pd.DataFrame:
        """Doc tep CSV bang cach thu tung bang ma hoa trong danh sach.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            DataFrame doc duoc tu tep CSV.

        Ngoai le:
            LoiNapDuLieuError: Khi tep hong, rong hoac moi bang ma hoa that bai.
        """
        loi_cuoi: Exception | None = None
        for ma_hoa in self._ma_hoa:
            try:
                df = pd.read_csv(
                    self.duong_dan, encoding=ma_hoa, low_memory=False
                )
                nhat_ky.info("Doc %s bang ma hoa %s", self.duong_dan, ma_hoa)
                return df
            except UnicodeDecodeError as loi:
                nhat_ky.warning(
                    "Ma hoa %s that bai voi %s", ma_hoa, self.duong_dan
                )
                loi_cuoi = loi
            except Exception as loi:
                raise LoiNapDuLieuError(
                    f"Loi doc tep CSV {self.duong_dan}: {loi}"
                ) from loi
        raise LoiNapDuLieuError(
            f"Khong doc duoc {self.duong_dan} voi cac ma hoa "
            f"{self._ma_hoa}: {loi_cuoi}"
        ) from loi_cuoi


class NapExcel(BoNapTep):
    """Doc du lieu tu tep Excel."""

    def doc(self) -> pd.DataFrame:
        """Doc trang tinh mac dinh tu tep Excel thanh DataFrame.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            DataFrame doc duoc tu tep Excel.

        Ngoai le:
            LoiNapDuLieuError: Khi tep Excel hong hoac khong the doc.
        """
        try:
            return pd.read_excel(self.duong_dan)
        except Exception as loi:
            raise LoiNapDuLieuError(
                f"Loi doc tep Excel {self.duong_dan}: {loi}"
            ) from loi


def nap_du_lieu(duong_dan: str | Path, ma_hoa: Iterable[str] = MA_HOA_MAC_DINH) -> pd.DataFrame:
    """Nap du lieu tu tep CSV hoac Excel theo duoi tep.

    Tham so:
        duong_dan: Duong dan toi tep CSV hoac Excel can nap.
        ma_hoa: Danh sach bang ma hoa thu lan luot khi doc tep CSV.

    Tra ve:
        DataFrame chua du lieu hop le (khong rong).

    Ngoai le:
        TepKhongTonTaiError: Khi tep khong ton tai.
        DuLieuRongError: Khi tep chi co tieu de, khong co dong du lieu.
        LoiNapDuLieuError: Khi dinh dang tep khong duoc ho tro hoac loi doc.
    """
    duong_dan = Path(duong_dan)
    dinh_dang = duong_dan.suffix.lower()

    if dinh_dang == ".csv":
        bo_nap: BoNapTep = NapCSV(duong_dan, ma_hoa)
    elif dinh_dang in (".xlsx", ".xls"):
        bo_nap = NapExcel(duong_dan)
    else:
        raise LoiNapDuLieuError(
            f"Dinh dang tep khong duoc ho tro: {dinh_dang}"
        )

    return bo_nap()


def nap_theo_cau_hinh(cau_hinh: Any) -> dict[str, pd.DataFrame]:
    """Nap hai nguon du lieu (tai_nan, phuong_tien) theo CauHinhDuAn.

    Tham so:
        cau_hinh: Doi tuong cau hinh cung cap phuong thuc lay() va duong_dan().

    Tra ve:
        Tu dien gom hai khoa 'tai_nan' va 'phuong_tien' ung voi hai DataFrame.

    Ngoai le:
        TepKhongTonTaiError: Khi mot trong hai tep du lieu khong ton tai.
        LoiNapDuLieuError: Khi doc tep that bai.
    """
    ma_hoa = cau_hinh.lay("nap", "ma_hoa_thu_tu", mac_dinh=MA_HOA_MAC_DINH)
    ket_qua: dict[str, pd.DataFrame] = {}
    for ten in ("tai_nan", "phuong_tien"):
        duong_dan = cau_hinh.duong_dan("du_lieu", ten)
        ket_qua[ten] = nap_du_lieu(duong_dan, ma_hoa)
        nhat_ky.info("Nap %s: %d dong, %d cot", ten, *ket_qua[ten].shape)
    return ket_qua
