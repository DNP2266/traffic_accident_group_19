"""Kiem thu tu dong cho khau lam sach, 3 ca bien va bat bien tinh tay."""

from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from tai_nan_giao_thong import (  # noqa: E402
    lam_sach,
    nap_du_lieu,
    thong_ke_lam_sach,
)
from tai_nan_giao_thong.lam_sach import BoLamSachDuLieu
from tai_nan_giao_thong.lop_co_so import (
    LoiDuLieuError,
    ThieuCotError,
)

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _bang_tinh_tay_6_dong() -> pd.DataFrame:
    """Tao bang 6 dong co dap so dem tay chinh xac cho ca 4 khoa lam sach."""
    return pd.DataFrame(
        {
            "Accident_Index": ["B1", "B1", "B2", "B3", "B4", "B5"],
            "Vehicle_Reference": [1, 1, 1, 1, 1, 1],
            "Date": [
                "2016-01-01",
                "2016-01-01",
                "2016-01-02",
                "2016-01-03",
                "2016-01-04",
                "2016-01-05",
            ],
            "Time": ["08:30", "08:30", "14:00", "21:15", "02:10", np.nan],
            "Year": [2016, 2016, 2016, 2016, 2016, 2016],
            "Accident_Severity": [
                "Fatal",
                "Fatal",
                "Slight",
                "Serious",
                "Slight",
                "Slight",
            ],
            "Number_of_Casualties": [2, 2, 1, 1, 1, 1],
            "Road_Type": [
                "Single carriageway",
                "Single carriageway",
                "Dual carriageway",
                "Roundabout",
                "Data missing or out of range",
                "Single carriageway",
            ],
            "Speed_limit": [60.0, 60.0, 70.0, 0.0, 30.0, 30.0],
            "Weather_Conditions": [
                "Fine no high winds",
                "Fine no high winds",
                "Raining no high winds",
                "Unknown",
                "Fog or mist",
                "Fine no high winds",
            ],
            "Vehicle_Type": [
                "Car",
                "Car",
                "Car",
                "Car",
                "109",
                "Car",
            ],
            "Age_of_Vehicle": [np.nan, np.nan, 5.0, 111.0, 14.0, 3.0],
            "make": [" ford ", " ford ", "TOYOTA", "Honda", "Bmw", "FORD"],
        }
    )


def test_lam_sach_thuong() -> None:
    """Lam sach du lieu mau dat hau dieu kien HD-03 va loai dung 2 dong loi."""
    df_tho = nap_du_lieu(THU_MUC_MAU)
    df_sach = lam_sach(df_tho)

    # 21 dong ghep - 1 dong trung (A010,1) - 1 dong thieu Time (A012) = 19 dong
    assert len(df_sach) == 19
    assert df_sach.duplicated(
        subset=["Accident_Index", "Vehicle_Reference"]
    ).sum() == 0
    for cot in (
        "gio",
        "khung_gio",
        "la_nghiem_trong",
        "nhom_phuong_tien",
        "nhom_tuoi_xe",
        "nhom_loai_duong",
        "thoi_tiet_chuan",
    ):
        assert cot in df_sach.columns
    assert df_sach["gio"].between(0, 23).all()
    assert set(df_sach["la_nghiem_trong"].unique()).issubset({0, 1})
    assert not df_sach["nhom_phuong_tien"].isin(["109", "106", "108"]).any()
    assert df_sach["Age_of_Vehicle"].dropna().max() <= 50


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1 (Muc 5.5): bang rong phai phat sinh LoiDuLieuError."""
    with pytest.raises(LoiDuLieuError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc() -> None:
    """Ca bien 2 (Muc 5.5): thieu cot bat buoc phai phat sinh ThieuCotError."""
    df_thieu = pd.DataFrame({"Accident_Index": ["A1"], "Year": [2016]})
    with pytest.raises(ThieuCotError):
        lam_sach(df_thieu)


def test_lam_sach_cot_toan_thieu() -> None:
    """Ca bien 3 (Muc 5.5): cot bat buoc toan NaN/thieu an -> LoiDuLieuError."""
    df = _bang_tinh_tay_6_dong()
    df["Time"] = [
        np.nan,
        "Data missing or out of range",
        "Unknown",
        "",
        np.nan,
        "Not known",
    ]
    with pytest.raises(LoiDuLieuError):
        lam_sach(df)


def test_lam_sach_khong_sua_dau_vao_va_luy_dang() -> None:
    """lam_sach khong sua df truyen vao va goi 2 lan cho ket qua bang nhau."""
    df = nap_du_lieu(THU_MUC_MAU)
    ban_luu = df.copy(deep=True)

    kq1 = lam_sach(df)
    kq2 = lam_sach(df)

    pd.testing.assert_frame_equal(df, ban_luu)
    pd.testing.assert_frame_equal(kq1, kq2)


def test_thong_ke_lam_sach_bat_bien_tinh_tay() -> None:
    """Kiem thu bat bien (Muc 5.5): 4 khoa thong_ke_lam_sach khop 100% tinh tay."""
    df_truoc = _bang_tinh_tay_6_dong()
    df_sau = lam_sach(df_truoc)
    tk = thong_ke_lam_sach(df_truoc, df_sau)

    assert len(df_sau) == 4
    assert tk == {
        "gia_tri_thieu": 4,
        "ban_ghi_trung": 1,
        "kieu_sai": 3,
        "danh_muc_chuan_hoa": 14,
    }


def test_thong_ke_lam_sach_du_bon_khoa_va_oop() -> None:
    """Kiem tra dung 4 khoa int thuan Python va cac phuong thuc OOP cua BoLamSach."""
    df_tho = nap_du_lieu(THU_MUC_MAU)
    df_sach = lam_sach(df_tho)
    tk = thong_ke_lam_sach(df_tho, df_sach)

    assert set(tk.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert all(type(v) is int and v >= 0 for v in tk.values())

    bo1 = BoLamSachDuLieu()
    bo2 = BoLamSachDuLieu()
    assert len(bo1) == 4
    assert bo1 == bo2
    assert "BoLamSachDuLieu" in repr(bo1)
    assert BoLamSachDuLieu.la_gia_tri_thieu_an(np.nan, {"Unknown"})
    assert BoLamSachDuLieu.la_gia_tri_thieu_an(" Unknown ", {"Unknown"})
    assert not BoLamSachDuLieu.la_gia_tri_thieu_an("Car", {"Unknown"})

    with pytest.raises(LoiDuLieuError):
        thong_ke_lam_sach(df_tho, pd.DataFrame())
