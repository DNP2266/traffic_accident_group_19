"""Cac lop co so, giao dien va ngoai le dung chung cho goi du lieu."""

from abc import ABC, abstractmethod
from typing import Any


class LoiDuAnError(Exception):
    """Ngoai le co so cho cac loi nghiep vu cua du an."""


class TepKhongTonTaiError(LoiDuAnError):
    """Duong dan hoac tep du lieu khong ton tai."""


class LoiCauHinhError(LoiDuAnError):
    """Tep cau hinh sai cu phap, thieu muc bat buoc hoac gia tri khong hop le."""


class DuLieuRongError(LoiDuAnError):
    """Bang du lieu khong co ban ghi hoac khong co du lieu de xu ly."""


class LoiNapDuLieuError(LoiDuAnError):
    """Khong the nap du lieu tu nguon hoac dinh dang khong ho tro."""


class ThieuCotError(LoiDuAnError):
    """Bang du lieu thieu mot hoac nhieu cot bat buoc."""


class GiaTriThieuToanBoError(LoiDuAnError):
    """Mot cot bat buoc chi chua gia tri thieu."""


class LoiLamSachError(LoiDuAnError):
    """Co loi khi lam sach hoac chuan hoa du lieu."""


class LoiPhanTichError(LoiDuAnError):
    """Tham so hoac du lieu khong hop le trong giai doan phan tich."""


class BoNapDuLieu(ABC):
    """Giao dien co so cho cac lop doc mot dinh dang du lieu."""

    @abstractmethod
    def doc(self) -> Any:
        """Doc du lieu tu nguon va tra ve bang du lieu.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Bang du lieu (DataFrame) doc duoc tu nguon.

        Ngoai le:
            LoiNapDuLieuError: Khi khong the doc du lieu tu nguon.
        """


class XuLyDuLieu(ABC):
    """Lop co so cho cac thao tac xu ly du lieu."""

    @abstractmethod
    def thuc_hien(self) -> Any:
        """Thuc hien thao tac xu ly du lieu."""
        pass


class PhanTichDuLieu(XuLyDuLieu):
    """Lop co so cho cac thao tac phan tich du lieu."""

    @abstractmethod
    def phan_tich(self, du_lieu: Any) -> Any:
        """Phan tich du lieu dau vao."""
        pass
