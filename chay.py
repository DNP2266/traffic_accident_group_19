import argparse
import logging
import sys

from pathlib import Path

from ten_goi import (
    nap_du_lieu,
    lam_sach,
    thong_ke_lam_sach,
    tong_hop,
    tra_loi_cau_hoi,
    ve_bieu_do
)


def tao_parser():
    """Tao bo phan tich tham so dong lenh."""

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--giai-doan",
        choices=["nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca"],
        default="tat-ca"
    )

    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml"
    )

    return parser


def main():
    """Dieu phoi cac giai doan xu ly du lieu."""

    args = tao_parser().parse_args()

    try:
        # 1. Doc cau hinh
        # 2. Nap du lieu
        # 3. Lam sach
        # 4. Phan tich
        # 5. Ve bieu do

        pass

    except Exception as e:
        print(f"[loi] {e}")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
