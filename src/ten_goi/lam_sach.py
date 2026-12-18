
from pathlib import Path
from collections.abc import Mapping
import pandas as pd
from .cau_hinh import CauHinh


class BoLamSach:
    """Quan ly cac quy tac lam sach du lieu tu file cau hinh."""

    def __init__(self, cau_hinh: CauHinh | dict | None = None) -> None:
        if cau_hinh is None:
            cau_hinh = CauHinh()

        if isinstance(cau_hinh, CauHinh):
            self._quy_tac = cau_hinh.lay("lam_sach")
        else:
            self._quy_tac = cau_hinh["lam_sach"]

    def _lay_quy_tac(self, ten_muc: str) -> dict:
        """Gop quy tac cua cac bang tai_nan va phuong_tien."""
        muc = self._quy_tac.get(ten_muc, {})
        ket_qua = {}

        for ten_bang, quy_tac in muc.items():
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
                    ten for ten in nhom
                    if ten not in ket_qua.columns
                ]

                if cot_thieu:
                    raise ValueError(
                        f"Thieu cot nhom khi dien {cot}: {cot_thieu}"
                    )

                if nhom:
                    mode_nhom = ket_qua.groupby(
                        nhom,
                        dropna=False,
                        sort=False
                    )[cot].transform(
                        lambda s: (
                            s.mode(dropna=True).iloc[0]
                            if not s.mode(dropna=True).empty
                            else pd.NA
                        )
                    )

                    ket_qua[cot] = ket_qua[cot].fillna(mode_nhom)

            elif phuong_phap is not None:
                raise ValueError(
                    f"Phuong phap xu ly thieu khong hop le: {phuong_phap}"
                )

        return ket_qua

    def _xu_ly_ban_ghi_trung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai bo ban ghi trung theo khoa trong cau hinh."""
        ket_qua = df.copy()

        quy_tac = self._quy_tac.get("danh_muc_trung", {})

        if not quy_tac:
            return ket_qua

        # Ho tro ca khoa chung va khoa rieng tung bang.
        if isinstance(quy_tac, Mapping):
            khoa = quy_tac.get("khoa", [])

            if khoa:
                khoa_hop_le = [
                    cot for cot in khoa if cot in ket_qua.columns
                ]
                if not khoa_hop_le:
                    raise ValueError("Khong tim thay cot khoa trung.")

                return ket_qua.drop_duplicates(
                    subset=khoa_hop_le,
                    keep="first"
                ).copy()

            for ten_bang, cau_hinh in quy_tac.items():
                if not isinstance(cau_hinh, Mapping):
                    continue

                khoa = cau_hinh.get("khoa", [])
                khoa_hop_le = [
                    cot for cot in khoa if cot in ket_qua.columns
                ]

                if khoa_hop_le:
                    ket_qua = ket_qua.drop_duplicates(
                        subset=khoa_hop_le,
                        keep="first"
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
                    ket_qua[cot],
                    format=dinh_dang,
                    errors="coerce"
                )

            elif phuong_phap == "time":
                thoi_gian = pd.to_datetime(
                    ket_qua[cot].astype("string").str.strip(),
                    format=dinh_dang,
                    errors="coerce"
                )
                ket_qua[cot] = thoi_gian.dt.time

            elif phuong_phap == "numeric":
                ket_qua[cot] = pd.to_numeric(
                    ket_qua[cot],
                    errors="coerce"
                )

            else:
                raise ValueError(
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

                ket_qua[cot] = chuoi.mask(
                    chuoi.isin(danh_muc),
                    pd.NA
                )

            elif phuong_phap == "anh_xa":
                anh_xa = cau_hinh.get("anh_xa", {})
                ket_qua[cot] = ket_qua[cot].replace(anh_xa)

            else:
                raise ValueError(
                    f"Phuong phap chuan hoa khong hop le: {phuong_phap}"
                )

        return ket_qua

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc hien day du cac buoc lam sach."""
        if not isinstance(df, pd.DataFrame):
            raise TypeError("Du lieu dau vao phai la DataFrame.")

        if df.empty:
            raise ValueError("Du lieu dau vao rong.")

        # Tao ban sao, khong thay doi DataFrame goc.
        ket_qua = df.copy()

        # Thuc hien theo thu tu.
        ket_qua = self._xu_ly_gia_tri_thieu(ket_qua)
        ket_qua = self._chuan_hoa_danh_muc(ket_qua)
        ket_qua = self._xu_ly_kieu_du_lieu_sai(ket_qua)
        ket_qua = self._xu_ly_ban_ghi_trung(ket_qua)

        return ket_qua


def lam_sach(
    df: pd.DataFrame,
    cau_hinh: CauHinh | dict | None = None
) -> pd.DataFrame:

    bo_lam_sach = BoLamSach(cau_hinh)
    return bo_lam_sach.lam_sach(df)


def thong_ke_lam_sach(
    truoc: pd.DataFrame,
    sau: pd.DataFrame
) -> dict[str, int]:
    """Thong ke cac khuyet tat du lieu da duoc xu ly."""

    if not isinstance(truoc, pd.DataFrame) or not isinstance(sau, pd.DataFrame):
        raise TypeError("Dau vao phai la pandas DataFrame.")

    # So ban ghi da loai bo.
    ban_ghi_trung = max(0, len(truoc) - len(sau))

    cot_chung = [
        cot for cot in truoc.columns
        if cot in sau.columns
    ]

    # Tao khoa dong bang index va thu tu xuat hien.
    # Cach nay ho tro ca DataFrame co index trung lap.
    def tao_khoa(df: pd.DataFrame) -> pd.DataFrame:
        tam = pd.DataFrame(index=df.index)
        tam["_index_goc"] = list(df.index)
        tam["_thu_tu"] = tam.groupby(
            "_index_goc", sort=False
        ).cumcount()
        tam.index = pd.MultiIndex.from_frame(
            tam[["_index_goc", "_thu_tu"]]
        )
        return tam

    khoa_truoc = tao_khoa(truoc)
    khoa_sau = tao_khoa(sau)

    khoa_chung = khoa_truoc.index.intersection(khoa_sau.index)

    truoc_ss = truoc.loc[khoa_truoc.index.isin(khoa_chung)].copy()
    sau_ss = sau.loc[khoa_sau.index.isin(khoa_chung)].copy()

    # Sap xep lai theo khoa dong de dam bao dung thu tu.
    truoc_ss.index = khoa_truoc.index[khoa_truoc.index.isin(khoa_chung)]
    sau_ss.index = khoa_sau.index[khoa_sau.index.isin(khoa_chung)]

    truoc_ss = truoc_ss.reindex(khoa_chung)
    sau_ss = sau_ss.reindex(khoa_chung)

    gia_tri_thieu = 0
    danh_muc_chuan_hoa = 0
    kieu_sai = 0

    for cot in cot_chung:
        a = truoc_ss[cot]
        b = sau_ss[cot]

        # Dem o du lieu moi duoc chuyen thanh NA.
        gia_tri_thieu += int((a.notna() & b.isna()).sum())

        # Dem so cot co thay doi kieu du lieu.
        if a.dtype != b.dtype:
            kieu_sai += 1

        # Dem gia tri danh muc da thay doi.
        if (
            pd.api.types.is_object_dtype(b.dtype)
            or isinstance(b.dtype, pd.StringDtype)
        ):
            hop_le = a.notna() & b.notna()
            thay_doi = a.astype("string") != b.astype("string")
            danh_muc_chuan_hoa += int((hop_le & thay_doi).sum())

    return {
        "gia_tri_thieu": gia_tri_thieu,
        "ban_ghi_trung": ban_ghi_trung,
        "kieu_sai": kieu_sai,
        "danh_muc_chuan_hoa": danh_muc_chuan_hoa
    }
