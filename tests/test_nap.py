"""Kiem thu src/ten_goi/nap.py.

Cach chay (o thu muc goc du an):  python -m pytest tests/test_nap.py -v
(Dat file nay vao thu muc tests/; can: pip install pytest)
"""

from pathlib import Path

import pandas as pd
import pytest

from src.ten_goi.lop_co_so import (
    BoNapDuLieu,
    DuLieuRongError,
    LoiNapDuLieuError,
    TepKhongTonTaiError,
)
from src.ten_goi.nap import (
    BoNapTep,
    NapCSV,
    NapExcel,
    nap_du_lieu,
    nap_theo_cau_hinh,
)


# ----------------------------------------------------------------------
# Du lieu mau
# ----------------------------------------------------------------------
@pytest.fixture
def csv_utf8(tmp_path: Path) -> Path:
    duong_dan = tmp_path / "mau.csv"
    duong_dan.write_text("Accident_Index,Road_Type\nA1,Single\nA2,Dual\n", encoding="utf-8")
    return duong_dan


@pytest.fixture
def csv_latin1(tmp_path: Path) -> Path:
    duong_dan = tmp_path / "latin1.csv"
    duong_dan.write_bytes("Accident_Index,Ten\nA1,caf\xe9\n".encode("latin1"))
    return duong_dan


# ----------------------------------------------------------------------
# Khoi tao / thuoc tinh chung
# ----------------------------------------------------------------------
class TestKhoiTao:
    def test_ke_thua_giao_dien_co_so(self, csv_utf8):
        bo_nap = NapCSV(csv_utf8)
        assert isinstance(bo_nap, BoNapTep)
        assert isinstance(bo_nap, BoNapDuLieu)

    def test_tep_khong_ton_tai(self, tmp_path):
        with pytest.raises(TepKhongTonTaiError):
            NapCSV(tmp_path / "khong_co.csv")

    def test_duong_dan_la_tep_khong_phai_thu_muc(self, tmp_path):
        with pytest.raises(TepKhongTonTaiError):
            NapCSV(tmp_path)

    def test_duong_dan_va_repr(self, csv_utf8):
        bo_nap = NapCSV(csv_utf8)
        assert bo_nap.duong_dan == csv_utf8
        assert repr(bo_nap) == f"NapCSV({csv_utf8})"

    def test_ho_tro(self, csv_utf8, tmp_path):
        assert BoNapTep.ho_tro(csv_utf8) is True
        assert BoNapTep.ho_tro(tmp_path / "khong_co.csv") is False

    def test_khong_khoi_tao_duoc_lop_truu_tuong(self, csv_utf8):
        with pytest.raises(TypeError):
            BoNapTep(csv_utf8)


# ----------------------------------------------------------------------
# NapCSV
# ----------------------------------------------------------------------
class TestNapCSV:
    def test_doc_csv_utf8(self, csv_utf8):
        df = NapCSV(csv_utf8).doc()
        assert list(df.columns) == ["Accident_Index", "Road_Type"]
        assert len(df) == 2

    def test_goi_nhu_ham(self, csv_utf8):
        bo_nap = NapCSV(csv_utf8)
        pd.testing.assert_frame_equal(bo_nap(), bo_nap.nap())

    def test_utf8_sig_bo_bom(self, tmp_path):
        duong_dan = tmp_path / "bom.csv"
        duong_dan.write_bytes(b"\xef\xbb\xbfAccident_Index\nA1\n")
        df = NapCSV(duong_dan).nap()
        assert list(df.columns) == ["Accident_Index"]  # khong con ky tu BOM

    def test_chuyen_sang_latin1_khi_utf8_that_bai(self, csv_latin1):
        df = NapCSV(csv_latin1).nap()
        assert df.loc[0, "Ten"] == "caf\xe9"

    def test_tat_ca_ma_hoa_deu_that_bai(self, csv_latin1):
        with pytest.raises(LoiNapDuLieuError):
            NapCSV(csv_latin1, ma_hoa=("utf-8",)).nap()

    def test_tep_rong_hoan_toan(self, tmp_path):
        duong_dan = tmp_path / "rong.csv"
        duong_dan.write_text("", encoding="utf-8")
        with pytest.raises(LoiNapDuLieuError):
            NapCSV(duong_dan).nap()

    def test_chi_co_tieu_de_khong_co_dong(self, tmp_path):
        duong_dan = tmp_path / "chi_tieu_de.csv"
        duong_dan.write_text("Accident_Index,Road_Type\n", encoding="utf-8")
        with pytest.raises(DuLieuRongError):
            NapCSV(duong_dan).nap()


# ----------------------------------------------------------------------
# NapExcel
# ----------------------------------------------------------------------
class TestNapExcel:
    def test_doc_excel(self, tmp_path):
        pytest.importorskip("openpyxl")
        duong_dan = tmp_path / "mau.xlsx"
        pd.DataFrame({"a": [1, 2], "b": ["x", "y"]}).to_excel(duong_dan, index=False)
        df = NapExcel(duong_dan).nap()
        assert list(df.columns) == ["a", "b"]
        assert len(df) == 2

    def test_tep_excel_hong(self, tmp_path):
        pytest.importorskip("openpyxl")
        duong_dan = tmp_path / "hong.xlsx"
        duong_dan.write_text("khong phai excel", encoding="utf-8")
        with pytest.raises(LoiNapDuLieuError):
            NapExcel(duong_dan).nap()


# ----------------------------------------------------------------------
# nap_du_lieu
# ----------------------------------------------------------------------
class TestNapDuLieu:
    def test_csv(self, csv_utf8):
        assert len(nap_du_lieu(csv_utf8)) == 2

    def test_nhan_duong_dan_dang_chuoi(self, csv_utf8):
        assert len(nap_du_lieu(str(csv_utf8))) == 2

    def test_duoi_tep_viet_hoa(self, tmp_path):
        duong_dan = tmp_path / "MAU.CSV"
        duong_dan.write_text("a\n1\n", encoding="utf-8")
        assert len(nap_du_lieu(duong_dan)) == 1

    def test_dinh_dang_khong_ho_tro(self, tmp_path):
        duong_dan = tmp_path / "mau.json"
        duong_dan.write_text("{}", encoding="utf-8")
        with pytest.raises(LoiNapDuLieuError):
            nap_du_lieu(duong_dan)

    def test_tep_khong_ton_tai(self, tmp_path):
        with pytest.raises(TepKhongTonTaiError):
            nap_du_lieu(tmp_path / "khong_co.csv")

    def test_truyen_ma_hoa(self, csv_latin1):
        df = nap_du_lieu(csv_latin1, ma_hoa=("latin1",))
        assert df.loc[0, "Ten"] == "caf\xe9"


# ----------------------------------------------------------------------
# nap_theo_cau_hinh (dung cau hinh gia, khong can cau_hinh.yaml)
# ----------------------------------------------------------------------
class _CauHinhGia:
    """Chi co 2 ham ma nap_theo_cau_hinh su dung."""

    def __init__(self, duong_dan_tai_nan, duong_dan_phuong_tien, ma_hoa):
        self._dan = {"tai_nan": duong_dan_tai_nan, "phuong_tien": duong_dan_phuong_tien}
        self._ma_hoa = ma_hoa

    def lay(self, *khoa, mac_dinh=None):
        return self._ma_hoa if khoa == ("nap", "ma_hoa_thu_tu") else mac_dinh

    def duong_dan(self, *khoa):
        return self._dan[khoa[1]]


class TestNapTheoCauHinh:
    def test_nap_ca_hai_nguon(self, tmp_path):
        tai_nan = tmp_path / "tai_nan.csv"
        phuong_tien = tmp_path / "phuong_tien.csv"
        tai_nan.write_text("Accident_Index\nA1\nA2\nA3\n", encoding="utf-8")
        phuong_tien.write_text("Accident_Index,Vehicle_Reference\nA1,1\n", encoding="utf-8")

        cfg = _CauHinhGia(tai_nan, phuong_tien, ["utf-8-sig", "latin1"])
        ket_qua = nap_theo_cau_hinh(cfg)

        assert set(ket_qua) == {"tai_nan", "phuong_tien"}
        assert len(ket_qua["tai_nan"]) == 3
        assert len(ket_qua["phuong_tien"]) == 1

    def test_thieu_mot_tep(self, tmp_path):
        tai_nan = tmp_path / "tai_nan.csv"
        tai_nan.write_text("Accident_Index\nA1\n", encoding="utf-8")
        cfg = _CauHinhGia(tai_nan, tmp_path / "khong_co.csv", ["utf-8-sig"])
        with pytest.raises(TepKhongTonTaiError):
            nap_theo_cau_hinh(cfg)
