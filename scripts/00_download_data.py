"""
00_download_data.py — veriyi ve yayimlanmis sonuclari GitHub'dan SABIT commit ile indirir.

  * Tox21 ve SIDER CSV (MoleculeNet / Hu ve ark. SNAP surumu) -> ltorres97/FS-GCvTR @ commit (SHA256 dogrulanir)
  * FS-GCvTR yayimlanmis gorev-bazli sonuclari (FS-GCvTR, GIN, GCN, GraphSAGE; 5/10-shot) -> results-exp/*.txt
  * Meta-Mol gorev tanimlari (data/dataset.py) -> jiacai0101/Meta-Mol @ commit; 9/3 ve 21/6 bolmesi dogrulanir
Cikti: data/raw/*.csv, data/published/fsgcvtr_published.csv, data/published/metamol_dataset.py, data/download_manifest.json
  python scripts/00_download_data.py
"""
import os, sys, json, hashlib, re, urllib.request, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "configs", "benchmarks.json")))
RAW, PUB = os.path.join(ROOT, "data", "raw"), os.path.join(ROOT, "data", "published")
os.makedirs(RAW, exist_ok=True); os.makedirs(PUB, exist_ok=True)


def fetch(url, retries=3):
    for i in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception as e:
            if i == retries - 1:
                raise SystemExit(f"INDIRME HATASI: {url}\n  {e}")
            time.sleep(3)


def raw_url(repo_url, commit, path):
    owner_repo = repo_url.replace("https://github.com/", "")
    return f"https://raw.githubusercontent.com/{owner_repo}/{commit}/{path}"


src = CFG["source_repo"]; man = {"source_repo": src["url"], "commit": src["commit"], "files": {}}
for fn, meta in src["files"].items():
    b = fetch(raw_url(src["url"], src["commit"], meta["path"]))
    h = hashlib.sha256(b).hexdigest()
    if h != meta["sha256"]:
        raise SystemExit(f"SHA256 UYUSMUYOR: {fn} (beklenen {meta['sha256'][:12]}, gelen {h[:12]})")
    open(os.path.join(RAW, fn), "wb").write(b)
    man["files"][fn] = h; print(f"[ok] {fn}  ({len(b)/1e6:.1f} MB, sha256 dogrulandi)")

# yayimlanmis FS-GCvTR sonuclari
rows = []
for model in src["published_models"]:
    for d in ["tox21", "sider"]:
        for k in [5, 10]:
            path = f"{src['published_results_dir']}/mean-{model}_{d}_{k}.txt"
            try:
                txt = fetch(raw_url(src["url"], src["commit"], path)).decode()
            except SystemExit:
                print(f"[uyari] yok: {path}"); continue
            means = [float(x) for x in re.findall(r"Mean:([0-9.]+)", txt)]
            test = CFG["datasets"][d]["test_tasks"]
            if len(means) != len(test):
                print(f"[uyari] {path}: {len(means)} gorev ortalamasi bulundu (beklenen {len(test)}) - atlandi"); continue
            # FS-GCvTR dongusu son gorevden basa dogru ilerler: ilk ortalama = son test gorevi
            for task, m in zip(reversed(test), means):
                rows.append(f"{d},{k},{model},{task},{m:.5f}")
open(os.path.join(PUB, "fsgcvtr_published.csv"), "w").write("dataset,shot,model,task,roc_auc\n" + "\n".join(rows) + "\n")
print(f"[ok] FS-GCvTR yayimlanmis sonuclari: {len(rows)} gorev-satiri")

# --- kilitli dis dogrulama veri seti (istege bagli: --with-locked)
if "--with-locked" in sys.argv and "locked_external" in CFG:
    lk = CFG["locked_external"]
    for fn, meta in lk["files"].items():
        b = fetch(raw_url(lk["repo"], lk["commit"], meta["path"]))
        h = hashlib.sha256(b).hexdigest()
        if h != meta["sha256"]:
            raise SystemExit(f"SHA256 UYUSMUYOR: {fn}")
        open(os.path.join(RAW, fn), "wb").write(b)
        man["files"][fn] = h
        print(f"[ok] {fn} (KILITLI dis dogrulama, {len(b)/1e6:.1f} MB, sha256 dogrulandi)")
    # gorev secimi: her sinifta >=30 molekul olan gorevlerden sabit tohumla 20 gorev
    import pandas as pd, numpy as np
    df = pd.read_csv(os.path.join(RAW, "toxcast.csv"))
    tasks = [c for c in df.columns if c != "smiles"]
    ok = [c for c in tasks if min(int((df[c] == 0).sum()), int((df[c] == 1).sum())) >= 30]
    sel = sorted(np.random.default_rng(20261001).choice(ok, 20, replace=False).tolist())
    keep = ["smiles"] + sel
    df[keep].to_csv(os.path.join(RAW, "toxcast.csv"), index=False)
    CFG["datasets"]["toxcast"]["test_tasks"] = list(range(10, 20))
    CFG["datasets"]["toxcast"]["n_tasks"] = 20
    json.dump(CFG, open(os.path.join(ROOT, "configs", "benchmarks.json"), "w"), indent=2, ensure_ascii=False)
    man["locked_external"] = dict(repo=lk["repo"], commit=lk["commit"], selected_tasks=sel,
                                  test_tasks=sel[10:], selection_seed=20261001)
    print(f"[ok] ToxCast: {len(ok)} uygun gorevden 20 gorev secildi; son 10'u TEST (kilitli)")

mm = CFG["metamol_repo"]
b = fetch(raw_url(mm["url"], mm["commit"], mm["provenance_file"]))
open(os.path.join(PUB, "metamol_dataset.py"), "wb").write(b)
txt = b.decode(errors="ignore")
ok_t = "'tox21': ['Tox21', 'tox21', 'tox21', -1, slice(0, 12), 9, 3]" in txt
ok_s = "'sider': ['SIDER', 'sider', 'sider', 0, slice(1, 28), 21, 6]" in txt
print(f"[{'ok' if ok_t and ok_s else 'UYARI'}] Meta-Mol gorev bolmesi: Tox21 9/3 {'ayni' if ok_t else 'FARKLI'}, "
      f"SIDER 21/6 {'ayni' if ok_s else 'FARKLI'} (son N gorev = meta-test)")
man["metamol"] = {"repo": mm["url"], "commit": mm["commit"], "split_verified": bool(ok_t and ok_s)}
man["downloaded"] = time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(man, open(os.path.join(ROOT, "data", "download_manifest.json"), "w"), indent=2)
print("Bitti -> data/raw, data/published, data/download_manifest.json")
