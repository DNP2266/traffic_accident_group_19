from __future__ import annotations

import csv
from pathlib import Path

import pandas as pd
import numpy as np

from .lop_co_so import (
    DuLieuRongError,
    ThieuCotError,
    LoiPhanTichError,
    GiaTriThieuToanBoError,
    PhanTichDuLieu,
)

class ThongKeCoBan:
    """Thực hiện các phép thống kê cơ bản trên dữ liệu."""

    def thong_ke_mo_ta(self, df, cac_cot=None):
        """Thống kê mô tả các cột số."""
        if cac_cot is None:
            cac_cot = df.select_dtypes(include='number').columns

        return df[cac_cot].describe()

    def dem_gia_tri(self, df, cot):
        """Đếm số lần xuất hiện của từng giá trị."""
        return df[cot].value_counts()

    def tinh_trung_binh(self, df, cot):
        """Tính giá trị trung bình."""
        return df[cot].mean()

    def tinh_trung_vi(self, df, cot):
        """Tính trung vị."""
        return df[cot].median()

    def tinh_do_lech_chuan(self, df, cot):
        """Tính độ lệch chuẩn."""
        return df[cot].std()

    def thong_ke_nhom(self, df, cot_nhom, cot_tinh_toan):
        """Thống kê dữ liệu theo từng nhóm."""
        return df.groupby(cot_nhom)[cot_tinh_toan].agg(
            ['count', 'mean', 'median', 'min', 'max']
        )
    
    @staticmethod
    def tinh_ty_le_nghiem_trong(
        du_lieu: pd.Series
    ) -> float:
        """Tinh ty le tai nan nghiem trong bang NumPy."""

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
    def tom_tat_phan_bo(
        du_lieu: pd.Series
    ) -> dict:
        """Tinh cac chi so thong ke mo ta bang NumPy."""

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
        self._theo_tuoi = PhanTichTheoNhomTuoi()
        self._theo_duong = PhanTichTheoLoaiDuong()
        self._theo_thoi_gian = PhanTichTheoThoiGian()

    def phan_bo_muc_do(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Thong ke so vu theo muc do nghiem trong."""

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

    def phan_tich_theo_tuoi_xe(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich KSI theo nhom tuoi xe."""

        return self._theo_tuoi.phan_tich(df)

    def phan_tich_theo_loai_duong(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich KSI theo loai duong."""

        return self._theo_duong.phan_tich(df)

    def phan_tich_theo_khu_vuc(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich KSI theo khu vuc."""

        return self._theo_duong.theo_khu_vuc(df)

    def phan_tich_theo_nam(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich xu huong KSI theo nam."""

        return self._theo_thoi_gian.theo_nam(df)

class PhanTichKetHop:
    """Phan tich ket hop nhieu yeu to lien quan den tai nan."""

    def __init__(
        self,
        nguong_mau: int = 30
    ) -> None:

        self._ty_le = PhanTichTyLeNghiemTrong(
            nguong_mau
        )

        self._theo_tuoi = PhanTichTheoNhomTuoi()
        self._theo_duong = PhanTichTheoLoaiDuong()

    def phan_tich_cheo(
        self,
        df: pd.DataFrame,
        cot_1: str,
        cot_2: str
    ) -> pd.DataFrame:
        """Tinh ty le KSI theo hai yeu to ket hop."""

        if cot_1 == cot_2:
            raise LoiPhanTichError(
                "Hai cot phan tich phai khac nhau."
            )

        return tong_hop(
            df,
            [cot_1, cot_2]
        )

    def phan_tich_tuoi_xe_loai_duong(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich ket hop tuoi xe va loai duong."""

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

    def tim_nhom_cao_nhat(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tim to hop co KSI cao nhat va du nguong mau."""

        return self._ty_le.ty_le_cao_nhat(df)

    def so_sanh_ty_le(
        self,
        df: pd.DataFrame,
        cot_nhom: str | list[str]
    ) -> pd.DataFrame:
        """So sanh KSI tung nhom voi KSI chung."""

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

        return (
            f"PhanTichKetHop("
            f"nguong_mau={self._ty_le.nguong_mau})"
        )


def tong_hop(
    df: pd.DataFrame,
    theo: str | list[str]
) -> pd.DataFrame:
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
    def tao_nhom_tuoi(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuan hoa tuoi xe thanh cac nhom phan tich."""

        if df.empty:
            raise DuLieuRongError(
                "Du lieu phuong tien rong."
            )

        if "Age_of_Vehicle" not in df.columns:
            raise ThieuCotError(
                "Thieu cot Age_of_Vehicle."
            )

        ket_qua = df.copy()

        tuoi = pd.to_numeric(
            ket_qua["Age_of_Vehicle"],
            errors="coerce"
        )

        tuoi = tuoi.where(
            (tuoi >= 0) & np.isfinite(tuoi)
        )

        nhom = pd.cut(
            tuoi,
            bins=[-1, 3, 7, 12, np.inf],
            labels=[
                "0-3",
                "4-7",
                "8-12",
                "Tren 12 nam"
            ]
        )

        ket_qua["nhom_tuoi_xe"] = (
            nhom.cat.add_categories(["Khong ro"])
            .fillna("Khong ro")
        )

        return ket_qua

    def phan_tich(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tong hop ty le KSI theo nhom tuoi xe."""

        du_lieu = self.tao_nhom_tuoi(df)

        return tong_hop(
            du_lieu,
            ["nhom_tuoi_xe"]
        )

    def theo_loai_duong(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich ket hop tuoi xe va loai duong."""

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
    def chuan_hoa_loai_duong(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuan hoa cot loai duong."""

        if df.empty:
            raise DuLieuRongError(
                "Du lieu tai nan rong."
            )

        if "Road_Type" not in df.columns:
            raise ThieuCotError(
                "Thieu cot Road_Type."
            )

        ket_qua = df.copy()

        loai_duong = (
            ket_qua["Road_Type"]
            .astype("string")
            .str.strip()
            .fillna("Unknown")
        )

        danh_muc = [
            "Single carriageway",
            "Dual carriageway",
            "Roundabout",
            "One way street",
            "Slip road",
            "Unknown"
        ]

        ket_qua["nhom_loai_duong"] = (
            loai_duong.where(
                loai_duong.isin(danh_muc),
                "Unknown"
            )
        )

        return ket_qua

    def phan_tich(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tinh ty le KSI theo tung loai duong."""

        du_lieu = self.chuan_hoa_loai_duong(df)

        return tong_hop(
            du_lieu,
            ["nhom_loai_duong"]
        )

    def theo_khu_vuc(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich theo khu vuc thanh thi va nong thon."""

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

    def __init__(
        self,
        nguong_mau: int = 30
    ) -> None:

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

    def theo_nhom(
        self,
        df: pd.DataFrame,
        cot_nhom: str | list[str]
    ) -> pd.DataFrame:
        """Tinh ty le KSI theo nhom."""

        return tong_hop(
            df,
            cot_nhom
        )

    def ty_le_cao_nhat(
        self,
        bang: pd.DataFrame,
        cot_ty_le: str = "ty_le_vu_nghiem_trong_pct"
    ) -> pd.DataFrame:
        """Tim nhom co ty le KSI cao nhat va du nguong mau."""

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

    def so_sanh_voi_trung_binh(
        self,
        bang: pd.DataFrame,
        ty_le_chung: float
    ) -> pd.DataFrame:
        """So sanh KSI tung nhom voi KSI chung."""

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

        return (
            f"PhanTichTyLeNghiemTrong("
            f"nguong_mau={self._nguong_mau})"
        )

class PhanTichTheoThoiGian:
    """Phan tich tai nan theo ngay, nam va khung gio."""

    @staticmethod
    def chuan_hoa_khung_gio(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Chia thoi gian thanh cac khung gio phan tich."""

        if df.empty:
            raise DuLieuRongError(
                "Du lieu tai nan rong."
            )

        ket_qua = df.copy()

        if "Hour" in ket_qua.columns:
            gio = pd.to_numeric(
                ket_qua["Hour"],
                errors="coerce"
            )

        elif "Time" in ket_qua.columns:
            gio = pd.to_datetime(
                ket_qua["Time"],
                format="%H:%M",
                errors="coerce"
            ).dt.hour

        else:
            raise ThieuCotError(
                "Thieu cot Hour hoac Time."
            )

        gio = gio.where(
            gio.between(0, 23) & (gio % 1 == 0)
        )

        ket_qua["gio"] = gio.astype("Int64")

        mang_gio = gio.to_numpy(
            dtype=float,
            na_value=np.nan
        )

        dieu_kien = [
            (mang_gio >= 0) & (mang_gio <= 5),
            (mang_gio >= 6) & (mang_gio <= 9),
            (mang_gio >= 10) & (mang_gio <= 15),
            (mang_gio >= 16) & (mang_gio <= 19),
            (mang_gio >= 20) & (mang_gio <= 23)
        ]

        nhan = [
            "Dem",
            "Cao diem sang",
            "Giua ngay",
            "Cao diem chieu",
            "Toi"
        ]

        ket_qua["khung_gio"] = np.select(
            dieu_kien,
            nhan,
            default="Khong ro"
        )

        return ket_qua

    def theo_ngay(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich tai nan theo ngay trong tuan."""

        return tong_hop(
            df,
            ["Day_of_Week"]
        )

    def theo_nam(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich xu huong tai nan theo nam."""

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

    def theo_khung_gio(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tinh ty le KSI theo tung khung gio."""

        du_lieu = self.chuan_hoa_khung_gio(df)

        return tong_hop(
            du_lieu,
            ["khung_gio"]
        )

    def theo_loai_duong_va_khung_gio(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich ket hop loai duong va khung gio."""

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
    def chuan_hoa_thoi_tiet(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuan hoa cac nhom dieu kien thoi tiet."""

        if df.empty:
            raise DuLieuRongError(
                "Du lieu tai nan rong."
            )

        if "Weather_Conditions" not in df.columns:
            raise ThieuCotError(
                "Thieu cot Weather_Conditions."
            )

        ket_qua = df.copy()

        thoi_tiet = (
            ket_qua["Weather_Conditions"]
            .astype("string")
            .str.strip()
            .str.lower()
            .fillna("unknown")
        )

        dieu_kien = [
            thoi_tiet.str.startswith("fine").to_numpy(dtype=bool),
            thoi_tiet.str.startswith("raining").to_numpy(dtype=bool),
            thoi_tiet.str.startswith("snowing").to_numpy(dtype=bool),
            thoi_tiet.eq("fog or mist").to_numpy(dtype=bool),
            thoi_tiet.isin(["unknown", ""]).to_numpy(dtype=bool)
        ]

        nhan = [
            "Troi tot",
            "Mua",
            "Tuyet",
            "Suong mu",
            "Khong ro"
        ]

        ket_qua["thoi_tiet_chuan"] = np.select(
            dieu_kien,
            nhan,
            default="Khac"
        )

        return ket_qua

    @staticmethod
    def chuan_hoa_mat_duong(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuan hoa dieu kien be mat duong."""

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

    def theo_mat_duong(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tinh ty le KSI theo dieu kien mat duong."""

        du_lieu = self.chuan_hoa_mat_duong(df)

        return tong_hop(
            du_lieu,
            ["Road_Surface_Conditions"]
        )

    def theo_thoi_tiet(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tinh ty le KSI theo dieu kien thoi tiet."""

        du_lieu = self.chuan_hoa_thoi_tiet(df)

        return tong_hop(
            du_lieu,
            ["thoi_tiet_chuan"]
        )

    def ket_hop(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich ket hop thoi tiet va mat duong."""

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
    def chuan_hoa_loai_xe(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Chuan hoa loai phuong tien thanh 7 nhom."""

        if df.empty:
            raise DuLieuRongError(
                "Du lieu phuong tien rong."
            )

        if "Vehicle_Type" not in df.columns:
            raise ThieuCotError(
                "Thieu cot Vehicle_Type."
            )

        ket_qua = df.copy()

        loai_xe = (
            ket_qua["Vehicle_Type"]
            .astype("string")
            .str.strip()
            .str.lower()
            .fillna("unknown")
        )

        dieu_kien = [
            loai_xe.eq("car").to_numpy(dtype=bool),

            loai_xe.str.contains(
                "motorcycle",
                regex=False
            ).to_numpy(dtype=bool),

            loai_xe.eq(
                "pedal cycle"
            ).to_numpy(dtype=bool),

            loai_xe.str.contains(
                r"bus|coach"
            ).to_numpy(dtype=bool),

            loai_xe.str.contains(
                r"goods|van"
            ).to_numpy(dtype=bool),

            loai_xe.str.contains(
                "taxi",
                regex=False
            ).to_numpy(dtype=bool)
        ]

        nhan = [
            "O to",
            "Xe may",
            "Xe dap",
            "Xe buyt",
            "Xe tai va xe van",
            "Taxi"
        ]

        ket_qua["nhom_phuong_tien"] = np.select(
            dieu_kien,
            nhan,
            default="Khac/Khong ro"
        )

        return ket_qua

    def phan_tich(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Tinh ty le KSI theo nhom phuong tien."""

        du_lieu = self.chuan_hoa_loai_xe(df)

        return tong_hop(
            du_lieu,
            ["nhom_phuong_tien"]
        )

    def tan_suat(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Thong ke so luot phuong tien theo nhom."""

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

    def theo_tuoi_xe(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Phan tich ket hop loai xe va nhom tuoi xe."""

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

    def __init__(
        self,
        du_lieu: pd.DataFrame,
        nguong_mau: int = 30
    ) -> None:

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
    def chuan_bi_du_lieu(
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Kiem tra va chuan hoa bang du lieu da ghep."""

        if not isinstance(df, pd.DataFrame):
            raise LoiPhanTichError(
                "Du lieu dau vao phai la DataFrame."
            )

        if df.empty:
            raise DuLieuRongError(
                "Du lieu phan tich rong."
            )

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

        return len(self._du_lieu_cap_vu)

    @property
    def so_luot_phuong_tien(self) -> int:

        return len(self._du_lieu)

    @property
    def so_vu_nghiem_trong(self) -> int:

        return int(
            self._du_lieu_cap_vu[
                "la_nghiem_trong"
            ].sum()
        )

    @property
    def ty_le_nghiem_trong_chung(self) -> float:

        return self.thong_ke.tinh_ty_le_nghiem_trong(
            self._du_lieu_cap_vu["la_nghiem_trong"]
        )

    @property
    def tong_so_nguoi_thuong_vong(self) -> int:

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

    def phan_tich(
        self,
        du_lieu: pd.DataFrame
    ) -> pd.DataFrame:
        """Trien khai phuong thuc cua lop cha."""

        return self.tong_quan.phan_bo_muc_do(
            du_lieu
        )

    def thuc_hien(self) -> pd.DataFrame:
        """Thuc hien phan tich tong quan."""

        return self.phan_tich(
            self._du_lieu_cap_vu
        )
    
    def tao_bang_ket_qua(
        self
    ) -> dict[str, pd.DataFrame]:
        """Tao 5 bang phan tich chinh thuc cua de tai."""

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
                self._du_lieu,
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
                    (tuoi >= 0) & np.isfinite(tuoi)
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
    def bang_ket_qua(
        self
    ) -> dict[str, pd.DataFrame]:
        """Tra ve ban sao cac bang ket qua."""

        if not self._bang_ket_qua:
            return self.tao_bang_ket_qua()

        return {
            ten: bang.copy()
            for ten, bang in self._bang_ket_qua.items()
        }

    def luu_bang_csv(
        self,
        thu_muc_bang: str | Path
    ) -> list[Path]:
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
    def _chon_nhom(
        bang: pd.DataFrame,
        cot_nhom: list[str],
        nguong_mau: int,
        cao_nhat: bool = True
    ) -> dict[str, object] | None:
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

    def tra_loi_cau_hoi(
        self
    ) -> dict[str, object]:
        """Rut trich cac chi so tra loi cau hoi nghien cuu."""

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

        # Khong xep hang cac nhom chua xac dinh.
        bang_tuoi = bang_tuoi.loc[
            bang_tuoi["nhom_tuoi_xe"] != "Khong ro"
        ]

        bang_duong = bang_duong.loc[
            bang_duong["nhom_loai_duong"] != "Unknown"
        ]

        bang_to_hop = bang_to_hop.loc[
            (bang_to_hop["nhom_tuoi_xe"] != "Khong ro")
            & (
                bang_to_hop["nhom_loai_duong"]
                != "Unknown"
            )
        ]

        bang_gio = bang_gio.loc[
            bang_gio["khung_gio"] != "Khong ro"
        ]

        bang_thoi_tiet = bang_thoi_tiet.loc[
            ~bang_thoi_tiet["thoi_tiet_chuan"].isin(
                ["Khong ro", "Khac"]
            )
        ]

        bang_xe = bang_xe.loc[
            bang_xe["nhom_phuong_tien"]
            != "Khac/Khong ro"
        ]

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
                    nguong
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

        return self.so_vu

    def __getitem__(self, ten_cot: str) -> pd.Series:

        return self._du_lieu[ten_cot].copy()

    def __repr__(self) -> str:

        return (
            f"BoPhanTichTaiNan("
            f"so_vu={self.so_vu}, "
            f"so_luot_phuong_tien="
            f"{self.so_luot_phuong_tien})"
        )

    def __str__(self) -> str:

        return (
            f"Bo phan tich: {self.so_vu} vu tai nan, "
            f"{self.so_luot_phuong_tien} luot phuong tien, "
            f"KSI={self.ty_le_nghiem_trong_chung:.4f}%"
        )

def tra_loi_cau_hoi(
    df: pd.DataFrame
) -> dict[str, object]:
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