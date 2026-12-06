
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


class LoiBieuDo(Exception):
    """Exception for chart generation errors."""


class BieuDo:
    """Create and save charts from a DataFrame."""

    def __init__(self, thu_muc_luu="reports/figures"):
        self.thu_muc_luu = Path(thu_muc_luu)
        self.thu_muc_luu.mkdir(parents=True, exist_ok=True)

    @property
    def duong_dan_luu(self):
        return self.thu_muc_luu

    def ve_histogram(self, df, cot):
        """Create a histogram for a numerical column."""
        if cot not in df.columns:
            raise LoiBieuDo(f"Column '{cot}' does not exist.")

        plt.figure(figsize=(8, 5))
        df[cot].dropna().hist(bins=20)

        plt.title(f"Distribution of {cot}")
        plt.xlabel(cot)
        plt.ylabel("Frequency")

        return self._luu_bieu_do(cot)

    def ve_bieu_do_cot(self, df, cot):
        """Create a bar chart for a categorical column."""
        if cot not in df.columns:
            raise LoiBieuDo(f"Column '{cot}' does not exist.")

        du_lieu = df[cot].value_counts().head(20)

        plt.figure(figsize=(8, 5))
        du_lieu.plot(kind="bar")

        plt.title(f"Distribution of {cot}")
        plt.xlabel(cot)
        plt.ylabel("Frequency")
        plt.xticks(rotation=45, ha="right")

        return self._luu_bieu_do(cot)

    def _luu_bieu_do(self, ten_file):
        """Save and close the current chart."""
        duong_dan = self.thu_muc_luu / f"{ten_file}.png"

        plt.tight_layout()
        plt.savefig(duong_dan, dpi=300)
        plt.close()

        return duong_dan

    def ve(self, df):
        """Automatically create charts based on column data types."""
        if not isinstance(df, pd.DataFrame):
            raise LoiBieuDo("Input must be a DataFrame.")

        cac_file = []

        try:
            for cot in df.columns:
                if pd.api.types.is_numeric_dtype(df[cot]):
                    cac_file.append(self.ve_histogram(df, cot))

                elif df[cot].nunique() <= 20:
                    cac_file.append(self.ve_bieu_do_cot(df, cot))

            return cac_file

        except Exception as e:
            plt.close("all")
            if isinstance(e, LoiBieuDo):
                raise
            raise LoiBieuDo(f"Cannot create chart: {e}") from e

    def __repr__(self):
        return f"BieuDo(thu_muc_luu='{self.thu_muc_luu}')"


def ve_bieu_do(
    df: pd.DataFrame,
    thu_muc_ra: str | Path
) -> list[Path]:
    """Public function required by the assignment."""
    bieu_do = BieuDo(thu_muc_ra)
    return bieu_do.ve(df)
