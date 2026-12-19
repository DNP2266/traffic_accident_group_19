"""Diem vao dong lenh dieu phoi 4 giai doan xu ly du lieu tai nan giao thong."""

from __future__ import annotations

import argparse
import json
import logging
import os
import platform
import random
import sys
import time
from pathlib import Path
from typing import Any

import matplotlib
import numpy as np
import pandas as pd

from src.ten_goi import lam_sach, nap_du_lieu, thong_ke_lam_sach
from src.ten_goi.bieu_do import BangSoLieuBieuDo, BoVeBieuDo
from src.ten_goi.cau_hinh import CauHinhDuAn, doc_cau_hinh
from src.ten_goi.lop_co_so import LoiDuAnError
from src.ten_goi.phan_tich import BoPhanTichTaiNan

TAT_CA_GIAI_DOAN: tuple[str, ...] = (
    "nap",
    "lam-sach",
    "phan-tich",
    "bieu-do",
)
GIAI_DOAN_KIEM_TRA_YAML: tuple[str, ...] = (
    "nap",
    "hop_nhat",
    "lam_sach",
    "phan_tich",
    "bieu_do",
)


class LoiChay(LoiDuAnError):
    """Ngoai le nghiep vu phat sinh trong qua trinh dieu phoi chay.py."""


def tao_parser() -> argparse.ArgumentParser:
    """Tao bo phan tich tham so dong lenh cho chay.py.

    Tham so:
        Khong co tham so bo sung.

    Tra ve:
        Doi tuong ArgumentParser nhan --giai-doan va --cau-hinh.

    Ngoai le:
        Khong phat sinh ngoai le nghiep vu.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Chay quy trinh nap, lam sach, phan tich va ve bieu do "
            "du lieu tai nan giao thong tai Vuong quoc Anh."
        )
    )
    parser.add_argument(
        "--giai-doan",
        choices=[*TAT_CA_GIAI_DOAN, "tat-ca"],
        default="tat-ca",
        help="Chon giai doan can chay (mac dinh: tat-ca).",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser


def cau_hinh_logging(duong_dan_log: str | Path = Path("ket_qua") / "nhat_ky.log") -> None:
    """Cau hinh ghi nhat ky UTF-8 vao tep nhat_ky.log.

    Tham so:
        duong_dan_log: Duong dan toi tep nhat ky can ghi.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        OSError: Khi khong the tao thu muc cha hoac mo tep nhat ky.
    """
    tep_log = Path(duong_dan_log)
    tep_log.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        filename=tep_log,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8",
        force=True,
    )


def thiet_lap_seed(seed: int) -> None:
    """Co dinh hat giong ngau nhien de dam bao tinh tai lap.

    Tham so:
        seed: Gia tri so nguyen co dinh doc tu cau_hinh.yaml.

    Tra ve:
        Khong tra ve gia tri.

    Ngoai le:
        Khong phat sinh ngoai le nghiep vu.
    """
    random.seed(seed)
    np.random.seed(seed)


def tai_cau_hinh(duong_dan: str | Path) -> CauHinhDuAn:
    """Doc, kiem tra day du 5 muc cau hinh YAML va tao thu muc dau ra.

    Tham so:
        duong_dan: Duong dan toi tep cau hinh YAML.

    Tra ve:
        Doi tuong CauHinhDuAn da xac thuc hop le.

    Ngoai le:
        TepKhongTonTaiError: Khi khong tim thay tep cau hinh.
        LoiCauHinhError: Khi cu phap YAML loi hoac thieu khoa bat buoc.
    """
    cau_hinh = doc_cau_hinh(duong_dan, giai_doan=GIAI_DOAN_KIEM_TRA_YAML)
    cau_hinh.tao_thu_muc()
    return cau_hinh


def _kiem_tra_cot(
    df: pd.DataFrame,
    danh_sach_cot: list[str],
    duong_dan_tep: Path,
) -> None:
    """Kiem tra cac cot bat buoc co ton tai trong DataFrame hay khong."""
    cot_thieu = [cot for cot in danh_sach_cot if cot not in df.columns]
    if cot_thieu:
        raise LoiChay(f"Tep {duong_dan_tep} thieu cot: {cot_thieu}")


def _hop_nhat_hai_bang(
    df_tai_nan: pd.DataFrame,
    df_phuong_tien: pd.DataFrame,
    cau_hinh: CauHinhDuAn,
    nhan_buoc: str,
) -> tuple[pd.DataFrame, int, int]:
    """Hop nhat bang phuong tien va tai nan, dem va ghi log khoa khong khop."""
    cau_hinh_ghep = cau_hinh.hop_nhat
    khoa = str(cau_hinh_ghep["khoa"])
    kieu = str(cau_hinh_ghep["kieu"])
    validate = str(cau_hinh_ghep["validate"])
    hau_to = tuple(cau_hinh_ghep["hau_to_cot"])

    ma_tai_nan = set(df_tai_nan[khoa].dropna())
    ma_phuong_tien = set(df_phuong_tien[khoa].dropna())

    so_xe_khong_khop = int((~df_phuong_tien[khoa].isin(ma_tai_nan)).sum())
    so_vu_khong_khop = int((~df_tai_nan[khoa].isin(ma_phuong_tien)).sum())

    logging.info(
        "[%s] Doi chieu khoa '%s': tai_nan=%d dong (%d vu khong khop xe), "
        "phuong_tien=%d dong (%d dong khong khop tai_nan, chu yeu nam 2004).",
        nhan_buoc,
        khoa,
        len(df_tai_nan),
        so_vu_khong_khop,
        len(df_phuong_tien),
        so_xe_khong_khop,
    )

    df_ghep = df_phuong_tien.merge(
        df_tai_nan,
        how=kieu,
        on=khoa,
        validate=validate,
        suffixes=hau_to,
    )
    logging.info(
        "[%s] Ket qua hop nhat (%s): %d dong, %d cot (loai %d dong phuong_tien khong khop).",
        nhan_buoc,
        kieu,
        len(df_ghep),
        len(df_ghep.columns),
        max(0, len(df_phuong_tien) - len(df_ghep)),
    )
    return df_ghep, so_xe_khong_khop, so_vu_khong_khop


def _duong_dan_tuong_doi(duong_dan: Path, thu_muc_goc: Path) -> str:
    """Chuyen Path sang chuoi tuong doi dang POSIX tinh tu thu muc goc."""
    try:
        return duong_dan.resolve().relative_to(thu_muc_goc.resolve()).as_posix()
    except ValueError:
        return duong_dan.as_posix()


def _tai_tom_tat_hien_co(duong_dan_json: Path) -> dict[str, Any]:
    """Doc lai tom_tat.json hien co (neu co) khi chay le tung giai doan."""
    if not duong_dan_json.is_file():
        return {}
    try:
        noi_dung = json.loads(duong_dan_json.read_text(encoding="utf-8"))
        return noi_dung if isinstance(noi_dung, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def lam_phang_ket_qua(ket_qua_tho: dict[str, Any]) -> dict[str, int | float | str]:
    """Chuyen ket qua tra_loi_cau_hoi sang tu dien phang (so/chuoi) chuan Muc 5.4.

    Tham so:
        ket_qua_tho: Tu dien tra ve tu BoPhanTichTaiNan.tra_loi_cau_hoi().

    Tra ve:
        Tu dien chi gom cac gia tri so (int/float) hoac chuoi (str).

    Ngoai le:
        LoiChay: Khi ket_qua_tho khong phai tu dien hop le.
    """
    if not isinstance(ket_qua_tho, dict):
        raise LoiChay("Ket qua phan tich phai la mot tu dien.")

    ket_qua: dict[str, int | float | str] = {
        "pham_vi_nam_du_lieu_ghep": str(ket_qua_tho.get("pham_vi_nam_du_lieu_ghep", "")),
        "so_vu_hop_le": int(ket_qua_tho.get("so_vu_hop_le", 0)),
        "so_luot_phuong_tien": int(ket_qua_tho.get("so_luot_phuong_tien", 0)),
        "so_vu_nghiem_trong": int(ket_qua_tho.get("so_vu_nghiem_trong", 0)),
        "tong_thuong_vong_cap_vu": int(ket_qua_tho.get("tong_thuong_vong_cap_vu", 0)),
        "ty_le_vu_nghiem_trong_pct": float(
            ket_qua_tho.get("ty_le_vu_nghiem_trong_pct", 0.0)
        ),
        "nguong_mau_toi_thieu": int(ket_qua_tho.get("nguong_mau_toi_thieu", 30)),
    }

    nhom_don = (
        ("nhom_tuoi_xe_cao_nhat", "nhom_tuoi_xe", "nhom_tuoi_xe_cao_nhat"),
        ("nhom_tuoi_xe_thap_nhat", "nhom_tuoi_xe", "nhom_tuoi_xe_thap_nhat"),
        ("loai_duong_cao_nhat", "nhom_loai_duong", "loai_duong_cao_nhat"),
        ("loai_duong_thap_nhat", "nhom_loai_duong", "loai_duong_thap_nhat"),
        ("khung_gio_cao_nhat", "khung_gio", "khung_gio_cao_nhat"),
        ("thoi_tiet_cao_nhat", "thoi_tiet_chuan", "thoi_tiet_cao_nhat"),
        ("nhom_phuong_tien_cao_nhat", "nhom_phuong_tien", "nhom_phuong_tien_cao_nhat"),
    )
    for khoa_goc, cot_nhan, tien_to in nhom_don:
        muc = ket_qua_tho.get(khoa_goc)
        if isinstance(muc, dict):
            ket_qua[tien_to] = str(muc.get(cot_nhan, ""))
            ket_qua[f"so_vu_{tien_to}"] = int(muc.get("so_vu", 0))
            ket_qua[f"ty_le_{tien_to}_pct"] = float(
                muc.get("ty_le_vu_nghiem_trong_pct", 0.0)
            )

    to_hop = ket_qua_tho.get("to_hop_cao_nhat")
    if isinstance(to_hop, dict):
        tuoi = str(to_hop.get("nhom_tuoi_xe", ""))
        duong = str(to_hop.get("nhom_loai_duong", ""))
        ket_qua["to_hop_cao_nhat"] = f"{tuoi} x {duong}"
        ket_qua["so_vu_to_hop_cao_nhat"] = int(to_hop.get("so_vu", 0))
        ket_qua["ty_le_to_hop_cao_nhat_pct"] = float(
            to_hop.get("ty_le_vu_nghiem_trong_pct", 0.0)
        )

    return ket_qua


def ghi_tom_tat_json(
    cau_hinh: CauHinhDuAn,
    so_dong_tho: int,
    so_dong_sach: int,
    thong_ke_sach: dict[str, int],
    ket_qua: dict[str, int | float | str],
    danh_sach_hinh: list[str],
    danh_sach_bang: list[str],
    thoi_gian_giay: float,
) -> Path:
    """Ghi tep ket_qua/tom_tat.json ma hoa UTF-8 voi dung 13 khoa Muc 5.4.

    Tham so:
        cau_hinh: Doi tuong cau hinh du an.
        so_dong_tho: Tong so dong tho dau vao truoc khi lam sach va hop nhat.
        so_dong_sach: Tong so dong sach sau khi lam sach va hop nhat.
        thong_ke_sach: Tu dien 4 chi so khuyet tat da xu ly.
        ket_qua: Tu dien phang cac chi so tra loi cau hoi nghien cuu.
        danh_sach_hinh: Danh sach duong dan tuong doi toi cac tep PNG.
        danh_sach_bang: Danh sach duong dan tuong doi toi cac tep CSV.
        thoi_gian_giay: Tong thoi gian chay chuong trinh (giay).

    Tra ve:
        Duong dan Path toi tep tom_tat.json da ghi.

    Ngoai le:
        OSError: Khi khong the ghi tep JSON.
    """
    nguon_raw = cau_hinh.lay("nguon_du_lieu")
    danh_sach_nguon: list[dict[str, str]] = []
    for ten_khoa in ("tai_nan", "phuong_tien"):
        thong_tin = nguon_raw.get(ten_khoa, {})
        danh_sach_nguon.append(
            {
                "ten": str(thong_tin.get("ten", ten_khoa)),
                "loai": str(thong_tin.get("loai", "csv")),
                "duong_dan": str(thong_tin.get("duong_dan", "")),
            }
        )

    du_lieu_json: dict[str, Any] = {
        "nhom": cau_hinh.nhom,
        "thanh_vien": cau_hinh.thanh_vien,
        "cau_hoi": cau_hinh.cau_hoi,
        "nguon_du_lieu": danh_sach_nguon,
        "so_dong_tho": int(so_dong_tho),
        "so_dong_sach": int(so_dong_sach),
        "thong_ke_lam_sach": {
            "gia_tri_thieu": int(thong_ke_sach.get("gia_tri_thieu", 0)),
            "ban_ghi_trung": int(thong_ke_sach.get("ban_ghi_trung", 0)),
            "kieu_sai": int(thong_ke_sach.get("kieu_sai", 0)),
            "danh_muc_chuan_hoa": int(thong_ke_sach.get("danh_muc_chuan_hoa", 0)),
        },
        "ket_qua": ket_qua,
        "hinh": sorted(danh_sach_hinh),
        "bang": sorted(danh_sach_bang),
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(float(thoi_gian_giay), 2),
    }

    duong_dan_json = cau_hinh.duong_dan("ket_qua", "tom_tat")
    duong_dan_json.parent.mkdir(parents=True, exist_ok=True)
    duong_dan_json.write_text(
        json.dumps(du_lieu_json, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    logging.info("Da ghi tep tong hop ket qua: %s", duong_dan_json)
    return duong_dan_json


def chay_giai_doan_nap(
    cau_hinh: CauHinhDuAn,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Nap hai tep nguon tho, kiem tra cot va luu tep trung gian da ghep.

    Tham so:
        cau_hinh: Doi tuong cau hinh du an.

    Tra ve:
        Bo ba (df_tai_nan, df_phuong_tien, df_trung_gian).

    Ngoai le:
        TepKhongTonTaiError: Khi khong tim thay mot trong hai tep tho.
        LoiChay: Khi thieu cot bat buoc hoac cot su dung trong tep tho.
    """
    tep_tai_nan = cau_hinh.duong_dan("du_lieu", "tai_nan")
    tep_phuong_tien = cau_hinh.duong_dan("du_lieu", "phuong_tien")
    ma_hoa = cau_hinh.ma_hoa_thu_tu

    df_tai_nan = nap_du_lieu(tep_tai_nan, ma_hoa)
    df_phuong_tien = nap_du_lieu(tep_phuong_tien, ma_hoa)

    logging.info(
        "[nap] Da nap tai_nan (%d dong, %d cot) va phuong_tien (%d dong, %d cot).",
        len(df_tai_nan),
        len(df_tai_nan.columns),
        len(df_phuong_tien),
        len(df_phuong_tien.columns),
    )

    cot_tn = cau_hinh.cot_su_dung("tai_nan")
    cot_pt = cau_hinh.cot_su_dung("phuong_tien")
    _kiem_tra_cot(df_tai_nan, cot_tn, tep_tai_nan)
    _kiem_tra_cot(df_phuong_tien, cot_pt, tep_phuong_tien)

    trung_lap = cau_hinh.lay("lam_sach", "trung_lap")
    giu_lai = str(trung_lap["giu_lai"])

    tn_tam = df_tai_nan[cot_tn].drop_duplicates(
        subset=list(trung_lap["tai_nan"]), keep=giu_lai
    )
    pt_tam = df_phuong_tien[cot_pt].drop_duplicates(
        subset=list(trung_lap["phuong_tien"]), keep=giu_lai
    )

    loai_trung_tn = len(df_tai_nan) - len(tn_tam)
    loai_trung_pt = len(df_phuong_tien) - len(pt_tam)
    logging.info(
        "[nap] Kiem tra trung khoa: tai_nan loai %d dong, phuong_tien loai %d dong.",
        loai_trung_tn,
        loai_trung_pt,
    )

    df_trung_gian, _, _ = _hop_nhat_hai_bang(tn_tam, pt_tam, cau_hinh, "nap")

    tep_trung_gian = cau_hinh.duong_dan("du_lieu", "trung_gian")
    tep_trung_gian.parent.mkdir(parents=True, exist_ok=True)
    df_trung_gian.to_csv(tep_trung_gian, index=False, encoding="utf-8")
    logging.info(
        "[nap] Da luu tep trung gian: %s (%d dong, %d cot).",
        tep_trung_gian,
        len(df_trung_gian),
        len(df_trung_gian.columns),
    )
    return df_tai_nan, df_phuong_tien, df_trung_gian


def chay_giai_doan_lam_sach(
    cau_hinh: CauHinhDuAn,
    df_tai_nan: pd.DataFrame | None = None,
    df_phuong_tien: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, dict[str, int], int]:
    """Lam sach rieng hai bang, tinh thong ke khuyet tat, hop nhat va xuat CSV.

    Tham so:
        cau_hinh: Doi tuong cau hinh du an.
        df_tai_nan: DataFrame tai nan tho (None de tu doc tu dia).
        df_phuong_tien: DataFrame phuong tien tho (None de tu doc tu dia).

    Tra ve:
        Bo ba (df_da_ghep, thong_ke_tong, so_dong_tho).

    Ngoai le:
        TepKhongTonTaiError: Khi khong tim thay tep nguon luc doc tu dia.
        LoiLamSachError: Khi du lieu hoac quy tac lam sach khong hop le.
    """
    ma_hoa = cau_hinh.ma_hoa_thu_tu
    if df_tai_nan is None:
        df_tai_nan = nap_du_lieu(cau_hinh.duong_dan("du_lieu", "tai_nan"), ma_hoa)
    if df_phuong_tien is None:
        df_phuong_tien = nap_du_lieu(
            cau_hinh.duong_dan("du_lieu", "phuong_tien"), ma_hoa
        )

    so_dong_tho = len(df_phuong_tien)
    logging.info(
        "[lam-sach] Dau vao tho: tai_nan=%d dong (%d cot), phuong_tien=%d dong (%d cot).",
        len(df_tai_nan),
        len(df_tai_nan.columns),
        len(df_phuong_tien),
        len(df_phuong_tien.columns),
    )

    tai_nan_sau = lam_sach(df_tai_nan, cau_hinh)
    phuong_tien_sau = lam_sach(df_phuong_tien, cau_hinh)

    tk_tai_nan = thong_ke_lam_sach(df_tai_nan, tai_nan_sau)
    tk_phuong_tien = thong_ke_lam_sach(df_phuong_tien, phuong_tien_sau)
    thong_ke_tong: dict[str, int] = {
        khoa: int(tk_tai_nan[khoa]) + int(tk_phuong_tien[khoa])
        for khoa in (
            "gia_tri_thieu",
            "ban_ghi_trung",
            "kieu_sai",
            "danh_muc_chuan_hoa",
        )
    }

    logging.info(
        "[lam-sach] Tai nan: vao=%d, ra=%d, loai=%d | thong_ke=%s",
        len(df_tai_nan),
        len(tai_nan_sau),
        len(df_tai_nan) - len(tai_nan_sau),
        tk_tai_nan,
    )
    logging.info(
        "[lam-sach] Phuong tien: vao=%d, ra=%d, loai=%d | thong_ke=%s",
        len(df_phuong_tien),
        len(phuong_tien_sau),
        len(df_phuong_tien) - len(phuong_tien_sau),
        tk_phuong_tien,
    )

    cot_tn = [c for c in cau_hinh.cot_su_dung("tai_nan") if c in tai_nan_sau.columns]
    cot_pt = [
        c for c in cau_hinh.cot_su_dung("phuong_tien") if c in phuong_tien_sau.columns
    ]
    tai_nan_xuat = tai_nan_sau[cot_tn]
    phuong_tien_xuat = phuong_tien_sau[cot_pt]

    tep_tn_sach = cau_hinh.duong_dan("du_lieu", "da_lam_sach", "tai_nan")
    tep_pt_sach = cau_hinh.duong_dan("du_lieu", "da_lam_sach", "phuong_tien")
    tep_da_ghep = cau_hinh.duong_dan("du_lieu", "da_lam_sach", "da_ghep")
    for tep in (tep_tn_sach, tep_pt_sach, tep_da_ghep):
        tep.parent.mkdir(parents=True, exist_ok=True)

    tai_nan_xuat.to_csv(tep_tn_sach, index=False, encoding="utf-8")
    phuong_tien_xuat.to_csv(tep_pt_sach, index=False, encoding="utf-8")

    df_da_ghep, _, _ = _hop_nhat_hai_bang(
        tai_nan_xuat, phuong_tien_xuat, cau_hinh, "lam-sach"
    )
    df_da_ghep.to_csv(tep_da_ghep, index=False, encoding="utf-8")
    logging.info(
        "[lam-sach] Da luu 3 tep da lam sach tai %s (da_ghep: %d dong, %d cot).",
        tep_da_ghep.parent,
        len(df_da_ghep),
        len(df_da_ghep.columns),
    )

    return df_da_ghep, thong_ke_tong, so_dong_tho


def _doc_du_lieu_da_lam_sach(cau_hinh: CauHinhDuAn) -> pd.DataFrame:
    """Doc bang da lam sach va da ghep tu data/processed/du_lieu_da_ghep.csv."""
    tep_da_ghep = cau_hinh.duong_dan("du_lieu", "da_lam_sach", "da_ghep")
    if not tep_da_ghep.is_file():
        raise LoiChay(
            f"Khong tim thay tep du lieu da lam sach: {tep_da_ghep}. "
            "Hay chay giai doan lam-sach truoc."
        )
    return nap_du_lieu(tep_da_ghep, cau_hinh.ma_hoa_thu_tu)


def chay_giai_doan_phan_tich(
    cau_hinh: CauHinhDuAn,
    df: pd.DataFrame | None = None,
) -> tuple[pd.DataFrame, dict[str, int | float | str], list[Path]]:
    """Chay BoPhanTichTaiNan, xuat 5 bang CSV va trich xuat ket qua phang.

    Tham so:
        cau_hinh: Doi tuong cau hinh du an.
        df: DataFrame da lam sach va da ghep (None de doc tu dia).

    Tra ve:
        Bo ba (df, ket_qua_phang, danh_sach_tep_bang).

    Ngoai le:
        LoiChay: Khi khong tim thay tep da lam sach.
        LoiPhanTichError: Khi du lieu dau vao khong dat kiem tra toan ven.
    """
    if df is None:
        df = _doc_du_lieu_da_lam_sach(cau_hinh)

    nguong_mau = int(cau_hinh.lay("phan_tich", "nguong_mau", mac_dinh=30))
    bo_phan_tich = BoPhanTichTaiNan(df, nguong_mau=nguong_mau)

    thu_muc_bang = cau_hinh.duong_dan("ket_qua", "bang")
    danh_sach_bang = bo_phan_tich.luu_bang_csv(thu_muc_bang)
    ket_qua_tho = bo_phan_tich.tra_loi_cau_hoi()
    ket_qua_phang = lam_phang_ket_qua(ket_qua_tho)

    so_loai_ngoai_nam = len(df) - bo_phan_tich.so_luot_phuong_tien
    logging.info(
        "[phan-tich] Dau vao=%d dong, hop le (2005-2016)=%d luot xe / %d vu "
        "(loai %d dong ngoai pham vi nam). Da xuat %d bang CSV tai %s.",
        len(df),
        bo_phan_tich.so_luot_phuong_tien,
        bo_phan_tich.so_vu,
        so_loai_ngoai_nam,
        len(danh_sach_bang),
        thu_muc_bang,
    )
    logging.info("[phan-tich] Ket qua tom tat: %s", ket_qua_phang)
    return df, ket_qua_phang, danh_sach_bang


def chay_giai_doan_bieu_do(
    cau_hinh: CauHinhDuAn,
    df: pd.DataFrame | None = None,
) -> list[Path]:
    """Ve va luu 5 bieu do PNG theo dung do phan giai dpi trong cau_hinh.yaml.

    Tham so:
        cau_hinh: Doi tuong cau hinh du an.
        df: DataFrame da lam sach va da ghep (None de doc tu dia).

    Tra ve:
        Danh sach 5 duong dan Path toi cac tep bieu do PNG da luu.

    Ngoai le:
        LoiChay: Khi khong tim thay tep du lieu da lam sach.
        LoiDuAnError: Khi du lieu khong hop le de ve bieu do.
    """
    if df is None:
        df = _doc_du_lieu_da_lam_sach(cau_hinh)

    matplotlib.use("Agg")
    thu_muc_hinh = cau_hinh.duong_dan("ket_qua", "hinh")
    dpi = int(cau_hinh.lay("bieu_do", "dpi", mac_dinh=150))

    bang_so_lieu = BangSoLieuBieuDo(df)
    bo_ve = BoVeBieuDo(bang_so_lieu, thu_muc_hinh, dpi=dpi)
    danh_sach_hinh = bo_ve.ve_tat_ca()

    logging.info(
        "[bieu-do] Da tao %d bieu do PNG (%d dpi) tai %s tu %d dong dau vao.",
        len(danh_sach_hinh),
        dpi,
        thu_muc_hinh,
        len(df),
    )
    return danh_sach_hinh


def thuc_thi(giai_doan_chon: str, duong_dan_cau_hinh: str | Path) -> int:
    """Dieu phoi thuc thi giai doan duoc chon va ghi ket_qua/tom_tat.json.

    Tham so:
        giai_doan_chon: Mot trong nap, lam-sach, phan-tich, bieu-do, tat-ca.
        duong_dan_cau_hinh: Duong dan toi tep cau hinh YAML.

    Tra ve:
        Ma thoat 0 neu hoan tat khong co loi.

    Ngoai le:
        LoiDuAnError: Khi xay ra bat ky loi nghiep vu nao trong qua trinh chay.
    """
    bat_dau = time.perf_counter()
    cau_hinh = tai_cau_hinh(duong_dan_cau_hinh)
    cau_hinh_logging(cau_hinh.duong_dan("ket_qua", "nhat_ky"))
    thiet_lap_seed(cau_hinh.seed)

    logging.info("===== BAT DAU CHUONG TRINH =====")
    logging.info(
        "Giai doan: %s | Cau hinh: %s | Seed: %d",
        giai_doan_chon,
        duong_dan_cau_hinh,
        cau_hinh.seed,
    )

    cac_buoc = (
        list(TAT_CA_GIAI_DOAN)
        if giai_doan_chon == "tat-ca"
        else [giai_doan_chon]
    )

    tep_tom_tat = cau_hinh.duong_dan("ket_qua", "tom_tat")
    tom_tat_cu = _tai_tom_tat_hien_co(tep_tom_tat)

    df_tai_nan: pd.DataFrame | None = None
    df_phuong_tien: pd.DataFrame | None = None
    df_sach: pd.DataFrame | None = None

    so_dong_tho = int(tom_tat_cu.get("so_dong_tho", 0))
    so_dong_sach = int(tom_tat_cu.get("so_dong_sach", 0))
    thong_ke_sach: dict[str, int] = dict(
        tom_tat_cu.get(
            "thong_ke_lam_sach",
            {
                "gia_tri_thieu": 0,
                "ban_ghi_trung": 0,
                "kieu_sai": 0,
                "danh_muc_chuan_hoa": 0,
            },
        )
    )
    ket_qua: dict[str, int | float | str] = dict(tom_tat_cu.get("ket_qua", {}))
    danh_sach_hinh: list[str] = list(tom_tat_cu.get("hinh", []))
    danh_sach_bang: list[str] = list(tom_tat_cu.get("bang", []))

    for buoc in cac_buoc:
        logging.info("===== BAT DAU GIAI DOAN: %s =====", buoc)
        if buoc == "nap":
            df_tai_nan, df_phuong_tien, _ = chay_giai_doan_nap(cau_hinh)
            so_dong_tho = len(df_phuong_tien)

        elif buoc == "lam-sach":
            df_sach, thong_ke_sach, so_dong_tho = chay_giai_doan_lam_sach(
                cau_hinh, df_tai_nan, df_phuong_tien
            )
            so_dong_sach = len(df_sach)

        elif buoc == "phan-tich":
            df_sach, ket_qua, cac_bang = chay_giai_doan_phan_tich(cau_hinh, df_sach)
            so_dong_sach = len(df_sach)
            danh_sach_bang = [
                _duong_dan_tuong_doi(p, cau_hinh.thu_muc_goc) for p in cac_bang
            ]

        elif buoc == "bieu-do":
            cac_hinh = chay_giai_doan_bieu_do(cau_hinh, df_sach)
            danh_sach_hinh = [
                _duong_dan_tuong_doi(p, cau_hinh.thu_muc_goc) for p in cac_hinh
            ]

        logging.info("===== HOAN THANH GIAI DOAN: %s =====", buoc)
        print(f"[xong] {buoc}")

    if any(b in cac_buoc for b in ("lam-sach", "phan-tich", "bieu-do")):
        ghi_tom_tat_json(
            cau_hinh=cau_hinh,
            so_dong_tho=so_dong_tho,
            so_dong_sach=so_dong_sach,
            thong_ke_sach=thong_ke_sach,
            ket_qua=ket_qua,
            danh_sach_hinh=danh_sach_hinh,
            danh_sach_bang=danh_sach_bang,
            thoi_gian_giay=time.perf_counter() - bat_dau,
        )

    logging.info(
        "===== CHUONG TRINH HOAN TAT (%.2f giay) =====",
        time.perf_counter() - bat_dau,
    )
    return 0


def main() -> None:
    """Diem vao chinh cua chuong trinh dong lenh.

    Tham so:
        Khong co tham so bo sung.

    Tra ve:
        Khong tra ve gia tri; thoat chuong trinh qua sys.exit().

    Ngoai le:
        SystemExit: Thoat voi ma 0 khi thanh cong va ma 1 khi gap loi.
    """
    thu_muc_goc = Path(__file__).resolve().parent
    os.chdir(thu_muc_goc)

    args = tao_parser().parse_args()
    cau_hinh_logging()

    try:
        ma_thoat = thuc_thi(args.giai_doan, args.cau_hinh)
        sys.exit(ma_thoat)
    except Exception as loi:
        logging.exception("Chuong trinh gap loi")
        print(f"[LOI] {loi}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
