"""Cac ca kiem thu cho mo-dun ve bieu do."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from src.ten_goi.bieu_do import BangSoLieuBieuDo, BoVeBieuDo, ve_bieu_do
from src.ten_goi.lop_co_so import (
    DuLieuRongError,
    GiaTriThieuToanBoError,
    LoiDuAnError,
    ThieuCotError,
)


TEN_NAM_TEP_HINH: tuple[str, ...] = (
    "h1_to_hop_tuoi_xe_va_loai_duong.png",
    "h2_loai_duong_va_khung_gio.png",
    "h3_nhom_phuong_tien.png",
    "h4_dieu_kien_moi_truong.png",
    "h5_xu_huong_theo_nam.png",
)


def _tao_bang_mau_bieu_do() -> pd.DataFrame:
    """Tao bang du lieu mau de kiem thu ve bieu do."""
    return pd.DataFrame(
        {
            "Accident_Index": [
                "A01", "A01", "A02", "A03", "A04", "A05",
                "A06", "A07", "A08", "A09", "A10", "A11",
            ],
            "Accident_Severity": [
                "Fatal", "Fatal", "Serious", "Slight", "Slight", "Serious",
                "Slight", "Fatal", "Slight", "Slight", "Serious", "Slight",
            ],
            "Road_Type": [
                "Single carriageway", "Single carriageway",
                "Dual carriageway", "Roundabout",
                "Single carriageway", "Dual carriageway",
                "Roundabout", "Single carriageway",
                "Dual carriageway", "Roundabout",
                "Single carriageway", "One way street",
            ],
            "Age_of_Vehicle": [
                18, 2, 16, 1, 5, 9,
                10, 14, 6, 3, 19, 8,
            ],
            "Vehicle_Type": [
                "Motorcycle over 500cc", "Car",
                "Goods 7.5 tonnes mgw and over", "Car",
                "Pedal cycle", "Van / Goods 3.5 tonnes mgw or under",
                "Car", "Motorcycle 125cc and under",
                "Bus or coach (17 or more pass seats)", "Car",
                "Car", "Taxi/Private hire car",
            ],
            "Weather_Conditions": [
                "Fog or mist", "Fog or mist",
                "Fine no high winds", "Raining no high winds",
                "Fine no high winds", "Snowing no high winds",
                "Raining no high winds", "Fine no high winds",
                "Fine no high winds", "Raining no high winds",
                "Fog or mist", "Other",
            ],
            "Time": [
                "02:15", "02:15", "08:30", "14:20", "20:45", "01:10",
                "09:05", "16:40", "22:15", "07:50", "13:00", "19:30",
            ],
            "Year": [
                2015, 2015, 2015, 2015, 2015, 2015,
                2016, 2016, 2016, 2016, 2016, 2016,
            ],
        }
    )


def test_ve_bieu_do_truong_hop_thuong(tmp_path: Path) -> None:
    """Truong hop thuong: xuat du 5 tep PNG hop le, bat bien va khong ro bo nho."""
    plt.switch_backend("Agg")
    df_mau = _tao_bang_mau_bieu_do()
    df_goc = df_mau.copy()
    thu_muc_anh = tmp_path / "hinh"

    cac_tep = ve_bieu_do(df_mau, thu_muc_anh)

    assert len(cac_tep) == 5
    ten_da_xuat = tuple(tep.name for tep in cac_tep)
    assert ten_da_xuat == TEN_NAM_TEP_HINH
    for tep in cac_tep:
        assert isinstance(tep, Path)
        assert tep.parent == thu_muc_anh
        assert tep.exists()
        assert tep.suffix == ".png"
        assert tep.stat().st_size > 1000

    assert df_mau.equals(df_goc)
    assert plt.get_fignums() == []


def test_ve_bieu_do_chong_no_dong_cap_vu() -> None:
    """Kiem thu bat bien tinh tay: khu trung cap vu de khong no dong khi ghep xe."""
    df_nho = pd.DataFrame(
        {
            "Accident_Index": ["V01", "V01", "V02", "V03"],
            "Accident_Severity": ["Fatal", "Fatal", "Slight", "Slight"],
            "Road_Type": [
                "Single carriageway",
                "Single carriageway",
                "Single carriageway",
                "Dual carriageway",
            ],
            "Age_of_Vehicle": [2, 3, 1, 5],
            "Vehicle_Type": ["Car", "Car", "Car", "Car"],
            "Weather_Conditions": [
                "Fine no high winds",
                "Fine no high winds",
                "Fine no high winds",
                "Raining no high winds",
            ],
            "Time": ["08:00", "08:00", "14:00", "21:00"],
            "Year": [2015, 2015, 2015, 2016],
        }
    )

    bo_so = BangSoLieuBieuDo(df_nho)
    bang_ty_le, bang_so_vu = bo_so.bang_to_hop_tuoi_va_duong()

    assert bo_so.so_vu_duy_nhat == 3
    assert abs(bo_so.ty_le_nghiem_trong_chung - (100.0 / 3.0)) < 1e-9
    assert int(bang_so_vu.loc["0-3 nam", "Đường 1 làn/chiều"]) == 2
    assert abs(float(bang_ty_le.loc["0-3 nam", "Đường 1 làn/chiều"]) - 50.0) < 1e-9


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Ca bien 1: bang du lieu rong (0 dong) phai phat ra DuLieuRongError."""
    df_rong = _tao_bang_mau_bieu_do().iloc[0:0]
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(df_rong, tmp_path / "hinh")


def test_ve_bieu_do_thieu_cot(tmp_path: Path) -> None:
    """Ca bien 2: thieu mot cot bat buoc phai phat ra ThieuCotError."""
    df_thieu = _tao_bang_mau_bieu_do().drop(columns=["Road_Type"])
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path / "hinh")


def test_ve_bieu_do_cot_toan_gia_tri_thieu(tmp_path: Path) -> None:
    """Ca bien 3: mot cot bat buoc toan NaN phai phat ra GiaTriThieuToanBoError."""
    df_thieu_het = _tao_bang_mau_bieu_do()
    df_thieu_het["Weather_Conditions"] = np.nan
    with pytest.raises(GiaTriThieuToanBoError):
        ve_bieu_do(df_thieu_het, tmp_path / "hinh")


def test_ve_bieu_do_cot_toan_nhan_thieu_an(tmp_path: Path) -> None:
    """Ca bien thuc te: cot Road_Type toan nhan thieu an 'Unknown' phat DuLieuRongError."""
    df_an = _tao_bang_mau_bieu_do()
    df_an["Road_Type"] = "Unknown"
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(df_an, tmp_path / "hinh")


def test_ve_bieu_do_tham_so_khong_hop_le(tmp_path: Path) -> None:
    """Kiem tra chan dau vao sai kieu va do phan giai dpi nho hon 150."""
    with pytest.raises(LoiDuAnError):
        BangSoLieuBieuDo([{"Accident_Index": "A01"}])

    with pytest.raises(LoiDuAnError):
        BoVeBieuDo("khong_phai_bang_so_lieu", tmp_path / "hinh")

    bo_so = BangSoLieuBieuDo(_tao_bang_mau_bieu_do())
    with pytest.raises(LoiDuAnError):
        BoVeBieuDo(bo_so, tmp_path / "hinh", dpi=100)


def test_ve_bieu_do_tuong_thich_cot_gio_dt_time(tmp_path: Path) -> None:
    """Kiem tra tuong thich cot Time dang datetime.time (HH:MM:SS)."""
    plt.switch_backend("Agg")
    df_mau = _tao_bang_mau_bieu_do()
    df_mau["Time"] = pd.to_datetime(df_mau["Time"], format="%H:%M").dt.time

    gio_trich = BangSoLieuBieuDo.trich_gio(df_mau["Time"])
    assert int(gio_trich.iloc[0]) == 2
    assert int(gio_trich.iloc[2]) == 8
    assert int(gio_trich.iloc[3]) == 14
    assert int(gio_trich.iloc[4]) == 20

    bo_so = BangSoLieuBieuDo(df_mau)
    bo_ve = BoVeBieuDo(bo_so, tmp_path / "hinh_dt_time", dpi=150)
    cac_tep = bo_ve.ve_tat_ca()

    assert len(bo_ve) == 5
    assert len(cac_tep) == 5
    assert bo_ve.dpi == 150
    assert "BoVeBieuDo" in repr(bo_ve)
    assert plt.get_fignums() == []


def test_ve_bieu_do_tuong_thich_cot_nam_sau_ghep(tmp_path: Path) -> None:
    """Kiem tra tuong thich cot Year_tai_nan / Year_phuong_tien sau merge chay.py."""
    plt.switch_backend("Agg")
    df_ghep = _tao_bang_mau_bieu_do().rename(columns={"Year": "Year_tai_nan"})
    df_ghep["Year_phuong_tien"] = df_ghep["Year_tai_nan"]

    assert BangSoLieuBieuDo.tim_cot_nam(df_ghep) == "Year_tai_nan"
    cac_tep = ve_bieu_do(df_ghep, tmp_path / "hinh_sau_ghep")
    assert len(cac_tep) == 5
    assert plt.get_fignums() == []

    df_khong_nam = df_ghep.drop(columns=["Year_tai_nan", "Year_phuong_tien"])
    assert BangSoLieuBieuDo.tim_cot_nam(df_khong_nam) is None
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_khong_nam, tmp_path / "hinh_thieu_nam")
