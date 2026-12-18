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


class BuocLamSach(ABC):
    """Giao dien co so cho tung buoc trong quy trinh lam sach."""

    @property
    @abstractmethod
    def ten_buoc(self) -> str:
        """Tra ve ten dinh danh cua buoc lam sach."""

    @abstractmethod
    def ap_dung(self, du_lieu: Any) -> Any:
        """Ap dung buoc lam sach len du lieu dau vao.

        Tham so:
            du_lieu: Bang du lieu can lam sach.

        Tra ve:
            Bang du lieu sau khi ap dung buoc lam sach.

        Ngoai le:
            LoiLamSachError: Khi du lieu khong hop le cho buoc lam sach.
        """


class XuLyDuLieu(ABC):
    """Lop co so truu tuong cho cac thao tac xu ly du lieu."""

    @abstractmethod
    def thuc_hien(self) -> Any:
        """Thuc hien thao tac xu ly du lieu chinh cua lop con.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Ket qua sau khi thuc hien thao tac xu ly du lieu.

        Ngoai le:
            LoiDuAnError: Khi xay ra loi nghiep vu trong qua trinh xu ly.
        """


class DocDuLieu(XuLyDuLieu):
    """Lop co so cho cac thao tac doc du lieu tu nguon."""

    @abstractmethod
    def doc(self, duong_dan: Any) -> Any:
        """Doc du lieu tu duong dan nguon duoc chi dinh.

        Tham so:
            duong_dan: Duong dan toi tep hoac nguon du lieu.

        Tra ve:
            Du lieu doc duoc tu nguon.

        Ngoai le:
            LoiNapDuLieuError: Khi khong the doc du lieu tu nguon.
        """


class LamSachDuLieu(XuLyDuLieu):
    """Lop co so cho cac thao tac lam sach du lieu."""

    @abstractmethod
    def lam_sach(self, du_lieu: Any) -> Any:
        """Lam sach du lieu dau vao theo quy tac cua lop con.

        Tham so:
            du_lieu: Du lieu tho dau vao can lam sach.

        Tra ve:
            Du lieu da duoc lam sach.

        Ngoai le:
            LoiLamSachError: Khi du lieu dau vao khong hop le.
        """


class PhanTichDuLieu(XuLyDuLieu):
    """Lop co so cho cac thao tac phan tich du lieu."""

    @abstractmethod
    def phan_tich(self, du_lieu: Any) -> Any:
        """Thuc hien phan tich tren bang du lieu dau vao.

        Tham so:
            du_lieu: Bang du lieu da lam sach phuc vu phan tich.

        Tra ve:
            Ket qua phan tich (DataFrame, Series hoac tu dien chi so).

        Ngoai le:
            LoiPhanTichError: Khi du lieu hoac tham so phan tich khong hop le.
        """
