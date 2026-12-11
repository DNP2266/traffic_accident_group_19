"""Các lớp và hàm làm sạch dữ liệu."""


import numpy as np
import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import LoiDuLieuError, ThieuCotError


def _la_cot_chu(series: pd.Series) -> bool:
    """Kiem tra Series co phai kieu chuoi tren ca pandas 2 va pandas 3."""
    ten_kieu = str(series.dtype)
    return ten_kieu in ("object", "str", "string") or ten_kieu.startswith(
        "str"
    )


class BoLamSachDuLieu:
    """Xu ly bon nhom khuyet tat du lieu bat bien theo tham so CauHinhDuAn.

    Tham so:
        cau_hinh: doi tuong CauHinhDuAn chua nguong va bang anh xa lam sach.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """

    CAC_QUY_TAC: tuple[str, ...] = (
        "khu_ban_ghi_trung",
        "xu_ly_gia_tri_thieu",
        "chuan_hoa_kieu_va_mien_gia_tri",
        "chuan_hoa_danh_muc_va_cot_dan_xuat",
    )

    def __init__(self, cau_hinh: CauHinhDuAn | None = None) -> None:
        self._cau_hinh = (
            cau_hinh if cau_hinh is not None else CauHinhDuAn.mac_dinh()
        )
        self._muc_ls = self._cau_hinh.muc("lam_sach")
        self._thong_ke_gan_nhat: dict[str, int] = {
            "gia_tri_thieu": 0,
            "ban_ghi_trung": 0,
            "kieu_sai": 0,
            "danh_muc_chuan_hoa": 0,
        }

    @property
    def thong_ke_gan_nhat(self) -> dict[str, int]:
        """Tra ve ban sao thong ke bon khoa cua lan lam sach gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            Tu dien 4 khoa nguyen: gia_tri_thieu, ban_ghi_trung, kieu_sai,
            danh_muc_chuan_hoa.

        Ngoai le:
            Khong co.
        """
        return dict(self._thong_ke_gan_nhat)

    @staticmethod
    def la_gia_tri_thieu_an(
        gia_tri: object, danh_sach_an: set[str] | list[str]
    ) -> bool:
        """Kiem tra mot o don le co phai NaN hoac nhan chuoi thieu an khong.

        Tham so:
            gia_tri: gia tri cua o can kiem tra.
            danh_sach_an: tap cac chuoi bieu thi du lieu thieu an.

        Tra ve:
            True neu o la NaN hoac chuoi sau khi strip nam trong danh_sach_an.

        Ngoai le:
            Khong co.
        """
        if gia_tri is None:
            return True
        if isinstance(gia_tri, float) and gia_tri != gia_tri:
            return True
        if isinstance(gia_tri, str):
            tap = (
                danh_sach_an
                if isinstance(danh_sach_an, set)
                else set(danh_sach_an)
            )
            return gia_tri.strip() in tap
        return False

    def __len__(self) -> int:
        """Tra ve so buoc quy tac lam sach dang duoc kich hoat trong bo xu ly.

        Tham so:
            Khong co.

        Tra ve:
            So nguyen luong quy tac lam sach (4 nhom khuyet tat).

        Ngoai le:
            Khong co.
        """
        return len(self.CAC_QUY_TAC)

    def __eq__(self, khac: object) -> bool:
        """So sanh hai BoLamSachDuLieu theo bo quy tac trong cau hinh.

        Tham so:
            khac: doi tuong can doi chieu.

        Tra ve:
            True neu cung lop va cung toan bo tham so muc lam_sach.

        Ngoai le:
            Khong co.
        """
        if not isinstance(khac, BoLamSachDuLieu):
            return NotImplemented
        return self._muc_ls == khac._muc_ls

    def __repr__(self) -> str:
        """Tao chuoi bieu dien doi tuong BoLamSachDuLieu.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta so quy tac va cau hinh dang su dung.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoLamSachDuLieu(so_quy_tac={len(self)}, "
            f"cau_hinh={self._cau_hinh!r})"
        )

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra ba ca bien bat buoc: bang rong, thieu cot, cot toan thieu.

        Tham so:
            df: bang du lieu dau vao can kiem tra truoc khi lam sach.

        Tra ve:
            Khong co.

        Ngoai le:
            LoiDuLieuError: khi bang rong hoac co cot bat buoc toan gia tri thieu.
            ThieuCotError: khi thieu bat ky cot nao trong danh sach cot_bat_buoc.
        """
        if not isinstance(df, pd.DataFrame) or len(df) == 0:
            raise LoiDuLieuError("Bang du lieu dau vao rong (0 dong).")

        cot_bat_buoc = list(self._muc_ls.get("cot_bat_buoc", []))
        thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Bang du lieu thieu cot bat buoc cho khau lam sach: {thieu}"
            )

        tap_an = set(self._muc_ls.get("nhan_thieu", []))
        for cot in cot_bat_buoc:
            s = df[cot]
            if _la_cot_chu(s):
                hople = s.notna() & (~s.astype(str).str.strip().isin(tap_an))
            else:
                hople = s.notna()
            if int(hople.sum()) == 0:
                raise LoiDuLieuError(
                    f"Cot bat buoc '{cot}' chua toan gia tri thieu."
                )

    def _khu_trung(self, bang: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        """Loai cac dong trung lap theo khoa composite trong cau hinh."""
        khoa_trung = list(
            self._muc_ls.get(
                "khoa_khu_trung", ["Accident_Index", "Vehicle_Reference"]
            )
        )
        so_truoc = len(bang)
        kq = bang.drop_duplicates(subset=khoa_trung).copy()
        return kq, int(so_truoc - len(kq))

    def _xu_ly_gia_tri_thieu(
        self, bang: pd.DataFrame
    ) -> tuple[pd.DataFrame, int, int]:
        """Cat khoang trang, doi nhan thieu an thanh NaN va dem o thieu."""
        tap_an = set(self._muc_ls.get("nhan_thieu", []))
        dem_thieu = int(bang.isna().sum().sum())
        dem_cat_chuoi = 0
        for cot in bang.columns:
            if _la_cot_chu(bang[cot]):
                co_gt = bang[cot].notna()
                chuoi_goc = bang.loc[co_gt, cot].astype(str)
                chuoi_sach = chuoi_goc.str.strip()
                dem_cat_chuoi += int((chuoi_goc != chuoi_sach).sum())
                la_an = chuoi_sach.isin(tap_an)
                dem_thieu += int(la_an.sum())
                bang.loc[co_gt, cot] = chuoi_sach
                idx_an = chuoi_sach.index[la_an]
                if len(idx_an) > 0:
                    bang.loc[idx_an, cot] = np.nan
        return bang, dem_thieu, dem_cat_chuoi

    def _chuan_hoa_kieu_va_bat_thuong(
        self, bang: pd.DataFrame
    ) -> tuple[pd.DataFrame, int]:
        """Kiem tra Date/Time, ep kieu so va loai gia tri ngoai mien hop le."""
        dem_kieu_sai = 0

        # Kiem tra dinh dang Date (YYYY-MM-DD)
        ngay_hop_le = pd.to_datetime(
            bang["Date"], format="%Y-%m-%d", errors="coerce"
        )
        sai_ngay = bang["Date"].notna() & ngay_hop_le.isna()
        dem_kieu_sai += int(sai_ngay.sum())
        if int(sai_ngay.sum()) > 0:
            bang.loc[sai_ngay, "Date"] = np.nan

        # Tach 2 ky tu gio tu cot Time (HH:MM) va kiem mien 0..23
        gio_chu = bang["Time"].astype(str).str[:2]
        la_so_gio = bang["Time"].notna() & gio_chu.str.isdigit()
        gio_tam = pd.Series(np.nan, index=bang.index, dtype="float64")
        gio_tam.loc[la_so_gio] = gio_chu.loc[la_so_gio].astype(float)
        gio_ngoai_mien = gio_tam.notna() & (~gio_tam.between(0, 23))
        gio_khong_doc_duoc = bang["Time"].notna() & (~la_so_gio)
        dem_kieu_sai += int(gio_ngoai_mien.sum() + gio_khong_doc_duoc.sum())
        bang.loc[gio_ngoai_mien | gio_khong_doc_duoc, "Time"] = np.nan

        if "Speed_limit" in bang.columns:
            co_td = bang["Speed_limit"].notna()
            td_so = pd.to_numeric(bang["Speed_limit"], errors="coerce")
            ep_loi = co_td & td_so.isna()
            toc_do_chuan = list(
                self._muc_ls.get("toc_do_hop_le", [20, 30, 40, 50, 60, 70])
            )
            sai_td = td_so.notna() & (~td_so.isin(toc_do_chuan))
            dem_kieu_sai += int(ep_loi.sum() + sai_td.sum())
            td_so.loc[sai_td] = np.nan
            bang["Speed_limit"] = td_so

        if "Age_of_Vehicle" in bang.columns:
            co_tuoi = bang["Age_of_Vehicle"].notna()
            tuoi_so = pd.to_numeric(bang["Age_of_Vehicle"], errors="coerce")
            ep_loi = co_tuoi & tuoi_so.isna()
            t_min = float(self._muc_ls.get("tuoi_xe_min", 0))
            t_max = float(self._muc_ls.get("tuoi_xe_max", 50))
            sai_tuoi = tuoi_so.notna() & (~tuoi_so.between(t_min, t_max))
            dem_kieu_sai += int(ep_loi.sum() + sai_tuoi.sum())
            tuoi_so.loc[sai_tuoi] = np.nan
            bang["Age_of_Vehicle"] = tuoi_so

        if "Engine_Capacity_.CC." in bang.columns:
            co_cc = bang["Engine_Capacity_.CC."].notna()
            cc_so = pd.to_numeric(
                bang["Engine_Capacity_.CC."], errors="coerce"
            )
            ep_loi = co_cc & cc_so.isna()
            cc_min = float(self._muc_ls.get("dung_tich_min", 49))
            cc_max = float(self._muc_ls.get("dung_tich_max", 20000))
            sai_cc = cc_so.notna() & (~cc_so.between(cc_min, cc_max))
            dem_kieu_sai += int(ep_loi.sum() + sai_cc.sum())
            cc_so.loc[sai_cc] = np.nan
            bang["Engine_Capacity_.CC."] = cc_so

        ma_so_vt = bang["Vehicle_Type"].notna() & (
            bang["Vehicle_Type"].astype(str).str.isdigit()
        )
        dem_kieu_sai += int(ma_so_vt.sum())

        cot_loai = [
            c
            for c in self._muc_ls.get("cot_loai_dong_khi_thieu", [])
            if c in bang.columns
        ]
        bang = bang.dropna(subset=cot_loai).copy()
        if len(bang) == 0:
            raise LoiDuLieuError(
                "Khong con dong hop le nao sau khi loai dong thieu cot cot loi."
            )
        return bang, dem_kieu_sai

    def _chuan_hoa_danh_muc_va_tao_cot(
        self, bang: pd.DataFrame
    ) -> tuple[pd.DataFrame, int]:
        """Chuan hoa danh muc va tao 7 cot dan xuat theo hop dong HD-03."""
        dem_danh_muc = 0

        bang["gio"] = bang["Time"].astype(str).str[:2].astype(int)
        bang["khung_gio"] = pd.cut(
            bang["gio"],
            bins=[-1, 5, 9, 15, 19, 23],
            labels=[
                "Dem (00-05)",
                "Cao diem sang (06-09)",
                "Giua ngay (10-15)",
                "Cao diem chieu (16-19)",
                "Toi (20-23)",
            ],
        ).astype(str)

        muc_nt = list(
            self._muc_ls.get("muc_nghiem_trong", ["Fatal", "Serious"])
        )
        bang["la_nghiem_trong"] = np.where(
            bang["Accident_Severity"].isin(muc_nt), 1, 0
        )

        ax_xe = dict(self._muc_ls.get("anh_xa_loai_xe", {}))
        nhom_xe_tam = bang["Vehicle_Type"].map(ax_xe)
        nhom_xe = pd.Series(
            np.where(nhom_xe_tam.isna(), "Khac", nhom_xe_tam),
            index=bang.index,
        )
        dem_danh_muc += int((nhom_xe != bang["Vehicle_Type"]).sum())
        bang["nhom_phuong_tien"] = nhom_xe

        t_max = float(self._muc_ls.get("tuoi_xe_max", 50))
        if "Age_of_Vehicle" in bang.columns:
            cat_tuoi = pd.cut(
                bang["Age_of_Vehicle"],
                bins=[-0.1, 3, 7, 12, max(t_max, 13.0)],
                labels=["0-3 nam", "4-7 nam", "8-12 nam", "Tren 12 nam"],
            )
            bang["nhom_tuoi_xe"] = np.where(
                cat_tuoi.isna(), "Khong ro", cat_tuoi.astype(str)
            )
        else:
            bang["nhom_tuoi_xe"] = "Khong ro"

        ax_duong = dict(self._muc_ls.get("anh_xa_loai_duong", {}))
        nhom_duong_tam = bang["Road_Type"].map(ax_duong)
        nhom_duong = pd.Series(
            np.where(nhom_duong_tam.isna(), "Khong ro", nhom_duong_tam),
            index=bang.index,
        )
        dem_danh_muc += int(
            (bang["Road_Type"].notna() & (nhom_duong != bang["Road_Type"])).sum()
        )
        bang["nhom_loai_duong"] = nhom_duong

        if "Weather_Conditions" in bang.columns:
            ax_tt = dict(self._muc_ls.get("anh_xa_thoi_tiet", {}))
            tt_tam = bang["Weather_Conditions"].map(ax_tt)
            tt_chuan = pd.Series(
                np.where(tt_tam.isna(), "Khong ro", tt_tam),
                index=bang.index,
            )
            dem_danh_muc += int(
                (
                    bang["Weather_Conditions"].notna()
                    & (tt_chuan != bang["Weather_Conditions"])
                ).sum()
            )
            bang["thoi_tiet_chuan"] = tt_chuan
        else:
            bang["thoi_tiet_chuan"] = "Khong ro"

        if "Urban_or_Rural_Area" in bang.columns:
            bang["Urban_or_Rural_Area"] = np.where(
                bang["Urban_or_Rural_Area"].isin(["Urban", "Rural"]),
                bang["Urban_or_Rural_Area"],
                "Khong ro",
            )

        if "make" in bang.columns:
            co_make = bang["make"].notna()
            make_goc = bang.loc[co_make, "make"].astype(str)
            make_hoa = make_goc.str.upper()
            dem_danh_muc += int((make_goc != make_hoa).sum())
            bang.loc[co_make, "make"] = make_hoa

        return bang.reset_index(drop=True), dem_danh_muc

    def thuc_hien(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chay duong ong lam sach 4 khuyet tat tren ban sao va tao 7 cot moi.

        Tham so:
            df: bang du lieu tho sau khi nap/hop nhat (khong bi sua doi).

        Tra ve:
            Bang DataFrame moi da lam sach va bo sung 7 cot dan xuat HD-03.

        Ngoai le:
            LoiDuLieuError: khi bang rong, cot toan thieu hoac khong con dong nao.
            ThieuCotError: khi bang thieu cot bat buoc.
        """
        self.kiem_tra_dau_vao(df)
        bang = df.copy()

        bang, dem_trung = self._khu_trung(bang)
        bang, dem_thieu, dem_cat = self._xu_ly_gia_tri_thieu(bang)
        bang, dem_kieu_sai = self._chuan_hoa_kieu_va_bat_thuong(bang)
        bang, dem_dm = self._chuan_hoa_danh_muc_va_tao_cot(bang)

        self._thong_ke_gan_nhat = {
            "gia_tri_thieu": int(dem_thieu),
            "ban_ghi_trung": int(dem_trung),
            "kieu_sai": int(dem_kieu_sai),
            "danh_muc_chuan_hoa": int(dem_cat + dem_dm),
        }
        return bang


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang du lieu tho va tra ve bang moi (khong sua df dau vao).

    Tham so:
        df: bang du lieu tho can lam sach.

    Tra ve:
        DataFrame moi da xu ly gia tri thieu, trung lap, kieu sai va danh muc.

    Ngoai le:
        LoiDuLieuError: khi bang rong hoac co cot bat buoc toan gia tri thieu.
        ThieuCotError: khi bang thieu cot bat buoc.
    """
    return BoLamSachDuLieu().thuc_hien(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame, sau: pd.DataFrame
) -> dict[str, int]:
    """Thong ke so o/so dong da xu ly giua truoc va sau khi lam sach.

    Tham so:
        truoc: bang du lieu truoc khi lam sach.
        sau: bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom dung 4 khoa: 'gia_tri_thieu', 'ban_ghi_trung',
        'kieu_sai', 'danh_muc_chuan_hoa'.

    Ngoai le:
        LoiDuLieuError: khi bang truoc hoac bang sau rong.
        ThieuCotError: khi bang truoc thieu cot bat buoc.
    """
    if not isinstance(sau, pd.DataFrame) or len(sau) == 0:
        raise LoiDuLieuError("Bang du lieu 'sau' khong hop le hoac rong.")
    bo = BoLamSachDuLieu()
    bo.thuc_hien(truoc)
    return bo.thong_ke_gan_nhat
