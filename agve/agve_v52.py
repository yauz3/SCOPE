"""
AGVE-v5.3 — v5.1-simple tahmin motoru + v5.2 yorumlanabilirlik katmani + v5.3 cift-paylasimli atif
(ikili siniflandirma). Sinif adi tarihsel nedenle AGVEv52'dir; paket icinde `agve.AGVE` olarak kullanilir.

v5.1 tahmini:  p(x) = 0.75 * FW_cal(x) + 0.125 * Full_cal(x) + 0.125 * Stump(x)

Kesin (yaklasiksiz) ayristirma — tum terimler toplandiginda p(x)'i BIREBIR verir:
    p(x) = 0.5
         + sum_j  phi_j(x_j)              ozellik j'nin toplamsal katkisi  (FW 1B + Stump)
         + sum_ab psi_ab(x_a, x_b)        2B etkilesim ciftleri (FW; aday havuzundan RASTGELE secilen
                                           etkilesim alt-uzayi; 1B/2B karisim orani LOO ile secilir)
         + chi(x)                          tam boyutlu benzerlik uzmani (Full) katkisi
         + kappa(x)                        kalibrasyon (LOO sicaklik) duzeltmesi; kalibre katkilarda 0
    phi_j   = 0.75 * (f_j(x_j) - 0.5 m_j) + 0.125 * (s_j(x_j) - 0.5 u_j)
              f_j : FW'nin j. ozellik bileseni (tum alt-kume/keskinlik ortalamasi), m_j kutlesi
              s_j : Stump'in j. ozellik esiklerinin toplami, u_j kutlesi
    phi_j yalnizca x_j'ye baglidir -> "sekil egrisi" (GAM shape function) olarak cizilebilir.
    kappa, ham toplamsal skoru kalibre olasiliga ceviren monoton duzeltmedir; siralamayi degistirmez.

Kullanim:
    m = AGVEv52().fit(X, y, feature_names=names)
    e = m.explain(x)                 # dict: katkilar, ciftler, prototipler, kurallar, OOD
    print(m.explain_text(x))
    m.shape_function(j)              # (grid, phi_j(grid))
    m.plot_shapes("sekil.png"); m.plot_explanation(x, "aciklama.png")
    m.global_importance()
"""
import numpy as np
from .agve_v5x import AGVEv51

NEUTRAL = 0.5


class AGVEv52(AGVEv51):

    def fit(self, X, y, feature_names=None):
        X = np.asarray(X, float)
        super().fit(X, y)
        if len(self.classes_) != 2:
            raise ValueError("AGVE-v5.2 aciklamalari ikili siniflandirma icindir.")
        self.X_train_, self.y_train_ = X, (np.asarray(y) == self.classes_[1]).astype(int)
        self.feature_names_ = [str(f) for f in feature_names] if feature_names is not None else [f"x{j}" for j in range(X.shape[1])]
        self.lo_, self.hi_ = X.min(0), X.max(0)
        return self

    # ------------------------------------------------------------ FW bilesenleri
    def _fw_components(self, X):
        """FW ham skoru: F (N x d) ozellik bilesenleri, Pp (N x m) cift bilesenleri, kutleler."""
        fw = self.fw_
        N, d = X.shape
        F = np.zeros((N, d)); mass = np.zeros(d)
        pairs = list(fw.pairs_) if fw.pairs_ else []
        share = fw.share_ if pairs else 0.0
        Pp = np.zeros((N, len(pairs))); pmass = np.zeros(len(pairs))
        for lw, (k, cores) in zip(fw.level_w_, fw.levels_):
            for c in cores:
                a = lw / len(cores)
                P1 = c.post1(X)[:, 1, :]                          # N x d
                F += a * (1 - share) * c.w[None, :] * P1
                mass += a * (1 - share) * c.w
                if pairs and share > 0:
                    P2 = c.post2(X, pairs)[:, 1, :]               # N x m
                    Pp += a * share / len(pairs) * P2
                    pmass += a * share / len(pairs)
        return F, mass, Pp, pmass, pairs

    # ------------------------------------------------------------ Stump bilesenleri
    def _stump_components(self, X):
        st = self.stump_; N, d = X.shape
        S = np.zeros((N, d)); mass = np.zeros(d)
        if st.empty_:
            return S, mass
        z = (X[:, st.J_] - st.T_[None]) / (st.tau * st.S_[None])
        s = 1 / (1 + np.exp(-np.clip(z, -50, 50)))
        contrib = ((1 - s) * st.PL_ + s * st.PR_) * st.W_[None]
        for j in np.unique(st.J_):
            m = st.J_ == j
            S[:, j] = contrib[:, m].sum(1); mass[j] = st.W_[m].sum()
        return S, mass

    # ------------------------------------------------------------ ayristirma
    def decompose(self, X):
        """Her ornek icin kesin ayristirma. Donus: dict (N x d, N x m, N, N, N)."""
        X = np.atleast_2d(np.asarray(X, float))
        w = self.w_
        F, fm, Pp, pm, pairs = self._fw_components(X)
        S, sm = self._stump_components(X)
        phi = w[0] * (F - NEUTRAL * fm[None]) + w[2] * (S - NEUTRAL * sm[None])
        psi = w[0] * (Pp - NEUTRAL * pm[None])
        full = self.full_.predict_proba(X)[:, 1]
        chi = w[1] * (full - NEUTRAL)
        p = self.predict_proba(X)[:, 1]
        raw = NEUTRAL + phi.sum(1) + psi.sum(1) + chi
        kappa = p - raw
        # Kalibre katkilar: kalibrasyon (sicaklik) monoton bir olcekleme oldugu icin, ham katkilar
        # r = (p - 0.5) / (raw - 0.5) oraniyla olceklenir -> toplam yine BIREBIR p - 0.5, kappa = 0.
        # Isaretler ve goreli buyuklukler korunur.
        dev = raw - NEUTRAL
        r = np.where(np.abs(dev) > 1e-9, (p - NEUTRAL) / np.where(np.abs(dev) > 1e-9, dev, 1.0), 1.0)
        return dict(phi=phi, psi=psi, pairs=pairs, chi=chi, kappa=kappa, p=p, raw=raw, scale=r,
                    phi_cal=phi * r[:, None], psi_cal=psi * r[:, None], chi_cal=chi * r)

    def feature_attributions(self, X, pairs="split"):
        """Ozellik basina kalibre katki (N x d).
        pairs="split": her 2B cift katkisi psi_ab iki ozellige esit paylastirilir (etkilesim terimleri
        icin standart dagitim); pairs="none": yalnizca toplamsal phi_j.
        Tam-boyut uzmani (chi) ozelliklere dagitilmaz; ayrica raporlanir."""
        D = self.decompose(X)
        A = D["phi_cal"].copy()
        if pairs == "split" and len(D["pairs"]):
            for k, (a, b) in enumerate(D["pairs"]):
                A[:, a] += 0.5 * D["psi_cal"][:, k]; A[:, b] += 0.5 * D["psi_cal"][:, k]
        return A

    # ------------------------------------------------------------ sekil egrileri
    def shape_function(self, j, grid=None, n_grid=200, pad=0.25):
        """phi_j(x_j): ozellik j'nin katkisi (olasilik birimi). Diger ozelliklerden bagimsizdir."""
        lo, hi = self.lo_[j], self.hi_[j]; span = (hi - lo) or 1.0
        if grid is None:
            grid = np.linspace(lo - pad * span, hi + pad * span, n_grid)
        grid = np.asarray(grid, float)
        # v1 paketi: yalnizca ozellik j hesaplanir (eskiden tum d ozellik hesaplanip j seciliyordu; sonuc ayni)
        fw = self.fw_; share = fw.share_ if fw.pairs_ else 0.0
        Fj = np.zeros(len(grid)); mj = 0.0
        for lw, (k, cores) in zip(fw.level_w_, fw.levels_):
            a = lw / len(cores)
            for c in cores:
                Fj += a * (1 - share) * c.w[j] * c.post1_j(grid, j)[:, 1]
                mj += a * (1 - share) * c.w[j]
        X = np.tile(self.X_train_.mean(0), (len(grid), 1)); X[:, j] = grid
        S, sm = self._stump_components(X)
        w = self.w_
        return grid, w[0] * (Fj - NEUTRAL * mj) + w[2] * (S[:, j] - NEUTRAL * sm[j])

    def global_importance(self):
        """Egitim verisi uzerinde ortalama |phi_j| (olasilik birimi), buyukten kucuge."""
        d = self.decompose(self.X_train_)
        imp = np.abs(d["phi"]).mean(0)
        order = np.argsort(-imp)
        return [(self.feature_names_[j], float(imp[j])) for j in order]

    # ------------------------------------------------------------ yerel aciklama
    def prototypes(self, x, k=3):
        """Full uzmaninin kernel benzerligine gore en yakin egitim ornekleri."""
        x = np.atleast_2d(np.asarray(x, float))
        D = self.full_._D2(x, self.full_.X_)[0] / self.full_.med_
        sim = np.exp(-D)
        order = np.argsort(-sim)[:k]
        return [dict(index=int(i), label=self.classes_[self.y_train_[i]], similarity=float(sim[i])) for i in order]

    def rules(self, x, k=3):
        """Bu ornek icin en etkili yumusak esik kurallari (Stump)."""
        st = self.stump_
        if st.empty_:
            return []
        x = np.asarray(x, float).ravel()
        z = (x[st.J_] - st.T_) / (st.tau * st.S_)
        s = 1 / (1 + np.exp(-np.clip(z, -50, 50)))
        pc = (1 - s) * st.PL_ + s * st.PR_
        eff = self.w_[2] * st.W_ * (pc - NEUTRAL)
        out = []
        for i in np.argsort(-np.abs(eff))[:k]:
            j = st.J_[i]; side = ">" if s[i] >= 0.5 else "<="
            out.append(dict(rule=f"{self.feature_names_[j]} {side} {st.T_[i]:.4g}",
                            p_class1=float(pc[i]), effect=float(eff[i])))
        return out

    def ood_flags(self, x, min_distance=0.25, k=5):
        """Egitim araliginin disindaki ozellikler. distance = aralik disi uzaklik / aralik genisligi.
        Kucuk n'de aralik dar oldugundan yalnizca belirgin (>= min_distance) asimlar raporlanir."""
        x = np.asarray(x, float).ravel(); span = np.where(self.hi_ > self.lo_, self.hi_ - self.lo_, 1.0)
        dist = (np.maximum(0, x - self.hi_) + np.maximum(0, self.lo_ - x)) / span
        idx = [j for j in np.argsort(-dist) if dist[j] >= min_distance][:k]
        return [dict(feature=self.feature_names_[j], value=float(x[j]),
                     train_range=(float(self.lo_[j]), float(self.hi_[j])), distance=float(dist[j])) for j in idx]

    def explain(self, x, top=5, calibrated=True, pairs="split"):
        """calibrated=True: katkilar kalibre olasilik olcegindedir (kalibrasyon terimi 0).
        calibrated=False: ham toplamsal skor + ayri kalibrasyon terimi.
        pairs="split" (varsayilan, v5.3 sadakat testinde secildi): 2B cift katkilari iki ozellige esit
        paylastirilir, ozellik katkilarina dahil olur; pairs="separate": ayri kalem olarak gosterilir."""
        x = np.asarray(x, float).ravel()
        d = self.decompose(x[None])
        if calibrated:
            d = dict(d, phi=d["phi_cal"], psi=d["psi_cal"], chi=d["chi_cal"], kappa=np.zeros(1))
        split = pairs == "split"
        phi = d["phi"][0].copy()
        if split:
            for k, (a, b) in enumerate(d["pairs"]):
                phi[a] += 0.5 * d["psi"][0][k]; phi[b] += 0.5 * d["psi"][0][k]
        order = np.argsort(-np.abs(phi))
        feats = [dict(feature=self.feature_names_[j], value=float(x[j]), contribution=float(phi[j])) for j in order[:top]]
        rest = float(phi[order[top:]].sum()) if len(order) > top else 0.0
        pairs = [dict(pair=(self.feature_names_[a], self.feature_names_[b]), contribution=float(v))
                 for (a, b), v in sorted(zip(d["pairs"], d["psi"][0]), key=lambda t: -abs(t[1]))[:3]]
        return dict(p=float(d["p"][0]), predicted=self.classes_[int(d["p"][0] > 0.5)], baseline=NEUTRAL,
                    features=feats, other_features=rest, pairs=pairs, pairs_split=split,
                    pairs_total=0.0 if split else float(d["psi"][0].sum()),
                    full_similarity=float(d["chi"][0]), calibration=float(d["kappa"][0]),
                    prototypes=self.prototypes(x), rules=self.rules(x), out_of_range=self.ood_flags(x))

    def explain_text(self, x, top=5, calibrated=True, pairs="split"):
        e = self.explain(x, top, calibrated, pairs)
        L = [f"Tahmin: {e['predicted']}  (P(sinif={self.classes_[1]}) = {e['p']:.3f}, baslangic {e['baseline']:.2f})",
             "Ozellik katkilari:"]
        L += [f"  {f['feature']:>20s} = {f['value']:<10.4g} {f['contribution']:+.3f}" for f in e["features"]]
        L += [f"  {'diger ozellikler':>20s}              {e['other_features']:+.3f}",
              *([] if e["pairs_split"] else [f"  {'2B etkilesimler':>20s}              {e['pairs_total']:+.3f}"]),
              f"  {'tam-boyut benzerlik':>20s}              {e['full_similarity']:+.3f}",
              *([f"  {'kalibrasyon':>20s}              {e['calibration']:+.3f}"] if not calibrated else []),
              "En benzer egitim ornekleri: " + ", ".join(f"#{p['index']} ({p['label']}, {p['similarity']:.2f})" for p in e["prototypes"]),
              "Etkili kurallar: " + "; ".join(f"{r['rule']} -> P={r['p_class1']:.2f}" for r in e["rules"])]
        if e["out_of_range"]:
            L.append("UYARI (egitim araligi disi): " + ", ".join(
                f"{o['feature']}={o['value']:.4g} (aralik {o['train_range'][0]:.4g}-{o['train_range'][1]:.4g})" for o in e["out_of_range"]))
        return "\n".join(L)

    # ------------------------------------------------------------ grafikler
    def plot_shapes(self, path, features=None, n_cols=3):
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        if features is None:
            idx = {n: j for j, n in enumerate(self.feature_names_)}
            features = [idx[n] for n, _ in self.global_importance()[:6]]
        n_rows = int(np.ceil(len(features) / n_cols))
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(4.2 * n_cols, 3.2 * n_rows), squeeze=False)
        for ax, j in zip(axes.ravel(), features):
            g, v = self.shape_function(j)
            ax.axvspan(self.lo_[j], self.hi_[j], color="0.93", zorder=0, label="egitim araligi")
            ax.plot(g, v, color="k", lw=2)
            ax.axhline(0, color="0.5", lw=0.8, ls="--")
            for c, col in [(0, "tab:blue"), (1, "tab:red")]:
                xs = self.X_train_[self.y_train_ == c, j]
                ax.plot(xs, np.full(len(xs), ax.get_ylim()[0]), "|", color=col, ms=14, mew=2,
                        label=f"egitim: {self.classes_[c]}")
            ax.set_title(self.feature_names_[j]); ax.set_ylabel("katki (olasilik)")
        for ax in axes.ravel()[len(features):]:
            ax.axis("off")
        axes.ravel()[0].legend(fontsize=7, loc="best")
        fig.suptitle("AGVE-v5.2 sekil egrileri  (phi_j > 0: sinif " + str(self.classes_[1]) + " yonunde)")
        fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
        return path

    def plot_explanation(self, x, path, top=8, calibrated=True, pairs="split"):
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        e = self.explain(x, top, calibrated, pairs)
        pl = [] if e["pairs_split"] else ["2B etkilesimler"]; pv = [] if e["pairs_split"] else [e["pairs_total"]]
        labels = [f"{f['feature']} = {f['value']:.3g}" for f in e["features"]] + \
                 ["diger ozellikler"] + pl + ["tam-boyut benzerlik"] + ([] if calibrated else ["kalibrasyon"])
        vals = [f["contribution"] for f in e["features"]] + [e["other_features"]] + pv + [e["full_similarity"]] + \
               ([] if calibrated else [e["calibration"]])
        fig, ax = plt.subplots(figsize=(7, 0.45 * len(vals) + 1.5))
        start = e["baseline"]
        for i, (lab, v) in enumerate(zip(labels, vals)):
            ax.barh(i, v, left=start, color="tab:red" if v > 0 else "tab:blue")
            ax.text(start + v, i, f" {v:+.3f}", va="center", fontsize=8, ha="left" if v >= 0 else "right")
            start += v
        ax.axvline(e["baseline"], color="0.5", ls="--", lw=0.8); ax.axvline(e["p"], color="k", lw=1.5)
        ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels); ax.invert_yaxis()
        ax.set_xlabel(f"P(sinif = {self.classes_[1]})"); ax.set_title(f"Tahmin: {e['predicted']}  (p = {e['p']:.3f})")
        fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)
        return path
