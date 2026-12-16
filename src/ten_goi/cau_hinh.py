import copy
from dataclasses import dataclass
from pathlib import Path

import yaml

# src/giao_thong/cau_hinh.py -> thư mục gốc dự án
PROJECT_DIR = Path(__file__).resolve().parent.parent.parent
FILE_CAU_HINH = PROJECT_DIR / "cau_hinh.yaml"

TEN_DATASET_MAC_DINH = "tsiaras/uk-road-safety-accidents-and-vehicles"
FILE_TYPE_HOP_LE = {"csv", "parquet", "json"}
PHUONG_PHAP_TUONG_QUAN = {"pearson", "spearman", "kendall"}

# Giá trị mặc định cho các mục tuỳ chọn (YAML ghi đè lên đây)
PHAN_TICH_MAC_DINH = {
    "missing_values": True,
    "duplicate_values": True,
    "descriptive_statistics": True,
    "unique_values": True,
    "outlier": True,
    "correlation": {"methods": ["pearson"], "threshold": 0.6},
}
BIEU_DO_MAC_DINH = {
    "figsize": {"width": 12, "height": 6},
    "histogram": {"bins": 20, "kde": True},
    "boxplot": {"show_outliers": True},
    "heatmap": {"annot": True, "cmap": "coolwarm", "fmt": ".2f"},
    "save": {"enabled": False, "format": "png", "dpi": 300,
             "output_dir": "reports/figures"},
}

_KHOA_BAT_BUOC = {
    "data": ["raw_dir", "processed_dir", "file_name", "file_type", "encoding"],
    "lam_sach": ["gia_tri_loi", "kieu_du_lieu"],
}


@dataclass(frozen=True)
class CauHinh:
    ten_dataset: str
    raw_dir: Path
    processed_dir: Path
    file_name: str
    file_type: str
    encoding: str
    xoa_ban_ghi_trung: bool
    gia_tri_loi: dict
    kieu_du_lieu: dict
    phan_tich: dict
    bieu_do: dict
    figures_dir: Path

    @classmethod
    def doc_cau_hinh(cls, duong_dan=FILE_CAU_HINH):
        """Tiện ích: CauHinh.doc_cau_hinh() tương đương doc_cau_hinh()."""
        return doc_cau_hinh(duong_dan)


def _tron(mac_dinh, cfg):
    kq = copy.deepcopy(mac_dinh)
    for k, v in (cfg or {}).items():
        if isinstance(v, dict) and isinstance(kq.get(k), dict):
            kq[k] = _tron(kq[k], v)
        else:
            kq[k] = v
    return kq


def kiem_tra(cfg):
    for muc, khoa_list in _KHOA_BAT_BUOC.items():
        if muc not in cfg or not isinstance(cfg[muc], dict):
            raise ValueError(f"cau_hinh.yaml thiếu mục '{muc}'")
        for khoa in khoa_list:
            if khoa not in cfg[muc]:
                raise ValueError(f"cau_hinh.yaml thiếu khóa '{muc}.{khoa}'")

    ft = cfg["data"]["file_type"]
    if ft not in FILE_TYPE_HOP_LE:
        raise ValueError(f"data.file_type '{ft}' không hợp lệ, chọn: {sorted(FILE_TYPE_HOP_LE)}")

    tq = _tron(PHAN_TICH_MAC_DINH, cfg.get("phan_tich"))["correlation"]
    sai = set(tq["methods"]) - PHUONG_PHAP_TUONG_QUAN
    if sai:
        raise ValueError(f"phan_tich.correlation.methods không hợp lệ: {sorted(sai)}")
    if not 0 <= tq["threshold"] <= 1:
        raise ValueError("phan_tich.correlation.threshold phải trong [0, 1]")


def doc_cau_hinh(duong_dan=FILE_CAU_HINH):
    duong_dan = Path(duong_dan)
    if not duong_dan.exists():
        raise FileNotFoundError(f"Không thấy file cấu hình: {duong_dan}")

    with open(duong_dan, encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    kiem_tra(cfg)

    dl, ls = cfg["data"], cfg["lam_sach"]
    bieu_do = _tron(BIEU_DO_MAC_DINH, cfg.get("bieu_do"))
    return CauHinh(
        ten_dataset=dl.get("ten_dataset", TEN_DATASET_MAC_DINH),
        raw_dir=PROJECT_DIR / dl["raw_dir"],
        processed_dir=PROJECT_DIR / dl["processed_dir"],
        file_name=dl["file_name"],
        file_type=dl["file_type"],
        encoding=dl["encoding"],
        xoa_ban_ghi_trung=bool(ls.get("xoa_ban_ghi_trung", True)),
        gia_tri_loi=ls["gia_tri_loi"] or {},
        kieu_du_lieu=ls["kieu_du_lieu"] or {},
        phan_tich=_tron(PHAN_TICH_MAC_DINH, cfg.get("phan_tich")),
        bieu_do=bieu_do,
        figures_dir=PROJECT_DIR / bieu_do["save"]["output_dir"],
    )
