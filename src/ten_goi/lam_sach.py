
import re
import pandas as pd


class LoiLamSach(Exception):
    """Ngoai le trong qua trinh lam sach du lieu."""


class XuLyGiaTriThieu:
    """Chuan hoa cac cach bieu dien gia tri thieu."""

    GIA_TRI_THIEU = ["", "NA", "N/A", "NULL", "None"]

    def xu_ly(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        df = df.copy()
        so_luong = 0

        for cot in df.select_dtypes(include="object").columns:
            gia_tri = df[cot].astype("string").str.strip()

            mask = gia_tri.isin(self.GIA_TRI_THIEU)
            so_luong += int(mask.sum())

            df.loc[mask, cot] = pd.NA

        return df, so_luong


class XuLyBanGhiTrung:
    """Loai bo cac ban ghi trung lap."""

    def xu_ly(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        so_luong = int(df.duplicated().sum())

        df = df.drop_duplicates().copy()

        return df, so_luong


class XuLyKieuDuLieu:
    """Chuyen doi cac cot co kieu du lieu sai."""

    COT_SO = (
        "age_of_vehicle",
        "speed_limit",
        "longitude",
        "latitude",
        "engine_capacity",
        "number_of_vehicles",
        "number_of_casualties",
        "year",
    )

    @staticmethod
    def la_cot_so(cot: str) -> bool:
        ten_cot = cot.lower()
        return any(
            tu in ten_cot for tu in XuLyKieuDuLieu.COT_SO
        )

    @staticmethod
    def la_cot_ngay(cot: str) -> bool:
        ten_cot = cot.lower()
        return "date" in ten_cot or "time" in ten_cot

    def xu_ly(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        df = df.copy()
        so_luong = 0

        for cot in df.columns:

            if df[cot].dtype != "object":
                continue

            if self.la_cot_so(cot):
                gia_tri = pd.to_numeric(
                    df[cot], errors="coerce"
                )

            elif self.la_cot_ngay(cot):
                gia_tri = pd.to_datetime(
                    df[cot], errors="coerce"
                )

            else:
                continue

            hop_le = df[cot].notna() & gia_tri.notna()
            so_luong += int(hop_le.sum())

            df[cot] = gia_tri

        return df, so_luong


class ChuanHoaDanhMuc:
    """Chuan hoa khoang trang trong cac cot phan loai."""

    @staticmethod
    def chuan_hoa(gia_tri):
        if isinstance(gia_tri, str):
            gia_tri = gia_tri.replace("\xa0", " ")
            gia_tri = re.sub(r"\s+", " ", gia_tri)
            return gia_tri.strip()

        return gia_tri

    def xu_ly(self, df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
        df = df.copy()
        so_luong = 0

        for cot in df.select_dtypes(include="object").columns:
            truoc = df[cot]
            sau = truoc.map(self.chuan_hoa)

            so_luong += int((truoc != sau).sum())

            df[cot] = sau

        return df, so_luong


class BoLamSach:
    """Dieu phoi cac cong doan lam sach du lieu."""

    def __init__(
        self,
        xu_ly_thieu: XuLyGiaTriThieu,
        xu_ly_trung: XuLyBanGhiTrung,
        xu_ly_kieu: XuLyKieuDuLieu,
        chuan_hoa: ChuanHoaDanhMuc
    ):
        self.xu_ly_thieu = xu_ly_thieu
        self.xu_ly_trung = xu_ly_trung
        self.xu_ly_kieu = xu_ly_kieu
        self.chuan_hoa = chuan_hoa

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(df, pd.DataFrame):
            raise LoiLamSach("Du lieu dau vao phai la DataFrame.")

        df = df.copy()

        df, _ = self.xu_ly_thieu.xu_ly(df)
        df, _ = self.xu_ly_trung.xu_ly(df)
        df, _ = self.xu_ly_kieu.xu_ly(df)
        df, _ = self.chuan_hoa.xu_ly(df)

        return df


class ThongKeLamSach:
    """Thong ke cac thay doi trong qua trinh lam sach."""

    def tinh(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame
    ) -> dict[str, int]:

        if not isinstance(truoc, pd.DataFrame) or not isinstance(sau, pd.DataFrame):
            raise LoiLamSach("Hai doi tuong phai la DataFrame.")

        thieu = XuLyGiaTriThieu()
        kieu = XuLyKieuDuLieu()
        danh_muc = ChuanHoaDanhMuc()

        so_thieu = 0
        so_kieu = 0
        so_danh_muc = 0

        # Dem cac gia tri thieu dang duoc bieu dien bang chuoi
        for cot in truoc.select_dtypes(include="object").columns:
            gia_tri = truoc[cot].astype("string").str.strip()
            so_thieu += int(gia_tri.isin(thieu.GIA_TRI_THIEU).sum())

        # Dem cac gia tri duoc chuyen doi kieu
        for cot in truoc.columns:
            if cot not in sau.columns:
                continue

            if kieu.la_cot_so(cot) or kieu.la_cot_ngay(cot):
                if truoc[cot].dtype == "object":
                    so_kieu += int(
                        truoc[cot].notna().sum()
                    )

        # Dem cac gia tri danh muc duoc chuan hoa
        for cot in truoc.select_dtypes(include="object").columns:
            if cot not in sau.columns:
                continue

            if kieu.la_cot_so(cot) or kieu.la_cot_ngay(cot):
                continue

            gia_tri = truoc[cot]
            gia_tri_sach = gia_tri.map(
                danh_muc.chuan_hoa
            )

            so_danh_muc += int(
                (gia_tri != gia_tri_sach).sum()
            )

        return {
            "gia_tri_thieu": so_thieu,
            "ban_ghi_trung": int(truoc.duplicated().sum()),
            "kieu_sai": so_kieu,
            "danh_muc_chuan_hoa": so_danh_muc
        }


# Giao dien cong khai bat buoc

def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach DataFrame va tra ve du lieu moi."""

    bo_lam_sach = BoLamSach(
        XuLyGiaTriThieu(),
        XuLyBanGhiTrung(),
        XuLyKieuDuLieu(),
        ChuanHoaDanhMuc()
    )

    return bo_lam_sach.xu_ly(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame,
    sau: pd.DataFrame
) -> dict[str, int]:
    """Thong ke cac khuyet tat duoc xu ly."""

    return ThongKeLamSach().tinh(truoc, sau)
