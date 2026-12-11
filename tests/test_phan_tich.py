"""Kiem thu tu dong cho phan tich mo ta, chong dem lap va NumPy."""

import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from tai_nan_giao_thong import (
    lam_sach,
    nap_du_lieu,
    tong_hop,
    tra_loi_cau_hoi,
)
from tai_nan_giao_thong.lop_co_so import (
    LoiDuLieuError,
    ThieuCotError,
)
from tai_nan_giao_thong.phan_tich import BoPhanTichTaiNan

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def _df_sach_mau() -> pd.DataFrame:
    """Nap va lam sach bo du lieu mau dung chung trong tests/du_lieu_mau/."""
    return lam_sach(nap_du_lieu(THU_MUC_MAU))


def test_tong_hop_cap_vu_khong_dem_lap() -> None:
    """Chong bay dem lap 1-nhieu: tong so vu va thuong vong khop cap vu."""
    df = _df_sach_mau()
    # A001 co 3 xe (Fatal, 3 thuong vong), A002 co 1 xe (Slight, 1 thuong vong)
    b_duong = tong_hop(df, ["nhom_loai_duong"])
    assert int(b_duong["so_vu"].sum()) == df["Accident_Index"].nunique() == 12

    # To hop (0-3 nam, Duong don): A001 co 2 xe 0-3 nam (Fatal), A002 co 1 xe (Slight)
    # Ty le cap vu phai la 1/2 = 50.0% (KHONG phai 2/3 = 66.67%!)
    b_th = tong_hop(df, ["nhom_tuoi_xe", "nhom_loai_duong"])
    dong = b_th[
        (b_th["nhom_tuoi_xe"] == "0-3 nam")
        & (b_th["nhom_loai_duong"] == "Duong don (Single)")
    ].iloc[0]
    assert int(dong["so_luot_phuong_tien"]) == 3
    assert int(dong["so_vu_lien_quan"]) == 2
    assert int(dong["so_vu_nghiem_trong"]) == 1
    assert float(dong["ty_le_vu_nghiem_trong_pct"]) == 50.0


def test_tong_hop_cap_phuong_tien() -> None:
    """Tong so luot phuong tien bao toan 100% len(df) khi gom theo cot xe."""
    df = _df_sach_mau()
    b_xe = tong_hop(df, ["nhom_phuong_tien"])
    assert int(b_xe["so_luot_phuong_tien"].sum()) == len(df) == 19

    b_th = tong_hop(df, ["nhom_tuoi_xe", "nhom_loai_duong"])
    assert int(b_th["so_luot_phuong_tien"].sum()) == len(df) == 19


def test_tong_hop_thieu_cot() -> None:
    """Truyen cot khong ton tai trong `theo` phai nem ThieuCotError."""
    df = _df_sach_mau()
    with pytest.raises(ThieuCotError):
        tong_hop(df, ["cot_khong_ton_tai"])


def test_tong_hop_bang_rong() -> None:
    """Bang rong hoac danh sach `theo` rong phai nem LoiDuLieuError."""
    with pytest.raises(LoiDuLieuError):
        tong_hop(pd.DataFrame(), ["nhom_loai_duong"])
    with pytest.raises(LoiDuLieuError):
        tong_hop(_df_sach_mau(), [])


def test_tra_loi_cau_hoi_dung_dap_so_tinh_tay(tmp_path: Path) -> None:
    """tra_loi_cau_hoi khop tinh tay, tuan tu hoa JSON duoc va luu du 5 CSV."""
    df = _df_sach_mau()
    kq = tra_loi_cau_hoi(df)

    assert len(kq) >= 6
    assert kq["so_vu_hop_le"] == 12
    assert kq["so_luot_phuong_tien_hop_le"] == 19
    assert kq["to_hop_cao_nhat"] == "Tren 12 nam | Duong don (Single)"
    assert kq["ty_le_vu_nghiem_trong_to_hop_cao_nhat_pct"] == 100.0
    assert json.dumps(kq, ensure_ascii=False)

    bo = BoPhanTichTaiNan(df)
    assert len(bo) == 19
    assert "BoPhanTichTaiNan" in repr(bo)
    with pytest.raises(KeyError):
        _ = bo["bang_khong_co"]

    cac_csv = bo.luu_bang_csv(tmp_path)
    assert len(cac_csv) == 5
    assert all(p.exists() and p.suffix == ".csv" for p in cac_csv)


def test_tra_loi_cau_hoi_numpy_mang_rong_va_nan() -> None:
    """Kiem tra 2 phuong thuc tinh NumPy tren mang rong, NaN, le va chan."""
    assert BoPhanTichTaiNan.tinh_ty_le_nghiem_trong_numpy(np.array([])) == 0.0
    assert (
        BoPhanTichTaiNan.tinh_ty_le_nghiem_trong_numpy(
            np.array([np.nan, np.nan])
        )
        == 0.0
    )
    assert (
        BoPhanTichTaiNan.tinh_ty_le_nghiem_trong_numpy(
            np.array([1, 0, np.nan, 1, 0])
        )
        == 50.0
    )

    pb_le = BoPhanTichTaiNan.tom_tat_phan_bo_numpy(
        np.array([2, 4, 6, 8, 10, np.nan])
    )
    assert pb_le["so_luong"] == 5.0
    assert pb_le["trung_binh"] == 6.0
    assert pb_le["trung_vi"] == 6.0
    assert pb_le["do_lech_chuan"] == 2.83

    pb_chan = BoPhanTichTaiNan.tom_tat_phan_bo_numpy(np.array([10, 2, 8, 4]))
    assert pb_chan["trung_vi"] == 6.0

    pb_rong = BoPhanTichTaiNan.tom_tat_phan_bo_numpy(np.array([]))
    assert pb_rong["so_luong"] == 0.0
