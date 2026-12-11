
import json
from pathlib import Path
import subprocess
import sys

import pandas as pd
from PIL import Image
import pytest
import yaml

THU_MUC_GOC = Path(__file__).resolve().parent.parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from tai_nan_giao_thong import (
    lam_sach,
    nap_du_lieu,
    ve_bieu_do,
)
from tai_nan_giao_thong.bieu_do import BoVeBieuDo
from tai_nan_giao_thong.lop_co_so import (
    LoiDuLieuError,
    ThieuCotError,
)
from tai_nan_giao_thong.phan_tich import BoPhanTichTaiNan

THU_MUC_MAU = Path(__file__).resolve().parent / "du_lieu_mau"

KHOA_TOM_TAT_MUC_5_4 = {
    "nhom",
    "thanh_vien",
    "cau_hoi",
    "nguon_du_lieu",
    "so_dong_tho",
    "so_dong_sach",
    "thong_ke_lam_sach",
    "ket_qua",
    "hinh",
    "bang",
    "seed",
    "phien_ban_python",
    "thoi_gian_chay_giay",
}


def _df_sach_mau() -> pd.DataFrame:
    """Nap va lam sach bo du lieu mau dung chung."""
    return lam_sach(nap_du_lieu(THU_MUC_MAU))


def test_ve_bieu_do_tao_du_png(tmp_path: Path) -> None:
    """ve_bieu_do xuat du 5 tep PNG >= 150 dpi, dung luong > 5 KB."""
    df = _df_sach_mau()
    cac_hinh = ve_bieu_do(df, tmp_path)

    assert len(cac_hinh) == 5
    for p in cac_hinh:
        assert p.exists()
        assert p.suffix == ".png"
        assert p.stat().st_size > 5000
        with Image.open(p) as img:
            dpi_x, dpi_y = img.info.get("dpi", (0, 0))
            assert dpi_x >= 149 and dpi_y >= 149


def test_ve_bieu_do_chi_ghi_thu_muc_ra_va_oop(tmp_path: Path) -> None:
    """ve_bieu_do chi ghi vao thu_muc_ra; kiem tra OOP cua BoVeBieuDo."""
    dich = tmp_path / "hinh_rieng"
    df = _df_sach_mau()
    bo_pt = BoPhanTichTaiNan(df)
    bo_ve = BoVeBieuDo(bo_pt)
    cac_hinh = bo_ve.ve_tat_ca(dich)

    assert len(bo_ve) == 5
    assert "BoVeBieuDo" in repr(bo_ve)
    assert bo_ve.danh_sach_tep_hinh == cac_hinh
    assert BoVeBieuDo.dinh_dang_nhan_truc(17.1) == "17.10%"
    assert BoVeBieuDo.dinh_dang_nhan_truc(12345, don_vi="") == "12,345"
    assert all(p.parent == dich for p in cac_hinh)
    assert list(tmp_path.iterdir()) == [dich]


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Bang rong dua vao ve_bieu_do phai nem LoiDuLieuError."""
    with pytest.raises(LoiDuLieuError):
        ve_bieu_do(pd.DataFrame(), tmp_path)


def test_ve_bieu_do_thieu_cot(tmp_path: Path) -> None:
    """Bang thieu cot bat buoc dua vao ve_bieu_do phai nem ThieuCotError."""
    df_thieu = pd.DataFrame({"Accident_Index": ["A1"], "Year": [2016]})
    with pytest.raises(ThieuCotError):
        ve_bieu_do(df_thieu, tmp_path)


def test_chay_cli_toan_tuyen_du_lieu_mau(tmp_path: Path) -> None:
    """Chay chay.py --giai-doan tat-ca 2 lan tren du lieu mau, kiem tai lap."""
    cfg_goc = yaml.safe_load(
        (THU_MUC_GOC / "cau_hinh.yaml").read_text(encoding="utf-8")
    )
    # Tao ban sao cua thu muc lam viec trong tmp_path dung duong dan tuong doi
    (tmp_path / "data" / "raw").mkdir(parents=True)
    for ten in ("Accident_Information.csv", "Vehicle_Information.csv"):
        (tmp_path / "data" / "raw" / ten).write_text(
            (THU_MUC_MAU / ten).read_text(encoding="utf-8"), encoding="utf-8"
        )
    tep_cfg = tmp_path / "cau_hinh_mau.yaml"
    tep_cfg.write_text(
        yaml.safe_dump(cfg_goc, allow_unicode=True), encoding="utf-8"
    )

    lenh = [
        sys.executable,
        str(THU_MUC_GOC / "chay.py"),
        "--giai-doan",
        "tat-ca",
        "--cau-hinh",
        "cau_hinh_mau.yaml",
    ]
    r1 = subprocess.run(lenh, cwd=tmp_path, capture_output=True, text=True)
    assert r1.returncode == 0, r1.stderr
    assert "[xong] nap" in r1.stdout
    assert "[xong] lam-sach" in r1.stdout
    assert "[xong] phan-tich" in r1.stdout
    assert "[xong] bieu-do" in r1.stdout

    tep_json = tmp_path / "ket_qua" / "tom_tat.json"
    tep_log = tmp_path / "ket_qua" / "nhat_ky.log"
    assert tep_json.exists() and tep_log.exists()
    j1 = json.loads(tep_json.read_text(encoding="utf-8"))
    assert set(j1.keys()) == KHOA_TOM_TAT_MUC_5_4
    assert len(j1["hinh"]) == 5 and len(j1["bang"]) == 5
    assert "dong_vao=" in tep_log.read_text(encoding="utf-8")

    # Chay lan 2 de kiem tinh tai lap tung con so (tru thoi_gian_chay_giay)
    r2 = subprocess.run(lenh, cwd=tmp_path, capture_output=True, text=True)
    assert r2.returncode == 0, r2.stderr
    j2 = json.loads(tep_json.read_text(encoding="utf-8"))
    j1.pop("thoi_gian_chay_giay")
    j2.pop("thoi_gian_chay_giay")
    assert j1 == j2


def test_chay_cli_loi_tham_so_va_cau_hinh(tmp_path: Path) -> None:
    """Tham so sai hoac thieu cau hinh phai thoat ma != 0, khong lo traceback."""
    r_sai = subprocess.run(
        [sys.executable, str(THU_MUC_GOC / "chay.py"), "--giai-doan", "sai"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert r_sai.returncode != 0

    r_thieu = subprocess.run(
        [
            sys.executable,
            str(THU_MUC_GOC / "chay.py"),
            "--giai-doan",
            "nap",
            "--cau-hinh",
            "khong_ton_tai.yaml",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )
    assert r_thieu.returncode == 1
    assert "Traceback" not in r_thieu.stderr
    assert "[loi]" in r_thieu.stderr
