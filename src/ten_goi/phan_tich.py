"""Mo-dun phan tich thong ke va tra loi cau hoi nghien cuu tai nan giao thong."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np
import pandas as pd

from .bieu_do import (
    BANG_LOAI_DUONG,
    BangSoLieuBieuDo,
    THU_TU_KHUNG_GIO,
    THU_TU_TUOI_XE,
)
from .lop_co_so import (
    DuLieuRongError,
    GiaTriThieuToanBoError,
    LoiPhanTichError,
    PhanTichDuLieu,
    ThieuCotError,
)


class ThongKeCoBan:
    """Thuc hien cac phep thong ke co ban tren du lieu."""

    def thong_ke_mo_ta(self, df: pd.DataFrame, cac_cot: list[str] | None = None) -> pd.DataFrame:
        """Thong ke mo ta cac cot so trong DataFrame.

        Tham so:
            df: Bang du lieu dau vao.
            cac_cot: Danh sach cot can thong ke; None de chon tat ca cot so.

        Tra ve:
            DataFrame chua bang describe() cho cac cot duoc chon.

        Ngoai le:
            KeyError: Khi ten cot trong cac_cot khong ton tai trong df.
        """
        if cac_cot is None:
            cac_cot = df.select_dtypes(include='number').columns

        return df[cac_cot].describe()

    def dem_gia_tri(self, df: pd.DataFrame, cot: str) -> pd.Series:
        """Dem so lan xuat hien cua tung gia tri trong mot cot.

        Tham so:
            df: Bang du lieu dau vao.
            cot: Ten cot can dem tan suat.

        Tra ve:
            Series chua tan suat giam dan cua tung gia tri.

        Ngoai le:
            KeyError: Khi cot khong ton tai trong df.
        """
        return df[cot].value_counts()

    def tinh_trung_binh(self, df: pd.DataFrame, cot: str) -> float:
        """Tinh gia tri trung binh cua mot cot so.

        Tham so:
            df: Bang du lieu dau vao.
            cot: Ten cot so can tinh trung binh.

        Tra ve:
            Gia tri trung binh cua cot.

        Ngoai le:
            KeyError: Khi cot khong ton tai trong df.
        """
        return df[cot].mean()

    def tinh_trung_vi(self, df: pd.DataFrame, cot: str,) -> float:
        """Tinh trung vi cua mot cot so.

        Tham so:
            df: Bang du lieu dau vao.
            cot: Ten cot so can tinh trung vi.

        Tra ve:
            Gia tri trung vi cua cot.

        Ngoai le:
            KeyError: Khi cot khong ton tai trong df.
        """
        return df[cot].median()

    def tinh_do_lech_chuan(self, df: pd.DataFrame,cot: str) -> float:
        """Tinh do lech chuan cua mot cot so.

        Tham so:
            df: Bang du lieu dau vao.
            cot: Ten cot so can tinh do lech chuan.

        Tra ve:
            Gia tri do lech chuan cua cot.

        Ngoai le:
            KeyError: Khi cot khong ton tai trong df.
        """
        return df[cot].std()

    def thong_ke_nhom(self, df: pd.DataFrame, cot_nhom: str | list[str], 
                    cot_tinh_toan: str) -> pd.DataFrame:
        """Thong ke du lieu mot cot so theo tung nhom.

        Tham so:
            df: Bang du lieu dau vao.
            cot_nhom: Ten cot hoac danh sach cot dung de nhom.
            cot_tinh_toan: Ten cot so can tinh cac chi so tong hop.

        Tra ve:
            DataFrame chua count, mean, median, min, max theo tung nhom.

        Ngoai le:
            KeyError: Khi cot_nhom hoac cot_tinh_toan khong ton tai.
        """
        return df.groupby(cot_nhom)[cot_tinh_toan].agg(
            ['count', 'mean', 'median', 'min', 'max']
        )

    @staticmethod
    def tinh_ty_le_nghiem_trong(du_lieu: pd.Series) -> float:
        """Tinh ty le tai nan nghiem trong (%) bang NumPy.

        Tham so:
            du_lieu: Series nhi phan gom gia tri 0 va 1 (co the chua NaN).

        Tra ve:
            Ty le phan tram gia tri 1, lam tron 4 chu so thap phan.

        Ngoai le:
            DuLieuRongError: Khi khong co gia tri hop le sau khi loai NaN.
            LoiPhanTichError: Khi du lieu chua gia tri ngoai tap {0, 1}.
        """

        mang = pd.to_numeric(
            du_lieu,
            errors="coerce"
        ).to_numpy(dtype=float)

        mang = mang[~np.isnan(mang)]

        if mang.size == 0:
            raise DuLieuRongError(
                "Khong co du lieu hop le."
            )

        if not np.isin(mang, [0, 1]).all():
            raise LoiPhanTichError(
                "Du lieu phai chi gom 0 va 1."
            )

        return round(float(np.mean(mang) * 100), 4)

    @staticmethod
    def tom_tat_phan_bo(du_lieu: pd.Series) -> dict[str, int | float]:
        """Tinh cac chi so thong ke mo ta phan bo bang NumPy.

        Tham so:
            du_lieu: Series gia tri so can tom tat phan bo.

        Tra ve:
            Tu dien gom so_quan_sat, trung_binh, trung_vi, nho_nhat,
            lon_nhat va do_lech_chuan.

        Ngoai le:
            DuLieuRongError: Khi khong co gia tri so huu han hop le.
        """

        mang = pd.to_numeric(
            du_lieu,
            errors="coerce"
        ).to_numpy(dtype=float)

        mang = mang[np.isfinite(mang)]

        if mang.size == 0:
            raise DuLieuRongError(
                "Khong co du lieu hop le."
            )

        return {
            "so_quan_sat": int(mang.size),
            "trung_binh": float(np.mean(mang)),
            "trung_vi": float(np.median(mang)),
            "nho_nhat": float(np.min(mang)),
            "lon_nhat": float(np.max(mang)),
            "do_lech_chuan": float(np.std(mang))
        }


class PhanTichTaiNan:
    """Phan tich tong quan cac dac diem tai nan."""

    def __init__(self) -> None:
        """Khoi tao cac bo phan tich thanh phan theo tuoi, duong va thoi gian."""
        self._theo_tuoi = PhanTichTheoNhomTuoi()
        self._theo_duong = PhanTichTheoLoaiDuong()
        self._theo_thoi_gian = PhanTichTheoThoiGian()

    def phan_bo_muc_do(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thong ke so vu va ty le phan tram theo muc do nghiem trong.

        Tham so:
            df: Bang du lieu chua Accident_Index va Accident_Severity.

        Tra ve:
            DataFrame gom 3 muc Fatal, Serious, Slight voi so_vu va
            ty_le_phan_tram.

        Ngoai le:
            DuLieuRongError: Khi DataFrame dau vao rong.
            ThieuCotError: Khi thieu Accident_Index hoac Accident_Severity.
            GiaTriThieuToanBoError: Khi khong co gia tri muc do hop le.
            LoiPhanTichError: Khi khoa tai nan thieu hoac mau thuan muc do.
        """

        if df.empty:
            raise DuLieuRongError(
                "Du lieu tai nan rong."
            )

        cot_bat_buoc = [
            "Accident_Index",
            "Accident_Severity"
        ]

        cot_thieu = [
            cot for cot in cot_bat_buoc
            if cot not in df.columns
        ]

        if cot_thieu:
            raise ThieuCotError(
                f"Thieu cot: {cot_thieu}"
            )

        du_lieu = df.loc[
            df["Accident_Severity"].isin(
                ["Fatal", "Serious", "Slight"]
            ),
            cot_bat_buoc
        ].drop_duplicates()

        if du_lieu.empty:
            raise GiaTriThieuToanBoError(
                "Khong co muc do tai nan hop le."
            )

        if du_lieu["Accident_Index"].isna().any():
            raise LoiPhanTichError(
                "Khoa tai nan co gia tri thieu."
            )

        if du_lieu["Accident_Index"].duplicated().any():
            raise LoiPhanTichError(
                "Mot tai nan co nhieu muc do khac nhau."
            )

        bang = (
            du_lieu.groupby("Accident_Severity")
            .size()
            .reindex(
                ["Fatal", "Serious", "Slight"],
                fill_value=0
            )
            .reset_index(name="so_vu")
        )

        bang["ty_le_phan_tram"] = (
            bang["so_vu"]
            / bang["so_vu"].sum() * 100
        ).round(4)

        return bang

    def phan_tich_theo_tuoi_xe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ty le KSI theo nhom tuoi phuong tien.

        Tham so:
            df: Bang du lieu tai nan co cot Age_of_Vehicle.

        Tra ve:
            DataFrame tong hop so vu va ty le KSI theo nhom_tuoi_xe.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        return self._theo_tuoi.phan_tich(df)

    def phan_tich_theo_loai_duong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ty le KSI theo loai duong da chuan hoa.

        Tham so:
            df: Bang du lieu tai nan co cot Road_Type.

        Tra ve:
            DataFrame tong hop so vu va ty le KSI theo nhom_loai_duong.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        return self._theo_duong.phan_tich(df)

    def phan_tich_theo_khu_vuc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ty le KSI theo khu vuc thanh thi va nong thon.

        Tham so:
            df: Bang du lieu tai nan co cot Urban_or_Rural_Area.

        Tra ve:
            DataFrame tong hop so vu va ty le KSI theo Urban_or_Rural_Area.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot Urban_or_Rural_Area hoac cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        return self._theo_duong.theo_khu_vuc(df)

    def phan_tich_theo_nam(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich xu huong ty le KSI theo nam (2005-2016).

        Tham so:
            df: Bang du lieu tai nan co cot Year hoac Date.

        Tra ve:
            DataFrame tong hop so vu va ty le KSI tang dan theo Year.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu ca Year lan Date.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        return self._theo_thoi_gian.theo_nam(df)


class PhanTichKetHop:
    """Phan tich ket hop nhieu yeu to lien quan den tai nan."""

    def __init__(self, nguong_mau: int = 30) -> None:
        """Khoi tao bo phan tich ket hop voi nguong mau toi thieu."""

        self._ty_le = PhanTichTyLeNghiemTrong(
            nguong_mau
        )

        self._theo_tuoi = PhanTichTheoNhomTuoi()
        self._theo_duong = PhanTichTheoLoaiDuong()

    def phan_tich_cheo(self, df: pd.DataFrame, cot_1: str, cot_2: str) -> pd.DataFrame:
        """Tinh ty le KSI theo hai yeu to ket hop.

        Tham so:
            df: Bang du lieu dau vao.
            cot_1: Ten cot phan nhom thu nhat.
            cot_2: Ten cot phan nhom thu hai (phai khac cot_1).

        Tra ve:
            DataFrame tong hop cap vu va cap xe theo [cot_1, cot_2].

        Ngoai le:
            LoiPhanTichError: Khi cot_1 trung cot_2 hoac du lieu khong hop le.
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
        """

        if cot_1 == cot_2:
            raise LoiPhanTichError(
                "Hai cot phan tich phai khac nhau."
            )

        return tong_hop(
            df,
            [cot_1, cot_2]
        )

    def phan_tich_tuoi_xe_loai_duong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ket hop giua nhom tuoi xe va loai duong.

        Tham so:
            df: Bang du lieu tai nan co Age_of_Vehicle va Road_Type.

        Tra ve:
            DataFrame tong hop KSI theo [nhom_tuoi_xe, nhom_loai_duong].

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = (
            self._theo_tuoi.tao_nhom_tuoi(df)
        )

        du_lieu = (
            self._theo_duong.chuan_hoa_loai_duong(
                du_lieu
            )
        )

        return self.phan_tich_cheo(
            du_lieu,
            "nhom_tuoi_xe",
            "nhom_loai_duong"
        )

    def tim_nhom_cao_nhat(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tim to hop co ty le KSI cao nhat va dat nguong mau toi thieu.

        Tham so:
            df: Bang ket qua tong hop chua cot so_vu va ty le KSI.

        Tra ve:
            DataFrame chua cac dong dat ty le KSI cao nhat du nguong mau.

        Ngoai le:
            DuLieuRongError: Khi bang ket qua rong.
            ThieuCotError: Khi thieu cot so_vu hoac cot ty le.
        """

        return self._ty_le.ty_le_cao_nhat(df)

    def so_sanh_ty_le(self,df: pd.DataFrame,cot_nhom: str | list[str]) -> pd.DataFrame:
        """So sanh ty le KSI tung nhom voi ty le KSI chung toan bo du lieu.

        Tham so:
            df: Bang du lieu tai nan dau vao.
            cot_nhom: Ten cot hoac danh sach cot phan nhom.

        Tra ve:
            DataFrame bo sung cot chenh_lech_diem_phan_tram va ty_le_chung_pct.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi khoa tai nan thieu hoac mau thuan muc do.
        """

        bang = tong_hop(
            df,
            cot_nhom
        )

        du_lieu = df.loc[
            df["Accident_Severity"].isin(
                ["Fatal", "Serious", "Slight"]
            ),
            [
                "Accident_Index",
                "Accident_Severity"
            ]
        ].drop_duplicates()

        if du_lieu["Accident_Index"].isna().any():
            raise LoiPhanTichError(
                "Khoa tai nan co gia tri thieu."
            )

        if du_lieu["Accident_Index"].duplicated().any():
            raise LoiPhanTichError(
                "Mot tai nan co nhieu muc do khac nhau."
            )

        la_nghiem_trong = (
            du_lieu["Accident_Severity"]
            .isin(["Fatal", "Serious"])
            .astype("int8")
        )

        ty_le_chung = (
            ThongKeCoBan.tinh_ty_le_nghiem_trong(
                la_nghiem_trong
            )
        )

        ket_qua = (
            self._ty_le.so_sanh_voi_trung_binh(
                bang,
                ty_le_chung
            )
        )

        ket_qua["ty_le_chung_pct"] = ty_le_chung

        return ket_qua

    def __repr__(self) -> str:
        """Tra ve bieu dien chuoi ky thuat cua PhanTichKetHop."""

        return (
            f"PhanTichKetHop("
            f"nguong_mau={self._ty_le.nguong_mau})"
        )


def tong_hop(df: pd.DataFrame, theo: str | list[str]) -> pd.DataFrame:
    """Tong hop cac chi so tai nan theo nhom.

    Tham so:
        df: Bang du lieu tai nan hoac du lieu da ghep.
        theo: Ten cot hoac danh sach cot phan nhom.

    Tra ve:
        DataFrame chua cac chi so cap vu va cap xe.

    Ngoai le:
        DuLieuRongError: Du lieu rong.
        ThieuCotError: Thieu cot bat buoc.
        LoiPhanTichError: Du lieu hoac tham so sai.
        GiaTriThieuToanBoError: Khong co muc do hop le.
    """

    if not isinstance(df, pd.DataFrame):
        raise LoiPhanTichError(
            "Du lieu dau vao phai la DataFrame."
        )

    if df.empty:
        raise DuLieuRongError(
            "Du lieu phan tich rong."
        )

    if isinstance(theo, str):
        cot_nhom = [theo]

    elif isinstance(theo, list):
        cot_nhom = theo.copy()

    else:
        raise LoiPhanTichError(
            "Cot nhom phai la chuoi hoac danh sach."
        )

    if not cot_nhom:
        raise LoiPhanTichError(
            "Danh sach cot nhom rong."
        )

    if not all(
        isinstance(cot, str) for cot in cot_nhom
    ):
        raise LoiPhanTichError(
            "Ten cot nhom phai la chuoi."
        )

    if len(set(cot_nhom)) != len(cot_nhom):
        raise LoiPhanTichError(
            "Danh sach cot nhom bi trung."
        )

    cot_bat_buoc = [
        "Accident_Index",
        "Accident_Severity"
    ] + cot_nhom

    cot_thieu = [
        cot for cot in cot_bat_buoc
        if cot not in df.columns
    ]

    if cot_thieu:
        raise ThieuCotError(
            f"Thieu cot: {cot_thieu}"
        )

    du_lieu = df.loc[
        df["Accident_Severity"].isin(
            ["Fatal", "Serious", "Slight"]
        )
    ].copy()

    if du_lieu.empty:
        raise GiaTriThieuToanBoError(
            "Khong co muc do tai nan hop le."
        )

    if du_lieu["Accident_Index"].isna().any():
        raise LoiPhanTichError(
            "Khoa tai nan co gia tri thieu."
        )

    du_lieu["la_nghiem_trong"] = np.where(
        du_lieu["Accident_Severity"].isin(
            ["Fatal", "Serious"]
        ),
        1,
        0
    ).astype("int8")

    # Kiem tra tinh nhat quan cua muc do tai nan.
    muc_do = du_lieu[
        ["Accident_Index", "Accident_Severity"]
    ].drop_duplicates()

    if muc_do["Accident_Index"].duplicated().any():
        raise LoiPhanTichError(
            "Mot tai nan co nhieu muc do khac nhau."
        )

    # 1. Tong hop cap vu tai nan.
    khoa_vu = list(dict.fromkeys(
        ["Accident_Index"] + cot_nhom
    ))

    cap_vu = du_lieu.drop_duplicates(
        subset=khoa_vu
    ).copy()

    chi_so = {
        "so_vu": ("Accident_Index", "size"),
        "so_vu_nghiem_trong": (
            "la_nghiem_trong",
            "sum"
        )
    }

    # 2. Tong so nguoi thuong vong cap vu.
    if "Number_of_Casualties" in du_lieu.columns:

        thuong_vong = pd.to_numeric(
            du_lieu["Number_of_Casualties"],
            errors="coerce"
        )

        if (
            thuong_vong.isna().any()
            or not np.isfinite(thuong_vong).all()
            or (thuong_vong < 0).any()
            or (thuong_vong % 1 != 0).any()
        ):
            raise LoiPhanTichError(
                "So nguoi thuong vong khong hop le."
            )

        du_lieu["Number_of_Casualties"] = (
            thuong_vong.astype("int64")
        )

        kiem_tra = du_lieu[
            [
                "Accident_Index",
                "Number_of_Casualties"
            ]
        ].drop_duplicates()

        if kiem_tra["Accident_Index"].duplicated().any():
            raise LoiPhanTichError(
                "So nguoi thuong vong khong nhat quan."
            )

        cap_vu = du_lieu.drop_duplicates(
            subset=khoa_vu
        ).copy()

        chi_so["so_nguoi_thuong_vong"] = (
            "Number_of_Casualties",
            "sum"
        )

    bang = (
        cap_vu.groupby(
            cot_nhom,
            dropna=False,
            observed=True
        )
        .agg(**chi_so)
        .reset_index()
    )

    # 3. Tinh ty le tai nan nghiem trong.
    bang["ty_le_vu_nghiem_trong_pct"] = (
        np.divide(
            bang["so_vu_nghiem_trong"].to_numpy(
                dtype=float
            ),
            bang["so_vu"].to_numpy(dtype=float)
        ) * 100
    ).round(4)

    # 4. Tong hop cap luot phuong tien.
    if "Vehicle_Reference" in du_lieu.columns:

        khoa_xe = list(dict.fromkeys(
            [
                "Accident_Index",
                "Vehicle_Reference"
            ] + cot_nhom
        ))

        cap_xe = du_lieu.dropna(
            subset=["Vehicle_Reference"]
        ).drop_duplicates(
            subset=khoa_xe
        )

        bang_xe = (
            cap_xe.groupby(
                cot_nhom,
                dropna=False,
                observed=True
            )
            .size()
            .reset_index(
                name="so_luot_phuong_tien"
            )
        )

        bang = bang.merge(
            bang_xe,
            on=cot_nhom,
            how="left",
            validate="one_to_one"
        )

        bang["so_luot_phuong_tien"] = (
            bang["so_luot_phuong_tien"]
            .fillna(0)
            .astype("int64")
        )

    return bang


class PhanTichTheoNhomTuoi:
    """Phan tich tai nan theo nhom tuoi phuong tien."""

    @staticmethod
    def tao_nhom_tuoi(df: pd.DataFrame) -> pd.DataFrame:
        """Phan chia tuoi xe thanh 5 nhom dong bo theo quy tac TV4.

        Tham so:
            df: Bang du lieu chua cot Age_of_Vehicle.

        Tra ve:
            Ban sao DataFrame co them cot phan loai nhom_tuoi_xe.

        Ngoai le:
            DuLieuRongError: Khi DataFrame dau vao rong.
            ThieuCotError: Khi thieu cot Age_of_Vehicle.
        """
        if df.empty:
            raise DuLieuRongError("Du lieu rong.")
        if "Age_of_Vehicle" not in df:
            raise ThieuCotError("Thieu cot Age_of_Vehicle.")
        ket_qua = df.copy()
        tuoi_hop_le = pd.to_numeric(
            df["Age_of_Vehicle"],
            errors="coerce",
        ).where(lambda x: x.between(0, 50))
        ket_qua["nhom_tuoi_xe"] = pd.cut(
            tuoi_hop_le,
            [-0.1, 3, 7, 11, 15, 50],
            labels=THU_TU_TUOI_XE,
        )
        return ket_qua

    def phan_tich(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop ty le KSI theo nhom tuoi xe.

        Tham so:
            df: Bang du lieu tai nan chua Age_of_Vehicle va cot bat buoc.

        Tra ve:
            DataFrame tong hop so vu va ty le KSI theo nhom_tuoi_xe.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.tao_nhom_tuoi(df)

        return tong_hop(
            du_lieu,
            ["nhom_tuoi_xe"]
        )

    def theo_loai_duong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ket hop nhom tuoi xe va loai duong.

        Tham so:
            df: Bang du lieu chua Age_of_Vehicle va Road_Type (hoac nhom_loai_duong).

        Tra ve:
            DataFrame tong hop KSI theo [nhom_tuoi_xe, nhom_loai_duong].

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu Age_of_Vehicle, Road_Type hoac cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.tao_nhom_tuoi(df)

        if "nhom_loai_duong" not in du_lieu.columns:

            if "Road_Type" not in du_lieu.columns:
                raise ThieuCotError(
                    "Thieu cot Road_Type."
                )

            du_lieu["nhom_loai_duong"] = (
                du_lieu["Road_Type"]
                .astype("string")
                .fillna("Unknown")
            )

        return tong_hop(
            du_lieu,
            [
                "nhom_tuoi_xe",
                "nhom_loai_duong"
            ]
        )


class PhanTichTheoLoaiDuong:
    """Phan tich tai nan theo loai duong va khu vuc."""

    @staticmethod
    def chuan_hoa_loai_duong(df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa ten loai duong dong bo theo bang anh xa TV4.

        Tham so:
            df: Bang du lieu chua cot Road_Type.

        Tra ve:
            Ban sao DataFrame co them cot nhom_loai_duong.

        Ngoai le:
            DuLieuRongError: Khi DataFrame dau vao rong.
            ThieuCotError: Khi thieu cot Road_Type.
        """
        if df.empty:
            raise DuLieuRongError("Du lieu rong.")
        if "Road_Type" not in df:
            raise ThieuCotError("Thieu cot Road_Type.")
        ket_qua = df.copy()
        ket_qua["nhom_loai_duong"] = (
            df["Road_Type"]
            .astype(str)
            .str.strip()
            .str.lower()
            .map(BANG_LOAI_DUONG)
        )
        return ket_qua

    def phan_tich(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh ty le KSI theo tung loai duong da chuan hoa.

        Tham so:
            df: Bang du lieu tai nan chua cot Road_Type.

        Tra ve:
            DataFrame tong hop so vu va ty le KSI theo nhom_loai_duong.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.chuan_hoa_loai_duong(df)

        return tong_hop(
            du_lieu,
            ["nhom_loai_duong"]
        )

    def theo_khu_vuc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ty le KSI theo khu vuc thanh thi va nong thon.

        Tham so:
            df: Bang du lieu tai nan chua cot Urban_or_Rural_Area.

        Tra ve:
            DataFrame tong hop KSI theo Urban_or_Rural_Area.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu Urban_or_Rural_Area hoac cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        if "Urban_or_Rural_Area" not in df.columns:
            raise ThieuCotError(
                "Thieu cot Urban_or_Rural_Area."
            )

        return tong_hop(
            df,
            ["Urban_or_Rural_Area"]
        )


class PhanTichTyLeNghiemTrong:
    """Phan tich va so sanh ty le tai nan nghiem trong."""

    def __init__(self, nguong_mau: int = 30) -> None:
        """Khoi tao bo phan tich ty le nghiem trong voi nguong mau toi thieu."""

        if (
            isinstance(nguong_mau, bool)
            or not isinstance(nguong_mau, int)
            or nguong_mau < 1
        ):
            raise LoiPhanTichError(
                "Nguong mau phai la so nguyen duong."
            )

        self._nguong_mau = nguong_mau

    @property
    def nguong_mau(self) -> int:
        """Tra ve nguong mau toi thieu."""

        return self._nguong_mau

    def theo_nhom(self, df: pd.DataFrame,cot_nhom: str | list[str]) -> pd.DataFrame:
        """Tinh ty le KSI theo mot hoac nhieu cot phan nhom.

        Tham so:
            df: Bang du lieu tai nan dau vao.
            cot_nhom: Ten cot hoac danh sach cot phan nhom.

        Tra ve:
            DataFrame tong hop cap vu va ty le KSI theo cot_nhom.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu hoac tham so khong hop le.
        """

        return tong_hop(
            df,
            cot_nhom
        )

    def ty_le_cao_nhat(self, bang: pd.DataFrame,
                    cot_ty_le: str = "ty_le_vu_nghiem_trong_pct") -> pd.DataFrame:
        """Tim nhom co ty le KSI cao nhat trong so cac nhom du nguong mau.

        Tham so:
            bang: DataFrame ket qua tong hop co cot so_vu va cot_ty_le.
            cot_ty_le: Ten cot ty le KSI dung de xep hang.

        Tra ve:
            DataFrame chua cac dong dat gia tri cot_ty_le cao nhat (hoac
            DataFrame rong neu khong co nhom nao dat nguong mau).

        Ngoai le:
            DuLieuRongError: Khi bang ket qua dau vao rong.
            ThieuCotError: Khi thieu cot so_vu hoac cot_ty_le.
        """

        if bang.empty:
            raise DuLieuRongError(
                "Bang ket qua rong."
            )

        cot_bat_buoc = [
            "so_vu",
            cot_ty_le
        ]

        cot_thieu = [
            cot for cot in cot_bat_buoc
            if cot not in bang.columns
        ]

        if cot_thieu:
            raise ThieuCotError(
                f"Thieu cot: {cot_thieu}"
            )

        hop_le = bang.loc[
            (bang["so_vu"] >= self._nguong_mau)
            & bang[cot_ty_le].notna()
        ].copy()

        if hop_le.empty:
            return hop_le.reset_index(drop=True)

        ty_le_max = hop_le[cot_ty_le].max()

        return hop_le.loc[
            hop_le[cot_ty_le] == ty_le_max
        ].reset_index(drop=True)

    def so_sanh_voi_trung_binh(self, bang: pd.DataFrame, ty_le_chung: float) -> pd.DataFrame:
        """So sanh ty le KSI tung nhom voi ty le KSI chung (diem phan tram).

        Tham so:
            bang: DataFrame tong hop chua cot ty_le_vu_nghiem_trong_pct.
            ty_le_chung: Ty le KSI chung toan tap (nam trong [0, 100]).

        Tra ve:
            Ban sao DataFrame co them cot chenh_lech_diem_phan_tram.

        Ngoai le:
            DuLieuRongError: Khi bang ket qua rong.
            ThieuCotError: Khi thieu cot ty_le_vu_nghiem_trong_pct.
            LoiPhanTichError: Khi ty_le_chung khong huu han hoac ngoai [0, 100].
        """

        if bang.empty:
            raise DuLieuRongError(
                "Bang ket qua rong."
            )

        cot = "ty_le_vu_nghiem_trong_pct"

        if cot not in bang.columns:
            raise ThieuCotError(
                f"Thieu cot {cot}."
            )

        if not np.isfinite(ty_le_chung) or not (
            0 <= ty_le_chung <= 100
        ):
            raise LoiPhanTichError(
                "Ty le chung phai nam trong khoang 0-100."
            )

        ket_qua = bang.copy()

        ket_qua["chenh_lech_diem_phan_tram"] = (
            ket_qua[cot] - ty_le_chung
        ).round(4)

        return ket_qua

    def __repr__(self) -> str:
        """Tra ve bieu dien chuoi ky thuat cua PhanTichTyLeNghiemTrong."""

        return (
            f"PhanTichTyLeNghiemTrong("
            f"nguong_mau={self._nguong_mau})"
        )


class PhanTichTheoThoiGian:
    """Phan tich tai nan theo ngay, nam va khung gio."""

    @staticmethod
    def chuan_hoa_khung_gio(df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa gio va 4 khung gio dong bo TV4 (uu tien Time, du phong Hour).

        Tham so:
            df: Bang du lieu chua cot Time hoac Hour.

        Tra ve:
            Ban sao DataFrame co them cot gio (Int64) va khung_gio.

        Ngoai le:
            DuLieuRongError: Khi DataFrame dau vao rong.
            ThieuCotError: Khi thieu ca hai cot Time va Hour.
        """
        if df.empty:
            raise DuLieuRongError("Du lieu rong.")
        ket_qua = df.copy()
        if "Time" in df:
            gio = BangSoLieuBieuDo.trich_gio(df["Time"])
        elif "Hour" in df:
            gio = pd.to_numeric(df["Hour"], errors="coerce")
        else:
            raise ThieuCotError("Thieu Time hoac Hour.")
        gio = gio.where(gio.between(0, 23) & (gio % 1 == 0))
        ket_qua["gio"] = gio.astype("Int64")
        ket_qua["khung_gio"] = pd.cut(
            gio,
            [-1, 5, 11, 17, 23],
            labels=THU_TU_KHUNG_GIO,
        ).astype(object)
        return ket_qua

    def theo_ngay(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ty le KSI theo ngay trong tuan.

        Tham so:
            df: Bang du lieu tai nan chua cot Day_of_Week.

        Tra ve:
            DataFrame tong hop KSI theo Day_of_Week.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu Day_of_Week hoac cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        return tong_hop(
            df,
            ["Day_of_Week"]
        )

    def theo_nam(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich xu huong so vu va ty le KSI theo nam (2005-2016).

        Tham so:
            df: Bang du lieu tai nan chua cot Year hoac Date.

        Tra ve:
            DataFrame tong hop KSI sap xep tang dan theo Year.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong hoac khong co nam 2005-2016.
            ThieuCotError: Khi thieu ca Year lan Date.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        ket_qua = df.copy()

        if "Year" not in ket_qua.columns:

            if "Date" not in ket_qua.columns:
                raise ThieuCotError(
                    "Thieu cot Year hoac Date."
                )

            ket_qua["Year"] = pd.to_datetime(
                ket_qua["Date"],
                format="mixed",
                dayfirst=True,
                errors="coerce"
            ).dt.year

        ket_qua["Year"] = pd.to_numeric(
            ket_qua["Year"],
            errors="coerce"
        )

        ket_qua = ket_qua[
            ket_qua["Year"].between(2005, 2016)
        ].copy()

        ket_qua["Year"] = (
            ket_qua["Year"].astype("int64")
        )

        return tong_hop(
            ket_qua,
            ["Year"]
        ).sort_values("Year").reset_index(drop=True)

    def theo_khung_gio(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh ty le KSI theo 4 khung gio trong ngay.

        Tham so:
            df: Bang du lieu tai nan chua cot Time hoac Hour.

        Tra ve:
            DataFrame tong hop KSI theo khung_gio.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu Time/Hour hoac cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.chuan_hoa_khung_gio(df)

        return tong_hop(
            du_lieu,
            ["khung_gio"]
        )

    def theo_loai_duong_va_khung_gio(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ket hop loai duong va khung gio.

        Tham so:
            df: Bang du lieu tai nan chua Road_Type va Time (hoac Hour).

        Tra ve:
            DataFrame tong hop KSI theo [nhom_loai_duong, khung_gio].

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.chuan_hoa_khung_gio(df)

        du_lieu = (
            PhanTichTheoLoaiDuong
            .chuan_hoa_loai_duong(du_lieu)
        )

        return tong_hop(
            du_lieu,
            [
                "nhom_loai_duong",
                "khung_gio"
            ]
        )


class PhanTichMoiTruong:
    """Phan tich tai nan theo dieu kien moi truong."""

    @staticmethod
    def chuan_hoa_thoi_tiet(df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa dieu kien thoi tiet dong bo theo quy tac TV4.

        Tham so:
            df: Bang du lieu chua cot Weather_Conditions.

        Tra ve:
            Ban sao DataFrame co them cot thoi_tiet_chuan.

        Ngoai le:
            DuLieuRongError: Khi DataFrame dau vao rong.
            ThieuCotError: Khi thieu cot Weather_Conditions.
        """
        if df.empty:
            raise DuLieuRongError("Du lieu rong.")
        if "Weather_Conditions" not in df:
            raise ThieuCotError("Thieu cot Weather_Conditions.")
        ket_qua = df.copy()
        ket_qua["thoi_tiet_chuan"] = df["Weather_Conditions"].map(
            BangSoLieuBieuDo.chuan_hoa_thoi_tiet
        )
        return ket_qua

    @staticmethod
    def chuan_hoa_mat_duong(df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa dieu kien be mat duong ve 6 danh muc hop le.

        Tham so:
            df: Bang du lieu chua cot Road_Surface_Conditions.

        Tra ve:
            Ban sao DataFrame voi Road_Surface_Conditions da chuan hoa.

        Ngoai le:
            DuLieuRongError: Khi DataFrame dau vao rong.
            ThieuCotError: Khi thieu cot Road_Surface_Conditions.
        """

        if df.empty:
            raise DuLieuRongError(
                "Du lieu tai nan rong."
            )

        if "Road_Surface_Conditions" not in df.columns:
            raise ThieuCotError(
                "Thieu cot Road_Surface_Conditions."
            )

        ket_qua = df.copy()

        mat_duong = (
            ket_qua["Road_Surface_Conditions"]
            .astype("string")
            .str.strip()
            .fillna("Unknown")
        )

        danh_muc = [
            "Dry",
            "Wet or damp",
            "Frost or ice",
            "Snow",
            "Flood over 3cm. deep",
            "Unknown"
        ]

        ket_qua["Road_Surface_Conditions"] = (
            mat_duong.where(
                mat_duong.isin(danh_muc),
                "Unknown"
            )
        )

        return ket_qua

    def theo_mat_duong(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh ty le KSI theo dieu kien be mat duong.

        Tham so:
            df: Bang du lieu tai nan chua cot Road_Surface_Conditions.

        Tra ve:
            DataFrame tong hop KSI theo Road_Surface_Conditions.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.chuan_hoa_mat_duong(df)

        return tong_hop(
            du_lieu,
            ["Road_Surface_Conditions"]
        )

    def theo_thoi_tiet(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh ty le KSI theo dieu kien thoi tiet da chuan hoa.

        Tham so:
            df: Bang du lieu tai nan chua cot Weather_Conditions.

        Tra ve:
            DataFrame tong hop KSI theo thoi_tiet_chuan.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.chuan_hoa_thoi_tiet(df)

        return tong_hop(
            du_lieu,
            ["thoi_tiet_chuan"]
        )

    def ket_hop(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ket hop dieu kien thoi tiet va be mat duong.

        Tham so:
            df: Bang du lieu chua Weather_Conditions va Road_Surface_Conditions.

        Tra ve:
            DataFrame tong hop KSI theo [thoi_tiet_chuan, Road_Surface_Conditions].

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.chuan_hoa_thoi_tiet(df)

        du_lieu = self.chuan_hoa_mat_duong(du_lieu)

        return tong_hop(
            du_lieu,
            [
                "thoi_tiet_chuan",
                "Road_Surface_Conditions"
            ]
        )


class PhanTichTheoLoaiXe:
    """Phan tich tai nan theo nhom phuong tien."""

    @staticmethod
    def chuan_hoa_loai_xe(df: pd.DataFrame) -> pd.DataFrame:
        """Gom nhom loai phuong tien dong bo theo quy tac TV4.

        Tham so:
            df: Bang du lieu chua cot Vehicle_Type.

        Tra ve:
            Ban sao DataFrame co them cot nhom_phuong_tien.

        Ngoai le:
            DuLieuRongError: Khi DataFrame dau vao rong.
            ThieuCotError: Khi thieu cot Vehicle_Type.
        """
        if df.empty:
            raise DuLieuRongError("Du lieu rong.")
        if "Vehicle_Type" not in df:
            raise ThieuCotError("Thieu cot Vehicle_Type.")
        ket_qua = df.copy()
        ket_qua["nhom_phuong_tien"] = df["Vehicle_Type"].map(
            BangSoLieuBieuDo.gom_nhom_phuong_tien
        )
        return ket_qua

    def phan_tich(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh ty le KSI theo nhom phuong tien.

        Tham so:
            df: Bang du lieu tai nan chua cot Vehicle_Type.

        Tra ve:
            DataFrame tong hop KSI theo nhom_phuong_tien.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.chuan_hoa_loai_xe(df)

        return tong_hop(
            du_lieu,
            ["nhom_phuong_tien"]
        )

    def tan_suat(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thong ke so luot va ty le phan tram phuong tien theo nhom.

        Tham so:
            df: Bang du lieu chua cot Vehicle_Type (va khoa xe neu co).

        Tra ve:
            DataFrame gom nhom_phuong_tien, so_luot_phuong_tien va
            ty_le_phuong_tien_pct.

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot Vehicle_Type.
        """

        du_lieu = self.chuan_hoa_loai_xe(df)

        if {
            "Accident_Index",
            "Vehicle_Reference"
        }.issubset(du_lieu.columns):

            du_lieu = du_lieu.drop_duplicates(
                subset=[
                    "Accident_Index",
                    "Vehicle_Reference"
                ]
            )

        bang = (
            du_lieu.groupby(
                "nhom_phuong_tien",
                dropna=False
            )
            .size()
            .reset_index(
                name="so_luot_phuong_tien"
            )
        )

        tong = bang["so_luot_phuong_tien"].sum()

        bang["ty_le_phuong_tien_pct"] = (
            bang["so_luot_phuong_tien"]
            / tong * 100
        ).round(4)

        return bang

    def theo_tuoi_xe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Phan tich ket hop nhom phuong tien va nhom tuoi xe.

        Tham so:
            df: Bang du lieu tai nan chua Vehicle_Type va Age_of_Vehicle.

        Tra ve:
            DataFrame tong hop KSI theo [nhom_phuong_tien, nhom_tuoi_xe].

        Ngoai le:
            DuLieuRongError: Khi du lieu rong.
            ThieuCotError: Khi thieu cot bat buoc.
            LoiPhanTichError: Khi du lieu khong hop le.
        """

        du_lieu = self.chuan_hoa_loai_xe(df)

        du_lieu = (
            PhanTichTheoNhomTuoi
            .tao_nhom_tuoi(du_lieu)
        )

        return tong_hop(
            du_lieu,
            [
                "nhom_phuong_tien",
                "nhom_tuoi_xe"
            ]
        )


class BoPhanTichTaiNan(PhanTichDuLieu):
    """Dieu phoi phan tich tai nan theo cap vu va cap xe."""

    def __init__(self, du_lieu: pd.DataFrame, nguong_mau: int = 30) -> None:
        """Khoi tao bo dieu phoi phan tich va chuan bi du lieu cap vu, cap xe."""

        self.thong_ke = ThongKeCoBan()
        self.theo_tuoi = PhanTichTheoNhomTuoi()
        self.theo_duong = PhanTichTheoLoaiDuong()
        self.theo_loai_xe = PhanTichTheoLoaiXe()
        self.theo_thoi_gian = PhanTichTheoThoiGian()
        self.moi_truong = PhanTichMoiTruong()

        self.ty_le = PhanTichTyLeNghiemTrong(
            nguong_mau
        )

        self.tong_quan = PhanTichTaiNan()

        self.ket_hop = PhanTichKetHop(
            nguong_mau
        )

        self._du_lieu = self.chuan_bi_du_lieu(
            du_lieu
        )

        self._du_lieu_cap_vu = (
            self._du_lieu
            .drop_duplicates(
                subset=["Accident_Index"]
            )
            .reset_index(drop=True)
        )

        self._bang_ket_qua = {}

    @staticmethod
    def chuan_bi_du_lieu(df: pd.DataFrame) -> pd.DataFrame:
        """Kiem tra toan ven va chuan hoa bang du lieu da ghep (2005-2016).

        Tham so:
            df: DataFrame da ghep hai nguon tai nan va phuong tien.

        Tra ve:
            DataFrame da chuan hoa cac cot phan nhom, loc giai doan 2005-2016
            va bo sung cot nhi phan la_nghiem_trong.

        Ngoai le:
            LoiPhanTichError: Khi khong phai DataFrame, thieu/trung khoa,
                muc do sai hoac thong tin cap vu mau thuan.
            DuLieuRongError: Khi du lieu rong hoac khong co nam 2005-2016.
            ThieuCotError: Khi thieu bat ky cot bat buoc nao.
        """

        if not isinstance(df, pd.DataFrame):
            raise LoiPhanTichError(
                "Du lieu dau vao phai la DataFrame."
            )

        if df.empty:
            raise DuLieuRongError(
                "Du lieu phan tich rong."
            )

        if "Year" not in df and "Year_tai_nan" in df:
            df = df.assign(Year=df["Year_tai_nan"])
        cot_bat_buoc = [
            "Accident_Index",
            "Vehicle_Reference",
            "Accident_Severity",
            "Year",
            "Age_of_Vehicle",
            "Vehicle_Type",
            "Road_Type",
            "Weather_Conditions",
            "Number_of_Casualties"
        ]

        cot_thieu = [
            cot for cot in cot_bat_buoc
            if cot not in df.columns
        ]

        if cot_thieu:
            raise ThieuCotError(
                f"Thieu cot: {cot_thieu}"
            )

        ket_qua = df.copy()

        ket_qua["Year"] = pd.to_numeric(
            ket_qua["Year"],
            errors="coerce"
        )

        ket_qua = ket_qua.loc[
            ket_qua["Year"].between(2005, 2016)
        ].copy()

        if ket_qua.empty:
            raise DuLieuRongError(
                "Khong co du lieu trong giai doan 2005-2016."
            )

        khoa_xe = [
            "Accident_Index",
            "Vehicle_Reference"
        ]

        if ket_qua[khoa_xe].isna().any().any():
            raise LoiPhanTichError(
                "Khoa tai nan hoac phuong tien bi thieu."
            )

        if not ket_qua["Accident_Severity"].isin(
            ["Fatal", "Serious", "Slight"]
        ).all():
            raise LoiPhanTichError(
                "Muc do tai nan khong hop le."
            )

        cot_cap_vu = [
            "Accident_Severity",
            "Year",
            "Road_Type",
            "Weather_Conditions",
            "Number_of_Casualties"
        ]

        for cot in ["Hour", "Time"]:
            if cot in ket_qua.columns:
                cot_cap_vu.append(cot)

        mau_thuan = (
            ket_qua.groupby("Accident_Index")[cot_cap_vu]
            .nunique(dropna=False)
            .gt(1)
            .any()
            .any()
        )

        if mau_thuan:
            raise LoiPhanTichError(
                "Thong tin cap vu tai nan khong nhat quan."
            )

        if ket_qua.duplicated(khoa_xe).any():
            raise LoiPhanTichError(
                "Trung khoa Accident_Index va Vehicle_Reference."
            )

        ket_qua["Year"] = (
            ket_qua["Year"].astype("int64")
        )

        ket_qua["la_nghiem_trong"] = np.where(
            ket_qua["Accident_Severity"].isin(
                ["Fatal", "Serious"]
            ),
            1,
            0
        ).astype("int8")

        ket_qua = (
            PhanTichTheoNhomTuoi
            .tao_nhom_tuoi(ket_qua)
        )

        ket_qua = (
            PhanTichTheoLoaiDuong
            .chuan_hoa_loai_duong(ket_qua)
        )

        ket_qua = (
            PhanTichTheoLoaiXe
            .chuan_hoa_loai_xe(ket_qua)
        )

        ket_qua = (
            PhanTichTheoThoiGian
            .chuan_hoa_khung_gio(ket_qua)
        )

        ket_qua = (
            PhanTichMoiTruong
            .chuan_hoa_thoi_tiet(ket_qua)
        )

        return ket_qua.reset_index(drop=True)

    @property
    def du_lieu_cap_vu(self) -> pd.DataFrame:
        """Moi dong tuong ung mot vu tai nan."""

        return self._du_lieu_cap_vu.copy()

    @property
    def du_lieu_cap_xe(self) -> pd.DataFrame:
        """Moi dong tuong ung mot luot phuong tien."""

        return self._du_lieu.copy()

    @property
    def so_vu(self) -> int:
        """Tra ve tong so vu tai nan duy nhat trong pham vi phan tich."""

        return len(self._du_lieu_cap_vu)

    @property
    def so_luot_phuong_tien(self) -> int:
        """Tra ve tong so luot phuong tien trong pham vi phan tich."""

        return len(self._du_lieu)

    @property
    def so_vu_nghiem_trong(self) -> int:
        """Tra ve so vu tai nan nghiem trong (Fatal hoac Serious)."""

        return int(
            self._du_lieu_cap_vu[
                "la_nghiem_trong"
            ].sum()
        )

    @property
    def ty_le_nghiem_trong_chung(self) -> float:
        """Tra ve ty le KSI chung cap vu (%)."""

        return self.thong_ke.tinh_ty_le_nghiem_trong(
            self._du_lieu_cap_vu["la_nghiem_trong"]
        )

    @property
    def tong_so_nguoi_thuong_vong(self) -> int:
        """Tra ve tong so nguoi thuong vong tinh o cap vu tai nan."""

        thuong_vong = pd.to_numeric(
            self._du_lieu_cap_vu[
                "Number_of_Casualties"
            ],
            errors="coerce"
        )

        if (
            thuong_vong.isna().any()
            or not np.isfinite(thuong_vong).all()
            or (thuong_vong < 0).any()
            or (thuong_vong % 1 != 0).any()
        ):
            raise LoiPhanTichError(
                "So nguoi thuong vong khong hop le."
            )

        return int(thuong_vong.sum())

    def phan_tich(self, du_lieu: pd.DataFrame) -> pd.DataFrame:
        """Trien khai phuong thuc phan_tich cua lop cha PhanTichDuLieu.

        Tham so:
            du_lieu: Bang du lieu tai nan can thong ke phan bo muc do.

        Tra ve:
            DataFrame phan bo so vu va ty le theo Fatal, Serious, Slight.

        Ngoai le:
            DuLieuRongError: Khi du_lieu rong.
            ThieuCotError: Khi thieu Accident_Index hoac Accident_Severity.
            GiaTriThieuToanBoError: Khi khong co muc do hop le.
            LoiPhanTichError: Khi du lieu khong nhat quan.
        """

        return self.tong_quan.phan_bo_muc_do(
            du_lieu
        )

    def thuc_hien(self) -> pd.DataFrame:
        """Thuc hien phan tich phan bo muc do tren du lieu cap vu noi tai.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            DataFrame phan bo muc do nghiem trong cap vu.

        Ngoai le:
            DuLieuRongError: Khi du lieu cap vu rong.
            LoiPhanTichError: Khi du lieu khong nhat quan.
        """

        return self.phan_tich(
            self._du_lieu_cap_vu
        )

    def tao_bang_ket_qua(self) -> dict[str, pd.DataFrame]:
        """Tao 5 bang phan tich chinh thuc dong bo voi bieu do TV4.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Tu dien anh xa ten bang (b1..b5) toi ban sao DataFrame ket qua.

        Ngoai le:
            DuLieuRongError: Khi bang con rong sau khi loai gia tri thieu.
            LoiPhanTichError: Khi du lieu khong hop le trong qua trinh tong hop.
        """

        danh_sach_nhom = {
            "b1_to_hop_tuoi_xe_va_loai_duong": [
                "nhom_tuoi_xe",
                "nhom_loai_duong"
            ],

            "b2_theo_loai_duong_va_khung_gio": [
                "nhom_loai_duong",
                "khung_gio"
            ],

            "b3_theo_nhom_phuong_tien": [
                "nhom_phuong_tien"
            ],

            "b4_theo_dieu_kien_moi_truong": [
                "thoi_tiet_chuan"
            ],

            "b5_xu_huong_theo_nam": [
                "Year"
            ]
        }

        self._bang_ket_qua = {}

        for ten_bang, cot_nhom in danh_sach_nhom.items():

            bang = tong_hop(
                self._du_lieu.dropna(subset=cot_nhom),
                cot_nhom
            )

            if ten_bang in [
                "b1_to_hop_tuoi_xe_va_loai_duong",
                "b3_theo_nhom_phuong_tien"
            ]:

                bang["so_vu_lien_quan"] = bang["so_vu"]

                # Tinh trung vi tuoi xe o cap phuong tien.
                tuoi_xe = self._du_lieu[
                    cot_nhom + ["Age_of_Vehicle"]
                ].copy()

                tuoi_xe["Age_of_Vehicle"] = pd.to_numeric(
                    tuoi_xe["Age_of_Vehicle"],
                    errors="coerce"
                )

                tuoi = tuoi_xe["Age_of_Vehicle"]

                tuoi_xe["Age_of_Vehicle"] = tuoi.where(
                    tuoi.between(0, 50)
                )

                trung_vi = (
                    tuoi_xe.groupby(
                        cot_nhom,
                        dropna=False,
                        observed=True
                    )["Age_of_Vehicle"]
                    .median()
                    .reset_index(
                        name="tuoi_xe_trung_vi"
                    )
                )

                bang = bang.merge(
                    trung_vi,
                    on=cot_nhom,
                    how="left",
                    validate="one_to_one"
                )

                # Thuong vong khong the quy rieng cho tung xe.
                bang = bang.drop(
                    columns=["so_nguoi_thuong_vong"],
                    errors="ignore"
                )

            else:

                bang["tong_thuong_vong"] = (
                    bang["so_nguoi_thuong_vong"]
                )

                bang["thuong_vong_tb_moi_vu"] = (
                    bang["tong_thuong_vong"]
                    / bang["so_vu"]
                ).round(4)

            bang["du_nguong_mau"] = (
                bang["so_vu"] >= self.ty_le.nguong_mau
            )

            bang["chenh_lech_diem_phan_tram"] = (
                bang["ty_le_vu_nghiem_trong_pct"]
                - self.ty_le_nghiem_trong_chung
            ).round(4)

            bang = bang.sort_values(
                by=cot_nhom,
                kind="stable"
            ).reset_index(drop=True)

            self._bang_ket_qua[ten_bang] = bang

        return {
            ten: bang.copy()
            for ten, bang in self._bang_ket_qua.items()
        }

    @property
    def bang_ket_qua(self) -> dict[str, pd.DataFrame]:
        """Tra ve ban sao cac bang ket qua."""

        if not self._bang_ket_qua:
            return self.tao_bang_ket_qua()

        return {
            ten: bang.copy()
            for ten, bang in self._bang_ket_qua.items()
        }

    def luu_bang_csv(self, thu_muc_bang: str | Path) -> list[Path]:
        """Xuat 5 bang ket qua bang csv.writer.

        Tham so:
            thu_muc_bang: Thu muc chua cac tep CSV.

        Tra ve:
            Danh sach duong dan cac tep da tao.

        Ngoai le:
            OSError: Khong the tao hoac ghi tep.
        """

        thu_muc = Path(thu_muc_bang)

        thu_muc.mkdir(
            parents=True,
            exist_ok=True
        )

        danh_sach_tep = []

        for ten_bang, bang in self.bang_ket_qua.items():

            duong_dan = thu_muc / f"{ten_bang}.csv"

            with duong_dan.open(
                "w",
                encoding="utf-8-sig",
                newline=""
            ) as tep:

                writer = csv.writer(tep)

                writer.writerow(bang.columns.tolist())

                for dong in bang.itertuples(
                    index=False,
                    name=None
                ):

                    writer.writerow([
                        "" if pd.isna(gia_tri)
                        else gia_tri
                        for gia_tri in dong
                    ])

            danh_sach_tep.append(duong_dan)

        return danh_sach_tep

    @staticmethod
    def _chon_nhom(bang: pd.DataFrame, cot_nhom: list[str], nguong_mau: int,
        cao_nhat: bool = True) -> dict[str, object] | None:
        """Chon nhom co ty le KSI cao hoac thap nhat."""

        hop_le = bang.loc[
            bang["so_vu"] >= nguong_mau
        ].copy()

        if hop_le.empty:
            return None

        hop_le = hop_le.sort_values(
            by=[
                "ty_le_vu_nghiem_trong_pct",
                "so_vu"
            ] + cot_nhom,
            ascending=[
                not cao_nhat,
                False
            ] + [True] * len(cot_nhom),
            kind="stable"
        )

        dong = hop_le.iloc[0]

        ket_qua = {
            cot: str(dong[cot])
            for cot in cot_nhom
        }

        ket_qua["so_vu"] = int(
            dong["so_vu"]
        )

        ket_qua["so_vu_nghiem_trong"] = int(
            dong["so_vu_nghiem_trong"]
        )

        ket_qua["ty_le_vu_nghiem_trong_pct"] = float(
            dong["ty_le_vu_nghiem_trong_pct"]
        )

        return ket_qua

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        """Rut trich cac chi so tra loi cau hoi nghien cuu cua de tai.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Tu dien chua thong ke tong quan va nhom cao/thap nhat theo
            tuoi xe, loai duong, to hop, khung gio, thoi tiet va phuong tien.

        Ngoai le:
            DuLieuRongError: Khi bang tong hop rong.
            LoiPhanTichError: Khi so lieu khong hop le trong qua trinh tinh.
        """

        nguong = self.ty_le.nguong_mau

        bang_tuoi = tong_hop(
            self._du_lieu,
            ["nhom_tuoi_xe"]
        )

        bang_duong = tong_hop(
            self._du_lieu,
            ["nhom_loai_duong"]
        )

        bang_gio = tong_hop(
            self._du_lieu,
            ["khung_gio"]
        )

        cac_bang = self.bang_ket_qua

        bang_to_hop = cac_bang[
            "b1_to_hop_tuoi_xe_va_loai_duong"
        ]

        bang_xe = cac_bang[
            "b3_theo_nhom_phuong_tien"
        ]

        bang_thoi_tiet = cac_bang[
            "b4_theo_dieu_kien_moi_truong"
        ]

        bang_tuoi = bang_tuoi.dropna(subset=["nhom_tuoi_xe"])
        bang_duong = bang_duong.dropna(subset=["nhom_loai_duong"])
        bang_gio = bang_gio.dropna(subset=["khung_gio"])
        nguong_to_hop = max(nguong, 50 if self.so_vu >= 5000 else 1)

        return {
            "pham_vi_nam_du_lieu_ghep": "2005-2016",

            "so_vu_hop_le": self.so_vu,

            "so_luot_phuong_tien":
                self.so_luot_phuong_tien,

            "so_vu_nghiem_trong":
                self.so_vu_nghiem_trong,

            "tong_thuong_vong_cap_vu":
                self.tong_so_nguoi_thuong_vong,

            "ty_le_vu_nghiem_trong_pct":
                self.ty_le_nghiem_trong_chung,

            "nguong_mau_toi_thieu": nguong,

            "nhom_tuoi_xe_cao_nhat":
                self._chon_nhom(
                    bang_tuoi,
                    ["nhom_tuoi_xe"],
                    nguong
                ),

            "nhom_tuoi_xe_thap_nhat":
                self._chon_nhom(
                    bang_tuoi,
                    ["nhom_tuoi_xe"],
                    nguong,
                    cao_nhat=False
                ),

            "loai_duong_cao_nhat":
                self._chon_nhom(
                    bang_duong,
                    ["nhom_loai_duong"],
                    nguong
                ),

            "loai_duong_thap_nhat":
                self._chon_nhom(
                    bang_duong,
                    ["nhom_loai_duong"],
                    nguong,
                    cao_nhat=False
                ),

            "to_hop_cao_nhat":
                self._chon_nhom(
                    bang_to_hop,
                    [
                        "nhom_tuoi_xe",
                        "nhom_loai_duong"
                    ],
                    nguong_to_hop
                ),

            "khung_gio_cao_nhat":
                self._chon_nhom(
                    bang_gio,
                    ["khung_gio"],
                    nguong
                ),

            "thoi_tiet_cao_nhat":
                self._chon_nhom(
                    bang_thoi_tiet,
                    ["thoi_tiet_chuan"],
                    nguong
                ),

            "nhom_phuong_tien_cao_nhat":
                self._chon_nhom(
                    bang_xe,
                    ["nhom_phuong_tien"],
                    nguong
                )
        }

    def __len__(self) -> int:
        """Tra ve so vu tai nan duy nhat trong bo phan tich."""

        return self.so_vu

    def __getitem__(self, ten_cot: str) -> pd.Series:
        """Tra ve ban sao Series cua cot duoc truy cap tu du lieu cap xe."""

        return self._du_lieu[ten_cot].copy()

    def __repr__(self) -> str:
        """Tra ve bieu dien chuoi ky thuat cua BoPhanTichTaiNan."""

        return (
            f"BoPhanTichTaiNan("
            f"so_vu={self.so_vu}, "
            f"so_luot_phuong_tien="
            f"{self.so_luot_phuong_tien})"
        )

    def __str__(self) -> str:
        """Tra ve chuoi tom tat de doc cua BoPhanTichTaiNan."""

        return (
            f"Bo phan tich: {self.so_vu} vu tai nan, "
            f"{self.so_luot_phuong_tien} luot phuong tien, "
            f"KSI={self.ty_le_nghiem_trong_chung:.4f}%"
        )


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cac cau hoi nghien cuu tu bang du lieu sach.

    Tham so:
        df: DataFrame da lam sach va ghep hai nguon.

    Tra ve:
        Tu dien cac chi so co the chuyen sang JSON.

    Ngoai le:
        DuLieuRongError: Du lieu rong.
        ThieuCotError: Thieu cot bat buoc.
        LoiPhanTichError: Du lieu khong hop le.
    """

    bo_phan = BoPhanTichTaiNan(df)

    return bo_phan.tra_loi_cau_hoi()
