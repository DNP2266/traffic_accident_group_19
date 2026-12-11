"""Các lớp và hàm trực quan hóa dữ liệu."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import LoiDuLieuError, ThieuCotError
from .phan_tich import BoPhanTichTaiNan

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI"]
plt.rcParams["axes.unicode_minus"] = False

THU_TU_TUOI_XE: tuple[str, ...] = (
    "0-3 nam",
    "4-7 nam",
    "8-12 nam",
    "Tren 12 nam",
    "Khong ro",
)

THU_TU_LOAI_DUONG: tuple[str, ...] = (
    "Duong don (Single)",
    "Duong doi (Dual)",
    "Duong mot chieu",
    "Duong nhanh (Slip)",
    "Vong xuyen",
    "Khong ro",
)

THU_TU_KHUNG_GIO: tuple[str, ...] = (
    "Dem (00-05)",
    "Cao diem sang (06-09)",
    "Giua ngay (10-15)",
    "Cao diem chieu (16-19)",
    "Toi (20-23)",
)

NHAN_TUOI_VIET: dict[str, str] = {
    "0-3 nam": "0–3 năm",
    "4-7 nam": "4–7 năm",
    "8-12 nam": "8–12 năm",
    "Tren 12 nam": "Trên 12 năm",
    "Khong ro": "Không rõ",
}

NHAN_DUONG_VIET: dict[str, str] = {
    "Duong don (Single)": "Đường đơn\n(Single)",
    "Duong doi (Dual)": "Đường đôi\n(Dual)",
    "Duong mot chieu": "Đường một\nchiều",
    "Duong nhanh (Slip)": "Đường nhánh\n(Slip)",
    "Vong xuyen": "Vòng xuyến",
    "Khong ro": "Không rõ",
}

NHAN_KHUNG_GIO_VIET: dict[str, str] = {
    "Dem (00-05)": "Đêm\n(00–05h)",
    "Cao diem sang (06-09)": "Cao điểm sáng\n(06–09h)",
    "Giua ngay (10-15)": "Giữa ngày\n(10–15h)",
    "Cao diem chieu (16-19)": "Cao điểm chiều\n(16–19h)",
    "Toi (20-23)": "Tối\n(20–23h)",
}

NHAN_XE_VIET: dict[str, str] = {
    "Xe may": "Xe máy",
    "Khac": "Khác",
    "Xe dap": "Xe đạp",
    "Xe tai / Van": "Xe tải / Van",
    "O to con": "Ô tô con",
    "Xe buyt / Khach": "Xe buýt / Khách",
    "Taxi": "Taxi",
}

NHAN_THOI_TIET_VIET: dict[str, str] = {
    "Suong mu": "Sương mù",
    "Quang dang + gio manh": "Quang đãng + gió mạnh",
    "Quang dang": "Quang đãng",
    "Mua + gio manh": "Mưa + gió mạnh",
    "Mua": "Mưa",
    "Tuyet + gio manh": "Tuyết + gió mạnh",
    "Khac": "Khác",
    "Tuyet": "Tuyết",
    "Khong ro": "Không rõ",
}


class BoVeBieuDo:
    """Dung 5 bieu do PNG >= 150 dpi tu ket qua cua BoPhanTichTaiNan.

    Tham so:
        bo_phan_tich: doi tuong BoPhanTichTaiNan da khoi tao tren bang sach.
        cau_hinh: doi tuong CauHinhDuAn chua tham so dpi va co mau toi thieu.

    Tra ve:
        Khong co.

    Ngoai le:
        LoiDuLieuError: khi bo_phan_tich khong phai BoPhanTichTaiNan.
    """

    TEN_CAC_HINH: tuple[str, ...] = (
        "h1_to_hop_tuoi_xe_va_loai_duong.png",
        "h2_loai_duong_va_khung_gio.png",
        "h3_nhom_phuong_tien.png",
        "h4_dieu_kien_moi_truong.png",
        "h5_xu_huong_theo_nam_2005_2016.png",
    )

    def __init__(
        self,
        bo_phan_tich: BoPhanTichTaiNan,
        cau_hinh: CauHinhDuAn | None = None,
    ) -> None:
        if not isinstance(bo_phan_tich, BoPhanTichTaiNan):
            raise LoiDuLieuError(
                "BoVeBieuDo yeu cau mot doi tuong BoPhanTichTaiNan hop le."
            )
        self._bo_pt = bo_phan_tich
        self._cau_hinh = (
            cau_hinh if cau_hinh is not None else CauHinhDuAn.mac_dinh()
        )
        muc_bd = self._cau_hinh.muc("bieu_do")
        self._dpi = max(150, int(muc_bd.get("dpi", 150)))
        self._danh_sach_tep_hinh: list[Path] = []

    @property
    def danh_sach_tep_hinh(self) -> list[Path]:
        """Tra ve ban sao danh sach duong dan cac tep PNG da xuat gan nhat.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach doi tuong Path cua cac tep PNG da luu.

        Ngoai le:
            Khong co.
        """
        return list(self._danh_sach_tep_hinh)

    @staticmethod
    def dinh_dang_nhan_truc(gia_tri: float, don_vi: str = "%") -> str:
        """Dinh dang so hien thi tren nhan truc hoac nhan cot gon gang.

        Tham so:
            gia_tri: gia tri so can dinh dang.
            don_vi: '%' cho ty le phan tram, hoac chuoi rong cho so dem.

        Tra ve:
            Chuoi da dinh dang co dau phan cach nghin hoac 2 chu so thap phan.

        Ngoai le:
            Khong co.
        """
        if don_vi == "%":
            return f"{gia_tri:.2f}%"
        return f"{int(round(gia_tri)):,}"

    def __len__(self) -> int:
        """Tra ve so luong bieu do chuan ma bo ve ho tro (5 bieu do).

        Tham so:
            Khong co.

        Tra ve:
            So nguyen luong bieu do trong TEN_CAC_HINH.

        Ngoai le:
            Khong co.
        """
        return len(self.TEN_CAC_HINH)

    def __repr__(self) -> str:
        """Chuoi bieu dien doi tuong BoVeBieuDo.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta so bieu do, dpi va doi tuong phan tich thanh phan.

        Ngoai le:
            Khong co.
        """
        return (
            f"BoVeBieuDo(so_hinh={len(self)}, dpi={self._dpi}, "
            f"bo_phan_tich={self._bo_pt!r})"
        )

    def _luu_hinh(self, fig: plt.Figure, duong_dan: Path) -> Path:
        """Luu hinh PNG voi dpi >= 150 va dong figure de giai phong RAM."""
        fig.savefig(
            duong_dan,
            dpi=self._dpi,
            bbox_inches="tight",
            facecolor="white",
        )
        plt.close(fig)
        return duong_dan

    def _ve_h1_to_hop(self, dich: Path) -> Path:
        """Ve h1: Heatmap ty le vu nghiem trong (%) theo tuoi xe x loai duong."""
        b1 = self._bo_pt["b1_to_hop_tuoi_xe_va_loai_duong"]
        kq_hoi = self._bo_pt.tra_loi_cau_hoi()
        top_pair = str(kq_hoi["to_hop_cao_nhat"]).split(" | ")

        hang_co = [h for h in THU_TU_TUOI_XE if h in set(b1["nhom_tuoi_xe"])]
        cot_co = [c for c in THU_TU_LOAI_DUONG if c in set(b1["nhom_loai_duong"])]

        ma_tran = np.full((len(hang_co), len(cot_co)), np.nan, dtype=float)
        ma_tran_n = np.zeros((len(hang_co), len(cot_co)), dtype=int)
        for tuoi, duong, ty_le, n_vu in zip(
            b1["nhom_tuoi_xe"],
            b1["nhom_loai_duong"],
            b1["ty_le_vu_nghiem_trong_pct"],
            b1["so_vu_lien_quan"],
        ):
            r = hang_co.index(tuoi)
            c = cot_co.index(duong)
            ma_tran[r, c] = float(ty_le)
            ma_tran_n[r, c] = int(n_vu)

        fig, ax = plt.subplots(figsize=(10.5, 5.6))
        hop_le = ma_tran[~np.isnan(ma_tran)]
        vmax = float(hop_le.max()) if hop_le.size > 0 else 20.0
        im = ax.imshow(
            np.ma.masked_invalid(ma_tran),
            cmap="YlOrRd",
            aspect="auto",
            vmin=0.0,
            vmax=max(vmax, 1.0),
        )
        cbar = fig.colorbar(im, ax=ax, pad=0.02)
        cbar.set_label("Tỷ lệ vụ nghiêm trọng / tử vong (%)", fontsize=10)

        ax.set_xticks(range(len(cot_co)))
        ax.set_xticklabels(
            [NHAN_DUONG_VIET.get(c, c) for c in cot_co], fontsize=9.5
        )
        ax.set_yticks(range(len(hang_co)))
        ax.set_yticklabels(
            [NHAN_TUOI_VIET.get(h, h) for h in hang_co], fontsize=10
        )
        ax.set_xlabel("Nhóm loại đường (Nguồn 1: Accident)", fontsize=10.5)
        ax.set_ylabel("Nhóm tuổi phương tiện (Nguồn 2: Vehicle)", fontsize=10.5)
        ax.set_title(
            "Tỷ lệ vụ tai nạn nghiêm trọng (%) theo tổ hợp Nhóm tuổi xe × Loại đường\n"
            f"(Đơn vị: tỷ lệ cấp vụ khử lặp; phạm vi ghép {kq_hoi['pham_vi_nam_du_lieu_ghep']})",
            fontsize=11.5,
            fontweight="bold",
            pad=12,
        )

        nguong_chu_trang = vmax * 0.62
        for i, h in enumerate(hang_co):
            for j, c in enumerate(cot_co):
                val = ma_tran[i, j]
                if np.isnan(val):
                    ax.text(j, i, "—", ha="center", va="center", color="#666")
                    continue
                mau_chu = "white" if val >= nguong_chu_trang else "#1a1a1a"
                so_vu = self.dinh_dang_nhan_truc(ma_tran_n[i, j], don_vi="")
                ax.text(
                    j,
                    i,
                    f"{self.dinh_dang_nhan_truc(val)}\n(n={so_vu})",
                    ha="center",
                    va="center",
                    color=mau_chu,
                    fontsize=8.5,
                    fontweight="bold"
                    if ([h, c] == top_pair)
                    else "normal",
                )
                if [h, c] == top_pair:
                    vien = patches.Rectangle(
                        (j - 0.48, i - 0.48),
                        0.96,
                        0.96,
                        fill=False,
                        edgecolor="#111111",
                        linewidth=2.4,
                    )
                    ax.add_patch(vien)

        ty_le_top = float(kq_hoi["ty_le_vu_nghiem_trong_to_hop_cao_nhat_pct"])
        fig.text(
            0.01,
            -0.02,
            f"Ô đóng khung đậm: Tổ hợp cao nhất = {kq_hoi['to_hop_cao_nhat']} "
            f"({self.dinh_dang_nhan_truc(ty_le_top)}).",
            fontsize=9,
            color="#333333",
        )
        return self._luu_hinh(fig, dich / self.TEN_CAC_HINH[0])

    def _ve_h2_khung_gio_duong(self, dich: Path) -> Path:
        """Ve h2: Cot nhom ty le vu nghiem trong (%) theo khung gio va loai duong."""
        b2 = self._bo_pt["b2_theo_loai_duong_va_khung_gio"]
        duong_chinh = [
            d
            for d in THU_TU_LOAI_DUONG
            if d != "Khong ro" and d in set(b2["nhom_loai_duong"])
        ]
        if not duong_chinh:
            duong_chinh = sorted(b2["nhom_loai_duong"].unique().tolist())

        khung_co = [
            k for k in THU_TU_KHUNG_GIO if k in set(b2["khung_gio"])
        ]
        pivot = b2.pivot(
            index="khung_gio",
            columns="nhom_loai_duong",
            values="ty_le_vu_nghiem_trong_pct",
        ).reindex(index=khung_co, columns=duong_chinh)

        fig, ax = plt.subplots(figsize=(10.5, 5.4))
        x = np.arange(len(khung_co))
        so_nhom = max(1, len(duong_chinh))
        do_rong = 0.78 / so_nhom
        bang_mau = ["#c0392b", "#2980b9", "#27ae60", "#8e44ad", "#e67e22"]

        for idx, duong in enumerate(duong_chinh):
            gia_tri = pivot[duong].fillna(0.0).to_numpy()
            offset = (idx - (so_nhom - 1) / 2.0) * do_rong
            bars = ax.bar(
                x + offset,
                gia_tri,
                width=do_rong * 0.92,
                label=NHAN_DUONG_VIET.get(duong, duong).replace("\n", " "),
                color=bang_mau[idx % len(bang_mau)],
                edgecolor="white",
                linewidth=0.5,
            )
            for bar, val in zip(bars, gia_tri):
                if val > 0:
                    ax.text(
                        bar.get_x() + bar.get_width() / 2.0,
                        val + 0.35,
                        f"{val:.1f}",
                        ha="center",
                        va="bottom",
                        fontsize=7.2,
                        rotation=90 if so_nhom >= 5 else 0,
                    )

        ax.set_xticks(x)
        ax.set_xticklabels(
            [NHAN_KHUNG_GIO_VIET.get(k, k) for k in khung_co], fontsize=9.5
        )
        ymax = float(pivot.max().max()) if not pivot.empty else 25.0
        ax.set_ylim(0.0, max(ymax * 1.22, 10.0))
        ax.set_xlabel("Khung giờ trong ngày", fontsize=10.5)
        ax.set_ylabel("Tỷ lệ vụ nghiêm trọng / tử vong (%)", fontsize=10.5)
        ax.set_title(
            "Tỷ lệ vụ tai nạn nghiêm trọng (%) theo Khung giờ và Loại đường\n"
            "(Trục tung bắt đầu từ 0%; giá trị trên cột là tỷ lệ %)",
            fontsize=11.5,
            fontweight="bold",
            pad=10,
        )
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.set_axisbelow(True)
        ax.legend(title="Loại đường", ncol=3, loc="upper right", fontsize=8.5)
        return self._luu_hinh(fig, dich / self.TEN_CAC_HINH[1])

    def _ve_thanh_ngang(
        self,
        bang: pd.DataFrame,
        cot_nhom: str,
        cot_dem: str,
        nhan_map: dict[str, str],
        tieu_de: str,
        nhan_y: str,
        mau_chinh: str,
        duong_dan: Path,
    ) -> Path:
        """Ham dung chung ve bieu do thanh ngang giam dan goc truc X = 0."""
        df_ve = bang.sort_values(
            by=["ty_le_vu_nghiem_trong_pct", cot_dem],
            ascending=[True, True],
            kind="stable",
        )
        nhan = [nhan_map.get(str(v), str(v)) for v in df_ve[cot_nhom]]
        ty_le = df_ve["ty_le_vu_nghiem_trong_pct"].to_numpy(dtype=float)
        so_vu = df_ve[cot_dem].to_numpy(dtype=int)

        fig, ax = plt.subplots(figsize=(9.8, max(4.2, 0.55 * len(df_ve) + 1.4)))
        mau = [
            "#c0392b" if i == len(df_ve) - 1 else mau_chinh
            for i in range(len(df_ve))
        ]
        bars = ax.barh(nhan, ty_le, color=mau, height=0.62, edgecolor="white")
        xmax = float(ty_le.max()) if ty_le.size > 0 else 20.0
        ax.set_xlim(0.0, max(xmax * 1.40, 10.0))

        for bar, val, n in zip(bars, ty_le, so_vu):
            n_str = self.dinh_dang_nhan_truc(n, don_vi="")
            ax.text(
                val + xmax * 0.015,
                bar.get_y() + bar.get_height() / 2.0,
                f"{self.dinh_dang_nhan_truc(val)}  (n = {n_str} vụ)",
                va="center",
                ha="left",
                fontsize=9,
            )

        ax.set_xlabel("Tỷ lệ vụ nghiêm trọng / tử vong (%)", fontsize=10.5)
        ax.set_ylabel(nhan_y, fontsize=10.5)
        ax.set_title(tieu_de, fontsize=11.5, fontweight="bold", pad=10)
        ax.grid(axis="x", linestyle="--", alpha=0.35)
        ax.set_axisbelow(True)
        return self._luu_hinh(fig, duong_dan)

    def _ve_h3_phuong_tien(self, dich: Path) -> Path:
        """Ve h3: Thanh ngang ty le vu nghiem trong (%) theo 7 nhom phuong tien."""
        b3 = self._bo_pt["b3_theo_nhom_phuong_tien"]
        return self._ve_thanh_ngang(
            bang=b3,
            cot_nhom="nhom_phuong_tien",
            cot_dem="so_vu_lien_quan",
            nhan_map=NHAN_XE_VIET,
            tieu_de=(
                "Tỷ lệ vụ nghiêm trọng (%) theo Nhóm phương tiện (Nguồn 2)\n"
                "(Trục hoành bắt đầu từ 0%; thanh đỏ là nhóm cao nhất)"
            ),
            nhan_y="Nhóm phương tiện",
            mau_chinh="#2c7fb8",
            duong_dan=dich / self.TEN_CAC_HINH[2],
        )

    def _ve_h4_moi_truong(self, dich: Path) -> Path:
        """Ve h4: Thanh ngang ty le vu nghiem trong (%) theo dieu kien thoi tiet."""
        b4 = self._bo_pt["b4_theo_dieu_kien_moi_truong"]
        return self._ve_thanh_ngang(
            bang=b4,
            cot_nhom="thoi_tiet_chuan",
            cot_dem="so_vu",
            nhan_map=NHAN_THOI_TIET_VIET,
            tieu_de=(
                "Tỷ lệ vụ nghiêm trọng (%) theo Điều kiện thời tiết (Nguồn 1)\n"
                "(Trục hoành bắt đầu từ 0%; đơn vị cấp vụ duy nhất)"
            ),
            nhan_y="Điều kiện thời tiết chuẩn hóa",
            mau_chinh="#2ca25f",
            duong_dan=dich / self.TEN_CAC_HINH[3],
        )

    def _ve_h5_xu_huong_nam(self, dich: Path) -> Path:
        """Ve h5: 2 khung con doc (so vu & ty le %) theo nam, khong 2 truc Y."""
        b5 = self._bo_pt["b5_xu_huong_theo_nam"].sort_values("Year")
        nam = b5["Year"].astype(int).to_numpy()
        so_vu = b5["so_vu"].to_numpy(dtype=float)
        ty_le = b5["ty_le_vu_nghiem_trong_pct"].to_numpy(dtype=float)

        fig, (ax1, ax2) = plt.subplots(
            2, 1, figsize=(10.2, 6.4), sharex=True, gridspec_kw={"hspace": 0.16}
        )

        ax1.bar(nam, so_vu, color="#3b82c4", width=0.62, label="Số vụ tai nạn")
        ymax1 = float(so_vu.max()) if so_vu.size > 0 else 10.0
        ax1.set_ylim(0.0, max(ymax1 * 1.18, 5.0))
        ax1.set_ylabel("Số vụ tai nạn (vụ)", fontsize=10)
        ax1.set_title(
            "Diễn biến số vụ tai nạn và tỷ lệ vụ nghiêm trọng theo năm (Hướng A: 2005–2016)\n"
            "(Hai khung con tách riêng trục tung bắt đầu từ 0; không dùng hai trục Y chung hình)",
            fontsize=11,
            fontweight="bold",
            pad=10,
        )
        ax1.grid(axis="y", linestyle="--", alpha=0.35)
        ax1.set_axisbelow(True)
        ax1.legend(loc="upper left", fontsize=9)
        for x_i, y_i in zip(nam, so_vu):
            ax1.text(
                x_i,
                y_i + ymax1 * 0.025,
                self.dinh_dang_nhan_truc(y_i, don_vi=""),
                ha="center",
                va="bottom",
                fontsize=8,
            )

        ax2.plot(
            nam,
            ty_le,
            marker="o",
            color="#c0392b",
            linewidth=2.2,
            markersize=6,
            label="Tỷ lệ vụ nghiêm trọng (%)",
        )
        ymax2 = float(ty_le.max()) if ty_le.size > 0 else 20.0
        ax2.set_ylim(0.0, max(ymax2 * 1.25, 10.0))
        ax2.set_xlabel("Năm (dữ liệu hợp nhất 2 nguồn)", fontsize=10.5)
        ax2.set_ylabel("Tỷ lệ nghiêm trọng (%)", fontsize=10)
        ax2.set_xticks(nam)
        ax2.grid(axis="y", linestyle="--", alpha=0.35)
        ax2.set_axisbelow(True)
        ax2.legend(loc="upper left", fontsize=9)
        for x_i, y_i in zip(nam, ty_le):
            ax2.text(
                x_i,
                y_i + ymax2 * 0.04,
                f"{y_i:.2f}%",
                ha="center",
                va="bottom",
                fontsize=8.5,
                color="#922b21",
            )

        return self._luu_hinh(fig, dich / self.TEN_CAC_HINH[4])

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Xuat du 5 bieu do PNG vao thu_muc_ra va tra ve danh sach Path.

        Tham so:
            thu_muc_ra: thu muc dich chi ghi cac tep PNG.

        Tra ve:
            Danh sach 5 doi tuong Path cua cac tep PNG da tao.

        Ngoai le:
            ThieuCotError: khi bang du lieu thieu cot can de dung bieu do.
        """
        dich = Path(thu_muc_ra)
        dich.mkdir(parents=True, exist_ok=True)
        cac_tep = [
            self._ve_h1_to_hop(dich),
            self._ve_h2_khung_gio_duong(dich),
            self._ve_h3_phuong_tien(dich),
            self._ve_h4_moi_truong(dich),
            self._ve_h5_xu_huong_nam(dich),
        ]
        self._danh_sach_tep_hinh = list(cac_tep)
        return cac_tep


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve 5 bieu do phan tich va luu duoi dang PNG >= 150 dpi vao thu_muc_ra.

    Tham so:
        df: bang du lieu da lam sach gom cac cot dan xuat HD-03.
        thu_muc_ra: duong dan thu muc dich luu cac tep PNG (khong ghi noi khac).

    Tra ve:
        Danh sach 5 doi tuong Path cua cac tep PNG da luu.

    Ngoai le:
        LoiDuLieuError: khi bang du lieu dau vao rong.
        ThieuCotError: khi bang thieu mot hoac nhieu cot can de ve bieu do.
    """
    if not isinstance(df, pd.DataFrame) or len(df) == 0:
        raise LoiDuLieuError("Bang du lieu dua vao ve bieu do bi rong.")

    cot_can = [
        "Accident_Index",
        "Number_of_Casualties",
        "Year",
        "khung_gio",
        "nhom_loai_duong",
        "nhom_phuong_tien",
        "nhom_tuoi_xe",
        "thoi_tiet_chuan",
    ]
    thieu = [c for c in cot_can if c not in df.columns]
    if thieu:
        raise ThieuCotError(
            f"Bang du lieu thieu cot bat buoc de ve bieu do: {thieu}"
        )

    bo_pt = BoPhanTichTaiNan(df)
    bo_ve = BoVeBieuDo(bo_pt)
    return bo_ve.ve_tat_ca(thu_muc_ra)
