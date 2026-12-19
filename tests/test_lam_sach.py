"""Cac ca kiem thu tu dong cho lam_sach va thong_ke_lam_sach."""

import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal
import pytest

from src.ten_goi import lam_sach, thong_ke_lam_sach
from src.ten_goi.lop_co_so import (
    DuLieuRongError,
    GiaTriThieuToanBoError,
    LoiLamSachError,
    ThieuCotError,
)


def _tao_bang_mau_lam_sach() -> pd.DataFrame:
    """Tao bang du lieu mau gon nhe de kiem thu ham lam_sach."""
    return pd.DataFrame(
        {
            "Accident_Index": ["A001", "A002", "A003", "A004", "A005", "A006"],
            "Speed_limit": [30.0, 30.0, np.nan, 50.0, 50.0, np.nan],
            "Road_Type": [
                "Single carriageway",
                "Single carriageway",
                "Single carriageway",
                "Dual carriageway",
                "Dual carriageway",
                "Dual carriageway",
            ],
            "Urban_or_Rural_Area": [
                "Urban",
                "Urban",
                "Urban",
                "Rural",
                "Rural",
                "Rural",
            ],
        }
    )


def test_lam_sach_truong_hop_thuong() -> None:
    """Truong hop thuong: dien mode theo nhom, bat bien dau vao va on dinh 2 lan."""
    df = _tao_bang_mau_lam_sach()
    df_goc = df.copy(deep=True)

    df_sau = lam_sach(df)

    assert isinstance(df_sau, pd.DataFrame)
    assert df_sau is not df
    assert_frame_equal(df, df_goc)
    assert float(df_sau.loc[2, "Speed_limit"]) == 30.0
    assert float(df_sau.loc[5, "Speed_limit"]) == 50.0

    df_lan_2 = lam_sach(df)
    assert_frame_equal(df_sau, df_lan_2)


def test_lam_sach_bang_rong() -> None:
    """Ca bien 1: bang rong (0 dong) phai phat ra DuLieuRongError."""
    df_rong = _tao_bang_mau_lam_sach().iloc[0:0]
    with pytest.raises(DuLieuRongError):
        lam_sach(df_rong)


def test_lam_sach_thieu_cot_nhom() -> None:
    """Ca bien 2: thieu cot nhom Urban_or_Rural_Area khi dien Speed_limit."""
    df_thieu = _tao_bang_mau_lam_sach().drop(columns=["Urban_or_Rural_Area"])
    with pytest.raises(ThieuCotError):
        lam_sach(df_thieu)


def test_lam_sach_cot_toan_gia_tri_thieu() -> None:
    """Ca bien 3: cot cot loi Road_Type toan NaN phat ra GiaTriThieuToanBoError."""
    df_thieu_het = _tao_bang_mau_lam_sach()
    df_thieu_het["Road_Type"] = np.nan
    with pytest.raises(GiaTriThieuToanBoError):
        lam_sach(df_thieu_het)


def test_lam_sach_dau_vao_sai_kieu() -> None:
    """Ca bien: dau vao khong phai DataFrame phai phat ra LoiLamSachError."""
    with pytest.raises(LoiLamSachError):
        lam_sach([{"Accident_Index": "A001"}])


def test_thong_ke_lam_sach_bat_bien_tinh_tay() -> None:
    """Kiem thu bat bien tinh tay (Muc 5.5): doi chieu 4 khoa thong_ke_lam_sach."""
    df_tho = pd.DataFrame(
        {
            "Accident_Index": ["A001", "A001", "A002", "A003", "A004"],
            "Speed_limit": [30.0, 30.0, np.nan, 50.0, 50.0],
            "Road_Type": [
                "Single carriageway",
                "Single carriageway",
                "  Single carriageway  ",
                "Unknown",
                "Dual carriageway",
            ],
            "Urban_or_Rural_Area": ["Urban", "Urban", "Urban", "Rural", "Rural"],
            "Carriageway_Hazards": [np.nan, np.nan, np.nan, "None", "None"],
            "Date": [
                "2015-01-04",
                "2015-01-04",
                "2015-01-05",
                "2015-01-06",
                "2015-01-07",
            ],
            "Time": ["08:30", "08:30", "14:15", "20:45", "01:10"],
        }
    )

    df_sach = lam_sach(df_tho)
    tk = thong_ke_lam_sach(df_tho, df_sach)

    assert set(tk.keys()) == {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert tk["ban_ghi_trung"] == 1
    assert tk["gia_tri_thieu"] == 3
    assert tk["danh_muc_chuan_hoa"] == 2
    assert tk["kieu_sai"] == 2
    assert "Carriageway_Hazards" not in df_sach.columns
    assert pd.isna(df_sach.loc[3, "Road_Type"])
    assert df_sach.loc[2, "Road_Type"] == "Single carriageway"
    assert df_sach["Date"].notna().all()


def test_thong_ke_lam_sach_ca_bien() -> None:
    """Ca bien: thong_ke_lam_sach voi bang rong hoac sai kieu phat loi rieng."""
    df_rong = _tao_bang_mau_lam_sach().iloc[0:0]
    with pytest.raises(DuLieuRongError):
        thong_ke_lam_sach(df_rong, df_rong)

    with pytest.raises(LoiLamSachError):
        thong_ke_lam_sach("khong_phai_df", _tao_bang_mau_lam_sach())
