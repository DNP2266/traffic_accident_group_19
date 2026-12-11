"""Các lớp và hàm nạp dữ liệu."""


from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import BoNapDuLieu, LoiDuLieuError, ThieuCotError

COT_TAI_NAN_THIET_YEU: tuple[str, ...] = (
    "Accident_Index",
    "Date",
    "Time",
    "Year",
    "Day_of_Week",
    "Accident_Severity",
    "Number_of_Vehicles",
    "Number_of_Casualties",
    "Road_Type",
    "Speed_limit",
    "Light_Conditions",
    "Weather_Conditions",
    "Road_Surface_Conditions",
    "Urban_or_Rural_Area",
)

COT_PHUONG_TIEN_THIET_YEU: tuple[str, ...] = (
    "Accident_Index",
    "Vehicle_Reference",
    "Vehicle_Type",
    "Age_of_Vehicle",
    "Engine_Capacity_.CC.",
    "Age_Band_of_Driver",
    "Sex_of_Driver",
    "Journey_Purpose_of_Driver",
    "make",
)


class NapTaiNanCsv(BoNapDuLieu):
    """Bo nap du lieu vu tai nan tu tep CSV (Accident_Information.csv).

    Tham so:
        duong_dan: duong dan toi tep CSV tai nan.
        bang_ma: bang ma ky tu (mac dinh 'utf-8').
        cac_cot: danh sach cot can trich nap (mac dinh 14 cot thiet yeu).

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(
        self,
        duong_dan: str | Path,
        bang_ma: str = "utf-8",
        cac_cot: tuple[str, ...] | list[str] | None = None,
    ) -> None:
        super().__init__(duong_dan=duong_dan, bang_ma=bang_ma)
        self._cac_cot = (
            tuple(cac_cot) if cac_cot is not None else COT_TAI_NAN_THIET_YEU
        )

    def cot_bat_buoc(self) -> tuple[str, ...]:
        """Tra ve 14 cot bat buoc cua bang vu tai nan theo hop dong HD-02.

        Tham so:
            Khong co.

        Tra ve:
            Tuple chua ten cac cot bat buoc cua bang tai nan.

        Ngoai le:
            Khong co.
        """
        return self._cac_cot

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV thong tin vu tai nan, kiem tra cot va chuan hoa khoa.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame chua 14 cot thiet yeu cua bang vu tai nan.

        Ngoai le:
            LoiDuLieuError: khi tep khong ton tai, rong hoac loi doc CSV.
            ThieuCotError: khi tep thieu mot hoac nhieu cot bat buoc.
        """
        tep = self.kiem_tra_tep()
        try:
            df = pd.read_csv(
                tep,
                encoding=self.bang_ma,
                dtype={"Accident_Index": str},
            )
        except Exception as loi:
            raise LoiDuLieuError(
                f"Loi khi doc du lieu tep '{tep.name}': {loi}"
            )

        self.kiem_tra_cot(df)
        ket_qua = df[list(self.cot_bat_buoc())].copy()
        ket_qua["Accident_Index"] = (
            ket_qua["Accident_Index"].astype(str).str.strip()
        )
        return ket_qua


class NapPhuongTienCsv(BoNapDuLieu):
    """Bo nap du lieu phuong tien tu tep CSV (Vehicle_Information.csv).

    Tham so:
        duong_dan: duong dan toi tep CSV phuong tien.
        bang_ma: bang ma ky tu (mac dinh 'windows-1252').
        cac_cot: danh sach cot can trich nap (mac dinh 9 cot thiet yeu).

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(
        self,
        duong_dan: str | Path,
        bang_ma: str = "windows-1252",
        cac_cot: tuple[str, ...] | list[str] | None = None,
    ) -> None:
        super().__init__(duong_dan=duong_dan, bang_ma=bang_ma)
        self._cac_cot = (
            tuple(cac_cot)
            if cac_cot is not None
            else COT_PHUONG_TIEN_THIET_YEU
        )

    def cot_bat_buoc(self) -> tuple[str, ...]:
        """Tra ve 9 cot bat buoc cua bang phuong tien theo hop dong HD-02.

        Tham so:
            Khong co.

        Tra ve:
            Tuple chua ten cac cot bat buoc cua bang phuong tien.

        Ngoai le:
            Khong co.
        """
        return self._cac_cot

    def nap(self) -> pd.DataFrame:
        """Doc tep CSV phuong tien (kem cot Year neu co de doi chieu nam).

        Tham so:
            Khong co.

        Tra ve:
            DataFrame chua du lieu phuong tien da chuan hoa khoa ghep.

        Ngoai le:
            LoiDuLieuError: khi tep khong ton tai, rong hoac loi doc CSV.
            ThieuCotError: khi tep thieu mot hoac nhieu cot bat buoc.
        """
        tep = self.kiem_tra_tep()
        try:
            df = pd.read_csv(
                tep,
                encoding=self.bang_ma,
                dtype={"Accident_Index": str},
            )
        except UnicodeDecodeError:
            try:
                df = pd.read_csv(
                    tep,
                    encoding="utf-8",
                    dtype={"Accident_Index": str},
                )
            except Exception as loi:
                raise LoiDuLieuError(
                    f"Khong giai ma duoc tep '{tep.name}': {loi}"
                )
        except Exception as loi:
            raise LoiDuLieuError(
                f"Loi khi doc du lieu tep '{tep.name}': {loi}"
            )

        self.kiem_tra_cot(df)
        cot_lay = list(self.cot_bat_buoc())
        if "Year" in df.columns and "Year" not in cot_lay:
            cot_lay.append("Year")

        ket_qua = df[cot_lay].copy()
        ket_qua["Accident_Index"] = (
            ket_qua["Accident_Index"].astype(str).str.strip()
        )
        return ket_qua


class BoHopNhatDuLieu:
    """Hop nhat hai nguon tai nan va phuong tien theo khoa Accident_Index.

    Tham so:
        bo_nap_tai_nan: doi tuong BoNapDuLieu cho bang vu tai nan.
        bo_nap_phuong_tien: doi tuong BoNapDuLieu cho bang phuong tien.
        khoa_ghep: ten cot khoa chung (mac dinh 'Accident_Index').

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(
        self,
        bo_nap_tai_nan: BoNapDuLieu,
        bo_nap_phuong_tien: BoNapDuLieu,
        khoa_ghep: str = "Accident_Index",
    ) -> None:
        self._bo_nap_tai_nan = bo_nap_tai_nan
        self._bo_nap_phuong_tien = bo_nap_phuong_tien
        self._khoa_ghep = khoa_ghep
        self._thong_ke_ghep: dict[str, int] = {}

    @property
    def thong_ke_ghep(self) -> dict[str, int]:
        """Tra ve ban sao thong ke so dong va khoa mo coi cua lan ghep gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien chua so dong hai bang, so vu khop, khoa mo coi va lech nam.

        Ngoai le:
            Khong co.
        """
        return dict(self._thong_ke_ghep)

    def hop_nhat(self) -> pd.DataFrame:
        """Nap hai nguon, doi chieu khoa/nam va ghep inner many_to_one.

        Tham so:
            Khong co.

        Tra ve:
            Bang DataFrame cap luot phuong tien trong tung vu tai nan (22 cot).

        Ngoai le:
            LoiDuLieuError: khi khoa bang tai nan bi trung hoac ket qua ghep rong.
            ThieuCotError: khi mot trong hai bang thieu cot khoa_ghep.
        """
        vu = self._bo_nap_tai_nan.nap()
        xe = self._bo_nap_phuong_tien.nap()

        for ten_bang, bang in (("tai_nan", vu), ("phuong_tien", xe)):
            if self._khoa_ghep not in bang.columns:
                raise ThieuCotError(
                    f"Bang '{ten_bang}' thieu cot khoa ghep '{self._khoa_ghep}'."
                )

        so_khoa_vu = int(vu[self._khoa_ghep].nunique())
        if so_khoa_vu != len(vu):
            so_trung = len(vu) - so_khoa_vu
            raise LoiDuLieuError(
                f"Khoa '{self._khoa_ghep}' trong bang tai nan khong duy nhat "
                f"({so_trung} dong trung)."
            )

        tap_vu = set(vu[self._khoa_ghep])
        tap_xe = set(xe[self._khoa_ghep])
        tap_khop = tap_vu & tap_xe
        mo_coi_vu = len(tap_vu - tap_xe)
        mo_coi_xe = len(tap_xe - tap_vu)

        so_dong_lech_nam = 0
        if "Year" in xe.columns and "Year" in vu.columns:
            doi_chieu_nam = xe[[self._khoa_ghep, "Year"]].merge(
                vu[[self._khoa_ghep, "Year"]],
                on=self._khoa_ghep,
                how="inner",
                suffixes=("_xe", "_vu"),
                validate="many_to_one",
            )
            so_dong_lech_nam = int(
                (doi_chieu_nam["Year_xe"] != doi_chieu_nam["Year_vu"]).sum()
            )
            xe = xe.drop(columns="Year")

        bang_ghep = xe.merge(
            vu,
            on=self._khoa_ghep,
            how="inner",
            validate="many_to_one",
        )

        if len(bang_ghep) == 0:
            raise LoiDuLieuError(
                f"Khong co ban ghi nao khop khoa '{self._khoa_ghep}' giua hai bang."
            )

        cot_vu = [c for c in vu.columns if c in bang_ghep.columns]
        cot_xe = [
            c for c in xe.columns if c != self._khoa_ghep and c in bang_ghep.columns
        ]
        bang_ghep = bang_ghep[cot_vu + cot_xe]

        self._thong_ke_ghep = {
            "so_dong_tai_nan": int(len(vu)),
            "so_dong_phuong_tien": int(len(xe)),
            "so_khoa_phuong_tien_duy_nhat": int(len(tap_xe)),
            "so_vu_khop": int(len(tap_khop)),
            "so_mo_coi_tai_nan": int(mo_coi_vu),
            "so_mo_coi_phuong_tien": int(mo_coi_xe),
            "so_dong_lech_nam": so_dong_lech_nam,
            "so_dong_sau_ghep": int(len(bang_ghep)),
        }
        return bang_ghep

    def __repr__(self) -> str:
        """Chuoi bieu dien doi tuong BoHopNhatDuLieu.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta hai bo nap thanh phan va khoa ghep.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoHopNhatDuLieu(bo_nap_tai_nan={self._bo_nap_tai_nan!r}, "
            f"bo_nap_phuong_tien={self._bo_nap_phuong_tien!r}, "
            f"khoa_ghep={self._khoa_ghep!r})"
        )


def _doc_tep_da_ghep(tep: Path) -> pd.DataFrame:
    """Doc mot tep CSV da hop nhat san va kiem tra du 22 cot thiet yeu."""
    try:
        df = pd.read_csv(
            tep, encoding="utf-8", dtype={"Accident_Index": str}
        )
    except UnicodeDecodeError:
        df = pd.read_csv(
            tep, encoding="windows-1252", dtype={"Accident_Index": str}
        )
    except Exception as loi:
        raise LoiDuLieuError(f"Khong doc duoc tep CSV '{tep.name}': {loi}")

    cot_can = list(COT_TAI_NAN_THIET_YEU) + [
        c for c in COT_PHUONG_TIEN_THIET_YEU if c != "Accident_Index"
    ]
    thieu = [c for c in cot_can if c not in df.columns]
    if thieu:
        raise ThieuCotError(f"Tep '{tep.name}' thieu cot bat buoc: {thieu}")
    if len(df) == 0:
        raise LoiDuLieuError(f"Tep du lieu '{tep.name}' rong (0 dong).")
    df["Accident_Index"] = df["Accident_Index"].astype(str).str.strip()
    return df


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu tu thu muc chua hai tep CSV nguon hoac mot tep CSV da ghep.

    Tham so:
        duong_dan: duong dan toi thu muc chua du lieu tho hoac mot tep CSV.

    Tra ve:
        Bang DataFrame sau khi nap va hop nhat theo khoa (khong ghi tep).

    Ngoai le:
        LoiDuLieuError: khi duong dan khong ton tai, rong hoac sai dinh dang.
        ThieuCotError: khi du lieu thieu cot bat buoc.
    """
    goc = Path(duong_dan)
    if not goc.exists():
        raise LoiDuLieuError(f"Duong dan du lieu khong ton tai: {goc}")

    if goc.is_dir():
        cfg = CauHinhDuAn.mac_dinh().muc("nap_du_lieu")
        ten_vu = str(cfg.get("ten_tep_tai_nan", "Accident_Information.csv"))
        ten_xe = str(cfg.get("ten_tep_phuong_tien", "Vehicle_Information.csv"))
        ma_vu = str(cfg.get("bang_ma_tai_nan", "utf-8"))
        ma_xe = str(cfg.get("bang_ma_phuong_tien", "windows-1252"))
        khoa = str(cfg.get("khoa_ghep", "Accident_Index"))

        bo_vu = NapTaiNanCsv(goc / ten_vu, bang_ma=ma_vu)
        bo_xe = NapPhuongTienCsv(goc / ten_xe, bang_ma=ma_xe)
        return BoHopNhatDuLieu(bo_vu, bo_xe, khoa_ghep=khoa).hop_nhat()

    if goc.is_file() and goc.suffix.lower() == ".csv":
        return _doc_tep_da_ghep(goc)

    raise LoiDuLieuError(
        f"Dinh dang duong dan khong duoc ho tro (can thu muc hoac .csv): {goc}"
    )
