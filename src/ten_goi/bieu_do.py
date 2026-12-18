"""Mo-dun tinh bang tong hop va ve bieu do."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd

from .lop_co_so import (
    DuLieuRongError,
    GiaTriThieuToanBoError,
    LoiDuAnError,
    ThieuCotError,
)


COT_BAT_BUOC: tuple[str, ...] = (
    "Accident_Index",
    "Accident_Severity",
    "Road_Type",
    "Age_of_Vehicle",
    "Vehicle_Type",
    "Weather_Conditions",
    "Time",
    "Year",
)

TEN_COT_NAM_HOP_LE: tuple[str, ...] = (
    "Year",
    "Year_tai_nan",
    "Year_phuong_tien",
)

NHAN_THIEU_AN: set[str] = {
    "",
    "-1",
    "unknown",
    "not known",
    "data missing or out of range",
    "unallocated",
    "na",
    "n/a",
    "null",
    "none",
}

THU_TU_TUOI_XE: tuple[str, ...] = (
    "0-3 nam",
    "4-7 nam",
    "8-11 nam",
    "12-15 nam",
    "Tren 15 nam",
)

NHAN_TUOI_XE_HIENTHI: dict[str, str] = {
    "0-3 nam": "0–3 năm",
    "4-7 nam": "4–7 năm",
    "8-11 nam": "8–11 năm",
    "12-15 nam": "12–15 năm",
    "Tren 15 nam": "Trên 15 năm",
}

BANG_LOAI_DUONG: dict[str, str] = {
    "single carriageway": "Đường 1 làn/chiều",
    "dual carriageway": "Đường đôi",
    "roundabout": "Vòng xuyến",
    "one way street": "Đường 1 chiều",
    "slip road": "Đường dẫn",
}

THU_TU_LOAI_DUONG: tuple[str, ...] = (
    "Đường 1 làn/chiều",
    "Đường đôi",
    "Vòng xuyến",
    "Đường 1 chiều",
    "Đường dẫn",
)

THU_TU_KHUNG_GIO: tuple[str, ...] = (
    "Đêm (00–05h)",
    "Sáng (06–11h)",
    "Chiều (12–17h)",
    "Tối (18–23h)",
)


class BangSoLieuBieuDo:
    """Kiem tra du lieu dau vao va tinh nam bang tong hop phuc vu ve bieu do."""

    def __init__(self, df: pd.DataFrame) -> None:
        """Khoi tao bo chuan bi so lieu bieu do tu bang du lieu tai nan.

        Tham so:
            df: Bang du lieu tai nan da ghep thong tin phuong tien.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuAnError: Khi dau vao khong phai pandas DataFrame.
            DuLieuRongError: Khi bang dau vao rong (0 dong).
            ThieuCotError: Khi bang thieu it nhat mot cot trong COT_BAT_BUOC.
            GiaTriThieuToanBoError: Khi mot cot bat buoc toan gia tri thieu.
        """
        if not isinstance(df, pd.DataFrame):
            raise LoiDuAnError("Du lieu dau vao phai la pandas DataFrame.")
        if df.empty:
            raise DuLieuRongError("Bang du lieu rong, khong the ve bieu do.")

        cot_nam = self.tim_cot_nam(df)
        cot_can_kiem = [
            cot_nam if (cot == "Year" and cot_nam is not None) else cot
            for cot in COT_BAT_BUOC
        ]

        cot_thieu = [cot for cot in cot_can_kiem if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Thieu cot bat buoc cho bieu do: {', '.join(cot_thieu)}."
            )

        for cot in cot_can_kiem:
            if df[cot].isna().all():
                raise GiaTriThieuToanBoError(
                    f"Cot '{cot}' toan gia tri thieu, khong the ve bieu do."
                )

        self._cot_nam = cot_nam if cot_nam is not None else "Year"
        self._df = self._chuan_bi_bang(df)
        self._df_cap_vu = self._df.drop_duplicates(
            subset=["Accident_Index"]
        ).copy()

    @staticmethod
    def tim_cot_nam(df: pd.DataFrame) -> str | None:
        """Tim ten cot nam hop le trong bang du lieu sau khi ghep nguon.

        Tham so:
            df: Bang du lieu tai nan da ghep thong tin phuong tien.

        Tra ve:
            Ten cot nam dau tien tim thay trong TEN_COT_NAM_HOP_LE, hoac None.

        Ngoai le:
            Khong phat sinh ngoai le nghiep vu.
        """
        for ten_cot in TEN_COT_NAM_HOP_LE:
            if ten_cot in df.columns:
                return ten_cot
        return None

    @staticmethod
    def trich_gio(cot_thoi_gian: pd.Series) -> pd.Series:
        """Trich xuat gia tri gio (0..23) tu cot Time (chuoi, dt.time, datetime).

        Tham so:
            cot_thoi_gian: Cot Time dang 'HH:MM', 'HH:MM:SS', dt.time hoac datetime.

        Tra ve:
            Series so thuc chua gio trong ngay (0..23), o loi la NaN.

        Ngoai le:
            Khong phat sinh ngoai le nghiep vu.
        """
        try:
            return cot_thoi_gian.dt.hour
        except AttributeError:
            chuoi = cot_thoi_gian.astype(str).str.strip()
            gio_phut = chuoi.str.extract(r"^(\d{1,2}:\d{2})(:\d{2})?$")[0]
            thoi_gian = pd.to_datetime(
                gio_phut, format="%H:%M", errors="coerce"
            )
            return thoi_gian.dt.hour

    @staticmethod
    def gom_nhom_phuong_tien(nhan: object) -> str | float:
        """Gom nhan Vehicle_Type goc ve bay nhom phuong tien tieu chuan.

        Tham so:
            nhan: Gia tri goc trong cot Vehicle_Type.

        Tra ve:
            Ten nhom phuong tien tieng Viet, hoac np.nan neu la gia tri thieu.

        Ngoai le:
            Khong phat sinh ngoai le nghiep vu.
        """
        if pd.isna(nhan):
            return np.nan
        chu = str(nhan).strip().lower()
        if chu in NHAN_THIEU_AN:
            return np.nan
        if "motorcycle" in chu or "scooter" in chu or chu in {"109", "106", "108"}:
            return "Xe máy"
        if "pedal cycle" in chu or "bicycle" in chu:
            return "Xe đạp"
        if "bus" in chu or "coach" in chu or "minibus" in chu:
            return "Xe buýt / Khách"
        if "goods 7.5" in chu or "goods over 3.5" in chu or "hgv" in chu:
            return "Xe tải nặng (HGV)"
        if "van" in chu or "goods" in chu:
            return "Xe tải nhỏ / Van"
        if "car" in chu or "taxi" in chu:
            return "Ô tô con / Taxi"
        return "Phương tiện khác"

    @staticmethod
    def chuan_hoa_thoi_tiet(nhan: object) -> str | float:
        """Gom nhan Weather_Conditions goc ve cac nhom dieu kien thoi tiet chinh.

        Tham so:
            nhan: Gia tri goc trong cot Weather_Conditions.

        Tra ve:
            Ten nhom thoi tiet tieng Viet, hoac np.nan neu khong ro.

        Ngoai le:
            Khong phat sinh ngoai le nghiep vu.
        """
        if pd.isna(nhan):
            return np.nan
        chu = str(nhan).strip().lower()
        if chu in NHAN_THIEU_AN:
            return np.nan
        if "fine" in chu:
            return "Quang đãng"
        if "rain" in chu:
            return "Mưa"
        if "snow" in chu:
            return "Tuyết"
        if "fog" in chu or "mist" in chu:
            return "Sương mù"
        return "Thời tiết khác"

    def _chuan_bi_bang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tao ban sao sach co cac cot dan xuat dung cho nam bieu do."""
        ban_sao = df.copy()

        muc_do = ban_sao["Accident_Severity"].astype(str).str.strip().str.lower()
        ban_sao["la_nghiem_trong"] = np.where(
            muc_do.isin(["fatal", "serious"]),
            1.0,
            np.where(muc_do == "slight", 0.0, np.nan),
        )

        tuoi = pd.to_numeric(ban_sao["Age_of_Vehicle"], errors="coerce")
        tuoi = tuoi.where((tuoi >= 0) & (tuoi <= 50))
        ban_sao["nhom_tuoi_xe"] = pd.cut(
            tuoi,
            bins=[-0.1, 3, 7, 11, 15, 50],
            labels=list(THU_TU_TUOI_XE),
        ).astype("object")

        duong_thuong = ban_sao["Road_Type"].astype(str).str.strip().str.lower()
        ban_sao["nhom_loai_duong"] = duong_thuong.map(BANG_LOAI_DUONG)

        gio = self.trich_gio(ban_sao["Time"])
        ban_sao["khung_gio"] = pd.cut(
            gio,
            bins=[-1, 5, 11, 17, 23],
            labels=list(THU_TU_KHUNG_GIO),
        ).astype("object")

        ban_sao["nhom_phuong_tien"] = ban_sao["Vehicle_Type"].map(
            self.gom_nhom_phuong_tien
        )
        ban_sao["nhom_thoi_tiet"] = ban_sao["Weather_Conditions"].map(
            self.chuan_hoa_thoi_tiet
        )
        ban_sao["nam_so"] = pd.to_numeric(
            ban_sao[self._cot_nam], errors="coerce"
        )
        return ban_sao

    @property
    def du_lieu_sach(self) -> pd.DataFrame:
        """Tra ve ban sao bang du lieu da bo sung cot dan xuat."""
        return self._df.copy()

    @property
    def so_vu_duy_nhat(self) -> int:
        """Tra ve so vu tai nan duy nhat theo Accident_Index."""
        return int(len(self._df_cap_vu))

    @property
    def ty_le_nghiem_trong_chung(self) -> float:
        """Tra ve ty le vu chet nguoi hoac bi thuong nang (%) o cap vu."""
        hop_le = self._df_cap_vu["la_nghiem_trong"].dropna()
        if hop_le.empty:
            return 0.0
        return float(hop_le.mean() * 100.0)

    @property
    def khoang_nam(self) -> tuple[int, int]:
        """Tra ve cap (nam_nho_nhat, nam_lon_nhat) co trong bang du lieu."""
        nam = self._df_cap_vu["nam_so"].dropna()
        if nam.empty:
            return (0, 0)
        return (int(nam.min()), int(nam.max()))

    def _nguong_mau_toi_thieu(self) -> int:
        """Xac dinh nguong so vu toi thieu tu dong theo quy mo bo du lieu."""
        if self.so_vu_duy_nhat >= 5000:
            return 50
        return 1

    def bang_to_hop_tuoi_va_duong(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Tinh bang xoay ty le nghiem trong (%) va so vu theo tuoi xe x loai duong.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Cap (bang_ty_le_pct, bang_so_vu) dang DataFrame hai chieu.

        Ngoai le:
            DuLieuRongError: Khi khong co dong hop le nao cho to hop tuoi xe va duong.
        """
        cot_can = [
            "Accident_Index",
            "nhom_tuoi_xe",
            "nhom_loai_duong",
            "la_nghiem_trong",
        ]
        hop_le = self._df[cot_can].dropna().drop_duplicates(
            subset=["Accident_Index", "nhom_tuoi_xe", "nhom_loai_duong"]
        )
        if hop_le.empty:
            raise DuLieuRongError(
                "Khong co du lieu hop le cho to hop nhom tuoi xe va loai duong."
            )

        so_vu = hop_le.pivot_table(
            index="nhom_tuoi_xe",
            columns="nhom_loai_duong",
            values="la_nghiem_trong",
            aggfunc="count",
        )
        ty_le = (
            hop_le.pivot_table(
                index="nhom_tuoi_xe",
                columns="nhom_loai_duong",
                values="la_nghiem_trong",
                aggfunc="mean",
            )
            * 100.0
        )

        hang_co = [h for h in THU_TU_TUOI_XE if h in ty_le.index]
        cot_co = [c for c in THU_TU_LOAI_DUONG if c in ty_le.columns]
        so_vu = so_vu.reindex(index=hang_co, columns=cot_co).fillna(0)
        ty_le = ty_le.reindex(index=hang_co, columns=cot_co)

        nguong = self._nguong_mau_toi_thieu()
        ty_le = ty_le.where(so_vu >= nguong)
        return ty_le, so_vu

    def bang_loai_duong_va_khung_gio(self, so_loai_duong: int = 3) -> pd.DataFrame:
        """Tinh bang xoay ty le nghiem trong (%) theo khung gio va top loai duong.

        Tham so:
            so_loai_duong: So loai duong pho bien nhat giu lai de so sanh.

        Tra ve:
            DataFrame voi dong la khung gio va cot la cac loai duong pho bien.

        Ngoai le:
            DuLieuRongError: Khi khong co du lieu hop le cho khung gio va loai duong.
        """
        hop_le = self._df_cap_vu[
            ["khung_gio", "nhom_loai_duong", "la_nghiem_trong"]
        ].dropna()
        if hop_le.empty:
            raise DuLieuRongError(
                "Khong co du lieu hop le cho khung gio va loai duong."
            )

        top_duong = (
            hop_le["nhom_loai_duong"]
            .value_counts()
            .head(so_loai_duong)
            .index.tolist()
        )
        loc = hop_le[hop_le["nhom_loai_duong"].isin(top_duong)]
        bang = (
            loc.pivot_table(
                index="khung_gio",
                columns="nhom_loai_duong",
                values="la_nghiem_trong",
                aggfunc="mean",
            )
            * 100.0
        )
        hang_co = [h for h in THU_TU_KHUNG_GIO if h in bang.index]
        return bang.reindex(index=hang_co, columns=top_duong)

    def bang_nhom_phuong_tien(self) -> pd.DataFrame:
        """Tinh so vu va ty le nghiem trong (%) theo tung nhom phuong tien.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            DataFrame gom cot nhom_phuong_tien, so_vu, ty_le_pct sap giam dan.

        Ngoai le:
            DuLieuRongError: Khi khong co du lieu hop le cho nhom phuong tien.
        """
        hop_le = self._df[
            ["Accident_Index", "nhom_phuong_tien", "la_nghiem_trong"]
        ].dropna().drop_duplicates(
            subset=["Accident_Index", "nhom_phuong_tien"]
        )
        if hop_le.empty:
            raise DuLieuRongError("Khong co du lieu hop le cho nhom phuong tien.")

        bang = (
            hop_le.groupby("nhom_phuong_tien", as_index=False)
            .agg(
                so_vu=("la_nghiem_trong", "count"),
                ty_le_pct=("la_nghiem_trong", lambda s: float(s.mean() * 100.0)),
            )
            .sort_values(
                ["ty_le_pct", "nhom_phuong_tien"],
                ascending=[False, True],
                kind="stable",
            )
            .reset_index(drop=True)
        )
        return bang

    def bang_dieu_kien_moi_truong(self) -> pd.DataFrame:
        """Tinh so vu va ty le nghiem trong (%) theo dieu kien thoi tiet.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            DataFrame gom cot nhom_thoi_tiet, so_vu, ty_le_pct sap giam dan.

        Ngoai le:
            DuLieuRongError: Khi khong co du lieu hop le cho dieu kien thoi tiet.
        """
        hop_le = self._df_cap_vu[
            ["nhom_thoi_tiet", "la_nghiem_trong"]
        ].dropna()
        if hop_le.empty:
            raise DuLieuRongError(
                "Khong co du lieu hop le cho dieu kien thoi tiet."
            )

        bang = (
            hop_le.groupby("nhom_thoi_tiet", as_index=False)
            .agg(
                so_vu=("la_nghiem_trong", "count"),
                ty_le_pct=("la_nghiem_trong", lambda s: float(s.mean() * 100.0)),
            )
            .sort_values(
                ["ty_le_pct", "nhom_thoi_tiet"],
                ascending=[False, True],
                kind="stable",
            )
            .reset_index(drop=True)
        )
        return bang

    def bang_xu_huong_theo_nam(self) -> pd.DataFrame:
        """Tinh tong so vu va ty le nghiem trong (%) theo tung nam (cap vu).

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            DataFrame gom cot nam, so_vu, ty_le_pct sap tang dan theo nam.

        Ngoai le:
            DuLieuRongError: Khi khong co gia tri nam hop le.
        """
        hop_le = self._df_cap_vu[["nam_so", "la_nghiem_trong"]].dropna()
        if hop_le.empty:
            raise DuLieuRongError("Khong co gia tri nam hop le de ve xu huong.")

        bang = (
            hop_le.groupby("nam_so", as_index=False)
            .agg(
                so_vu=("la_nghiem_trong", "count"),
                ty_le_pct=("la_nghiem_trong", lambda s: float(s.mean() * 100.0)),
            )
            .sort_values("nam_so", ascending=True, kind="stable")
            .reset_index(drop=True)
        )
        bang["nam"] = bang["nam_so"].astype(int)
        return bang[["nam", "so_vu", "ty_le_pct"]]

    def __len__(self) -> int:
        """Tra ve tong so dong du lieu dau vao."""
        return int(len(self._df))

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta gon trang thai cua bang so lieu bieu do."""
        return (
            f"BangSoLieuBieuDo(so_dong={len(self._df)}, "
            f"so_vu={self.so_vu_duy_nhat})"
        )


class BoVeBieuDo:
    """Ve va xuat bieu do tu BangSoLieuBieuDo."""

    MAU_CHINH = "#2b5c8f"
    MAU_NOI_BAT = "#c62828"
    MAU_PHU = ("#2b5c8f", "#d97706", "#1f7a6e")
    MAU_NEN_KHUNG = "#f7f6f2"
    MAU_NEN_O = "#ffffff"

    def __init__(
        self,
        bang_so_lieu: BangSoLieuBieuDo,
        thu_muc_ra: str | Path,
        dpi: int = 150,
    ) -> None:
        """Khoi tao bo ve bieu do theo quan he chua voi BangSoLieuBieuDo.

        Tham so:
            bang_so_lieu: Doi tuong BangSoLieuBieuDo da kiem tra va tong hop.
            thu_muc_ra: Duong dan thu muc luu cac tep PNG.
            dpi: Do phan giai anh xuat ra (mac dinh 150 dpi theo Muc 5.7).

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiDuAnError: Khi bang_so_lieu sai kieu hoac dpi nho hon 150.
        """
        if not isinstance(bang_so_lieu, BangSoLieuBieuDo):
            raise LoiDuAnError(
                "BoVeBieuDo can nhan doi tuong BangSoLieuBieuDo hop le."
            )
        if dpi < 150:
            raise LoiDuAnError("Do phan giai dpi phai tu 150 tro len.")

        self._bang = bang_so_lieu
        self._thu_muc_ra = Path(thu_muc_ra)
        self._dpi = int(dpi)
        self._danh_sach_tep: list[Path] = []
        self._cau_hinh_phong()

    @staticmethod
    def _cau_hinh_phong() -> None:
        """Thiet lap phong chu ho tro dau tieng Viet cho matplotlib."""
        plt.rcParams["font.family"] = "DejaVu Sans"
        plt.rcParams["axes.titlesize"] = 11.5
        plt.rcParams["axes.labelsize"] = 10

    @staticmethod
    def dinh_dang_phan_tram(gia_tri: float) -> str:
        """Dinh dang mot so thuc thanh chuoi phan tram mot chu so thap phan.

        Tham so:
            gia_tri: Gia tri ty le phan tram (vi du 15.24).

        Tra ve:
            Chuoi dinh dang dang '15.2%'.

        Ngoai le:
            Khong phat sinh ngoai le nghiep vu.
        """
        return f"{gia_tri:.1f}%"

    @staticmethod
    def dinh_dang_so_vu(gia_tri: float, vi_tri: int) -> str:
        """Dinh dang nhan truc so vu lon thanh dang gon (k) cho FuncFormatter.

        Tham so:
            gia_tri: Gia tri tai vach chia truc.
            vi_tri: Vi tri vach chia do matplotlib truyen vao.

        Tra ve:
            Chuoi nhan ngan gon (vi du '120k' hoac '500').

        Ngoai le:
            Khong phat sinh ngoai le nghiep vu.
        """
        _ = vi_tri
        if gia_tri >= 1000:
            return f"{gia_tri / 1000:.0f}k"
        return f"{gia_tri:.0f}"

    @property
    def thu_muc_ra(self) -> Path:
        """Tra ve duong dan thu muc xuat bieu do."""
        return self._thu_muc_ra

    @property
    def dpi(self) -> int:
        """Tra ve do phan giai dpi dung khi luu anh."""
        return self._dpi

    @property
    def danh_sach_tep_hinh(self) -> list[Path]:
        """Tra ve ban sao danh sach duong dan cac tep PNG da luu."""
        return list(self._danh_sach_tep)

    def _chu_nguon(self) -> str:
        """Tao dong chu ghi nguon du lieu dong theo khoang nam thuc te."""
        nam_dau, nam_cuoi = self._bang.khoang_nam
        if nam_dau > 0 and nam_cuoi >= nam_dau:
            giai_doan = f"{nam_dau}–{nam_cuoi}"
        else:
            giai_doan = "UK"
        return (
            f"Nguồn: UK DfT Road Safety Data ({giai_doan}) | "
            f"Số vụ duy nhất: {self._bang.so_vu_duy_nhat:,} | Nhóm 19"
        )

    def _luu_va_dong(self, fig: plt.Figure, ten_tep: str) -> Path:
        """Luu khung hinh ra tep PNG trong thu_muc_ra roi dong giai phong RAM."""
        self._thu_muc_ra.mkdir(parents=True, exist_ok=True)
        duong_dan = self._thu_muc_ra / ten_tep
        fig.savefig(duong_dan, dpi=self._dpi, bbox_inches="tight")
        plt.close(fig)
        if duong_dan not in self._danh_sach_tep:
            self._danh_sach_tep.append(duong_dan)
        return duong_dan

    def ve_h1_to_hop_tuoi_xe_va_loai_duong(self) -> Path:
        """Ve bieu do h1: ban do nhiet ty le nghiem trong theo tuoi xe x loai duong.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Duong dan tep PNG h1_to_hop_tuoi_xe_va_loai_duong.png da luu.

        Ngoai le:
            DuLieuRongError: Khi khong co o hop le nao de ve ban do nhiet.
        """
        ty_le, so_vu = self._bang.bang_to_hop_tuoi_va_duong()
        ma_tran = ty_le.to_numpy(dtype=float)

        gia_tri_max = -1.0
        hang_max_idx = -1
        cot_max_idx = -1
        for i in range(ma_tran.shape[0]):
            for j in range(ma_tran.shape[1]):
                gt = ma_tran[i, j]
                if not pd.isna(gt) and float(gt) > gia_tri_max:
                    gia_tri_max = float(gt)
                    hang_max_idx = i
                    cot_max_idx = j

        if hang_max_idx == -1:
            raise DuLieuRongError(
                "Toan bo o trong bang tuoi xe x loai duong deu duoi nguong mau."
            )

        vmax = max(gia_tri_max * 1.05, 1.0)
        hang_max = NHAN_TUOI_XE_HIENTHI.get(
            str(ty_le.index[hang_max_idx]), str(ty_le.index[hang_max_idx])
        )
        cot_max = str(ty_le.columns[cot_max_idx])

        fig, ax = plt.subplots(figsize=(9.2, 5.2), layout="constrained")
        fig.set_facecolor(self.MAU_NEN_KHUNG)
        ax.set_facecolor(self.MAU_NEN_O)

        anh = ax.imshow(
            ma_tran,
            cmap="YlOrBr",
            aspect="auto",
            vmin=0.0,
            vmax=vmax,
        )
        fig.colorbar(
            anh,
            ax=ax,
            label="Tỷ lệ vụ nghiêm trọng / tử vong (%)",
        )

        nhan_hang = [
            NHAN_TUOI_XE_HIENTHI.get(str(h), str(h)) for h in ty_le.index
        ]
        ax.set_xticks(range(len(ty_le.columns)))
        ax.set_xticklabels(ty_le.columns, fontsize=9)
        ax.set_yticks(range(len(ty_le.index)))
        ax.set_yticklabels(nhan_hang, fontsize=9.5)
        ax.tick_params(axis="x", labelrotation=12)

        for i in range(ma_tran.shape[0]):
            for j in range(ma_tran.shape[1]):
                gt = ma_tran[i, j]
                if pd.isna(gt):
                    ax.text(
                        j, i, "—",
                        ha="center", va="center",
                        color="#64748b", fontsize=9,
                    )
                else:
                    mau_chu = "white" if gt >= vmax * 0.58 else "#1f2937"
                    la_dinh = (i == hang_max_idx) and (j == cot_max_idx)
                    n_vu = int(so_vu.iloc[i, j])
                    nhan_o = f"{self.dinh_dang_phan_tram(gt)}\n(n={n_vu:,})"
                    ax.text(
                        j, i, nhan_o,
                        ha="center", va="center",
                        color=mau_chu,
                        fontsize=8.5,
                        fontweight="bold" if la_dinh else "normal",
                    )

        ax.set_xlabel("Loại đường")
        ax.set_ylabel("Nhóm tuổi phương tiện")
        ax.set_title(
            f"Cao nhất: {hang_max} × {cot_max} "
            f"({self.dinh_dang_phan_tram(gia_tri_max)})",
            fontsize=10.5,
            color="#334155",
        )
        fig.suptitle(
            "Tỷ lệ vụ tai nạn nghiêm trọng theo nhóm tuổi xe và loại đường",
            fontsize=13,
            fontweight="bold",
        )
        fig.text(0.01, -0.02, self._chu_nguon(), fontsize=8, color="#475569")
        return self._luu_va_dong(fig, "h1_to_hop_tuoi_xe_va_loai_duong.png")

    def ve_h2_loai_duong_va_khung_gio(self) -> Path:
        """Ve bieu do h2: cot dat canh nhau theo khung gio va top loai duong.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Duong dan tep PNG h2_loai_duong_va_khung_gio.png da luu.

        Ngoai le:
            DuLieuRongError: Khi bang tong hop khung gio va loai duong rong.
        """
        bang = self._bang.bang_loai_duong_va_khung_gio(so_loai_duong=3)
        so_nhom = len(bang.columns)
        x = np.arange(len(bang.index))
        do_rong = 0.72 / max(so_nhom, 1)

        fig, ax = plt.subplots(figsize=(9.2, 4.8), layout="constrained")
        fig.set_facecolor(self.MAU_NEN_KHUNG)
        ax.set_facecolor(self.MAU_NEN_O)

        gia_tri_max = 0.0
        for chi_so, cot in enumerate(bang.columns):
            lech = (chi_so - (so_nhom - 1) / 2.0) * do_rong
            gt = bang[cot].fillna(0.0).to_numpy(dtype=float)
            if gt.size > 0 and float(gt.max()) > gia_tri_max:
                gia_tri_max = float(gt.max())
            mau = self.MAU_PHU[chi_so % len(self.MAU_PHU)]
            thanh = ax.bar(
                x + lech,
                gt,
                width=do_rong,
                label=str(cot),
                color=mau,
            )
            ax.bar_label(thanh, fmt="%.1f%%", padding=2, fontsize=8)

        ax.set_xticks(x)
        ax.set_xticklabels(bang.index, fontsize=9.5)
        ax.set_ylim(0.0, max(gia_tri_max * 1.20, 1.0))
        ax.set_xlabel("Khung giờ trong ngày")
        ax.set_ylabel("Tỷ lệ vụ nghiêm trọng / tử vong (%)")
        ax.set_title("So sánh 3 loại đường phổ biến nhất (gốc trục tung = 0%)")
        ax.grid(axis="y", linestyle="--", alpha=0.55)
        ax.set_axisbelow(True)
        ax.legend(title="Loại đường")
        fig.suptitle(
            "Tỷ lệ tai nạn nghiêm trọng theo khung giờ và loại đường",
            fontsize=13,
            fontweight="bold",
        )
        fig.text(0.01, -0.02, self._chu_nguon(), fontsize=8, color="#475569")
        return self._luu_va_dong(fig, "h2_loai_duong_va_khung_gio.png")

    def ve_h3_nhom_phuong_tien(self) -> Path:
        """Ve bieu do h3: cot ngang da sap theo nhom phuong tien (thay hinh tron).

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Duong dan tep PNG h3_nhom_phuong_tien.png da luu.

        Ngoai le:
            DuLieuRongError: Khi khong co nhom phuong tien hop le.
        """
        bang = self._bang.bang_nhom_phuong_tien()
        nhan = bang["nhom_phuong_tien"].tolist()[::-1]
        gia_tri = bang["ty_le_pct"].to_numpy(dtype=float)[::-1]
        ty_le_tb = self._bang.ty_le_nghiem_trong_chung
        max_gt = max(float(gia_tri.max()), ty_le_tb, 1.0)

        fig, ax = plt.subplots(figsize=(8.8, 4.8), layout="constrained")
        fig.set_facecolor(self.MAU_NEN_KHUNG)
        ax.set_facecolor(self.MAU_NEN_O)

        ax.axvline(
            ty_le_tb,
            color="#475569",
            linestyle="--",
            linewidth=1.3,
            alpha=0.6,
            label=f"Trung bình chung ({self.dinh_dang_phan_tram(ty_le_tb)})",
        )
        thanh = ax.barh(nhan, gia_tri, color=self.MAU_CHINH)
        if len(thanh) > 0:
            thanh[-1].set_color(self.MAU_NOI_BAT)
        ax.bar_label(thanh, fmt="%.1f%%", padding=3, fontsize=8.5)

        ax.set_xlim(0.0, max_gt * 1.18)
        ax.set_xlabel("Tỷ lệ vụ nghiêm trọng / tử vong (%)")
        ax.set_ylabel("Nhóm phương tiện")
        ax.set_title("Sắp xếp giảm dần; tô đỏ nhóm có tỷ lệ cao nhất")
        ax.grid(axis="x", linestyle="--", alpha=0.55)
        ax.set_axisbelow(True)
        ax.legend(loc="lower right")
        fig.suptitle(
            "Tỷ lệ tai nạn nghiêm trọng theo nhóm phương tiện",
            fontsize=13,
            fontweight="bold",
        )
        fig.text(0.01, -0.02, self._chu_nguon(), fontsize=8, color="#475569")
        return self._luu_va_dong(fig, "h3_nhom_phuong_tien.png")

    def ve_h4_dieu_kien_moi_truong(self) -> Path:
        """Ve bieu do h4: cot ngang da sap theo dieu kien thoi tiet.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Duong dan tep PNG h4_dieu_kien_moi_truong.png da luu.

        Ngoai le:
            DuLieuRongError: Khi khong co du lieu thoi tiet hop le.
        """
        bang = self._bang.bang_dieu_kien_moi_truong()
        nhan = bang["nhom_thoi_tiet"].tolist()[::-1]
        gia_tri = bang["ty_le_pct"].to_numpy(dtype=float)[::-1]
        ty_le_tb = self._bang.ty_le_nghiem_trong_chung
        max_gt = max(float(gia_tri.max()), ty_le_tb, 1.0)

        fig, ax = plt.subplots(figsize=(8.6, 4.4), layout="constrained")
        fig.set_facecolor(self.MAU_NEN_KHUNG)
        ax.set_facecolor(self.MAU_NEN_O)

        ax.axvline(
            ty_le_tb,
            color="#475569",
            linestyle="--",
            linewidth=1.3,
            alpha=0.6,
            label=f"Trung bình chung ({self.dinh_dang_phan_tram(ty_le_tb)})",
        )
        thanh = ax.barh(nhan, gia_tri, color="#1f7a6e")
        if len(thanh) > 0:
            thanh[-1].set_color(self.MAU_NOI_BAT)
        ax.bar_label(thanh, fmt="%.1f%%", padding=3, fontsize=8.5)

        ax.set_xlim(0.0, max_gt * 1.18)
        ax.set_xlabel("Tỷ lệ vụ nghiêm trọng / tử vong (%)")
        ax.set_ylabel("Điều kiện thời tiết")
        ax.set_title("Đếm theo từng vụ duy nhất (gốc trục hoành = 0%)")
        ax.grid(axis="x", linestyle="--", alpha=0.55)
        ax.set_axisbelow(True)
        ax.legend(loc="lower right")
        fig.suptitle(
            "Tỷ lệ tai nạn nghiêm trọng theo điều kiện thời tiết",
            fontsize=13,
            fontweight="bold",
        )
        fig.text(0.01, -0.02, self._chu_nguon(), fontsize=8, color="#475569")
        return self._luu_va_dong(fig, "h4_dieu_kien_moi_truong.png")

    def ve_h5_xu_huong_theo_nam(self) -> Path:
        """Ve bieu do h5: hai o xep chong so vu va ty le nghiem trong theo nam.

        Tach rieng hai o ve plt.subplots(2, 1) thay vi dung hai truc tung
        ax.twinx() de tuan thu nguyen tac trinh bay trung thuc (Bai 17 & Muc 6.2).

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Duong dan tep PNG h5_xu_huong_theo_nam.png da luu.

        Ngoai le:
            DuLieuRongError: Khi khong co gia tri nam hop le.
        """
        bang = self._bang.bang_xu_huong_theo_nam()
        cac_nam = bang["nam"].to_numpy(dtype=int)
        so_vu = bang["so_vu"].to_numpy(dtype=float)
        ty_le = bang["ty_le_pct"].to_numpy(dtype=float)
        nam_dau, nam_cuoi = int(cac_nam.min()), int(cac_nam.max())

        fig, axs = plt.subplots(
            2, 1, figsize=(9.2, 6.2), layout="constrained"
        )
        fig.set_facecolor(self.MAU_NEN_KHUNG)
        for o_ve in axs:
            o_ve.set_facecolor(self.MAU_NEN_O)

        axs[0].bar(cac_nam, so_vu, color="#7aa0c4", width=0.62)
        axs[0].set_ylim(0.0, max(float(so_vu.max()) * 1.18, 1.0))
        axs[0].set_xticks(cac_nam)
        axs[0].yaxis.set_major_formatter(FuncFormatter(self.dinh_dang_so_vu))
        axs[0].set_ylabel("Tổng số vụ (vụ)")
        axs[0].set_title("Tổng số vụ tai nạn theo năm (gốc trục tung = 0)")
        axs[0].grid(axis="y", linestyle="--", alpha=0.55)
        axs[0].set_axisbelow(True)

        axs[1].plot(
            cac_nam,
            ty_le,
            marker="o",
            markersize=5,
            linewidth=2.0,
            color=self.MAU_NOI_BAT,
            label="Tỷ lệ vụ nghiêm trọng / tử vong (%)",
        )
        max_ty_le = max(float(ty_le.max()), 1.0)
        axs[1].set_ylim(0.0, max_ty_le * 1.28)
        axs[1].set_xticks(cac_nam)
        axs[1].set_xlabel("Năm")
        axs[1].set_ylabel("Tỷ lệ nghiêm trọng (%)")
        axs[1].set_title(
            "Tỷ lệ vụ chết người / thương nặng theo năm (tách riêng ô vẽ)"
        )
        axs[1].grid(axis="y", linestyle="--", alpha=0.55)
        axs[1].set_axisbelow(True)
        axs[1].legend(loc="lower left")

        vi_tri_dinh = int(np.argmax(ty_le))
        nam_dinh = int(cac_nam[vi_tri_dinh])
        gt_dinh = float(ty_le[vi_tri_dinh])
        lech_x = -1.8 if nam_dinh == nam_cuoi and len(cac_nam) > 2 else 0.0
        axs[1].annotate(
            f"Đỉnh {nam_dinh}: {self.dinh_dang_phan_tram(gt_dinh)}",
            xy=(nam_dinh, gt_dinh),
            xytext=(nam_dinh + lech_x, gt_dinh + max_ty_le * 0.14),
            fontsize=8.5,
            arrowprops={"arrowstyle": "->", "color": "#334155"},
        )

        fig.suptitle(
            f"Diễn biến quy mô và tỷ lệ tai nạn nghiêm trọng ({nam_dau}–{nam_cuoi})",
            fontsize=13,
            fontweight="bold",
        )
        fig.text(0.01, -0.02, self._chu_nguon(), fontsize=8, color="#475569")
        return self._luu_va_dong(fig, "h5_xu_huong_theo_nam.png")

    def ve_tat_ca(self) -> list[Path]:
        """Ve va luu bieu do vao thu_muc_ra.

        Tham so:
            Khong co tham so bo sung.

        Tra ve:
            Danh sach nam doi tuong Path tro toi nam tep PNG da luu.

        Ngoai le:
            LoiDuAnError: Khi xay ra loi du lieu trong qua trinh ve.
        """
        self._danh_sach_tep = []
        try:
            self.ve_h1_to_hop_tuoi_xe_va_loai_duong()
            self.ve_h2_loai_duong_va_khung_gio()
            self.ve_h3_nhom_phuong_tien()
            self.ve_h4_dieu_kien_moi_truong()
            self.ve_h5_xu_huong_theo_nam()
        except Exception:
            plt.close("all")
            raise
        return self.danh_sach_tep_hinh

    def __len__(self) -> int:
        """Tra ve so luong bieu do da xuat."""
        return len(self._danh_sach_tep)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta gon trang thai cua bo ve bieu do."""
        return (
            f"BoVeBieuDo(thu_muc_ra='{self._thu_muc_ra}', "
            f"dpi={self._dpi}, da_luu={len(self._danh_sach_tep)})"
        )


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve va xuat bieu do tra loi cau hoi phan tich vao thu_muc_ra.

    Tham so:
        df: Bang du lieu tai nan da lam sach (gom thong tin phuong tien).
        thu_muc_ra: Duong dan thu muc dich luu cac tep PNG.

    Tra ve:
        Danh sach nam duong dan Path cua nam tep PNG da xuat.

    Ngoai le:
        LoiDuAnError: Khi dau vao khong phai DataFrame.
        DuLieuRongError: Khi bang dau vao rong hoac khong con du lieu hop le.
        ThieuCotError: Khi bang thieu cot bat buoc de ve bieu do.
        GiaTriThieuToanBoError: Khi mot cot bat buoc toan gia tri thieu.
    """
    bang_so_lieu = BangSoLieuBieuDo(df)
    bo_ve = BoVeBieuDo(bang_so_lieu, thu_muc_ra)
    return bo_ve.ve_tat_ca()
