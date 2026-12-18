"""Cau hinh du an: ham doc_cau_hinh (doc YAML) va lop CauHinhDuAn (giu cau hinh)."""

import logging
from pathlib import Path
from typing import Any, Iterable

import yaml

from .lop_co_so import LoiCauHinhError, TepKhongTonTaiError

nhat_ky = logging.getLogger(__name__)

DUONG_DAN_MAC_DINH = Path("cau_hinh.yaml")

# Cac giai doan duoc kiem tra mac dinh.
GIAI_DOAN_MAC_DINH = ("nap", "hop_nhat")

# Duong dan khoa (long nhau) bat buoc phai co cho tung giai doan.
MUC_BAT_BUOC: dict[str, tuple[tuple[str, ...], ...]] = {
    "nap": (
        ("seed",),
        ("duong_dan", "du_lieu", "tai_nan"),
        ("duong_dan", "du_lieu", "phuong_tien"),
        ("duong_dan", "ket_qua", "thu_muc"),
        ("duong_dan", "ket_qua", "nhat_ky"),
        ("nguon_du_lieu", "tai_nan", "cot_bat_buoc"),
        ("nguon_du_lieu", "phuong_tien", "cot_bat_buoc"),
        ("nap", "ma_hoa_thu_tu"),
    ),
    "hop_nhat": (
        ("hop_nhat", "bang_chinh"),
        ("hop_nhat", "bang_phu"),
        ("hop_nhat", "khoa"),
        ("hop_nhat", "kieu"),
        ("hop_nhat", "validate"),
        ("hop_nhat", "hau_to_cot"),
        ("duong_dan", "du_lieu", "trung_gian"),
        ("nap", "tep_trung_gian_hop_nhat"),
    ),
    "lam_sach": (
        ("lam_sach", "gia_tri_thieu"),
        ("lam_sach", "kieu_du_lieu_sai"),
        ("lam_sach", "chuan_hoa_danh_muc"),
        ("duong_dan", "du_lieu", "da_lam_sach"),
    ),
    "phan_tich": (
        ("phan_tich", "cot_gio"),
        ("phan_tich", "cot_thu"),
        ("phan_tich", "cot_loai_duong"),
        ("phan_tich", "cot_loai_phuong_tien"),
        ("phan_tich", "cot_muc_do"),
        ("phan_tich", "thu_tu_thu"),
        ("phan_tich", "khung_gio"),
        ("duong_dan", "ket_qua", "bang"),
        ("duong_dan", "ket_qua", "tom_tat"),
    ),
    "bieu_do": (
        ("bieu_do", "dpi"),
        ("bieu_do", "kich_thuoc_mac_dinh"),
        ("bieu_do", "ten_tep"),
        ("duong_dan", "ket_qua", "hinh"),
    ),
}

# (khoa, la_tep): la_tep=True thi chi tao thu muc cha.
_THU_MUC_CAN_TAO = (
    (("duong_dan", "du_lieu", "trung_gian"), False),
    (("duong_dan", "du_lieu", "da_lam_sach"), True),
    (("duong_dan", "ket_qua", "thu_muc"), False),
    (("duong_dan", "ket_qua", "hinh"), False),
    (("duong_dan", "ket_qua", "bang"), False),
    (("duong_dan", "ket_qua", "tom_tat"), True),
    (("duong_dan", "ket_qua", "nhat_ky"), True),
)

_THIEU = object()


def _lay_long(du_lieu: Any, khoa: Iterable[str]) -> Any:
    """Lay gia tri long nhau; tra ve _THIEU neu khong co."""
    hien_tai = du_lieu
    for k in khoa:
        if not isinstance(hien_tai, dict) or k not in hien_tai:
            return _THIEU
        hien_tai = hien_tai[k]
    return hien_tai


class _TrinhNapYAML(yaml.SafeLoader):
    """SafeLoader giu khoa xuat hien DAU TIEN khi bi trung khoa va ghi canh bao.

    PyYAML mac dinh am tham lay khoa xuat hien CUOI (vi du khoa
    `nguon_du_lieu` khai bao hai lan trong cau_hinh.yaml).
    """

    def construct_mapping(self, node, deep=False):
        mapping = {}
        for nut_khoa, nut_gia_tri in node.value:
            khoa = self.construct_object(nut_khoa, deep=True)
            gia_tri = self.construct_object(nut_gia_tri, deep=deep)
            if khoa in mapping:
                nhat_ky.warning(
                    "Khoa bi trung trong cau hinh: '%s' (dong %d) - "
                    "giu gia tri dau tien, bo qua gia tri sau.",
                    khoa,
                    nut_khoa.start_mark.line + 1,
                )
                continue
            mapping[khoa] = gia_tri
        return mapping


class CauHinhDuAn:
    """Cau hinh du an: giu dict da doc, kiem tra va cung cap cach truy cap."""

    def __init__(
        self,
        du_lieu: dict[str, Any],
        duong_dan_tep: str | Path,
        giai_doan: Iterable[str] = GIAI_DOAN_MAC_DINH,
    ):
        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError("Du lieu cau hinh phai la mot dict")
        self._du_lieu = du_lieu
        self._duong_dan_tep = Path(duong_dan_tep)
        self.kiem_tra(*giai_doan)

    # ------------------------------------------------------------------
    # Kiem tra
    # ------------------------------------------------------------------
    def kiem_tra(self, *giai_doan: str) -> None:
        """Kiem tra muc bat buoc cua tung giai doan (goi them khi can)."""
        thieu: list[str] = []
        for gd in giai_doan:
            if gd not in MUC_BAT_BUOC:
                raise LoiCauHinhError(
                    f"Giai doan khong hop le: '{gd}'. Hop le: {list(MUC_BAT_BUOC)}"
                )
            for khoa in MUC_BAT_BUOC[gd]:
                if _lay_long(self._du_lieu, khoa) is _THIEU:
                    thieu.append(f"{gd}: {'.'.join(khoa)}")

        if thieu:
            raise LoiCauHinhError(
                f"Cau hinh ({self._duong_dan_tep}) thieu cac muc bat buoc:\n  - "
                + "\n  - ".join(thieu)
            )

        seed = self._du_lieu.get("seed")
        if seed is not None and (not isinstance(seed, int) or isinstance(seed, bool)):
            raise LoiCauHinhError(f"'seed' phai la so nguyen, dang la: {seed!r}")

    # ------------------------------------------------------------------
    # Truy cap
    # ------------------------------------------------------------------
    @property
    def du_lieu(self) -> dict[str, Any]:
        """Dict cau hinh goc."""
        return self._du_lieu

    @property
    def thu_muc_goc(self) -> Path:
        """Thu muc chua tep cau hinh; duong dan tuong doi tinh tu day."""
        return self._duong_dan_tep.resolve().parent

    @property
    def seed(self) -> int:
        return int(self.lay("seed"))

    # --- Cac muc cap cao nhat theo cau_hinh.yaml ---------------------
    @property
    def nhom(self) -> str:
        return str(self.lay("nhom", mac_dinh=""))

    @property
    def thanh_vien(self) -> list[str]:
        return list(self.lay("thanh_vien", mac_dinh=[]))

    @property
    def cau_hoi(self) -> str:
        return str(self.lay("cau_hoi", mac_dinh="")).strip()

    @property
    def hop_nhat(self) -> dict[str, Any]:
        return self.lay("hop_nhat")

    @property
    def lam_sach(self) -> dict[str, Any]:
        return self.lay("lam_sach")

    @property
    def phan_tich(self) -> dict[str, Any]:
        return self.lay("phan_tich")

    @property
    def bieu_do(self) -> dict[str, Any]:
        return self.lay("bieu_do")

    @property
    def ma_hoa_thu_tu(self) -> list[str]:
        return list(self.lay("nap", "ma_hoa_thu_tu"))

    def nguon(self, ten: str) -> dict[str, Any]:
        """Mo ta nguon du lieu ('tai_nan' hoac 'phuong_tien')."""
        return self.lay("nguon_du_lieu", ten)

    def cot_bat_buoc(self, ten: str) -> list[str]:
        return list(self.nguon(ten)["cot_bat_buoc"])

    def cot_su_dung(self, ten: str) -> list[str]:
        return list(self.nguon(ten).get("cot_su_dung", self.cot_bat_buoc(ten)))

    def duong_dan_bieu_do(self, ma: str) -> Path:
        """Duong dan day du cua hinh, vi du duong_dan_bieu_do("nhiet_gio_thu")."""
        return self.duong_dan("ket_qua", "hinh") / self.lay("bieu_do", "ten_tep", ma)

    def lay(self, *khoa: str, mac_dinh: Any = _THIEU) -> Any:
        """Lay gia tri long nhau, vi du: lay("nap", "ma_hoa_thu_tu").

        Khong co khoa va khong dat `mac_dinh` thi nem LoiCauHinhError.
        """
        gia_tri = _lay_long(self._du_lieu, khoa)
        if gia_tri is _THIEU:
            if mac_dinh is _THIEU:
                raise LoiCauHinhError(f"Khong co muc cau hinh: {'.'.join(khoa)}")
            return mac_dinh
        return gia_tri

    def duong_dan_tuyet_doi(self, *khoa: str) -> Path:
        """Gia tri (chuoi duong dan) o `khoa`, doi thanh duong dan tuyet doi."""
        gia_tri = self.lay(*khoa)
        if not isinstance(gia_tri, (str, Path)):
            raise LoiCauHinhError(f"Muc {'.'.join(khoa)} khong phai duong dan: {gia_tri!r}")
        duong_dan = Path(gia_tri)
        return duong_dan if duong_dan.is_absolute() else self.thu_muc_goc / duong_dan

    def duong_dan(self, *khoa: str) -> Path:
        """Duong dan tuyet doi trong muc `duong_dan`, vi du duong_dan("ket_qua", "hinh")."""
        return self.duong_dan_tuyet_doi("duong_dan", *khoa)

    def tao_thu_muc(self) -> None:
        """Tao cac thu muc dau ra (interim, processed, ket_qua, hinh, bang...)."""
        for khoa, la_tep in _THU_MUC_CAN_TAO:
            if _lay_long(self._du_lieu, khoa) is _THIEU:
                continue
            duong_dan = self.duong_dan_tuyet_doi(*khoa)
            (duong_dan.parent if la_tep else duong_dan).mkdir(parents=True, exist_ok=True)

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self._duong_dan_tep})"


def doc_cau_hinh(
    duong_dan: str | Path = DUONG_DAN_MAC_DINH,
    giai_doan: Iterable[str] = GIAI_DOAN_MAC_DINH,
) -> CauHinhDuAn:
    """Doc tep YAML, kiem tra cac giai doan yeu cau, tra ve CauHinhDuAn."""
    duong_dan = Path(duong_dan)

    if not duong_dan.is_file():
        raise TepKhongTonTaiError(f"Khong tim thay tep cau hinh: {duong_dan}")

    try:
        with duong_dan.open(encoding="utf-8") as tep:
            noi_dung = yaml.load(tep, Loader=_TrinhNapYAML)
    except yaml.YAMLError as loi:
        raise LoiCauHinhError(f"Sai cu phap YAML trong {duong_dan}: {loi}") from loi

    if not isinstance(noi_dung, dict):
        raise LoiCauHinhError(f"Tep cau hinh phai la mot dict: {duong_dan}")

    return CauHinhDuAn(noi_dung, duong_dan, giai_doan)
