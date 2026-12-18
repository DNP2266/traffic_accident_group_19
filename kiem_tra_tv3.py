import json
from pathlib import Path
import pandas as pd
import numpy as np
from src.ten_goi.phan_tich import BoPhanTichTaiNan
from src.ten_goi.bieu_do import BangSoLieuBieuDo

base = Path("data/processed")
a = pd.read_csv(base/"tai_nan_da_lam_sach.csv", usecols=["Accident_Index","Accident_Severity","Year","Road_Type","Weather_Conditions","Number_of_Casualties","Time"], dtype={"Accident_Index":"string"})
v = pd.read_csv(base/"phuong_tien_da_lam_sach.csv", usecols=["Accident_Index","Vehicle_Reference","Age_of_Vehicle","Vehicle_Type","Year"], dtype={"Accident_Index":"string"})
v = v.loc[v["Year"].between(2005,2016)].drop(columns="Year")
df = a.merge(v, on="Accident_Index", validate="one_to_many")
del a,v
bo = BoPhanTichTaiNan(df)
del df
tv4 = BangSoLieuBieuDo(bo.du_lieu_cap_xe)
b1,b2,b3,b4,b5 = bo.bang_ket_qua.values()
rate = "ty_le_vu_nghiem_trong_pct"
h1,counts = tv4.bang_to_hop_tuoi_va_duong()
for _,r in b1.iterrows():
    i,j = r["nhom_tuoi_xe"],r["nhom_loai_duong"]
    assert r["so_vu"] == counts.loc[i,j]
    if pd.notna(h1.loc[i,j]):
        assert np.isclose(r[rate],h1.loc[i,j],atol=0.0001)
h2 = tv4.bang_loai_duong_va_khung_gio()
for _,r in b2.iterrows():
    if r["nhom_loai_duong"] in h2.columns:
        assert np.isclose(r[rate],h2.loc[r["khung_gio"],r["nhom_loai_duong"]],atol=0.0001)
for left,right,key,other in [(b3,tv4.bang_nhom_phuong_tien(),"nhom_phuong_tien","nhom_phuong_tien"),(b4,tv4.bang_dieu_kien_moi_truong(),"thoi_tiet_chuan","nhom_thoi_tiet"),(b5,tv4.bang_xu_huong_theo_nam(),"Year","nam")]:
    m=left.merge(right,left_on=key,right_on=other)
    assert len(m)==len(left)==len(right)
    assert (m.so_vu_x==m.so_vu_y).all()
    assert np.allclose(m[rate],m.ty_le_pct,atol=0.0001)
print("OK: 5 bang TV3 khop TV4")
del tv4
result=bo.tra_loi_cau_hoi()
print(json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2))
bo.luu_bang_csv("ket_qua/bang")
readme=Path("README.md")
text=readme.read_text()
start=text.index("## Ket qua chinh")
end=text.index("\n## ",start+3)
section="## Ket qua chinh\n\nKet qua tren mau ghep 2005–2016, dong bo quy tac phan nhom TV4. KSI la ty le vu Fatal/Serious, khong phai nguy co tai nan tren luu luong giao thong. Khong suy dien quan he nhan qua.\n\n"
section+="```json\n"+json.dumps(result,ensure_ascii=False,allow_nan=False,indent=2)+"\n```\n\n"
section+="Da doi chieu 5 bang voi TV4; H2 doi chieu 3 loai duong pho bien, H1 chi hien thi o du nguong TV4. Cac nhom thieu duoc loai khoi bang theo nhom, khong loai khoi tong so vu.\n\n"
for name,table in bo.bang_ket_qua.items():
    section+=f"- `{name}.csv`: {len(table)} dong.\n"
readme.write_text(text[:start]+section+"\n"+text[end:])
print("OK: CSV va README")
