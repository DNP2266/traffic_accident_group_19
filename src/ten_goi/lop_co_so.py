"""Các lớp trừu tượng và lớp dùng chung."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class LoiDuAnError(Exception):
    """Lop ngoai le goc cho moi loi do chuong trinh chu dong phat ra.

    Tham so:
        thong_diep: noi dung mo ta loi cu the (tep nao, cot nao).

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """


class LoiCauHinhError(LoiDuAnError):
    """Phat ra khi tep cau hinh thieu khoa, sai kieu hoac chua duong dan tuyet doi.

    Tham so:
        thong_diep: mo ta chi tiet loi cau hinh.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """


class LoiDuLieuError(LoiDuAnError):
    """Phat ra khi tep du lieu khong ton tai, rong hoac khong doc duoc.

    Tham so:
        thong_diep: mo ta chi tiet loi du lieu va duong dan tep.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """


class ThieuCotError(LoiDuLieuError):
    """Phat ra khi bang du lieu thieu mot hoac nhieu cot bat buoc.

    Tham so:
        thong_diep: mo ta danh sach ten cot bi thieu va nguon du lieu.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """


class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho moi bo nap du lieu.

    Tham so:
        duong_dan: duong dan tuong doi hoac Path toi tep nguon.
        bang_ma: bang ma ky tu dung khi doc tep (mac dinh la 'utf-8').

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(self, duong_dan: str | Path, bang_ma: str = "utf-8") -> None:
        self._duong_dan = Path(duong_dan)
        self._bang_ma = bang_ma

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan tep du lieu nguon dang doi tuong Path.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path tro toi tep du lieu nguon.

        Ngoai le:
            Khong co.
        """
        return self._duong_dan

    @property
    def bang_ma(self) -> str:
        """Tra ve ten bang ma ky tu cua tep du lieu nguon.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi ten bang ma (vi du: 'utf-8', 'windows-1252').

        Ngoai le:
            Khong co.
        """
        return self._bang_ma

    @abstractmethod
    def cot_bat_buoc(self) -> tuple[str, ...]:
        """Khai bao danh sach cac cot bat buoc phai co trong nguon du lieu.

        Tham so:
            Khong co.

        Tra ve:
            Tuple chua ten cac cot bat buoc cua nguon.

        Ngoai le:
            Khong co.
        """

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Nap du lieu tu nguon va tra ve bang DataFrame da kiem tra cot.

        Tham so:
            Khong co.

        Tra ve:
            Bang DataFrame chua du lieu cua nguon.

        Ngoai le:
            LoiDuLieuError: khi tep khong ton tai, rong hoac khong doc duoc.
            ThieuCotError: khi tep thieu mot hoac nhieu cot trong cot_bat_buoc.
        """

    def kiem_tra_tep(self) -> Path:
        """Kiem tra tep nguon ton tai va la tep hop le truoc khi doc.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path da xac thuc ton tai.

        Ngoai le:
            LoiDuLieuError: khi duong dan khong ton tai hoac khong phai la tep.
        """
        if not self._duong_dan.exists():
            raise LoiDuLieuError(
                f"Khong tim thay tep du lieu nguon: {self._duong_dan}"
            )
        if not self._duong_dan.is_file():
            raise LoiDuLieuError(
                f"Duong dan khong phai la tep hop le: {self._duong_dan}"
            )
        return self._duong_dan

    def kiem_tra_cot(self, df: pd.DataFrame) -> None:
        """Kiem tra bang du lieu du cot bat buoc va khong rong.

        Tham so:
            df: bang DataFrame vua doc tu tep nguon.

        Tra ve:
            Khong co.

        Ngoai le:
            ThieuCotError: khi thieu bat ky cot nao trong cot_bat_buoc().
            LoiDuLieuError: khi bang du lieu khong co dong nao (0 dong).
        """
        thieu = [cot for cot in self.cot_bat_buoc() if cot not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Tep '{self._duong_dan.name}' thieu cot bat buoc: {thieu}"
            )
        if len(df) == 0:
            raise LoiDuLieuError(
                f"Tep du lieu '{self._duong_dan.name}' rong (0 dong)."
            )

    def __repr__(self) -> str:
        """Tao chuoi bieu dien doi tuong bo nap ro rang, de go lai.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop, duong dan va bang ma.

        Ngoai le:
            Khong co.
        """
        return (
            f"{type(self).__name__}("
            f"duong_dan={str(self._duong_dan)!r}, bang_ma={self._bang_ma!r})"
        )
