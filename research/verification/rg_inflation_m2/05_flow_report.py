"""rg_inflation_m2 script 05 -- prints the unpooled flow tables (markdown) from PF_RG_INFLATION_M2_FLOW_TABLES.json, rg_stageA.json and rg_kpm_*.json.  Report only; no new computation.  Usage: python3 05_flow_report.py > tables.md"""
import json,glob
T=json.load(open("PF_RG_INFLATION_M2_FLOW_TABLES.json"));A=json.load(open("rg_stageA.json"));tab=T["tables"];comb=T["combined"]
f=lambda x:"—" if x is None else "%.5f"%x
print("| region | t~ | series | graph | R values | values | label (series) |\n|---|---|---|---|---|---|---|")
for k,v in tab.items():
    reg,tt,ser,g=k.split("|")
    if tt.endswith("4.0") :continue
    print("| %s | %s | %s | %s | %s | %s | %s |"%(reg,tt[3:],ser[7:],g,", ".join("%.3f"%r for r in v["R"]),", ".join(f(x) for x in v["values"]),T["series_labels"][k].split(" (")[0]))
print("\nCombined labels (t~=0.25, 1.0; report-only rows marked):\n| key | label | A | B |\n|---|---|---|---|")
for k,v in comb.items():
    if "t~=4.0" in k:continue
    print("| %s%s | %s | %s | %s |"%(k," (report-only)" if v["report_only"] else "",v["label"],v["A"].split(" (")[0],v["B"].split(" (")[0]))
