"""Kiem thu mo-dun phan tich tai nan giao thong."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.ten_goi.lop_co_so import (
    DuLieuRongError,
    GiaTriThieuToanBoError,
    LoiPhanTichError,
    ThieuCotError,
    PhanTichDuLieu,
)

from src.ten_goi.phan_tich import (
    ThongKeCoBan,
    PhanTichTheoNhomTuoi,
    PhanTichTyLeNghiemTrong,
    PhanTichTheoThoiGian,
    PhanTichKetHop,
    BoPhanTichTaiNan,
    tong_hop,
    tra_loi_cau_hoi,
)


def tao_du_lieu_mau() -> pd.DataFrame:
    """Tao du lieu nho de kiem thu doc lap."""

    return pd.DataFrame({
        "Accident_Index": [
            "A1", "A1", "A1", "A2", "A3", "A4"
        ],
        "Vehicle_Reference": [
            1, 2, 3, 1, 1, 1
        ],
        "Accident_Severity": [
            "Serious", "Serious", "Serious",
            "Slight", "Fatal", "Slight"
        ],
        "Year": [
            2010, 2010, 2010, 2011, 2012, 2017
        ],
        "Age_of_Vehicle": [
            2, 5, 8, 12, 15, 3
        ],
        "Vehicle_Type": [
            "Car",
            "Car",
            "Pedal cycle",
            "Car",
            "Motorcycle over 500cc",
            "Car"
        ],
        "Road_Type": [
            "Single carriageway",
            "Single carriageway",
            "Single carriageway",
            "Dual carriageway",
            "Roundabout",
            "Single carriageway"
        ],
        "Weather_Conditions": [
            "Fine no high winds",
            "Fine no high winds",
            "Fine no high winds",
            "Raining no high winds",
            "Fog or mist",
            "Fine no high winds"
        ],
        "Number_of_Casualties": [
            3, 3, 3, 1, 2, 1
        ],
        "Hour": [
            8, 8, 8, 12, 18, 20
        ]
    })


def kiem_tra_ngoai_le(
    loai_loi,
    ham,
    *args,
    **kwargs
) -> None:
    """Kiem tra ham co phat sinh dung ngoai le."""

    try:
        ham(*args, **kwargs)

    except loai_loi:
        return

    raise AssertionError(
        f"Khong phat sinh {loai_loi.__name__}"
    )


def test_tong_hop() -> None:
    """Kiem tra tong hop cap vu va cap xe."""

    df = tao_du_lieu_mau()

    bang = tong_hop(df, "Road_Type")

    assert isinstance(bang, pd.DataFrame)
    assert not bang.empty

    assert bang["so_vu"].sum() == 4
    assert bang["so_vu_nghiem_trong"].sum() == 2
    assert bang["so_luot_phuong_tien"].sum() == 6
    assert bang["so_nguoi_thuong_vong"].sum() == 7

    assert bang[
        "ty_le_vu_nghiem_trong_pct"
    ].between(0, 100).all()

    assert "la_nghiem_trong" not in df.columns


def test_du_lieu_dau_vao() -> None:
    """Kiem tra du lieu rong va tham so khong hop le."""

    df = tao_du_lieu_mau()

    kiem_tra_ngoai_le(
        DuLieuRongError,
        tong_hop,
        df.iloc[:0],
        "Road_Type"
    )

    kiem_tra_ngoai_le(
        ThieuCotError,
        tong_hop,
        df,
        "Cot_Khong_Ton_Tai"
    )

    kiem_tra_ngoai_le(
        LoiPhanTichError,
        tong_hop,
        df,
        []
    )

    kiem_tra_ngoai_le(
        LoiPhanTichError,
        tong_hop,
        df,
        ["Road_Type", "Road_Type"]
    )

    df_loi = df.copy()
    df_loi["Accident_Severity"] = "Unknown"

    kiem_tra_ngoai_le(
        GiaTriThieuToanBoError,
        tong_hop,
        df_loi,
        "Road_Type"
    )


def test_thong_ke_numpy() -> None:
    """Kiem tra cac chi so thong ke NumPy."""

    ty_le = ThongKeCoBan.tinh_ty_le_nghiem_trong(
        pd.Series([1, 0, 1, 0])
    )

    assert np.isclose(ty_le, 50.0)

    thong_ke = ThongKeCoBan.tom_tat_phan_bo(
        pd.Series([2, 4, 6, 8, 10, np.nan])
    )

    assert thong_ke["so_quan_sat"] == 5
    assert thong_ke["trung_binh"] == 6
    assert thong_ke["trung_vi"] == 6
    assert thong_ke["nho_nhat"] == 2
    assert thong_ke["lon_nhat"] == 10

    assert np.isclose(
        thong_ke["do_lech_chuan"],
        2.8284,
        atol=0.0001
    )


def test_nhom_tuoi_xe() -> None:
    """Kiem tra cac moc phan nhom tuoi xe."""

    df = pd.DataFrame({
        "Age_of_Vehicle": [
            0, 3, 4, 7, 8, 12, 13, np.nan, -1
        ]
    })

    ket_qua = PhanTichTheoNhomTuoi.tao_nhom_tuoi(df)

    assert ket_qua["nhom_tuoi_xe"].iloc[:7].tolist() == [
        "0-3 nam", "0-3 nam", "4-7 nam", "4-7 nam",
        "8-11 nam", "12-15 nam", "12-15 nam"
    ]
    assert ket_qua["nhom_tuoi_xe"].iloc[7:].isna().all()
    assert "nhom_tuoi_xe" not in df.columns


def test_khung_gio() -> None:
    """Kiem tra cac moc phan nhom khung gio."""

    df = pd.DataFrame({
        "Hour": [
            0, 5, 6, 9, 10, 15,
            16, 19, 20, 23, np.nan, 25
        ]
    })

    ket_qua = (
        PhanTichTheoThoiGian
        .chuan_hoa_khung_gio(df)
    )

    assert ket_qua["khung_gio"].iloc[:10].tolist() == [
        "Đêm (00–05h)", "Đêm (00–05h)",
        "Sáng (06–11h)", "Sáng (06–11h)", "Sáng (06–11h)",
        "Chiều (12–17h)", "Chiều (12–17h)",
        "Tối (18–23h)", "Tối (18–23h)", "Tối (18–23h)"
    ]
    assert ket_qua["khung_gio"].iloc[10:].isna().all()

    assert pd.api.types.is_integer_dtype(
        ket_qua["gio"]
    )

    assert ket_qua["gio"].isna().sum() == 2


def test_nguong_mau() -> None:
    """Kiem tra nguong mau toi thieu 30 vu."""

    bang = pd.DataFrame({
        "nhom": ["A", "B", "C"],
        "so_vu": [100, 50, 2],
        "so_vu_nghiem_trong": [20, 15, 2],
        "ty_le_vu_nghiem_trong_pct": [
            20.0, 30.0, 100.0
        ]
    })

    bo_phan = PhanTichTyLeNghiemTrong()

    cao_nhat = bo_phan.ty_le_cao_nhat(bang)

    assert bo_phan.nguong_mau == 30
    assert len(cao_nhat) == 1
    assert cao_nhat["nhom"].iloc[0] == "B"

    assert (
        cao_nhat["ty_le_vu_nghiem_trong_pct"].iloc[0]
        == 30.0
    )


def test_phan_tich_ket_hop() -> None:
    """Kiem tra phan tich ket hop tuoi xe va loai duong."""

    df = tao_du_lieu_mau()

    bo_phan = PhanTichKetHop(
        nguong_mau=1
    )

    bang = bo_phan.phan_tich_tuoi_xe_loai_duong(df)

    assert not bang.empty

    assert {
        "nhom_tuoi_xe",
        "nhom_loai_duong",
        "so_vu",
        "so_vu_nghiem_trong",
        "ty_le_vu_nghiem_trong_pct"
    }.issubset(bang.columns)

    assert bang["so_luot_phuong_tien"].sum() == 6

    kiem_tra_ngoai_le(
        LoiPhanTichError,
        bo_phan.phan_tich_cheo,
        df,
        "Road_Type",
        "Road_Type"
    )


def test_lop_dieu_phoi() -> None:
    """Kiem tra OOP va thong ke tong quan."""

    df = tao_du_lieu_mau()

    bo_phan = BoPhanTichTaiNan(df)

    assert isinstance(bo_phan, PhanTichDuLieu)

    assert len(bo_phan) == 3
    assert bo_phan.so_vu == 3
    assert bo_phan.so_luot_phuong_tien == 5
    assert bo_phan.so_vu_nghiem_trong == 2
    assert bo_phan.tong_so_nguoi_thuong_vong == 6

    assert np.isclose(
        bo_phan.ty_le_nghiem_trong_chung,
        66.6667
    )

    assert bo_phan["Year"].max() == 2012

    assert bo_phan.thuc_hien()["so_vu"].sum() == 3

    assert isinstance(repr(bo_phan), str)
    assert isinstance(str(bo_phan), str)


def test_kieu_du_lieu() -> None:
    """Kiem tra kieu du lieu sau khi chuan hoa."""

    bo_phan = BoPhanTichTaiNan(
        tao_du_lieu_mau()
    )

    df = bo_phan.du_lieu_cap_xe

    assert pd.api.types.is_integer_dtype(df["Year"])
    assert pd.api.types.is_integer_dtype(df["gio"])

    assert pd.api.types.is_integer_dtype(
        df["la_nghiem_trong"]
    )

    assert df["la_nghiem_trong"].isin([0, 1]).all()

    assert isinstance(
        df["nhom_tuoi_xe"].dtype,
        pd.CategoricalDtype
    )

    assert df["Year"].between(2005, 2016).all()

    assert not df.duplicated(
        ["Accident_Index", "Vehicle_Reference"]
    ).any()


def test_dong_goi_du_lieu() -> None:
    """Kiem tra ban sao khong lam thay doi du lieu goc."""

    df = tao_du_lieu_mau()

    bo_phan = BoPhanTichTaiNan(df)

    ban_sao = bo_phan.du_lieu_cap_xe
    ban_sao["Year"] = 9999

    assert bo_phan["Year"].max() == 2012

    assert "la_nghiem_trong" not in df.columns


def test_khoa_trung() -> None:
    """Kiem tra phat hien khoa phuong tien trung."""

    df = tao_du_lieu_mau()

    df_trung = pd.concat(
        [df, df.iloc[[0]]],
        ignore_index=True
    )

    kiem_tra_ngoai_le(
        LoiPhanTichError,
        BoPhanTichTaiNan,
        df_trung
    )


def test_nam_bang_ket_qua() -> None:
    """Kiem tra 5 bang ket qua phan tich."""

    bo_phan = BoPhanTichTaiNan(
        tao_du_lieu_mau()
    )

    cac_bang = bo_phan.tao_bang_ket_qua()

    assert len(cac_bang) == 5

    assert cac_bang[
        "b1_to_hop_tuoi_xe_va_loai_duong"
    ]["so_luot_phuong_tien"].sum() == 5

    assert cac_bang[
        "b2_theo_loai_duong_va_khung_gio"
    ]["so_vu"].sum() == 3

    assert cac_bang[
        "b3_theo_nhom_phuong_tien"
    ]["so_luot_phuong_tien"].sum() == 5

    assert cac_bang[
        "b4_theo_dieu_kien_moi_truong"
    ]["so_vu"].sum() == 3

    assert cac_bang[
        "b5_xu_huong_theo_nam"
    ]["so_vu"].sum() == 3

    for bang in cac_bang.values():

        assert not bang.empty

        assert bang[
            "ty_le_vu_nghiem_trong_pct"
        ].between(0, 100).all()


def test_xuat_csv() -> None:
    """Kiem tra xuat va doc lai 5 tep CSV."""

    bo_phan = BoPhanTichTaiNan(
        tao_du_lieu_mau()
    )

    cac_bang = bo_phan.tao_bang_ket_qua()

    with tempfile.TemporaryDirectory() as thu_muc:

        danh_sach = bo_phan.luu_bang_csv(
            Path(thu_muc)
        )

        assert len(danh_sach) == 5

        for tep in danh_sach:

            assert tep.is_file()

            pd.testing.assert_frame_equal(
                pd.read_csv(tep),
                cac_bang[tep.stem],
                check_dtype=False,
                check_categorical=False
            )


def test_tra_loi_cau_hoi() -> None:
    """Kiem tra tu dien ket qua va kha nang tao JSON."""

    df = tao_du_lieu_mau()

    ket_qua = tra_loi_cau_hoi(df)

    assert isinstance(ket_qua, dict)

    assert ket_qua["so_vu_hop_le"] == 3
    assert ket_qua["so_luot_phuong_tien"] == 5
    assert ket_qua["so_vu_nghiem_trong"] == 2
    assert ket_qua["tong_thuong_vong_cap_vu"] == 6

    assert np.isclose(
        ket_qua["ty_le_vu_nghiem_trong_pct"],
        66.6667
    )

    assert ket_qua["nguong_mau_toi_thieu"] == 30

    assert ket_qua["to_hop_cao_nhat"] is None

    chuoi_json = json.dumps(
        ket_qua,
        ensure_ascii=False,
        allow_nan=False
    )

    assert json.loads(chuoi_json) == ket_qua

    assert ket_qua == tra_loi_cau_hoi(df)


def test_doi_chieu_tv4() -> None:
    from src.ten_goi.bieu_do import BangSoLieuBieuDo
    df = tao_du_lieu_mau()
    df["Time"] = df["Hour"].map(lambda h: f"{h:02d}:00")
    df.loc[1, "Age_of_Vehicle"] = 51
    df.loc[2, "Vehicle_Type"] = "109"
    bo = BoPhanTichTaiNan(df)
    tv4 = BangSoLieuBieuDo(bo.du_lieu_cap_xe)
    b1, b2, b3, b4, b5 = bo.bang_ket_qua.values()
    rate = "ty_le_vu_nghiem_trong_pct"
    h1, counts = tv4.bang_to_hop_tuoi_va_duong()
    for _, row in b1.iterrows():
        i, j = row["nhom_tuoi_xe"], row["nhom_loai_duong"]
        assert row["so_vu"] == counts.loc[i, j]
        assert np.isclose(row[rate], h1.loc[i, j], atol=0.0001)
    h2 = tv4.bang_loai_duong_va_khung_gio()
    for _, row in b2.iterrows():
        if row["nhom_loai_duong"] in h2.columns:
            assert np.isclose(row[rate], h2.loc[row["khung_gio"], row["nhom_loai_duong"]], atol=0.0001)
    for left, right, key, other in [
        (b3, tv4.bang_nhom_phuong_tien(), "nhom_phuong_tien", "nhom_phuong_tien"),
        (b4, tv4.bang_dieu_kien_moi_truong(), "thoi_tiet_chuan", "nhom_thoi_tiet"),
        (b5, tv4.bang_xu_huong_theo_nam(), "Year", "nam"),
    ]:
        merged = left.merge(right, left_on=key, right_on=other)
        assert len(merged) == len(left) == len(right)
        assert (merged["so_vu_x"] == merged["so_vu_y"]).all()
        assert np.allclose(merged[rate], merged["ty_le_pct"], atol=0.0001)


def chay_kiem_thu() -> None:
    """Chay lan luot cac ca kiem thu."""

    danh_sach = [
        test_tong_hop,
        test_du_lieu_dau_vao,
        test_thong_ke_numpy,
        test_nhom_tuoi_xe,
        test_khung_gio,
        test_nguong_mau,
        test_phan_tich_ket_hop,
        test_lop_dieu_phoi,
        test_kieu_du_lieu,
        test_dong_goi_du_lieu,
        test_khoa_trung,
        test_nam_bang_ket_qua,
        test_xuat_csv,
        test_tra_loi_cau_hoi,
        test_doi_chieu_tv4
    ]

    so_thanh_cong = 0

    for ham in danh_sach:

        ham()

        so_thanh_cong += 1

        print(f"[OK] {ham.__name__}")

    print("-" * 60)

    print(
        f"KIEM THU THANH CONG: "
        f"{so_thanh_cong}/{len(danh_sach)} CA"
    )


if __name__ == "__main__":
    chay_kiem_thu()