
from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class LoiNapDuLieu(Exception):
    """Ngoai le khi co loi trong qua trinh nap du lieu."""


class BoNapDuLieu(ABC):
    """Lop co so cho cac bo nap du lieu."""

    def __init__(self, duong_dan: str | Path):
        self._duong_dan = Path(duong_dan)

        if not self._duong_dan.is_file():
            raise LoiNapDuLieu(
                f"Khong tim thay tep: {self._duong_dan}"
            )

    @property
    def duong_dan(self) -> Path:
        """Duong dan den tep du lieu."""
        return self._duong_dan

    @staticmethod
    def ho_tro(duong_dan: str | Path) -> bool:
        """Kiem tra tep co ton tai hay khong."""
        return Path(duong_dan).is_file()

    @abstractmethod
    def nap(self) -> pd.DataFrame:
        """Nap du lieu tu nguon cu the."""
        ...

    def __call__(self) -> pd.DataFrame:
        """Cho phep goi doi tuong nhu mot ham."""
        return self.nap()

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self._duong_dan})"


class NapCSV(BoNapDuLieu):
    """Doc du lieu tu tep CSV."""

    def nap(self) -> pd.DataFrame:
        try:
            return pd.read_csv(
                self.duong_dan,
                encoding="latin1",
                low_memory=False
            )
        except Exception as e:
            raise LoiNapDuLieu(
                f"Loi doc tep CSV {self.duong_dan}: {e}"
            ) from e


class NapExcel(BoNapDuLieu):
    """Doc du lieu tu tep Excel."""

    def nap(self) -> pd.DataFrame:
        try:
            return pd.read_excel(self.duong_dan)
        except Exception as e:
            raise LoiNapDuLieu(
                f"Loi doc tep Excel {self.duong_dan}: {e}"
            ) from e


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu tu tep CSV hoac Excel."""

    duong_dan = Path(duong_dan)
    dinh_dang = duong_dan.suffix.lower()

    if dinh_dang == ".csv":
        bo_nap = NapCSV(duong_dan)

    elif dinh_dang in [".xlsx", ".xls"]:
        bo_nap = NapExcel(duong_dan)

    else:
        raise LoiNapDuLieu(
            f"Dinh dang tep khong duoc ho tro: {dinh_dang}"
        )

    return bo_nap()
