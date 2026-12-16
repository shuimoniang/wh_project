"""Check report embedding, matched denominators, paired rows and data provenance."""
import base64
import csv
import math
import re
from pathlib import Path

root=Path("results/post_physics")
def rows(key):
    with (root/(key+".csv")).open() as f:
        return list(csv.DictReader(f))

def main():
    html=Path("report/summary.html").read_text()
    images=re.findall('<img [^>]*src="([^"]+)"',html)
    assert all(x.startswith("data:image/svg+xml;base64,") for x in images)
    for i in range(1,10):
        assert "图 "+str(i)+"　" in html
        assert "data:image/svg+xml;base64,"+base64.b64encode((root/f"fig{i}.svg").read_bytes()).decode() in images
    index={r["id"]:r for r in rows("index")}
    assert len(index)==99 and len(rows("windows"))==12
    assert all(Path(r[k]).exists() for r in rows("windows") for k in ["raw","evidence"])
    assert all(Path(r[k]).exists() for r in index.values() for k in ["qc","structure","run"])
    assert len(rows("rdf"))==960 and len(rows("peaks"))==36
    assert len(rows("elements"))==275
    assert all((r["Ge"]=="")== (r["system"]=="beta") for r in rows("elements"))
    assert len(rows("audit"))==14 and len(rows("matched"))==1018
    for r in rows("matched"):
        assert float(r["lag_ps"])<=float(r["duration_ps"])/3+1e-10
        assert math.isclose(float(r["archived_A2"]),float(r["direct_A2"]),abs_tol=2e-13)
        assert int(r["origins"])==1+round((float(r["duration_ps"])-float(r["lag_ps"]))/0.03)
    assert max(float(r["slope_abs_difference"]) for r in rows("audit"))<1e-12
    selected=set()
    for g in rows("accuracy"):
        for seed in g["seeds"].split("/"):
            key,=[k for k,r in index.items() if all(g[c]==r[c] for c in ["reference","K","model"]) and r["seed"]==seed]
            assert index[key]["risk"]=="False" and index[key]["status"]=="released_per_seed"
            selected.add(key)
        assert float(g["log10_error"])>0
        r,=[t for t in rows("temperature") if t["source"]=="aimd" and t["reference"]==g["reference"] and t["K"]==g["K"]]
        assert math.isclose(math.exp(float(r["lnD"])),float(g["aimd"]))
    assert len(selected)==27 and set(index)-selected=={r["id"] for r in rows("excluded")}
    assert sum(r["risk"]=="True" for r in rows("excluded"))==52
    assert all(float(r["diagnostic_D"])>0 for r in rows("excluded"))
    assert len(rows("temperature"))==22 and len(rows("speed"))==3
    assert {r["id"] for r in rows("paired")}==set(index)
    assert len(rows("heat"))==1760 and len(rows("order"))==660 and len(rows("trial"))==24
    print(len(images),"embedded SVGs, nine postprocessing figures verified, all 99 seeds accounted for")

if __name__=="__main__":
    main()
