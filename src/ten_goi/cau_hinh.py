"""Đọc và kiểm tra cấu hình từ cau_hinh.yaml."""


from copy import deepcopy
from pathlib import Path

from .lop_co_so import LoiCauHinhError

ANH_XA_LOAI_XE_MAC_DINH: dict[str, str] = {
    "Car": "O to con",
    "Taxi/Private hire car": "Taxi",
    "Motorcycle 50cc and under": "Xe may",
    "Motorcycle 125cc and under": "Xe may",
    "Motorcycle over 125cc and up to 500cc": "Xe may",
    "Motorcycle over 500cc": "Xe may",
    "Motorcycle - unknown cc": "Xe may",
    "Electric motorcycle": "Xe may",
    "109": "Xe may",
    "Van / Goods 3.5 tonnes mgw or under": "Xe tai / Van",
    "Goods over 3.5t. and under 7.5t": "Xe tai / Van",
    "Goods 7.5 tonnes mgw and over": "Xe tai / Van",
    "Goods vehicle - unknown weight": "Xe tai / Van",
    "106": "Xe tai / Van",
    "108": "Xe tai / Van",
    "Bus or coach (17 or more pass seats)": "Xe buyt / Khach",
    "Minibus (8 - 16 passenger seats)": "Xe buyt / Khach",
    "Pedal cycle": "Xe dap",
    "Agricultural vehicle": "Khac",
    "Other vehicle": "Khac",
    "Mobility scooter": "Khac",
    "Ridden horse": "Khac",
    "Tram": "Khac",
}

ANH_XA_LOAI_DUONG_MAC_DINH: dict[str, str] = {
    "Single carriageway": "Duong don (Single)",
    "Dual carriageway": "Duong doi (Dual)",
    "Roundabout": "Vong xuyen",
    "One way street": "Duong mot chieu",
    "Slip road": "Duong nhanh (Slip)",
}

ANH_XA_THOI_TIET_MAC_DINH: dict[str, str] = {
    "Fine no high winds": "Quang dang",
    "Fine + high winds": "Quang dang + gio manh",
    "Raining no high winds": "Mua",
    "Raining + high winds": "Mua + gio manh",
    "Snowing no high winds": "Tuyet",
    "Snowing + high winds": "Tuyet + gio manh",
    "Fog or mist": "Suong mu",
    "Other": "Khac",
}

CAU_HINH_MAC_DINH: dict[str, dict] = {
    "du_an": {
        "nhom": "19",
        "thanh_vien": ["24280114", "TV2_MSSV", "TV3_MSSV", "TV4_MSSV"],
        "de_tai": (
            "M\u1ee9c \u0111\u1ed9 nghi\u00eam tr\u1ecdng c\u1ee7a c\u00e1c v\u1ee5 "
            "tai n\u1ea1n giao th\u00f4ng t\u1ea1i V\u01b0\u01a1ng qu\u1ed1c Anh "
            "thay \u0111\u1ed5i nh\u01b0 th\u1ebf n\u00e0o theo lo\u1ea1i "
            "\u0111\u01b0\u1eddng, \u0111\u1eb7c \u0111i\u1ec3m ph\u01b0\u01a1ng "
            "ti\u1ec7n, y\u1ebfu t\u1ed1 th\u1eddi gian v\u00e0 \u0111i\u1ec1u "
            "ki\u1ec7n m\u00f4i tr\u01b0\u1eddng trong giai \u0111o\u1ea1n "
            "2005\u20132017?"
        ),
        "cau_hoi": (
            "T\u1ef7 l\u1ec7 v\u1ee5 c\u00f3 ng\u01b0\u1eddi ch\u1ebft "
            "ho\u1eb7c b\u1ecb th\u01b0\u01a1ng n\u1eb7ng kh\u00e1c nhau "
            "th\u1ebf n\u00e0o gi\u1eefa c\u00e1c nh\u00f3m tu\u1ed5i xe "
            "v\u00e0 gi\u1eefa c\u00e1c lo\u1ea1i \u0111\u01b0\u1eddng, "
            "v\u00e0 t\u1ed5 h\u1ee3p n\u00e0o c\u00f3 t\u1ef7 l\u1ec7 "
            "cao nh\u1ea5t \u1edf Anh trong giai \u0111o\u1ea1n 2005-2017?"
        ),
        "pham_vi_nam_hop_nhat": "2005-2016",
        "seed": 20262,
    },
    "duong_dan": {
        "du_lieu_tai_nan": "data/raw/Accident_Information.csv",
        "du_lieu_phuong_tien": "data/raw/Vehicle_Information.csv",
        "thu_muc_external": "data/external",
        "thu_muc_interim": "data/interim",
        "thu_muc_processed": "data/processed",
        "tep_trung_gian": "data/interim/du_lieu_hop_nhat.csv",
        "tep_thong_ke_tuyen": "data/interim/thong_ke_tuyen.json",
        "tep_da_lam_sach": "data/processed/du_lieu_sach.csv",
        "thu_muc_hinh": "ket_qua/hinh",
        "thu_muc_bang": "ket_qua/bang",
        "tep_tom_tat": "ket_qua/tom_tat.json",
        "tep_nhat_ky": "ket_qua/nhat_ky.log",
    },
    "nap_du_lieu": {
        "ten_tep_tai_nan": "Accident_Information.csv",
        "ten_tep_phuong_tien": "Vehicle_Information.csv",
        "bang_ma_tai_nan": "utf-8",
        "bang_ma_phuong_tien": "windows-1252",
        "khoa_ghep": "Accident_Index",
    },
    "lam_sach": {
        "nhan_thieu": [
            "Data missing or out of range",
            "Not known",
            "Unknown",
            "Unclassified",
            "Darkness - lighting unknown",
            "Other/Not known (2005-10)",
            "NA",
            "",
        ],
        "khoa_khu_trung": ["Accident_Index", "Vehicle_Reference"],
        "cot_bat_buoc": [
            "Accident_Index",
            "Vehicle_Reference",
            "Date",
            "Time",
            "Year",
            "Accident_Severity",
            "Number_of_Casualties",
            "Road_Type",
            "Vehicle_Type",
        ],
        "cot_loai_dong_khi_thieu": [
            "Accident_Index",
            "Vehicle_Reference",
            "Date",
            "Time",
            "Accident_Severity",
        ],
        "toc_do_hop_le": [20, 30, 40, 50, 60, 70],
        "tuoi_xe_min": 0,
        "tuoi_xe_max": 50,
        "dung_tich_min": 49,
        "dung_tich_max": 20000,
        "muc_nghiem_trong": ["Fatal", "Serious"],
        "anh_xa_loai_xe": ANH_XA_LOAI_XE_MAC_DINH,
        "anh_xa_loai_duong": ANH_XA_LOAI_DUONG_MAC_DINH,
        "anh_xa_thoi_tiet": ANH_XA_THOI_TIET_MAC_DINH,
    },
    "phan_tich": {
        "co_mau_toi_thieu_to_hop": 30,
        "cot_cap_vu": [
            "Accident_Index",
            "Date",
            "Year",
            "Day_of_Week",
            "Accident_Severity",
            "Road_Type",
            "Speed_limit",
            "Light_Conditions",
            "Weather_Conditions",
            "Road_Surface_Conditions",
            "Urban_or_Rural_Area",
            "gio",
            "khung_gio",
            "nhom_loai_duong",
            "thoi_tiet_chuan",
        ],
        "cot_cap_phuong_tien": [
            "Vehicle_Reference",
            "Vehicle_Type",
            "Age_of_Vehicle",
            "Engine_Capacity_.CC.",
            "Age_Band_of_Driver",
            "Sex_of_Driver",
            "Journey_Purpose_of_Driver",
            "make",
            "nhom_phuong_tien",
            "nhom_tuoi_xe",
        ],
    },
    "bieu_do": {
        "dpi": 150,
    },
}


class CauHinhDuAn:
    """Dong goi va xac thuc toan bo tham so cau hinh cua du an.

    Tham so:
        du_lieu: tu dien tham so cau hinh theo khuon cau_hinh.yaml.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiCauHinhError: khi thieu muc bat buoc, seed sai kieu hoac chua
            duong dan tuyet doi.
    """

    def __init__(self, du_lieu: dict) -> None:
        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError("Du lieu cau hinh phai la mot tu dien.")
        for khoa in ("du_an", "duong_dan"):
            if khoa not in du_lieu or not isinstance(du_lieu[khoa], dict):
                raise LoiCauHinhError(
                    f"Thieu hoac sai dinh dang muc '{khoa}' trong cau hinh."
                )

        du_an = du_lieu["du_an"]
        seed = du_an.get("seed", 20262)
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise LoiCauHinhError(f"Gia tri seed phai la so nguyen: {seed!r}")

        duong_dan = du_lieu["duong_dan"]
        for ten_dd, gia_tri in duong_dan.items():
            if not isinstance(gia_tri, str) or not gia_tri.strip():
                raise LoiCauHinhError(
                    f"Duong dan '{ten_dd}' phai la chuoi khac rong."
                )
            p = Path(gia_tri)
            if (
                p.is_absolute()
                or bool(p.drive)
                or gia_tri.startswith("/")
                or gia_tri.startswith("\\")
            ):
                raise LoiCauHinhError(
                    f"Cam dung duong dan tuyet doi cho '{ten_dd}': {gia_tri}"
                )

        self._du_lieu: dict = deepcopy(du_lieu)

    @classmethod
    def mac_dinh(cls) -> "CauHinhDuAn":
        """Tao doi tuong CauHinhDuAn tu bo tham so chuan mac dinh.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinhDuAn hop le.

        Ngoai le:
            Khong co.
        """
        return cls(CAU_HINH_MAC_DINH)

    @classmethod
    def tu_tep_yaml(cls, duong_dan: str | Path) -> "CauHinhDuAn":
        """Khoi tao CauHinhDuAn tu tep YAML tren dia.

        Tham so:
            duong_dan: duong dan tuong doi toi tep cau_hinh.yaml.

        Tra ve:
            Doi tuong CauHinhDuAn da xac thuc.

        Ngoai le:
            LoiCauHinhError: khi tep khong ton tai hoac noi dung khong hop le.
        """
        noi_dung = doc_cau_hinh(duong_dan)
        gop = deepcopy(CAU_HINH_MAC_DINH)
        for khoa, gia_tri in noi_dung.items():
            if khoa in gop and isinstance(gia_tri, dict):
                for khoa_con, gt_con in gia_tri.items():
                    gop[khoa][khoa_con] = gt_con
            else:
                gop[khoa] = gia_tri
        return cls(gop)

    @property
    def seed(self) -> int:
        """Tra ve gia tri seed co dinh cua du an.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen seed dung cho tai lap ket qua.

        Ngoai le:
            Khong co.
        """
        return int(self._du_lieu["du_an"]["seed"])

    @property
    def khoa_ghep(self) -> str:
        """Tra ve ten cot khoa dung de hop nhat hai nguon du lieu.

        Tham so:
            Khong co.

        Tra ve:
            Ten cot khoa ghep (mac dinh 'Accident_Index').

        Ngoai le:
            Khong co.
        """
        muc_nap = self._du_lieu.get("nap_du_lieu", {})
        if isinstance(muc_nap, dict):
            return str(muc_nap.get("khoa_ghep", "Accident_Index"))
        return "Accident_Index"

    def duong_dan(self, ten_khoa: str) -> Path:
        """Tra ve duong dan tuong doi dang Path theo khoa trong muc duong_dan.

        Tham so:
            ten_khoa: khoa duong dan trong muc duong_dan cua cau hinh.

        Tra ve:
            Doi tuong Path tuong doi.

        Ngoai le:
            LoiCauHinhError: khi ten_khoa khong ton tai trong muc duong_dan.
        """
        bang_dd = self._du_lieu["duong_dan"]
        if ten_khoa not in bang_dd:
            raise LoiCauHinhError(
                f"Khong tim thay khoa duong dan '{ten_khoa}' trong cau hinh."
            )
        return Path(bang_dd[ten_khoa])

    def muc(self, ten_muc: str) -> dict:
        """Lay ban sao tu dien con cua mot muc cau hinh theo ten.

        Tham so:
            ten_muc: ten muc cap 1 (vi du: 'lam_sach', 'phan_tich').

        Tra ve:
            Ban sao tu dien cua muc duoc yeu cau (hoac tu dien rong).

        Ngoai le:
            Khong co.
        """
        gia_tri = self._du_lieu.get(ten_muc, {})
        if isinstance(gia_tri, dict):
            return deepcopy(gia_tri)
        return {}

    def __eq__(self, khac: object) -> bool:
        """So sanh hai doi tuong CauHinhDuAn theo noi dung tham so.

        Tham so:
            khac: doi tuong can so sanh.

        Tra ve:
            True neu cung lop va cung toan bo tham so cau hinh.

        Ngoai le:
            Khong co.
        """
        if not isinstance(khac, CauHinhDuAn):
            return NotImplemented
        return self._du_lieu == khac._du_lieu

    def __repr__(self) -> str:
        """Chuoi bieu dien ngan gon doi tuong CauHinhDuAn.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta nhom, seed va khoa ghep.

        Ngoai le:
            Khong co.
        """
        nhom = self._du_lieu["du_an"].get("nhom", "19")
        return (
            f"CauHinhDuAn(nhom={nhom!r}, seed={self.seed}, "
            f"khoa_ghep={self.khoa_ghep!r})"
        )


def doc_cau_hinh(duong_dan: str | Path) -> dict:
    """Doc tep cau_hinh.yaml va kiem tra cac khoa bat buoc.

    Tham so:
        duong_dan: duong dan tuong doi toi tep cau hinh YAML.

    Tra ve:
        Tu dien chua toan bo tham so cau hinh cua du an.

    Ngoai le:
        LoiCauHinhError: khi tep khong ton tai, thieu thu vien PyYAML,
            hoac noi dung YAML khong hop le.
    """
    tep = Path(duong_dan)
    if not tep.exists():
        raise LoiCauHinhError(f"Khong tim thay tep cau hinh: {tep}")

    try:
        import yaml
    except ImportError:
        raise LoiCauHinhError(
            "Chua cai dat thu vien PyYAML (python -m pip install pyyaml)."
        )

    try:
        du_lieu = yaml.safe_load(tep.read_text(encoding="utf-8"))
    except Exception as loi:
        raise LoiCauHinhError(f"Loi cu phap YAML tai '{tep}': {loi}")

    if not isinstance(du_lieu, dict):
        raise LoiCauHinhError(
            f"Noi dung tep cau hinh khong phai tu dien: {tep}"
        )

    for khoa in ("du_an", "duong_dan"):
        if khoa not in du_lieu:
            raise LoiCauHinhError(
                f"Thieu muc '{khoa}' trong tep cau hinh: {tep}"
            )

    return du_lieu
