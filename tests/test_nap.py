"""Kiem thu tu dong cho khoi cau hinh, lop co so ABC va nap/hop nhat."""

from pathlib import Path
import sys

import pandas as pd
import pytest

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from tai_nan_giao_thong import nap_du_lieu
from tai_nan_giao_thong.cau_hinh import CauHinhDuAn
from tai_nan_giao_thong.lop_co_so import (
    BoNapDuLieu,
    LoiCauHinhError,
    LoiDuAnError,
    LoiDuLieuError,
    ThieuCotError,
)
from tai_nan_giao_thong.nap import (
    BoHopNhatDuLieu,
    NapPhuongTienCsv,
    NapTaiNanCsv,
)

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def test_nap_du_lieu_thuong() -> None:
    """Nap hai tep mau chuan tra ve bang 22 cot, 21 dong va khong ghi tep."""
    so_tep_truoc = len(list(THU_MUC_MAU.iterdir()))
    df = nap_du_lieu(THU_MUC_MAU)
    assert isinstance(df, pd.DataFrame)
    assert df.shape == (21, 22)
    assert "Year_x" not in df.columns and "Year_y" not in df.columns
    assert "Accident_Index" in df.columns
    assert len(list(THU_MUC_MAU.iterdir())) == so_tep_truoc


def test_nap_du_lieu_tep_da_ghep(tmp_path: Path) -> None:
    """nap_du_lieu doc duoc ca mot tep CSV don da ghep cung luoc do 22 cot."""
    df_mau = nap_du_lieu(THU_MUC_MAU)
    tep_ghep = tmp_path / "da_ghep.csv"
    df_mau.to_csv(tep_ghep, index=False, encoding="utf-8")

    df_doc = nap_du_lieu(tep_ghep)
    assert df_doc.shape == df_mau.shape
    assert list(df_doc.columns) == list(df_mau.columns)


def test_nap_du_lieu_khong_ton_tai(tmp_path: Path) -> None:
    """Duong dan khong ton tai phai nem LoiDuLieuError."""
    with pytest.raises(LoiDuLieuError):
        nap_du_lieu(tmp_path / "khong_ton_tai")


def test_nap_du_lieu_thieu_cot(tmp_path: Path) -> None:
    """Tep CSV thieu cot bat buoc phai nem ThieuCotError."""
    tep_thieu = tmp_path / "Accident_Information.csv"
    tep_thieu.write_text("Accident_Index,Date\nA1,2016-01-01\n", encoding="utf-8")
    bo = NapTaiNanCsv(tep_thieu)
    with pytest.raises(ThieuCotError):
        bo.nap()


def test_nap_du_lieu_bang_rong(tmp_path: Path) -> None:
    """Tep CSV chi co dong tieu de (0 dong du lieu) phai nem LoiDuLieuError."""
    tieu_de = (THU_MUC_MAU / "Accident_Information.csv").read_text(
        encoding="utf-8"
    ).splitlines()[0]
    tep_rong = tmp_path / "Accident_Information.csv"
    tep_rong.write_text(tieu_de + "\n", encoding="utf-8")
    bo = NapTaiNanCsv(tep_rong)
    with pytest.raises(LoiDuLieuError):
        bo.nap()


def test_nap_du_lieu_khoa_mo_coi_va_1_nhieu() -> None:
    """Kiem tra bat bien khoa mo coi 2 phia va quan he 1-nhieu khop tinh tay."""
    bo_vu = NapTaiNanCsv(THU_MUC_MAU / "Accident_Information.csv")
    bo_xe = NapPhuongTienCsv(THU_MUC_MAU / "Vehicle_Information.csv")
    bo_ghep = BoHopNhatDuLieu(bo_vu, bo_xe)
    df = bo_ghep.hop_nhat()
    tk = bo_ghep.thong_ke_ghep

    assert tk["so_dong_tai_nan"] == 15
    assert tk["so_dong_phuong_tien"] == 23
    assert tk["so_vu_khop"] == 13
    assert tk["so_mo_coi_tai_nan"] == 2
    assert tk["so_mo_coi_phuong_tien"] == 2
    assert tk["so_dong_lech_nam"] == 0
    assert tk["so_dong_sau_ghep"] == len(df) == 21
    assert tk["so_vu_khop"] + tk["so_mo_coi_tai_nan"] == tk["so_dong_tai_nan"]
    assert len(df) <= tk["so_dong_phuong_tien"]
    assert "BoHopNhatDuLieu" in repr(bo_ghep)


def test_nap_du_lieu_lop_truu_tuong_va_cau_hinh(tmp_path: Path) -> None:
    """BoNapDuLieu(ABC) khong khoi tao truc tiep; CauHinhDuAn chan loi cau hinh."""
    assert BoNapDuLieu.__abstractmethods__ == frozenset(
        {"nap", "cot_bat_buoc"}
    )
    assert issubclass(ThieuCotError, LoiDuAnError)
    with pytest.raises(TypeError):
        BoNapDuLieu("duong_dan.csv")

    cfg_yaml = CauHinhDuAn.tu_tep_yaml(THU_MUC_GOC / "cau_hinh.yaml")
    assert cfg_yaml.seed == 20262
    assert cfg_yaml.khoa_ghep == "Accident_Index"
    assert "CauHinhDuAn" in repr(cfg_yaml)

    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn.tu_tep_yaml(tmp_path / "khong_co.yaml")

    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(
            {
                "du_an": {"nhom": "19", "seed": 20262},
                "duong_dan": {
                    "du_lieu_tai_nan": str(tmp_path.resolve() / "tuyet_doi.csv")
                },
            }
        )

    with pytest.raises(LoiCauHinhError):
        CauHinhDuAn(
            {
                "du_an": {"nhom": "19", "seed": "khong_phai_so"},
                "duong_dan": {"du_lieu_tai_nan": "data/raw/a.csv"},
            }
        )
