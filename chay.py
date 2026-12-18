import argparse
import logging
import os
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


class LoiChay(Exception):
    """Loi phat sinh trong qua trinh dieu phoi chuong trinh."""
    pass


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

    duong_dan = Path(duong_dan)

    if not duong_dan.is_file():
        raise LoiChay(
            f"Khong tim thay tep cau hinh: {duong_dan}"
        )

    try:
        with open(duong_dan, "r", encoding="utf-8") as f:
            cau_hinh = yaml.safe_load(f)

    except yaml.YAMLError as loi:
        raise LoiChay(
            f"Loi cu phap YAML trong tep {duong_dan}: {loi}"
        ) from loi

    if not isinstance(cau_hinh, dict):
        raise LoiChay(
            f"Noi dung tep cau hinh khong hop le: {duong_dan}"
        )

    return cau_hinh


def cau_hinh_logging():
    """Cau hinh ghi nhat ky."""

    thu_muc = Path("ket_qua")
    thu_muc.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=thu_muc / "nhat_ky.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8",
        force=True
    )


def nap_va_hop_nhat(cau_hinh):
    """Nap va hop nhat hai nguon du lieu."""

    duong_dan = cau_hinh["duong_dan"]["du_lieu"]

    tai_nan = nap_du_lieu(duong_dan["tai_nan"])
    phuong_tien = nap_du_lieu(duong_dan["phuong_tien"])

    cot_tai_nan = cau_hinh["nguon_du_lieu"]["tai_nan"]["cot_su_dung"]
    cot_phuong_tien = cau_hinh["nguon_du_lieu"]["phuong_tien"]["cot_su_dung"]

    try:
        tai_nan = tai_nan[cot_tai_nan]
    except KeyError as loi:
        raise LoiChay(
            f"Tep {duong_dan['tai_nan']} thieu cot: {loi}"
        ) from loi

    try:
        phuong_tien = phuong_tien[cot_phuong_tien]
    except KeyError as loi:
        raise LoiChay(
            f"Tep {duong_dan['phuong_tien']} thieu cot: {loi}"
        ) from loi

    # Loai bo ban ghi trung lap.
    cau_hinh_trung = cau_hinh["lam_sach"]["trung_lap"]

    tai_nan = tai_nan.drop_duplicates(
        subset=cau_hinh_trung["tai_nan"],
        keep=cau_hinh_trung["giu_lai"]
    )

    phuong_tien = phuong_tien.drop_duplicates(
        subset=cau_hinh_trung["phuong_tien"],
        keep=cau_hinh_trung["giu_lai"]
    )

    # Hop nhat hai bang.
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

    logging.info(
        "Giai doan nap: da hop nhat du lieu, so dong: %d, so cot: %d, tep: %s",
        len(df), len(df.columns), duong_dan
    )

    return df


def chay_giai_doan_lam_sach(cau_hinh):
    """Lam sach hai bang, sau do hop nhat va xuat ket qua."""

    duong_dan = cau_hinh["duong_dan"]["du_lieu"]

    # 1. Nap hai bang du lieu.
    df_tai_nan = nap_du_lieu(duong_dan["tai_nan"])
    df_phuong_tien = nap_du_lieu(duong_dan["phuong_tien"])

    # 2. Lam sach rieng tung bang.
    tai_nan_sau = lam_sach(df_tai_nan, cau_hinh)
    phuong_tien_sau = lam_sach(df_phuong_tien, cau_hinh)

    # 3. Thong ke lam sach.
    thong_ke_tai_nan = thong_ke_lam_sach(
        df_tai_nan, tai_nan_sau
    )

    thong_ke_phuong_tien = thong_ke_lam_sach(
        df_phuong_tien, phuong_tien_sau
    )

    # 4. Tao thu muc processed.
    duong_dan_ra = duong_dan["da_lam_sach"]

    for tep in duong_dan_ra.values():
        Path(tep).parent.mkdir(parents=True, exist_ok=True)

    # 5. Xuat hai bang da lam sach.
    tai_nan_sau.to_csv(
        duong_dan_ra["tai_nan"],
        index=False,
        encoding="utf-8"
    )

    phuong_tien_sau.to_csv(
        duong_dan_ra["phuong_tien"],
        index=False,
        encoding="utf-8"
    )

    # 6. Hop nhat hai bang da lam sach.
    cau_hinh_ghep = cau_hinh["hop_nhat"]

    df = phuong_tien_sau.merge(
        tai_nan_sau,
        how=cau_hinh_ghep["kieu"],
        on=cau_hinh_ghep["khoa"],
        validate=cau_hinh_ghep["validate"],
        suffixes=tuple(cau_hinh_ghep["hau_to_cot"])
    )
    


    # Xuat du lieu trung gian truoc khi lam sach.
    df_trung_gian = df_phuong_tien.merge(
        df_tai_nan,
        how=cau_hinh_ghep["kieu"],
        on=cau_hinh_ghep["khoa"],
        validate=cau_hinh_ghep["validate"],
        suffixes=tuple(cau_hinh_ghep["hau_to_cot"])
    )

    duong_dan_trung_gian = Path(duong_dan["trung_gian"])
    duong_dan_trung_gian.parent.mkdir(parents=True, exist_ok=True)

    df_trung_gian.to_csv(
        duong_dan_trung_gian,
        index=False,
        encoding="utf-8"
    )
    # 7. Xuat bang da hop nhat.
    df.to_csv(
        duong_dan_ra["da_ghep"],
        index=False,
        encoding="utf-8"
    )


    # 8. Ghi log.
    logging.info(
        "Du lieu trung gian: %d dong, %d cot",
        len(df_trung_gian), len(df_trung_gian.columns)
    )
    
    logging.info(
        "Lam sach tai nan: %d -> %d dong",
        len(df_tai_nan), len(tai_nan_sau)
    )
    logging.info("Thong ke tai nan: %s", thong_ke_tai_nan)

    logging.info(
        "Lam sach phuong tien: %d -> %d dong",
        len(df_phuong_tien), len(phuong_tien_sau)
    )
    logging.info("Thong ke phuong tien: %s", thong_ke_phuong_tien)

    logging.info(
        "Hop nhat: %d dong, %d cot",
        len(df), len(df.columns)
    )

    return df


def chay_giai_doan_phan_tich(cau_hinh):
    """Thuc hien giai doan phan tich du lieu."""

    duong_dan = cau_hinh["duong_dan"]["du_lieu"]["da_lam_sach"]

    if not Path(duong_dan).is_file():
        raise LoiChay(
            f"Khong tim thay tep du lieu da lam sach: {duong_dan}. "
            "Hay chay giai doan lam-sach truoc."
        )

    df = nap_du_lieu(duong_dan)

    ket_qua = tra_loi_cau_hoi(df)

    logging.info(
        "Hoan thanh phan tich: %d dong, %d cot",
        len(df), len(df.columns)
    )
    logging.info("Ket qua phan tich: %s", ket_qua)

    return df, ket_qua


def chay_giai_doan_bieu_do(cau_hinh, df):
    """Thuc hien giai doan ve bieu do."""

    thu_muc = cau_hinh["duong_dan"]["ket_qua"]["hinh"]

    danh_sach_hinh = ve_bieu_do(df, thu_muc)

    logging.info(
        "Da tao %d bieu do tai %s",
        len(danh_sach_hinh), thu_muc
    )

    return danh_sach_hinh


if __name__ == "__main__":

    # Xac dinh thu muc goc cua kho ma.
    THU_MUC_GOC = Path(__file__).resolve().parent

    # Moi duong dan tuong doi deu duoc tinh tu thu muc goc.
    os.chdir(THU_MUC_GOC)

    # Phan tich tham so dong lenh.
    args = tao_parser().parse_args()

    # Cau hinh logging truoc khi doc tep cau hinh.
    cau_hinh_logging()

    try:
        logging.info("===== BAT DAU CHUONG TRINH =====")
        logging.info("Giai doan duoc chon: %s", args.giai_doan)
        logging.info("Tep cau hinh: %s", args.cau_hinh)

        cau_hinh = doc_cau_hinh(args.cau_hinh)

        if args.giai_doan == "tat-ca":
            giai_doan = [
                "nap",
                "lam-sach",
                "phan-tich",
                "bieu-do"
            ]
        else:
            giai_doan = [args.giai_doan]

        df = None

        for buoc in giai_doan:

            logging.info("===== BAT DAU GIAI DOAN: %s =====", buoc)

            if buoc == "nap":
                chay_giai_doan_nap(cau_hinh)

            elif buoc == "lam-sach":
                df = chay_giai_doan_lam_sach(cau_hinh)

            elif buoc == "phan-tich":
                df, ket_qua = chay_giai_doan_phan_tich(cau_hinh)

            elif buoc == "bieu-do":
                if df is None:
                    duong_dan = cau_hinh["duong_dan"]["du_lieu"]["da_lam_sach"]

                    if not Path(duong_dan).is_file():
                        raise LoiChay(
                            f"Khong tim thay tep du lieu: {duong_dan}. "
                            "Hay chay giai doan lam-sach truoc."
                        )

                    df = nap_du_lieu(duong_dan)

                chay_giai_doan_bieu_do(cau_hinh, df)

            logging.info("===== HOAN THANH GIAI DOAN: %s =====", buoc)

            # Moi giai doan chi in dung mot dong.
            print(f"[xong] {buoc}")

        logging.info("===== CHUONG TRINH HOAN TAT =====")

        sys.exit(0)

    except Exception as loi:
        logging.exception("Chuong trinh gap loi")

        print(f"[LOI] {loi}", file=sys.stderr)

        sys.exit(1)
