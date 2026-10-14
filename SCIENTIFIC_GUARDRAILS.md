# Bilimsel guardraillar — bu calismada UYULMASI gerekenler

1. **Model dondurulmustur.** `configs/frozen_config.json` ve `agve/frozen.py`. Tox21/SIDER
   sonuclarina gore HICBIR cekirdek parametre degistirilmez. Degistirilirse tum sonuclar gecersizdir.
2. **Hipotezler onceden belirlendi.** `configs/hypotheses.json`. H1/H2/H3 disindaki her sonuc
   ikincil veya kesifseldir ve makalede oyle etiketlenmelidir.
3. **Cikarim birimi gorevdir.** 50 epizodu bagimsiz deney saymak yanlistir; once tekrarlarin
   ortalamasi alinir, sonra gorevler uzerinde eslestirilmis test yapilir.
4. **Izler karistirilmaz.**
   - yapi: yalnizca hedef gorevin destek molekulleri (ANA IDDIA)
   - transfer: + meta-egitim gorevlerinin etiket profili (IKINCIL)
   - on-egitimli: TabPFN
   - yayimlanmis: meta-egitimli/on-egitimli derin modeller
   AGVE-LP sonucu "Meta-Mol'u gectik" diye sunulamaz: RF-LP de ayni seviyededir.
5. **Soylenemeyecek cumleler.**
   - "Optimizasyon ultra-kucuk n rejimini iyilestirdi" (n=4'te kazanc +0.0001).
   - "Optimizasyon hem ayrimi hem kalibrasyonu iyilestirdi" (ECE kotulesiyor).
   - "AGVE her molekuler veri setinde daha iyi" (SIDER'da klasiklerle basa bas).
   - "AGVE en hizli model" (RF'den yavas; iddia 'on-egitim/GPU gerektirmez' olmali).
6. **Yenilik bantlari yanlilik kontrolu ister.** Her bantta pozitif orani raporlanir
   (`results/novelty/band_pos_rate.csv`). Bantlar arasinda sinif dengesi cok farkliysa yalnizca
   bant ICI model karsilastirmasi yorumlanir.
7. **Istifleyici test gorevinde yeniden egitilmez.** Meta-ogrenici yalnizca meta-egitim
   gorevlerinde egitilir; aksi halde sizinti olur.
8. **Hic bakilmamis bir dogrulama seti gereklidir.** Tox21/SIDER artik gorulmustur. MUV/ToxCast/
   FS-Mol'den biri kilitlenmeli, tek seferde calistirilmali ve sonuca gore model degistirilmemelidir.
9. **Negatif sonuclar saklanmaz.** SIDER'daki esitlik, kalibrasyon kaybi ve kaybedilen veri setleri
   raporlanir; bunlar uygulama alanini (applicability domain) tanimlar.
