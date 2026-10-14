"""
AGVE-v5.4o — asama A (OFAT) parametre aramasindan secilen ayarlar.

Arama: 29 acik, kimyasal OLMAYAN kesif veri seti; n = 4, 6, 10, 20; 2 tekrar; 232 hucre; 121 konfigurasyon.
Her konfigurasyon DEFAULT ile ayni hucrede (ayni destek, ayni sorgu, ayni tohum) eslestirildi.
Tox21/SIDER veya herhangi bir kimyasal veri bu secimde KULLANILMADI.

Secim olcutu (onceden belirlendi): eslestirilmis delta AUC'nin %95 bootstrap GA'si sifiri icermeyecek
VE veri seti duzeyinde Wilcoxon p < 0.05 olacak. Yalnizca iki parametre bu esigi gecti:

  fw_min_frac : 0.50 -> 0.25    delta +0.0022  GA [+0.0013, +0.0031]  24/29 veri seti  p = 8e-5
  fw_alpha    : -1.0 -> -2.0    delta +0.0006  GA [+0.0002, +0.0009]  19/29 veri seti  p = 0.011

Neden en iyi seviye degil (min_frac 0.15 delta +0.0032, alpha -3 delta +0.0010)?
  * Ikisi de monoton bir egilimin ucunda; uc degerler asama A'da test edilen en kucuk/en buyuk
    seviyeler oldugu icin daha uc noktalarda ne oldugu bilinmiyor.
  * min_frac 0.15, n=20'de alt-kume seviyesi sayisini 11'den 18'e cikarir: ~1.6x daha yavas.
    AGVE zaten Tox21'de RF'den yavas; 0.25 kazancin %70'ini maliyetin yarisiyla verir.
  * Onceden belirlenmis sadelik tercihi: esdegere yakin secenekler arasinda DEFAULT'a yakin olan.
FULL uzmaninin alt-kume ayarlari degistirilmedi: full_min_frac ve full_alpha icin hicbir seviye
anlamli degildi (en iyi delta +0.0001, GA sifiri iceriyor).

Anlamsiz cikan 28 parametre (varsayilan korundu) — bu da bir bulgudur: model bu eksenlerde duyarsiz.
Negatif yonde anlamli cikanlar varsayilanin dogrulugunu destekliyor:
  fw_min_frac=1.0 (-0.0066), w_full=0.4 (-0.0055), fw_sep_power=3.0 (-0.0054),
  fw_scale_source="pool" (-0.0041), fw_pool="geo" (-0.0039), fw_feat_sharp="none" (-0.0029),
  fw_pair_select="loo" (-0.0027), fw_one_se=False (-0.0017).
"""
OPT_FW = dict(min_frac=0.25, alpha=-2.0)
OPT_FULL = {}
OPT_STUMP = {}
OPT_WEIGHTS = None                     # uzman agirliklari degismedi (0.75 / 0.125 / 0.125)

# Asama A'da en iyi ama secilmeyen alternatif (kosmak isterseniz: AGVE(optimized="aggressive"))
AGGRESSIVE_FW = dict(min_frac=0.15, alpha=-3.0)

PROVENANCE = dict(
    stage="A (OFAT)", datasets=29, cells=232, sizes=[4, 6, 10, 20], reps=2, configs=121,
    metric="paired delta ROC-AUC vs DEFAULT", rule="95% BCa CI excludes 0 and dataset-level Wilcoxon p<0.05",
    chemical_data_used=False,
)
