"""
Cac bo nap du lieu tai nan va phuong tien.
"""

import pandas as pd

from .lop_co_so import (
    BoNapDuLieu,
    TepKhongTonTaiError,
    DuLieuRongError,
    LoiNapDuLieuError
)

from .cau_hinh import CauHinhDuAn


class NapCSV(BoNapDuLieu):
    """Doc du lieu tu tep CSV."""

    def __init__(self, duong_dan, ma_hoa=None):
        super().__init__(duong_dan)
        self._ma_hoa = ma_hoa or ["utf-8-sig", "latin1"]

    def nap(self) -> pd.DataFrame:
        loi_cuoi = None

        for encoding in self._ma_hoa:
            try:
                df = pd.read_csv(
                    self.duong_dan,
                    encoding=encoding,
                    low_memory=False
                )

                if df.empty:
                    raise DuLieuRongError(
                        f"Tep khong co du lieu: {self.duong_dan}"
                    )

                return df

            except UnicodeDecodeError as e:
                loi_cuoi = e
                continue

            except DuLieuRongError:
                raise

            except Exception as e:
                raise LoiNapDuLieuError(
                    f"Loi doc CSV {self.duong_dan}: {e}"
                ) from e

        raise LoiNapDuLieuError(
            f"Khong the doc tep {self.duong_dan} "
            f"voi cac encoding {self._ma_hoa}. "
            f"Loi cuoi: {loi_cuoi}"
        )



class NapTaiNanCsv(NapCSV):
    """Nap du lieu tai nan giao thong."""

    def __init__(self, cau_hinh):
        duong_dan = cau_hinh.du_lieu_tho_tai_nan
        ma_hoa = cau_hinh.ma_hoa_thu_tu

        super().__init__(duong_dan, ma_hoa)



class NapPhuongTienCsv(NapCSV):
    """Nap du lieu phuong tien giao thong."""

    def __init__(self, cau_hinh):
        duong_dan = cau_hinh.du_lieu_tho_phuong_tien
        ma_hoa = cau_hinh.ma_hoa_thu_tu

        super().__init__(duong_dan, ma_hoa)




def nap_du_lieu() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Tu dong nap du lieu tai nan va phuong tien.

    Returns:
        df_tai_nan: Du lieu tai nan.
        df_phuong_tien: Du lieu phuong tien.
    """

    cau_hinh = CauHinhDuAn()

    df_tai_nan = NapTaiNanCsv(cau_hinh).nap()

    df_phuong_tien = NapPhuongTienCsv(cau_hinh).nap()

    return df_tai_nan, df_phuong_tien
