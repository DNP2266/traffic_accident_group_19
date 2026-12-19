"""Mo-dun lam sach du lieu va thong ke khuyet tat theo cau hinh YAML."""

from collections.abc import Mapping
from typing import Any

import pandas as pd

from .cau_hinh import CauHinhDuAn, doc_cau_hinh
from .lop_co_so import (
    DuLieuRongError,
    GiaTriThieuToanBoError,
    LoiLamSachError,
    ThieuCotError,
)


COT_KHONG_DUOC_THIEU_TOAN_BO: tuple[str, ...] = (
    "Accident_Index",
    "Accident_Severity",
    "Road_Type",
    "Speed_limit",
)


class BoLamSach:
    """Quan ly cac quy tac lam sach du lieu tu tep cau hinh."""

    def __init__(self, cau_hinh: CauHinhDuAn | Mapping[str, Any] | None = None) -> None:
        """Khoi tao bo lam sach tu CauHinhDuAn hoac tu dien cau hinh.

        Tham so:
            cau_hinh: Doi tuong CauHinhDuAn, dict chua khoa 'lam_sach' hoac None.

        Tra ve:
            Khong tra ve gia tri.

        Ngoai le:
            LoiLamSachError: Khi cau_hinh sai kieu hoac thieu khoa 'lam_sach'.
        """
        if cau_hinh is None:
            cau_hinh = doc_cau_hinh(giai_doan=("lam_sach",))

        if isinstance(cau_hinh, CauHinhDuAn):
            self._quy_tac: dict[str, Any] = dict(cau_hinh.lay("lam_sach"))
        elif isinstance(cau_hinh, Mapping) and "lam_sach" in cau_hinh:
            self._quy_tac = dict(cau_hinh["lam_sach"])
        else:
            raise LoiLamSachError(
                "Cau hinh lam sach phai la CauHinhDuAn hoac dict "
                "chua khoa 'lam_sach'."
            )

    def _lay_quy_tac(self, ten_muc: str) -> dict[str, Any]:
        """Gop quy tac cua cac bang tai_nan va phuong_tien."""
        muc = self._quy_tac.get(ten_muc, {})
        ket_qua: dict[str, Any] = {}

        if isinstance(muc, Mapping):
            for quy_tac in muc.values():
                if isinstance(quy_tac, Mapping):
                    ket_qua.update(quy_tac)

        return ket_qua

    def _xu_ly_gia_tri_thieu(self, df: pd.DataFrame) -> pd.DataFrame:
        """Xu ly gia tri thieu theo cau hinh."""
        ket_qua = df.copy()
        quy_tac = self._lay_quy_tac("gia_tri_thieu")

        for cot, cau_hinh in quy_tac.items():
            if cot not in ket_qua.columns:
                continue

            phuong_phap = cau_hinh.get("phuong_phap")

            if phuong_phap == "xoa_cot":
                ket_qua = ket_qua.drop(columns=[cot])

            elif phuong_phap == "giu_nguyen":
                continue

            elif phuong_phap == "mode":
                mode = ket_qua[cot].mode(dropna=True)
                if not mode.empty:
                    ket_qua[cot] = ket_qua[cot].fillna(mode.iloc[0])

            elif phuong_phap == "mode_theo_nhom":
                nhom = cau_hinh.get("nhom", [])
                cot_thieu = [
                    ten for ten in nhom if ten not in ket_qua.columns
                ]

                if cot_thieu:
                    raise ThieuCotError(
                        f"Thieu cot nhom khi dien '{cot}': "
                        f"{', '.join(cot_thieu)}."
                    )

                if nhom:
                    mode_nhom = ket_qua.groupby(
                        nhom, dropna=False, sort=False
                    )[cot].transform(
                        lambda s: (
                            s.mode(dropna=True).iloc[0]
                            if not s.mode(dropna=True).empty
                            else float("nan")
                        )
                    )
                    ket_qua[cot] = ket_qua[cot].fillna(mode_nhom)

            elif phuong_phap is not None:
                raise LoiLamSachError(
                    f"Phuong phap xu ly thieu khong hop le: {phuong_phap}"
                )

        return ket_qua

    def _xu_ly_ban_ghi_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai bo ban ghi trung theo khoa trong cau hinh."""
        ket_qua = df.copy()

        # Uu tien khoa trung_lap (cau_hinh.yaml) neu duoc khai bao.
        trung_lap = self._quy_tac.get("trung_lap", {})
        if isinstance(trung_lap, Mapping) and trung_lap:
            giu_lai = trung_lap.get("giu_lai", "first")
            khoa_pt = list(trung_lap.get("phuong_tien", []))
            khoa_tn = list(trung_lap.get("tai_nan", []))
            if khoa_pt and all(c in ket_qua.columns for c in khoa_pt):
                return ket_qua.drop_duplicates(
                    subset=khoa_pt, keep=giu_lai
                ).copy()
            if khoa_tn and all(c in ket_qua.columns for c in khoa_tn):
                return ket_qua.drop_duplicates(
                    subset=khoa_tn, keep=giu_lai
                ).copy()

        quy_tac = self._quy_tac.get("danh_muc_trung", {})
        if not quy_tac:
            return ket_qua

        if isinstance(quy_tac, Mapping):
            khoa = quy_tac.get("khoa", [])
            if khoa:
                khoa_hop_le = [
                    cot for cot in khoa if cot in ket_qua.columns
                ]
                if not khoa_hop_le:
                    raise ThieuCotError("Khong tim thay cot khoa trung.")
                return ket_qua.drop_duplicates(
                    subset=khoa_hop_le, keep="first"
                ).copy()

            for cau_hinh in quy_tac.values():
                if not isinstance(cau_hinh, Mapping):
                    continue
                khoa = cau_hinh.get("khoa", [])
                khoa_hop_le = [
                    cot for cot in khoa if cot in ket_qua.columns
                ]
                if khoa_hop_le:
                    ket_qua = ket_qua.drop_duplicates(
                        subset=khoa_hop_le, keep="first"
                    ).copy()

        return ket_qua

    def _xu_ly_kieu_du_lieu_sai(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuyen doi kieu du lieu theo cau hinh."""
        ket_qua = df.copy()
        quy_tac = self._lay_quy_tac("kieu_du_lieu_sai")

        for cot, cau_hinh in quy_tac.items():
            if cot not in ket_qua.columns:
                continue

            phuong_phap = cau_hinh.get("phuong_phap")
            dinh_dang = cau_hinh.get("format")

            if phuong_phap == "datetime":
                ket_qua[cot] = pd.to_datetime(
                    ket_qua[cot], format=dinh_dang, errors="coerce"
                )

            elif phuong_phap == "time":
                thoi_gian = pd.to_datetime(
                    ket_qua[cot].astype("string").str.strip(),
                    format=dinh_dang,
                    errors="coerce",
                )
                ket_qua[cot] = thoi_gian.dt.time

            elif phuong_phap == "numeric":
                ket_qua[cot] = pd.to_numeric(
                    ket_qua[cot], errors="coerce"
                )

            else:
                raise LoiLamSachError(
                    f"Kieu chuyen doi khong hop le: {phuong_phap}"
                )

        return ket_qua

    def _chuan_hoa_danh_muc(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa cac gia tri danh muc theo cau hinh."""
        ket_qua = df.copy()
        quy_tac = self._lay_quy_tac("chuan_hoa_danh_muc")

        for cot, cau_hinh in quy_tac.items():
            if cot not in ket_qua.columns:
                continue

            phuong_phap = cau_hinh.get("phuong_phap")

            if phuong_phap == "chuyen_na":
                danh_muc = cau_hinh.get("danh_muc", [])
                chuoi = (
                    ket_qua[cot]
                    .astype("string")
                    .str.replace("\xa0", " ", regex=False)
                    .str.strip()
                )
                ket_qua[cot] = chuoi.mask(chuoi.isin(danh_muc), pd.NA)

            elif phuong_phap == "anh_xa":
                anh_xa = cau_hinh.get("anh_xa", {})
                ket_qua[cot] = ket_qua[cot].replace(anh_xa)

            else:
                raise LoiLamSachError(
                    f"Phuong phap chuan hoa khong hop le: {phuong_phap}"
                )

        return ket_qua

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien day du cac buoc lam sach tren ban sao cua DataFrame.

        Tham so:
            df: Bang du lieu tho can lam sach.

        Tra ve:
            DataFrame moi da duoc lam sach, khong lam thay doi df dau vao.

        Ngoai le:
            LoiLamSachError: Khi dau vao khong phai DataFrame hoac quy tac sai.
            DuLieuRongError: Khi bang dau vao rong (0 dong).
            GiaTriThieuToanBoError: Khi cot cot loi toan gia tri thieu.
            ThieuCotError: Khi thieu cot nhom can thiet cho buoc dien mode.
        """
        if not isinstance(df, pd.DataFrame):
            raise LoiLamSachError("Du lieu dau vao phai la pandas DataFrame.")

        if df.empty:
            raise DuLieuRongError("Bang du lieu rong, khong the lam sach.")

        for cot in COT_KHONG_DUOC_THIEU_TOAN_BO:
            if cot in df.columns and df[cot].isna().all():
                raise GiaTriThieuToanBoError(
                    f"Cot '{cot}' toan gia tri thieu, khong the lam sach."
                )

        ket_qua = df.copy()
        ket_qua = self._chuan_hoa_danh_muc(ket_qua)
        ket_qua = self._xu_ly_gia_tri_thieu(ket_qua)
        ket_qua = self._xu_ly_kieu_du_lieu_sai(ket_qua)
        ket_qua = self._xu_ly_ban_ghi_trung(ket_qua)
        return ket_qua


def lam_sach(
    df: pd.DataFrame,
    cau_hinh: CauHinhDuAn | Mapping[str, Any] | None = None) -> pd.DataFrame:
    """Lam sach bang du lieu tho theo quy tac trong cau_hinh.yaml.

    Tham so:
        df: Bang du lieu tho dau vao.
        cau_hinh: CauHinhDuAn, tu dien cau hinh hoac None (doc mac dinh).

    Tra ve:
        DataFrame moi da duoc lam sach, giu nguyen df goc.

    Ngoai le:
        LoiLamSachError: Khi dau vao hoac cau hinh khong hop le.
        DuLieuRongError: Khi bang dau vao rong.
        ThieuCotError: Khi thieu cot bat buoc de dien mode theo nhom.
        GiaTriThieuToanBoError: Khi cot cot loi toan gia tri thieu.
    """
    bo_lam_sach = BoLamSach(cau_hinh)
    return bo_lam_sach.lam_sach(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke bon nhom khuyet tat du lieu da xu ly giua truoc va sau.

    Tham so:
        truoc: Bang du lieu truoc khi lam sach.
        sau: Bang du lieu sau khi lam sach.

    Tra ve:
        Tu dien gom dung bon khoa nguyen: gia_tri_thieu, ban_ghi_trung,
        kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        LoiLamSachError: Khi truoc hoac sau khong phai pandas DataFrame.
        DuLieuRongError: Khi bang truoc rong (0 dong).
    """
    if not isinstance(truoc, pd.DataFrame) or not isinstance(sau, pd.DataFrame):
        raise LoiLamSachError("Dau vao phai la pandas DataFrame.")

    if truoc.empty:
        raise DuLieuRongError("Bang du lieu truoc lam sach khong duoc rong.")

    ban_ghi_trung = max(0, len(truoc) - len(sau))
    cot_chung = [cot for cot in truoc.columns if cot in sau.columns]

    def tao_khoa(df: pd.DataFrame) -> pd.DataFrame:
        tam = pd.DataFrame(index=df.index)
        tam["_index_goc"] = list(df.index)
        tam["_thu_tu"] = tam.groupby("_index_goc", sort=False).cumcount()
        tam.index = pd.MultiIndex.from_frame(tam[["_index_goc", "_thu_tu"]])
        return tam

    khoa_truoc = tao_khoa(truoc)
    khoa_sau = tao_khoa(sau)
    khoa_chung = khoa_truoc.index.intersection(khoa_sau.index)

    truoc_ss = truoc.loc[khoa_truoc.index.isin(khoa_chung)].copy()
    sau_ss = sau.loc[khoa_sau.index.isin(khoa_chung)].copy()

    truoc_ss.index = khoa_truoc.index[khoa_truoc.index.isin(khoa_chung)]
    sau_ss.index = khoa_sau.index[khoa_sau.index.isin(khoa_chung)]

    truoc_ss = truoc_ss.reindex(khoa_chung)
    sau_ss = sau_ss.reindex(khoa_chung)

    gia_tri_thieu = 0
    danh_muc_chuan_hoa = 0
    kieu_sai = 0

    # Dem o thieu da xu ly o cac cot bi xoa (thieu nang 87%-98%).
    cot_bi_xoa = [cot for cot in truoc.columns if cot not in sau.columns]
    for cot in cot_bi_xoa:
        gia_tri_thieu += int(truoc_ss[cot].isna().sum())

    for cot in cot_chung:
        a = truoc_ss[cot]
        b = sau_ss[cot]

        # Dem o gia tri thieu that da duoc dien (NA -> gia tri hop le).
        gia_tri_thieu += int((a.isna() & b.notna()).sum())

        # Dem so cot thay doi kieu thuc su (bo qua str <-> string cua pandas 3).
        ca_hai_chuoi = (
            isinstance(a.dtype, pd.StringDtype)
            and isinstance(b.dtype, pd.StringDtype)
        )
        if a.dtype != b.dtype and not ca_hai_chuoi:
            kieu_sai += 1

        # Dem o danh muc chuoi da chuan hoa (cat khoang trang, anh xa, thieu an -> NA).
        la_cot_chuoi = isinstance(b.dtype, pd.StringDtype) or (
            pd.api.types.is_object_dtype(b.dtype)
            and not b.dropna().empty
            and all(isinstance(v, str) for v in b.dropna().head(20))
        )
        if la_cot_chuoi:
            hop_le = a.notna() & b.notna()
            thay_doi = a.astype("string") != b.astype("string")
            chuyen_thieu_an = a.notna() & b.isna()
            danh_muc_chuan_hoa += int((hop_le & thay_doi).sum())
            danh_muc_chuan_hoa += int(chuyen_thieu_an.sum())

    return {
        "gia_tri_thieu": gia_tri_thieu,
        "ban_ghi_trung": ban_ghi_trung,
        "kieu_sai": kieu_sai,
        "danh_muc_chuan_hoa": danh_muc_chuan_hoa,
    }
