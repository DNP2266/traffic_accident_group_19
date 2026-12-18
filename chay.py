
import argparse
import logging
import sys
import yaml
from pathlib import Path

from src.ten_goi import (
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


def doc_cau_hinh(duong_dan):
    """Doc tep cau hinh YAML."""

    with open(duong_dan, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def cau_hinh_logging():
    """Cau hinh ghi nhat ky."""

    thu_muc = Path("ket_qua")
    thu_muc.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=thu_muc / "nhat_ky.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8"
    )


def nap_va_hop_nhat(cau_hinh):
    """Nap va hop nhat hai nguon du lieu."""

    duong_dan = cau_hinh["duong_dan"]["du_lieu"]

    tai_nan = nap_du_lieu(duong_dan["tai_nan"])
    phuong_tien = nap_du_lieu(duong_dan["phuong_tien"])

    cot_tai_nan = cau_hinh["nguon_du_lieu"]["tai_nan"]["cot_su_dung"]
    cot_phuong_tien = cau_hinh["nguon_du_lieu"]["phuong_tien"]["cot_su_dung"]

    tai_nan = tai_nan[cot_tai_nan]
    phuong_tien = phuong_tien[cot_phuong_tien]

    # Loai bo ban ghi trung lap
    cau_hinh_trung = cau_hinh["lam_sach"]["trung_lap"]

    tai_nan = tai_nan.drop_duplicates(
        subset=cau_hinh_trung["tai_nan"],
        keep=cau_hinh_trung["giu_lai"]
    )

    phuong_tien = phuong_tien.drop_duplicates(
        subset=cau_hinh_trung["phuong_tien"],
        keep=cau_hinh_trung["giu_lai"]
    )

    # Hop nhat hai bang
    cau_hinh_ghep = cau_hinh["hop_nhat"]

    df = phuong_tien.merge(
        tai_nan,
        how=cau_hinh_ghep["kieu"],
        on=cau_hinh_ghep["khoa"],
        validate=cau_hinh_ghep["validate"],
        suffixes=tuple(cau_hinh_ghep["hau_to_cot"])
    )

    return df


def chay_giai_doan_nap(cau_hinh):
    """Thuc hien giai doan nap du lieu."""

    df = nap_va_hop_nhat(cau_hinh)

    thu_muc = Path(cau_hinh["duong_dan"]["du_lieu"]["trung_gian"])
    thu_muc.mkdir(parents=True, exist_ok=True)

    duong_dan = thu_muc / "du_lieu_da_ghep.csv"
    df.to_csv(duong_dan, index=False, encoding="utf-8")

    logging.info("Nap du lieu: %d dong", len(df))

    return df


def chay_giai_doan_lam_sach(cau_hinh):
    """Thuc hien lam sach rieng hai bang tai_nan va phuong_tien."""

    duong_dan = cau_hinh["duong_dan"]["du_lieu"]

    # 1. Nap hai DataFrame tu cau hinh.
    df_tai_nan = nap_du_lieu(duong_dan["tai_nan"])
    df_phuong_tien = nap_du_lieu(duong_dan["phuong_tien"])

    # 2. Lam sach rieng tung DataFrame.
    tai_nan_sau = lam_sach(df_tai_nan, cau_hinh)
    phuong_tien_sau = lam_sach(df_phuong_tien, cau_hinh)

    # 3. Thong ke lam sach rieng tung bang.
    thong_ke_tai_nan = thong_ke_lam_sach(
        df_tai_nan, tai_nan_sau
    )

    thong_ke_phuong_tien = thong_ke_lam_sach(
        df_phuong_tien, phuong_tien_sau
    )

    # 4. Tao thu muc luu du lieu.
    thu_muc_ra = Path(duong_dan["da_lam_sach"]).parent
    thu_muc_ra.mkdir(parents=True, exist_ok=True)

    # 5. Luu hai DataFrame rieng biet.
    tai_nan_sau.to_csv(
        thu_muc_ra / "tai_nan_da_lam_sach.csv",
        index=False,
        encoding="utf-8"
    )

    phuong_tien_sau.to_csv(
        thu_muc_ra / "phuong_tien_da_lam_sach.csv",
        index=False,
        encoding="utf-8"
    )

    # 6. Ghi nhat ky.
    logging.info(
        "Lam sach tai nan: %d -> %d dong",
        len(df_tai_nan), len(tai_nan_sau)
    )

    logging.info(
        "Lam sach phuong tien: %d -> %d dong",
        len(df_phuong_tien), len(phuong_tien_sau)
    )

    logging.info("Thong ke tai nan: %s", thong_ke_tai_nan)
    logging.info("Thong ke phuong tien: %s", thong_ke_phuong_tien)

    # 7. In ket qua.
    for ten, truoc, sau, thong_ke in [
        ("TAI NAN", df_tai_nan, tai_nan_sau, thong_ke_tai_nan),
        ("PHUONG TIEN", df_phuong_tien, phuong_tien_sau,
         thong_ke_phuong_tien)
    ]:
        print(f"\n===== THONG KE LAM SACH {ten} =====")

        for muc, so_luong in thong_ke.items():
            print(f"{muc}: {so_luong}")

        print(f"So dong truoc lam sach: {len(truoc)}")
        print(f"So dong sau lam sach: {len(sau)}")

    return {
        "tai_nan": tai_nan_sau,
        "phuong_tien": phuong_tien_sau
    }



def chay_giai_doan_phan_tich(cau_hinh):
    """Thuc hien giai doan phan tich du lieu."""

    duong_dan = cau_hinh["duong_dan"]["du_lieu"]["da_lam_sach"]
    df = nap_du_lieu(duong_dan)

    ket_qua = tra_loi_cau_hoi(df)

    logging.info("Hoan thanh phan tich")

    return df, ket_qua


def chay_giai_doan_bieu_do(cau_hinh, df):
    """Thuc hien giai doan ve bieu do."""

    thu_muc = cau_hinh["duong_dan"]["ket_qua"]["hinh"]

    danh_sach_hinh = ve_bieu_do(df, thu_muc)

    logging.info("Da tao %d bieu do", len(danh_sach_hinh))

    return danh_sach_hinh


def main():
    """Dieu phoi cac giai doan xu ly du lieu."""

    args = tao_parser().parse_args()

    try:
        cau_hinh = doc_cau_hinh(args.cau_hinh)
        cau_hinh_logging()

        giai_doan = (
            ["nap", "lam-sach", "phan-tich", "bieu-do"]
            if args.giai_doan == "tat-ca"
            else [args.giai_doan]
        )

        df = None

        for buoc in giai_doan:

            if buoc == "nap":
                chay_giai_doan_nap(cau_hinh)

            elif buoc == "lam-sach":
                chay_giai_doan_lam_sach(cau_hinh)

            elif buoc == "phan-tich":
                df, ket_qua = chay_giai_doan_phan_tich(cau_hinh)

            elif buoc == "bieu-do":
                if df is None:
                    duong_dan = cau_hinh["duong_dan"]["du_lieu"]["da_lam_sach"]
                    df = nap_du_lieu(duong_dan)

                chay_giai_doan_bieu_do(cau_hinh, df)

            print(f"[xong] {buoc}")

        return 0

    except Exception:
        logging.exception("Loi khi chay chuong trinh")
        raise


if __name__ == "__main__":
    sys.exit(main())
