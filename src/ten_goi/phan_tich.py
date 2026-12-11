"""Các lớp và hàm phân tích, tổng hợp dữ liệu."""


import csv
from pathlib import Path

import numpy as np
import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import LoiDuLieuError, ThieuCotError


class BoPhanTichTaiNan:
    """Tong hop mo ta chuan cap vu va tra loi cau hoi to hop tuoi xe - loai duong.

    Tham so:
        df: bang du lieu da lam sach (cap luot phuong tien trong tung vu).
        cau_hinh: doi tuong CauHinhDuAn chua danh sach cot cap vu va cap xe.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiDuLieuError: khi bang du lieu dau vao rong.
        ThieuCotError: khi bang thieu cac cot cot loi de phan tich.
    """

    TEN_CAC_BANG_CHUAN: tuple[str, ...] = (
        "b1_to_hop_tuoi_xe_va_loai_duong",
        "b2_theo_loai_duong_va_khung_gio",
        "b3_theo_nhom_phuong_tien",
        "b4_theo_dieu_kien_moi_truong",
        "b5_xu_huong_theo_nam",
    )

    def __init__(
        self, df: pd.DataFrame, cau_hinh: CauHinhDuAn | None = None
    ) -> None:
        if not isinstance(df, pd.DataFrame) or len(df) == 0:
            raise LoiDuLieuError("Bang du lieu dua vao phan tich bi rong.")

        self._cau_hinh = (
            cau_hinh if cau_hinh is not None else CauHinhDuAn.mac_dinh()
        )
        cot_can = ["Accident_Index", "Number_of_Casualties"]
        thieu = [c for c in cot_can if c not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Bang phan tich thieu cot cot loi: {thieu}"
            )
        if (
            "la_nghiem_trong" not in df.columns
            and "Accident_Severity" not in df.columns
        ):
            raise ThieuCotError(
                "Can co cot 'la_nghiem_trong' hoac 'Accident_Severity'."
            )

        bang = df.copy()
        if "la_nghiem_trong" not in bang.columns:
            muc_ls = self._cau_hinh.muc("lam_sach")
            muc_nt = list(muc_ls.get("muc_nghiem_trong", ["Fatal", "Serious"]))
            bang["la_nghiem_trong"] = np.where(
                bang["Accident_Severity"].isin(muc_nt), 1, 0
            )

        self._df = bang
        self._bang_cap_vu = bang.drop_duplicates(
            subset=["Accident_Index"]
        ).copy()

        muc_pt = self._cau_hinh.muc("phan_tich")
        self._tap_cot_xe = set(muc_pt.get("cot_cap_phuong_tien", []))
        self._co_mau_toi_thieu = int(
            muc_pt.get("co_mau_toi_thieu_to_hop", 30)
        )

    @property
    def so_vu_duy_nhat(self) -> int:
        """Tra ve so luong vu tai nan duy nhat (theo Accident_Index).

        Tham so:
            Khong co.

        Tra ve:
            So nguyen luong vu tai nan khong trung lap.

        Ngoai le:
            Khong co.
        """
        return int(len(self._bang_cap_vu))

    @property
    def so_luot_phuong_tien(self) -> int:
        """Tra ve tong so luot phuong tien tham gia tai nan trong bang.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen tong so dong cap luot phuong tien.

        Ngoai le:
            Khong co.
        """
        return int(len(self._df))

    def __len__(self) -> int:
        """Tra ve so dong ban ghi cap luot phuong tien dang luu giu.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen len(df).

        Ngoai le:
            Khong co.
        """
        return int(len(self._df))

    def __repr__(self) -> str:
        """Tao chuoi bieu dien doi tuong BoPhanTichTaiNan.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta so vu duy nhat va so luot phuong tien.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoPhanTichTaiNan(so_vu_duy_nhat={self.so_vu_duy_nhat}, "
            f"so_luot_phuong_tien={self.so_luot_phuong_tien})"
        )

    def __getitem__(self, ten_bang: str) -> pd.DataFrame:
        """Truy xuat nhanh mot trong nam bang phan tich chuan theo ten khoa.

        Tham so:
            ten_bang: mot trong nam ten trong TEN_CAC_BANG_CHUAN.

        Tra ve:
            DataFrame ket qua tong hop cua bang tuong ung.

        Ngoai le:
            KeyError: khi ten_bang khong nam trong TEN_CAC_BANG_CHUAN.
            ThieuCotError: khi bang du lieu thieu cot can cho bang do.
        """
        if ten_bang == "b1_to_hop_tuoi_xe_va_loai_duong":
            b1 = self.tong_hop(["nhom_tuoi_xe", "nhom_loai_duong"])
            return b1.sort_values(
                by=["ty_le_vu_nghiem_trong_pct", "so_vu_lien_quan"],
                ascending=[False, False],
                kind="stable",
            ).reset_index(drop=True)
        if ten_bang == "b2_theo_loai_duong_va_khung_gio":
            return self.tong_hop(["khung_gio", "nhom_loai_duong"])
        if ten_bang == "b3_theo_nhom_phuong_tien":
            b3 = self.tong_hop(["nhom_phuong_tien"])
            return b3.sort_values(
                by=["ty_le_vu_nghiem_trong_pct", "so_vu_lien_quan"],
                ascending=[False, False],
                kind="stable",
            ).reset_index(drop=True)
        if ten_bang == "b4_theo_dieu_kien_moi_truong":
            b4 = self.tong_hop(["thoi_tiet_chuan"])
            return b4.sort_values(
                by=["ty_le_vu_nghiem_trong_pct", "so_vu"],
                ascending=[False, False],
                kind="stable",
            ).reset_index(drop=True)
        if ten_bang == "b5_xu_huong_theo_nam":
            return self.tong_hop(["Year"])
        raise KeyError(
            f"Khong ho tro bang '{ten_bang}'. Chon trong {self.TEN_CAC_BANG_CHUAN}"
        )

    @staticmethod
    def tinh_ty_le_nghiem_trong_numpy(co_nghiem_trong: np.ndarray) -> float:
        """Tinh ty le phan tram nghiem trong bang vector hoa mang NumPy (Bai 12).

        Tham so:
            co_nghiem_trong: mang NumPy chua co nhi phan 0/1 (co the kem NaN).

        Tra ve:
            Ty le phan tram (0.0..100.0) lam tron 2 chu so; tra 0.0 neu rong.

        Ngoai le:
            Khong co.
        """
        mang = np.asarray(co_nghiem_trong, dtype=float)
        if mang.size == 0:
            return 0.0
        hop_le = mang[mang == mang]
        if hop_le.size == 0:
            return 0.0
        ty_le = float((hop_le >= 1.0).sum() / hop_le.size * 100.0)
        return round(ty_le, 2)

    @staticmethod
    def tom_tat_phan_bo_numpy(mang: np.ndarray) -> dict[str, float]:
        """Tinh thong ke mo ta (mean, median, min, max, std) thuan NumPy Bai 12.

        Tham so:
            mang: mang so NumPy 1 chieu (co the chua NaN hoac rong).

        Tra ve:
            Tu dien cac con so float thuan Python da lam tron 2 chu so.

        Ngoai le:
            Khong co.
        """
        arr = np.asarray(mang, dtype=float)
        hop_le = arr[arr == arr] if arr.size > 0 else arr
        if hop_le.size == 0:
            return {
                "so_luong": 0.0,
                "trung_binh": 0.0,
                "trung_vi": 0.0,
                "nho_nhat": 0.0,
                "lon_nhat": 0.0,
                "do_lech_chuan": 0.0,
            }

        tb = float(hop_le.mean())
        do_lech = float(np.sqrt(((hop_le - tb) ** 2).mean()))

        sap = np.sort(hop_le)
        n = int(sap.size)
        if n % 2 == 1:
            trung_vi = float(sap[n // 2])
        else:
            trung_vi = float((sap[n // 2 - 1] + sap[n // 2]) / 2.0)

        return {
            "so_luong": float(n),
            "trung_binh": round(tb, 2),
            "trung_vi": round(trung_vi, 2),
            "nho_nhat": round(float(hop_le.min()), 2),
            "lon_nhat": round(float(hop_le.max()), 2),
            "do_lech_chuan": round(do_lech, 2),
        }

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop so lieu theo danh sach cot, chuan hoa ty le cap vu.

        Tham so:
            theo: danh sach ten cot dung de gom nhom (khong rong).

        Tra ve:
            DataFrame phang moi dong mot nhom kem ty le vu nghiem trong.

        Ngoai le:
            LoiDuLieuError: khi danh sach `theo` rong hoac khong hop le.
            ThieuCotError: khi bat ky ten cot nao trong `theo` khong ton tai.
        """
        if not isinstance(theo, list) or len(theo) == 0:
            raise LoiDuLieuError(
                "Danh sach cot nhom 'theo' phai la list khac rong."
            )

        thieu = [c for c in theo if c not in self._df.columns]
        if thieu:
            raise ThieuCotError(
                f"Khong tim thay cot nhom trong bang du lieu: {thieu}"
            )

        la_cap_phuong_tien = any(c in self._tap_cot_xe for c in theo)

        if la_cap_phuong_tien:
            vu_theo_nhom = self._df.drop_duplicates(
                subset=["Accident_Index"] + theo
            )
            kq_vu = vu_theo_nhom.groupby(
                theo, dropna=False, as_index=False
            ).agg(
                so_vu_lien_quan=("Accident_Index", "size"),
                so_vu_nghiem_trong=("la_nghiem_trong", "sum"),
            )
            kq_vu["so_vu_nghiem_trong"] = kq_vu["so_vu_nghiem_trong"].astype(
                int
            )
            kq_vu["ty_le_vu_nghiem_trong_pct"] = (
                kq_vu["so_vu_nghiem_trong"]
                / kq_vu["so_vu_lien_quan"]
                * 100.0
            ).round(2)

            nhom_xe = self._df.groupby(theo, dropna=False, as_index=False)
            if (
                "Age_of_Vehicle" in self._df.columns
                and "Age_of_Vehicle" not in theo
            ):
                kq_xe = nhom_xe.agg(
                    so_luot_phuong_tien=("Accident_Index", "size"),
                    tuoi_xe_trung_vi=("Age_of_Vehicle", "median"),
                )
                kq_xe["tuoi_xe_trung_vi"] = kq_xe["tuoi_xe_trung_vi"].round(2)
            else:
                kq_xe = nhom_xe.agg(
                    so_luot_phuong_tien=("Accident_Index", "size"),
                )

            kq = kq_vu.merge(
                kq_xe, on=theo, how="inner", validate="one_to_one"
            )
        else:
            nhom = self._bang_cap_vu.groupby(
                theo, dropna=False, as_index=False
            )
            kq = nhom.agg(
                so_vu=("Accident_Index", "size"),
                tong_thuong_vong=("Number_of_Casualties", "sum"),
                so_vu_nghiem_trong=("la_nghiem_trong", "sum"),
            )
            kq["tong_thuong_vong"] = kq["tong_thuong_vong"].astype(int)
            kq["so_vu_nghiem_trong"] = kq["so_vu_nghiem_trong"].astype(int)
            kq["thuong_vong_tb_moi_vu"] = (
                kq["tong_thuong_vong"] / kq["so_vu"]
            ).round(2)
            kq["ty_le_vu_nghiem_trong_pct"] = (
                kq["so_vu_nghiem_trong"] / kq["so_vu"] * 100.0
            ).round(2)

        return kq.sort_values(by=theo, kind="stable").reset_index(drop=True)

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        """Rut trich bo chi so tra loi truc tiep cau hoi tuoi xe - loai duong.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien cac chi so (int/float/str thuan Python) khop tom_tat.json.

        Ngoai le:
            ThieuCotError: khi bang thieu cot can thiet cho cau hoi phan tich.
        """
        cot_hoi = ["nhom_tuoi_xe", "nhom_loai_duong"]
        thieu = [c for c in cot_hoi if c not in self._df.columns]
        if thieu:
            raise ThieuCotError(
                f"Bang thieu cot dan xuat de tra loi cau hoi: {thieu}"
            )

        pham_vi_nam = "2005-2016"
        if "Year" in self._bang_cap_vu.columns:
            nam_min = int(self._bang_cap_vu["Year"].min())
            nam_max = int(self._bang_cap_vu["Year"].max())
            pham_vi_nam = f"{nam_min}-{nam_max}"

        mang_nt_vu = self._bang_cap_vu["la_nghiem_trong"].to_numpy()
        ty_le_chung = self.tinh_ty_le_nghiem_trong_numpy(mang_nt_vu)
        tong_tv = int(self._bang_cap_vu["Number_of_Casualties"].sum())

        tuoi_tb = 0.0
        tuoi_tv = 0.0
        if "Age_of_Vehicle" in self._df.columns:
            pb_tuoi = self.tom_tat_phan_bo_numpy(
                self._df["Age_of_Vehicle"].to_numpy()
            )
            tuoi_tb = float(pb_tuoi["trung_binh"])
            tuoi_tv = float(pb_tuoi["trung_vi"])

        # Ve 1: So sanh ty le vu nghiem trong giua cac nhom tuoi xe
        b_tuoi = self.tong_hop(["nhom_tuoi_xe"])
        b_tuoi_ro = b_tuoi[b_tuoi["nhom_tuoi_xe"] != "Khong ro"]
        if len(b_tuoi_ro) > 0:
            b_tuoi = b_tuoi_ro
        b_tuoi = b_tuoi.sort_values(
            by=[
                "ty_le_vu_nghiem_trong_pct",
                "so_vu_lien_quan",
                "nhom_tuoi_xe",
            ],
            ascending=[False, False, True],
            kind="stable",
        )
        tuoi_cao = b_tuoi.iloc[0]
        tuoi_thap = b_tuoi.iloc[-1]

        # Ve 2: So sanh ty le vu nghiem trong giua cac loai duong
        b_duong = self.tong_hop(["nhom_loai_duong"])
        b_duong_ro = b_duong[b_duong["nhom_loai_duong"] != "Khong ro"]
        if len(b_duong_ro) > 0:
            b_duong = b_duong_ro
        b_duong = b_duong.sort_values(
            by=["ty_le_vu_nghiem_trong_pct", "so_vu", "nhom_loai_duong"],
            ascending=[False, False, True],
            kind="stable",
        )
        duong_cao = b_duong.iloc[0]
        duong_thap = b_duong.iloc[-1]

        # Ve 3: Tim to hop (nhom_tuoi_xe x nhom_loai_duong) co ty le cao nhat
        b_th = self.tong_hop(["nhom_tuoi_xe", "nhom_loai_duong"])
        b_th_ro = b_th[
            (b_th["nhom_tuoi_xe"] != "Khong ro")
            & (b_th["nhom_loai_duong"] != "Khong ro")
        ]
        if len(b_th_ro) > 0:
            b_th = b_th_ro
        b_th_du_mau = b_th[b_th["so_vu_lien_quan"] >= self._co_mau_toi_thieu]
        if len(b_th_du_mau) > 0:
            b_th = b_th_du_mau
        b_th = b_th.sort_values(
            by=[
                "ty_le_vu_nghiem_trong_pct",
                "so_vu_lien_quan",
                "nhom_tuoi_xe",
                "nhom_loai_duong",
            ],
            ascending=[False, False, True, True],
            kind="stable",
        )
        to_hop_top = b_th.iloc[0]
        ten_to_hop = (
            f"{to_hop_top['nhom_tuoi_xe']} | {to_hop_top['nhom_loai_duong']}"
        )

        khung_gio_top = "Khong ro"
        if "khung_gio" in self._df.columns:
            b_kg = self.tong_hop(["khung_gio"]).sort_values(
                by=["ty_le_vu_nghiem_trong_pct", "so_vu", "khung_gio"],
                ascending=[False, False, True],
                kind="stable",
            )
            khung_gio_top = str(b_kg.iloc[0]["khung_gio"])

        thoi_tiet_top = "Khong ro"
        if "thoi_tiet_chuan" in self._df.columns:
            b_tt = self.tong_hop(["thoi_tiet_chuan"])
            b_tt_ro = b_tt[
                ~b_tt["thoi_tiet_chuan"].isin(["Khong ro", "Khac"])
            ]
            if len(b_tt_ro) > 0:
                b_tt = b_tt_ro
            b_tt = b_tt.sort_values(
                by=["ty_le_vu_nghiem_trong_pct", "so_vu", "thoi_tiet_chuan"],
                ascending=[False, False, True],
                kind="stable",
            )
            thoi_tiet_top = str(b_tt.iloc[0]["thoi_tiet_chuan"])

        return {
            "pham_vi_nam_du_lieu_ghep": pham_vi_nam,
            "so_vu_hop_le": int(self.so_vu_duy_nhat),
            "so_luot_phuong_tien_hop_le": int(self.so_luot_phuong_tien),
            "tong_thuong_vong_cap_vu": tong_tv,
            "ty_le_vu_nghiem_trong_chung_pct": float(ty_le_chung),
            "tuoi_xe_trung_binh_nam": tuoi_tb,
            "tuoi_xe_trung_vi_nam": tuoi_tv,
            "nhom_tuoi_xe_cao_nhat": str(tuoi_cao["nhom_tuoi_xe"]),
            "ty_le_vu_nghiem_trong_tuoi_xe_cao_nhat_pct": float(
                tuoi_cao["ty_le_vu_nghiem_trong_pct"]
            ),
            "nhom_tuoi_xe_thap_nhat": str(tuoi_thap["nhom_tuoi_xe"]),
            "ty_le_vu_nghiem_trong_tuoi_xe_thap_nhat_pct": float(
                tuoi_thap["ty_le_vu_nghiem_trong_pct"]
            ),
            "loai_duong_cao_nhat": str(duong_cao["nhom_loai_duong"]),
            "ty_le_vu_nghiem_trong_loai_duong_cao_nhat_pct": float(
                duong_cao["ty_le_vu_nghiem_trong_pct"]
            ),
            "loai_duong_thap_nhat": str(duong_thap["nhom_loai_duong"]),
            "ty_le_vu_nghiem_trong_loai_duong_thap_nhat_pct": float(
                duong_thap["ty_le_vu_nghiem_trong_pct"]
            ),
            "to_hop_cao_nhat": ten_to_hop,
            "so_vu_to_hop_cao_nhat": int(to_hop_top["so_vu_lien_quan"]),
            "ty_le_vu_nghiem_trong_to_hop_cao_nhat_pct": float(
                to_hop_top["ty_le_vu_nghiem_trong_pct"]
            ),
            "khung_gio_nghiem_trong_cao_nhat": khung_gio_top,
            "thoi_tiet_nghiem_trong_cao_nhat": thoi_tiet_top,
        }

    def luu_bang_csv(self, thu_muc_ra: str | Path) -> list[Path]:
        """Xuat 5 bang tong hop chuan ra CSV bang csv.writer (Bai 06 & Lab 05).

        Tham so:
            thu_muc_ra: duong dan thu muc dich (vi du: 'ket_qua/bang').

        Tra ve:
            Danh sach 5 doi tuong Path cua cac tep CSV da ghi.

        Ngoai le:
            ThieuCotError: khi bang thieu cot can de tao 5 bang chuan.
        """
        dich = Path(thu_muc_ra)
        dich.mkdir(parents=True, exist_ok=True)
        ket_qua_tep: list[Path] = []
        for ten in self.TEN_CAC_BANG_CHUAN:
            bang = self[ten]
            duong_dan_tep = dich / f"{ten}.csv"
            with duong_dan_tep.open("w", encoding="utf-8", newline="") as f:
                bo_ghi = csv.writer(f)
                bo_ghi.writerow(bang.columns.tolist())
                cac_cot = [bang[c].tolist() for c in bang.columns]
                for i in range(len(bang)):
                    hang = [
                        ""
                        if (isinstance(cot[i], float) and cot[i] != cot[i])
                        else cot[i]
                        for cot in cac_cot
                    ]
                    bo_ghi.writerow(hang)
            ket_qua_tep.append(duong_dan_tep)
        return ket_qua_tep


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo danh sach cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de gom nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom kem ty le vu nghiem trong.

    Ngoai le:
        LoiDuLieuError: khi bang rong hoac danh sach `theo` rong.
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
    """
    return BoPhanTichTaiNan(df).tong_hop(theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tinh cac chi so tra loi truc tiep cau hoi phan tich cua do an.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien (tu 3 khoa tro len) chua cac con so hoac chuoi ket luan.

    Ngoai le:
        LoiDuLieuError: khi bang du lieu rong.
        ThieuCotError: khi bang thieu cot can thiet de tra loi cau hoi.
    """
    return BoPhanTichTaiNan(df).tra_loi_cau_hoi()
