
import pandas as pd
from pandas.testing import assert_frame_equal

from src.ten_goi import lam_sach


def test_lam_sach():
    """Kiem thu ham lam_sach bang du lieu mau."""

    # 1. Tao du lieu mau
    df = pd.DataFrame({
        "Accident_Index": [
            "A001", "A002", "A003",
            "A004", "A005", "A006"
        ],
        "Speed_limit": [30, 30, None, 50, 50, None],
        "Road_Type": [
            "Single carriageway",
            "Single carriageway",
            "Single carriageway",
            "Dual carriageway",
            "Dual carriageway",
            "Dual carriageway"
        ],
        "Urban_or_Rural_Area": [
            "Urban",
            "Urban",
            "Urban",
            "Rural",
            "Rural",
            "Rural"
        ]
    })

    # Luu ban sao de kiem tra du lieu goc
    df_goc = df.copy(deep=True)

    print("===== DU LIEU BAN DAU =====")
    print(df)

    # 2. Goi ham lam sach
    df_sau = lam_sach(df)

    print("\n===== DU LIEU SAU LAM SACH =====")
    print(df_sau)

    # 3. Kiem tra kieu du lieu tra ve
    assert isinstance(df_sau, pd.DataFrame), \
        "Ket qua khong phai DataFrame"

    print("\n[PASS] Ket qua la DataFrame")

    # 4. Kiem tra khong thay doi du lieu goc
    assert_frame_equal(df, df_goc)

    print("[PASS] Khong thay doi DataFrame dau vao")

    # 5. Kiem tra tra ve DataFrame moi
    assert df_sau is not df, \
        "Ham lam sach da tra ve chinh DataFrame dau vao"

    print("[PASS] Tra ve DataFrame moi")

    # 6. Kiem tra tinh on dinh khi goi lai
    df_lan_2 = lam_sach(df)

    assert_frame_equal(df_sau, df_lan_2)

    print("[PASS] Hai lan lam sach cho ket qua giong nhau")

    # 7. In thong tin tong ket
    print("\n===== KET QUA KIEM THU =====")
    print(f"So dong ban dau: {len(df)}")
    print(f"So dong sau lam sach: {len(df_sau)}")
    print("Tat ca kiem thu deu thanh cong!")


if __name__ == "__main__":
    test_lam_sach()
