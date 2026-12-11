"""Điểm vào duy nhất của chương trình."""

from __future__ import annotations

import argparse
import json
import logging
import platform
import random
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

THU_MUC_GOC = Path(__file__).resolve().parent
THU_MUC_SRC = THU_MUC_GOC / "src"
if str(THU_MUC_SRC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_SRC))

from tai_nan_giao_thong.bieu_do import BoVeBieuDo
from tai_nan_giao_thong.cau_hinh import CauHinhDuAn
from tai_nan_giao_thong.lam_sach import BoLamSachDuLieu
from tai_nan_giao_thong.lop_co_so import (
    LoiDuAnError,
    LoiDuLieuError,
)
from tai_nan_giao_thong.nap import (
    BoHopNhatDuLieu,
    NapPhuongTienCsv,
    NapTaiNanCsv,
)
from tai_nan_giao_thong.phan_tich import BoPhanTichTaiNan

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")


def tao_bo_phan_tich_tham_so() -> argparse.ArgumentParser:
    """Tao bo phan tich tham so dong lenh bang argparse (Muc 5.3).

    Tham so:
        Khong co.

    Tra ve:
        Doi tuong ArgumentParser nhan --giai-doan va --cau-hinh.

    Ngoai le:
        Khong co.
    """
    parser = argparse.ArgumentParser(
        description="Chuong trinh phan tich du lieu tai nan giao thong (G19)."
    )
    parser.add_argument(
        "--giai-doan",
        required=True,
        choices=CAC_GIAI_DOAN,
        help="Giai doan can chay: nap, lam-sach, phan-tich, bieu-do, tat-ca.",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return parser


def thiet_lap_nhat_ky(duong_dan_log: Path) -> logging.Logger:
    """Khoi tao bo ghi nhat ky logging ra tep ket_qua/nhat_ky.log.

    Tham so:
        duong_dan_log: duong dan tep log dich.

    Tra ve:
        Doi tuong Logger da cau hinh ghi UTF-8.

    Ngoai le:
        Khong co.
    """
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("tai_nan_giao_thong")
    logger.setLevel(logging.INFO)
    for h in list(logger.handlers):
        h.close()
        logger.removeHandler(h)
    handler = logging.FileHandler(duong_dan_log, mode="w", encoding="utf-8")
    dinh_dang = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    handler.setFormatter(dinh_dang)
    logger.addHandler(handler)
    return logger


def dong_nhat_ky(logger: logging.Logger) -> None:
    """Dong sach cac handler logging de giai phong tep tren Windows.

    Tham so:
        logger: doi tuong Logger can dong.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    for h in list(logger.handlers):
        h.flush()
        h.close()
        logger.removeHandler(h)


class DieuPhoiTuyen:
    """Dieu phoi 4 giai doan xu ly du lieu mot chieu va ghi tom_tat.json.

    Tham so:
        cau_hinh: doi tuong CauHinhDuAn da xac thuc tu cau_hinh.yaml.
        logger: doi tuong logging.Logger ghi chi tiet vao nhat_ky.log.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    def __init__(
        self, cau_hinh: CauHinhDuAn, logger: logging.Logger
    ) -> None:
        self._cau_hinh = cau_hinh
        self._logger = logger
        self._so_dong_tho: int = 0
        self._so_dong_sach: int = 0
        self._thong_ke_lam_sach: dict[str, int] = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }
        self._cac_tep_bang: list[Path] = []
        self._cac_tep_hinh: list[Path] = []

    @property
    def cau_hinh(self) -> CauHinhDuAn:
        """Tra ve doi tuong CauHinhDuAn dang su dung.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinhDuAn.

        Ngoai le:
            Khong co.
        """
        return self._cau_hinh

    def __repr__(self) -> str:
        """Chuoi bieu dien doi tuong DieuPhoiTuyen.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta cau hinh cua bo dieu phoi.

        Ngoai le:
            Khong co.
        """
        return f"DieuPhoiTuyen(cau_hinh={self._cau_hinh!r})"

    def _luu_thong_ke_tam(self) -> None:
        """Luu trang thai so dong va thong ke lam sach vao data/interim/."""
        tep_tk = self._cau_hinh.duong_dan("tep_thong_ke_tuyen")
        tep_tk.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "so_dong_tho": self._so_dong_tho,
            "so_dong_sach": self._so_dong_sach,
            "thong_ke_lam_sach": self._thong_ke_lam_sach,
        }
        tep_tk.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _doc_thong_ke_tam(self) -> None:
        """Doc lai thong ke tuyen khi chay roi giai doan bieu-do."""
        tep_tk = self._cau_hinh.duong_dan("tep_thong_ke_tuyen")
        if tep_tk.exists():
            du_lieu = json.loads(tep_tk.read_text(encoding="utf-8"))
            self._so_dong_tho = int(du_lieu.get("so_dong_tho", 0))
            self._so_dong_sach = int(du_lieu.get("so_dong_sach", 0))
            tk = du_lieu.get("thong_ke_lam_sach", {})
            if isinstance(tk, dict):
                self._thong_ke_lam_sach = {k: int(v) for k, v in tk.items()}

    def chay_nap(self) -> pd.DataFrame:
        """Giai doan 1: Nap va hop nhat 2 nguon CSV, luu ra data/interim/.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame da hop nhat (22 cot theo HD-02).

        Ngoai le:
            LoiDuLieuError: khi thieu tep nguon hoac loi doc/ghep.
        """
        muc_nap = self._cau_hinh.muc("nap_du_lieu")
        dd_vu = self._cau_hinh.duong_dan("du_lieu_tai_nan")
        dd_xe = self._cau_hinh.duong_dan("du_lieu_phuong_tien")
        ma_vu = str(muc_nap.get("bang_ma_tai_nan", "utf-8"))
        ma_xe = str(muc_nap.get("bang_ma_phuong_tien", "windows-1252"))
        cot_vu = muc_nap.get("cot_tai_nan")
        cot_xe = muc_nap.get("cot_phuong_tien")

        self._logger.info("Bat dau giai doan nap tu %s va %s", dd_vu, dd_xe)
        bo_vu = NapTaiNanCsv(dd_vu, bang_ma=ma_vu, cac_cot=cot_vu)
        bo_xe = NapPhuongTienCsv(dd_xe, bang_ma=ma_xe, cac_cot=cot_xe)
        bo_ghep = BoHopNhatDuLieu(
            bo_vu, bo_xe, khoa_ghep=self._cau_hinh.khoa_ghep
        )
        df_ghep = bo_ghep.hop_nhat()
        tk = bo_ghep.thong_ke_ghep
        self._so_dong_tho = int(len(df_ghep))

        tep_interim = self._cau_hinh.duong_dan("tep_trung_gian")
        tep_interim.parent.mkdir(parents=True, exist_ok=True)
        df_ghep.to_csv(tep_interim, index=False, encoding="utf-8")
        self._luu_thong_ke_tam()

        self._logger.info(
            "Xong nap | tai_nan=%d, phuong_tien=%d, vu_khop=%d, "
            "mo_coi_tai_nan=%d (khong co ho so xe, gom nam 2017), "
            "mo_coi_phuong_tien=%d (chu yeu nam 2004), lech_nam=%d, "
            "dong_ra=%d -> %s",
            tk["so_dong_tai_nan"],
            tk["so_dong_phuong_tien"],
            tk["so_vu_khop"],
            tk["so_mo_coi_tai_nan"],
            tk["so_mo_coi_phuong_tien"],
            tk["so_dong_lech_nam"],
            len(df_ghep),
            tep_interim.as_posix(),
        )
        print("[xong] nap")
        return df_ghep

    def chay_lam_sach(
        self, df_tho: pd.DataFrame | None = None
    ) -> pd.DataFrame:
        """Giai doan 2: Lam sach 4 khuyet tat va luu ra data/processed/.

        Tham so:
            df_tho: DataFrame trung gian (neu None se doc tu data/interim/).

        Tra ve:
            DataFrame da lam sach kem 7 cot dan xuat HD-03.

        Ngoai le:
            LoiDuLieuError: khi chua co tep trung gian hoac du lieu loi.
        """
        if df_tho is None:
            tep_interim = self._cau_hinh.duong_dan("tep_trung_gian")
            if not tep_interim.exists():
                raise LoiDuLieuError(
                    f"Chua co du lieu trung gian '{tep_interim}'. "
                    "Hay chay giai doan 'nap' truoc."
                )
            df_tho = pd.read_csv(
                tep_interim,
                encoding="utf-8",
                dtype={"Accident_Index": str, "Vehicle_Type": str},
            )
            self._so_dong_tho = int(len(df_tho))

        so_vao = int(len(df_tho))
        self._logger.info("Bat dau giai doan lam-sach | dong_vao=%d", so_vao)

        bo_ls = BoLamSachDuLieu(self._cau_hinh)
        df_sach = bo_ls.thuc_hien(df_tho)
        tk_ls = bo_ls.thong_ke_gan_nhat
        so_ra = int(len(df_sach))
        so_loai = so_vao - so_ra

        self._so_dong_tho = so_vao
        self._so_dong_sach = so_ra
        self._thong_ke_lam_sach = tk_ls

        tep_sach = self._cau_hinh.duong_dan("tep_da_lam_sach")
        tep_sach.parent.mkdir(parents=True, exist_ok=True)
        df_sach.to_csv(tep_sach, index=False, encoding="utf-8")
        self._luu_thong_ke_tam()

        self._logger.info(
            "Xong lam-sach | dong_vao=%d, dong_ra=%d, dong_bi_loai=%d "
            "(ly do: %d trung khoa composite va %d thieu/sai cot cot loi "
            "Date/Time/Accident_Severity) | thong_ke=%s -> %s",
            so_vao,
            so_ra,
            so_loai,
            tk_ls["ban_ghi_trung"],
            max(0, so_loai - tk_ls["ban_ghi_trung"]),
            tk_ls,
            tep_sach.as_posix(),
        )
        print("[xong] lam-sach")
        return df_sach

    def _tai_bang_sach(self, df_sach: pd.DataFrame | None) -> pd.DataFrame:
        """Tai du lieu sach tu bo nho hoac tu data/processed/."""
        if df_sach is not None:
            return df_sach
        tep_sach = self._cau_hinh.duong_dan("tep_da_lam_sach")
        if not tep_sach.exists():
            raise LoiDuLieuError(
                f"Chua co du lieu sach '{tep_sach}'. "
                "Hay chay giai doan 'lam-sach' truoc."
            )
        return pd.read_csv(
            tep_sach,
            encoding="utf-8",
            dtype={"Accident_Index": str, "Vehicle_Type": str},
        )

    def chay_phan_tich(
        self, df_sach: pd.DataFrame | None = None
    ) -> tuple[BoPhanTichTaiNan, dict[str, object]]:
        """Giai doan 3: Tong hop 5 bang CSV va tinh chi so tra loi cau hoi.

        Tham so:
            df_sach: bang du lieu sach (neu None se doc tu data/processed/).

        Tra ve:
            Cap (BoPhanTichTaiNan, dict ket_qua tra loi cau hoi).

        Ngoai le:
            LoiDuLieuError: khi chua co du lieu sach hoac bang rong.
        """
        bang = self._tai_bang_sach(df_sach)
        self._logger.info(
            "Bat dau giai doan phan-tich | dong_vao=%d", len(bang)
        )
        bo_pt = BoPhanTichTaiNan(bang, self._cau_hinh)
        thu_muc_bang = self._cau_hinh.duong_dan("thu_muc_bang")
        self._cac_tep_bang = bo_pt.luu_bang_csv(thu_muc_bang)
        ket_qua = bo_pt.tra_loi_cau_hoi()

        self._logger.info(
            "Xong phan-tich | vu_duy_nhat=%d, luot_xe=%d, da_xuat=%d bang CSV | "
            "to_hop_cao_nhat=%s (%.2f%%)",
            bo_pt.so_vu_duy_nhat,
            bo_pt.so_luot_phuong_tien,
            len(self._cac_tep_bang),
            ket_qua["to_hop_cao_nhat"],
            ket_qua["ty_le_vu_nghiem_trong_to_hop_cao_nhat_pct"],
        )
        print("[xong] phan-tich")
        return bo_pt, ket_qua

    def _ghi_tom_tat_json(
        self,
        ket_qua: dict[str, object],
        thoi_gian_giay: float,
    ) -> Path:
        """Ghi ket_qua/tom_tat.json (UTF-8) dung 13 khoa cap ngoai Muc 5.4."""
        du_an = self._cau_hinh.muc("du_an")
        dd_vu = self._cau_hinh.duong_dan("du_lieu_tai_nan").as_posix()
        dd_xe = self._cau_hinh.duong_dan("du_lieu_phuong_tien").as_posix()
        thu_muc_bang = self._cau_hinh.duong_dan("thu_muc_bang")

        if not self._cac_tep_bang:
            self._cac_tep_bang = [
                thu_muc_bang / f"{ten}.csv"
                for ten in BoPhanTichTaiNan.TEN_CAC_BANG_CHUAN
            ]

        tom_tat = {
            "nhom": str(du_an.get("nhom", "19")),
            "thanh_vien": list(du_an.get("thanh_vien", [])),
            "cau_hoi": str(du_an.get("cau_hoi", "")),
            "nguon_du_lieu": [
                {
                    "ten": "UK Road Safety Accidents (2005-2017)",
                    "loai": "csv",
                    "duong_dan": dd_vu,
                },
                {
                    "ten": "UK Road Safety Vehicles (2004-2016)",
                    "loai": "csv",
                    "duong_dan": dd_xe,
                },
            ],
            "so_dong_tho": int(self._so_dong_tho),
            "so_dong_sach": int(self._so_dong_sach),
            "thong_ke_lam_sach": dict(self._thong_ke_lam_sach),
            "ket_qua": ket_qua,
            "hinh": [p.as_posix() for p in self._cac_tep_hinh],
            "bang": [p.as_posix() for p in self._cac_tep_bang],
            "seed": int(self._cau_hinh.seed),
            "phien_ban_python": platform.python_version(),
            "thoi_gian_chay_giay": round(float(thoi_gian_giay), 2),
        }

        tep_json = self._cau_hinh.duong_dan("tep_tom_tat")
        tep_json.parent.mkdir(parents=True, exist_ok=True)
        tep_json.write_text(
            json.dumps(tom_tat, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return tep_json

    def chay_bieu_do(
        self,
        bo_pt: BoPhanTichTaiNan | None = None,
        ket_qua: dict[str, object] | None = None,
        moc_bat_dau: float | None = None,
    ) -> list[Path]:
        """Giai doan 4: Ve 5 bieu do PNG >= 150 dpi va xuat ket_qua/tom_tat.json.

        Tham so:
            bo_pt: BoPhanTichTaiNan da khoi tao (neu None se doc data/processed/).
            ket_qua: tu dien ket qua (neu None se tinh lai tu bo_pt).
            moc_bat_dau: thoi diem perf_counter de tinh tong thoi gian chay.

        Tra ve:
            Danh sach 5 Path cua cac tep PNG da luu.

        Ngoai le:
            LoiDuLieuError: khi chua co du lieu sach.
        """
        t0 = moc_bat_dau if moc_bat_dau is not None else time.perf_counter()
        if bo_pt is None:
            bang = self._tai_bang_sach(None)
            bo_pt = BoPhanTichTaiNan(bang, self._cau_hinh)
            self._doc_thong_ke_tam()
            if self._so_dong_sach == 0:
                self._so_dong_sach = int(len(bang))
        if ket_qua is None:
            ket_qua = bo_pt.tra_loi_cau_hoi()

        thu_muc_hinh = self._cau_hinh.duong_dan("thu_muc_hinh")
        self._logger.info(
            "Bat dau giai doan bieu-do -> %s", thu_muc_hinh.as_posix()
        )
        bo_ve = BoVeBieuDo(bo_pt, self._cau_hinh)
        self._cac_tep_hinh = bo_ve.ve_tat_ca(thu_muc_hinh)
        thoi_gian = time.perf_counter() - t0
        tep_json = self._ghi_tom_tat_json(ket_qua, thoi_gian)

        self._logger.info(
            "Xong bieu-do | da_xuat=%d hinh PNG | tom_tat=%s | "
            "thoi_gian=%.2fs",
            len(self._cac_tep_hinh),
            tep_json.as_posix(),
            thoi_gian,
        )
        print("[xong] bieu-do")
        return self._cac_tep_hinh

    def chay(self, giai_doan: str) -> None:
        """Thuc thi giai doan duoc yeu cau theo thu tu mot chieu.

        Tham so:
            giai_doan: mot trong ('nap', 'lam-sach', 'phan-tich',
                'bieu-do', 'tat-ca').

        Tra ve:
            Khong co.

        Ngoai le:
            LoiDuAnError: khi giai doan khong hop le hoac du lieu loi.
        """
        random.seed(self._cau_hinh.seed)
        np.random.seed(self._cau_hinh.seed)
        t0 = time.perf_counter()

        if giai_doan == "nap":
            self.chay_nap()
        elif giai_doan == "lam-sach":
            self.chay_lam_sach()
        elif giai_doan == "phan-tich":
            self.chay_phan_tich()
        elif giai_doan == "bieu-do":
            self.chay_bieu_do(moc_bat_dau=t0)
        elif giai_doan == "tat-ca":
            df_tho = self.chay_nap()
            df_sach = self.chay_lam_sach(df_tho)
            bo_pt, kq = self.chay_phan_tich(df_sach)
            self.chay_bieu_do(bo_pt=bo_pt, ket_qua=kq, moc_bat_dau=t0)
            print("[xong] tat-ca")
        else:
            raise LoiDuAnError(f"Giai doan khong hop le: {giai_doan}")


def chay_chuong_trinh(giai_doan: str, duong_dan_cau_hinh: str) -> int:
    """Dieu phoi thuc thi giai doan va bat moi ngoai le sach se.

    Tham so:
        giai_doan: ten giai doan (nap, lam-sach, phan-tich, bieu-do, tat-ca).
        duong_dan_cau_hinh: duong dan toi tep cau_hinh.yaml.

    Tra ve:
        Ma thoat: 0 neu thanh cong, 1 neu gap loi.

    Ngoai le:
        Khong de ngoai le tran ra ngoai duoi dang truy vet.
    """
    logger: logging.Logger | None = None
    try:
        cfg = CauHinhDuAn.tu_tep_yaml(duong_dan_cau_hinh)
        tep_log = cfg.duong_dan("tep_nhat_ky")
        logger = thiet_lap_nhat_ky(tep_log)
        logger.info(
            "Khoi dong chuong trinh | giai_doan=%s | cau_hinh=%s | seed=%d",
            giai_doan,
            duong_dan_cau_hinh,
            cfg.seed,
        )
        dieu_phoi = DieuPhoiTuyen(cfg, logger)
        dieu_phoi.chay(giai_doan)
        return 0
    except LoiDuAnError as loi:
        if logger is not None:
            logger.error("Loi du an: %s", loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1
    except FileNotFoundError as loi:
        if logger is not None:
            logger.error("Khong tim thay tep: %s", loi.filename)
        print(f"[loi] Khong tim thay tep: {loi.filename}", file=sys.stderr)
        return 1
    except Exception as loi:
        if logger is not None:
            logger.error("Loi khong mong doi: %s", loi)
        print(f"[loi] Loi he thong: {loi}", file=sys.stderr)
        return 1
    finally:
        if logger is not None:
            dong_nhat_ky(logger)


def main() -> None:
    """Diem vao chinh khi chay truc tiep tep chay.py."""
    parser = tao_bo_phan_tich_tham_so()
    args = parser.parse_args()
    ma_thoat = chay_chuong_trinh(args.giai_doan, args.cau_hinh)
    sys.exit(ma_thoat)


if __name__ == "__main__":
    main()
