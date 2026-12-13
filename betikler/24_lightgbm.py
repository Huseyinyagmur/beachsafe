"""Adim 24 (Asama 4, Gorev 3): LightGBM ile karsilastirma.
Okur : veri/model_veri.parquet, veri/olcum_gecmisi.parquet (21), veri/tahmin_kiyas.parquet (22),
       veri/tahmin_lojistik.parquet (23)
Yazar: veri/tahmin_lightgbm.parquet, cikti/asama4/g3_lightgbm.md, cikti/asama4/g3_sezon.csv,
       sekiller/g16_model_kalibrasyon.png, sekiller/g17_shap.png, sekiller/g18_model_sezon.png
Kullanim: python betikler/24_lightgbm.py   (once 23)
Girdiler lojistik modelle ayni; istasyon kimligi, ilce ve tip kategorik.
Ic dogrulama: egitim sezonlarinin dortte biri (IC_KAT) agac sayisini secer. Test sezonu hicbir secimde kullanilmaz.
Kalibrasyon: ic dogrulamada kalibrasyon hatasi KALIBRASYON_HATA_SINIRI'ni asarsa, ic dogrulama tahminlerine kurulan
  tek degiskenli lojistik regresyonla (Platt) duzeltilir.
SHAP: LightGBM'in kendi TreeSHAP hesabi (pred_contrib), butun veriyle kurulan model, rastgele satir ornegi.
"""
import lightgbm as lgb
import numpy as np
import pandas as pd
from scipy.special import logit
from sklearn.linear_model import LogisticRegression

from ayarlar import (IC_KAT, KALIBRASYON_HATA_SINIRI, LAB_GECIKME_DUYARLILIK, LGBM_AYARLARI, LGBM_EN_COK_AGAC,
                     LGBM_SABIR, MIKTAR_SINIRLARI, OLASILIK_KIRPMA, SHAP_ORNEK, TOHUM_LGBM)
from grafik import RENK, YAZI2, cizgi, plt
from ortak import (GUN_SAYISI, kalibrasyon_tablosu, kat_verisi, metin_yaz, metrikleri_birlestir, nowcast_tablosu,
                   onceki_olcum_ekle, parquet_yaz, sezon_metrikleri, sezon_ozeti, sorgu, tablo_md, takip_supheli_mi,
                   yol)

GIRDILER = ["olay_sonrasi", "gun", "log_yagis", "onceki_kuru_gun", "ilk_yagis", "mevsim", "tip", "ilce",
            "onceki_asim", "onceki_gun", "takip_supheli", "yil", "istasyon"]
KATEGORIK = ["mevsim", "tip", "ilce", "istasyon"]
YONTEMLER = {"kural_72": "72 saat kurali", "kuru_ref": "Kuru referans (onceki yillar)", "lojistik": "Lojistik",
             "lightgbm": "LightGBM", "lojistik_gecikme2": f"Lojistik (gecikme {LAB_GECIKME_DUYARLILIK} gun)",
             "lightgbm_gecikme2": f"LightGBM (gecikme {LAB_GECIKME_DUYARLILIK} gun)"}


# ---------------------------------------------------------------- egitim
def girdileri_hazirla(model):
    """Kategorik sutunlari butun veride ayni kodlarla hazirlar; bos degerleri LightGBM kendisi isler."""
    girdiler = model[GIRDILER].copy()
    for sutun in KATEGORIK:
        girdiler[sutun] = girdiler[sutun].astype("category")
    return girdiler.astype({"olay_sonrasi": float, "takip_supheli": float})


def ic_dogrulama_sezonlari(sezonlar):
    """Egitim sezonlarindan her IC_KAT'incisi; boylece eski ve yeni yillar birlikte temsil edilir."""
    return np.sort(np.unique(sezonlar))[IC_KAT // 2::IC_KAT]


def lightgbm_kur(girdiler, asim, sezonlar):
    """Agac sayisini ic dogrulamayla secerek modeli kurar; modeli ve ic dogrulama tahminlerini dondurur."""
    icte = np.isin(sezonlar, ic_dogrulama_sezonlari(sezonlar))
    egitim = lgb.Dataset(girdiler[~icte], asim[~icte])
    dogrulama = lgb.Dataset(girdiler[icte], asim[icte], reference=egitim)
    model = lgb.train(dict(LGBM_AYARLARI, seed=TOHUM_LGBM), egitim, LGBM_EN_COK_AGAC, valid_sets=[dogrulama],
                      callbacks=[lgb.early_stopping(LGBM_SABIR, verbose=False)])
    return model, asim[icte], model.predict(girdiler[icte])


def kalibrasyon_hatasi(gercek, olasilik):
    """Kutulardaki |gerceklesen - tahmin| farkinin satir agirlikli ortalamasi."""
    tablo = kalibrasyon_tablosu(gercek, olasilik)
    return float(np.average(tablo["fark"].abs(), weights=tablo["n"]))


def log_odds_sutunu(olasilik):
    """Olasiligi, kalibrasyon regresyonunun girdisi olacak tek sutunluk log-odds matrisine cevirir."""
    return logit(np.clip(olasilik, OLASILIK_KIRPMA, 1 - OLASILIK_KIRPMA)).reshape(-1, 1)


def sezonu_tahmin_et(girdiler, model, sezon):
    """Bir test sezonunun (gerekirse kalibre edilmis) tahminleri ve egitim ozeti."""
    egitim, test = kat_verisi(model, sezon)
    agaclar, ic_gercek, ic_tahmin = lightgbm_kur(girdiler.loc[egitim.index], egitim["asim"].to_numpy(),
                                                 egitim["su_yili"].to_numpy())
    tahmin = agaclar.predict(girdiler.loc[test.index])
    hata = kalibrasyon_hatasi(ic_gercek, ic_tahmin)
    kalibre = hata > KALIBRASYON_HATA_SINIRI
    if kalibre:
        duzeltme = LogisticRegression(C=np.inf).fit(log_odds_sutunu(ic_tahmin), ic_gercek)
        tahmin = duzeltme.predict_proba(log_odds_sutunu(tahmin))[:, 1]
    return tahmin, dict(su_yili=sezon, agac=agaclar.best_iteration, ic_kalibrasyon_hatasi=hata, kalibre=int(kalibre))


def capraz_dogrula(model, model_gecikme2):
    """Butun sezonlarin tahminleri, 1 ve 2 gun laboratuvar gecikmesiyle."""
    girdiler, girdiler_gecikme2 = girdileri_hazirla(model), girdileri_hazirla(model_gecikme2)
    parcalar, ozetler = [], []
    for sezon in sorted(model["su_yili"].unique()):
        test = model[model["su_yili"] == sezon]
        tahmin, ozet = sezonu_tahmin_et(girdiler, model, sezon)
        gecikmeli, _ = sezonu_tahmin_et(girdiler_gecikme2, model_gecikme2, sezon)
        parcalar.append(test[["istasyon", "tarih"]].assign(lightgbm=tahmin, lightgbm_gecikme2=gecikmeli))
        ozetler.append(ozet)
        print(f"  sezon {sezon}: {ozet['agac']} agac, ic kalibrasyon hatasi {ozet['ic_kalibrasyon_hatasi']:.4f}")
    return pd.concat(parcalar, ignore_index=True), pd.DataFrame(ozetler)


# ---------------------------------------------------------------- SHAP
def shap_hesapla(model):
    """Butun veriyle kurulan modelin SHAP degerleri (log-odds), rastgele satir orneginde."""
    girdiler = girdileri_hazirla(model)
    agaclar, _, _ = lightgbm_kur(girdiler, model["asim"].to_numpy(), model["su_yili"].to_numpy())
    secilen = np.sort(np.random.default_rng(TOHUM_LGBM).choice(len(model), SHAP_ORNEK, replace=False))
    degerler = agaclar.predict(girdiler.iloc[secilen], pred_contrib=True)
    shap = pd.DataFrame(degerler[:, :-1], columns=GIRDILER)  # son sutun modelin ortalama seviyesi
    return shap, model.iloc[secilen].reset_index(drop=True)


def onem_tablosu(shap, ornek):
    """Girdi basina ortalama |SHAP|: butun satirlar ve yagis sonrasi satirlar."""
    yagis = ornek["olay_sonrasi"] == 1
    tablo = pd.DataFrame({"butun_satirlar": shap.abs().mean(), "yagis_sonrasi": shap[yagis].abs().mean()})
    return tablo.sort_values("butun_satirlar", ascending=False).rename_axis("girdi").reset_index()


def gun_yagis_tablosu(shap, ornek):
    """Gun ve yagis miktarina gore yagis girdilerinin ortalama toplam etkisi (log-odds)."""
    etki = shap[["olay_sonrasi", "gun", "log_yagis"]].sum(axis=1)
    sinirlar = MIKTAR_SINIRLARI + [np.inf]
    yagis = ornek["olay_sonrasi"] == 1
    miktar = pd.cut(ornek["toplam_mm"], sinirlar, right=False, labels=["2,5-10 mm", "10-25 mm", ">=25 mm"])
    veri = pd.DataFrame({"gun": ornek["gun"], "miktar": miktar, "etki": etki})[yagis]
    return veri.pivot_table(index="gun", columns="miktar", values="etki", aggfunc="mean", observed=True)


# ---------------------------------------------------------------- sekiller
def kalibrasyon_sekli(tahminler):
    """Iki modelin kalibrasyonu: butun satirlar ve yagis sonrasi."""
    fig, eksenler = plt.subplots(1, 2, figsize=(10, 4.6))
    for eksen, grup, baslik in [(eksenler[0], tahminler, "Butun satirlar"),
                                (eksenler[1], tahminler[tahminler["olay_sonrasi"] == 1], "Yagis sonrasi (0-10. gun)")]:
        for sira, sutun in enumerate(["kural_72", "lojistik", "lightgbm"]):
            tablo = kalibrasyon_tablosu(grup["asim"], grup[sutun])
            cizgi(eksen, tablo["ortalama_tahmin"].values, tablo["gerceklesen"].values, sira, YONTEMLER[sutun],
                  son_etiket=False)
        eksen.plot([0, 0.8], [0, 0.8], color=YAZI2, lw=1, ls="--")
        eksen.set_title(baslik)
        eksen.set_xlabel("ortalama tahmin olasiligi")
    eksenler[0].set_ylabel("gerceklesen asim orani")
    eksenler[0].legend(fontsize=8)
    fig.savefig(yol("sekiller", "g16_model_kalibrasyon.png"), bbox_inches="tight")
    plt.close(fig)


def shap_sekli(onem, gun_yagis):
    """Solda onem siralamasi, sagda gun-yagis etkilesimi."""
    fig, (sol, sag) = plt.subplots(1, 2, figsize=(10, 4))
    sirali = onem.iloc[::-1]
    sol.barh(sirali["girdi"], sirali["butun_satirlar"], color=RENK[0])
    sol.set_axisbelow(True)
    sol.set_xlabel("ortalama |SHAP| (log-odds)")
    sol.set_title("Girdi onemi, butun satirlar")
    for sira, miktar in enumerate(gun_yagis.columns):
        cizgi(sag, gun_yagis.index.values, gun_yagis[miktar].values, sira, miktar, son_etiket=False)
    sag.axhline(0, color=YAZI2, lw=1)
    sag.set_xticks(range(GUN_SAYISI))
    sag.set_xlabel("olay bitisinden sonraki gun")
    sag.set_ylabel("yagis girdilerinin toplam SHAP'i")
    sag.set_title("Gun x yagis miktari")
    sag.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(yol("sekiller", "g17_shap.png"), bbox_inches="tight")
    plt.close(fig)


def sezon_sekli(sezonlar):
    """Sezon sezon Brier skill score."""
    fig, eksen = plt.subplots(figsize=(9, 4))
    for sira, sutun in enumerate(["kuru_ref", "lojistik", "lightgbm"]):
        grup = sezonlar[sezonlar["yontem"] == YONTEMLER[sutun]]
        cizgi(eksen, grup["su_yili"].values, grup["brier_skill"].values, sira, YONTEMLER[sutun], son_etiket=False)
    eksen.axhline(0, color=YAZI2, lw=1)
    eksen.set_xlabel("test sezonu (su yili)")
    eksen.set_ylabel("Brier skill score")
    eksen.set_title("72 saat kuralina gore basari (0'in ustu: kuraldan iyi)")
    eksen.legend(fontsize=8)
    fig.savefig(yol("sekiller", "g18_model_sezon.png"), bbox_inches="tight")
    plt.close(fig)


def lojistikten_iyi_sezon(sezonlar):
    """LightGBM'in Brier skorunun lojistikten dusuk oldugu sezon sayisi."""
    brier = sezonlar.pivot(index="su_yili", columns="yontem", values="brier")
    return int((brier[YONTEMLER["lightgbm"]] < brier[YONTEMLER["lojistik"]]).sum())


def rapor_metni(tahminler, sezonlar, egitim_ozeti, onem, gun_yagis):
    """g3_lightgbm.md icerigi."""
    yagis_sonrasi = tahminler[tahminler["olay_sonrasi"] == 1]
    butun = metrikleri_birlestir(sezonlar)
    yagis = metrikleri_birlestir(sezon_metrikleri(yagis_sonrasi, YONTEMLER))
    hatalar = [dict(yontem=YONTEMLER[sutun], butun_satirlar=kalibrasyon_hatasi(tahminler["asim"], tahminler[sutun]),
                    yagis_sonrasi=kalibrasyon_hatasi(yagis_sonrasi["asim"], yagis_sonrasi[sutun]))
               for sutun in ["kural_72", "lojistik", "lightgbm"]]
    return ("### Butun satirlar\n\n" + tablo_md(butun, 4) + "\n### Yalniz yagis sonrasi satirlar\n\n" + tablo_md(yagis, 4) +
            "\n### NowCast olcutu, butun satirlar\n\n" + tablo_md(nowcast_tablosu(butun)) +
            "\n### NowCast olcutu, yalniz yagis sonrasi\n\n" + tablo_md(nowcast_tablosu(yagis)) +
            "\n### Sezonlar arasi dagilim\n\n" + tablo_md(sezon_ozeti(sezonlar)) +
            f"\nLightGBM'in Brier skorunun lojistikten dusuk oldugu sezon: {lojistikten_iyi_sezon(sezonlar)} / "
            f"{sezonlar['su_yili'].nunique()}\n"
            "\n### Kalibrasyon hatasi (test tahminleri)\n\n" + tablo_md(pd.DataFrame(hatalar), 4) +
            "\n### Kalibrasyon, LightGBM, butun satirlar\n\n" +
            tablo_md(kalibrasyon_tablosu(tahminler["asim"], tahminler["lightgbm"])) +
            "\n### Egitim ozeti (ic dogrulama)\n\n" + tablo_md(egitim_ozeti, 4) +
            f"\n### SHAP onemi (ortalama |SHAP|, log-odds; {SHAP_ORNEK:,} satir)\n\n" + tablo_md(onem) +
            "\n### Gun x yagis: olay_sonrasi + gun + log_yagis SHAP toplami\n\n" +
            tablo_md(gun_yagis.rename_axis("gun").reset_index().astype({"gun": int})))


def main():
    print("1/4 Veri okunuyor...")
    model = sorgu(f"SELECT * FROM '{yol('veri', 'model_veri.parquet')}' ORDER BY istasyon, tarih")
    gecmis = sorgu(f"SELECT * FROM '{yol('veri', 'olcum_gecmisi.parquet')}' ORDER BY istasyon, tarih")
    onceki = sorgu(f"""SELECT * FROM '{yol('veri', 'tahmin_kiyas.parquet')}'
                       JOIN '{yol('veri', 'tahmin_lojistik.parquet')}' USING (istasyon, tarih)
                       ORDER BY istasyon, tarih""")
    model_gecikme2 = onceki_olcum_ekle(model, gecmis, LAB_GECIKME_DUYARLILIK)
    model_gecikme2["takip_supheli"] = takip_supheli_mi(model_gecikme2)
    print("2/4 Sezon disarida capraz dogrulama...")
    tahminler, egitim_ozeti = capraz_dogrula(model, model_gecikme2)
    parquet_yaz(tahminler, "tahmin_lightgbm.parquet", "istasyon, tarih")
    tahminler = onceki.merge(tahminler, on=["istasyon", "tarih"], how="left", validate="one_to_one")
    print("3/4 SHAP...")
    shap, ornek = shap_hesapla(model)
    onem, gun_yagis = onem_tablosu(shap, ornek), gun_yagis_tablosu(shap, ornek)
    print("4/4 Tablolar ve sekiller...")
    sezonlar = sezon_metrikleri(tahminler, YONTEMLER)
    sezonlar.round(6).to_csv(yol("cikti", "asama4", "g3_sezon.csv"), index=False)
    metin = rapor_metni(tahminler, sezonlar, egitim_ozeti, onem, gun_yagis)
    metin_yaz(yol("cikti", "asama4", "g3_lightgbm.md"), metin)
    kalibrasyon_sekli(tahminler)
    shap_sekli(onem, gun_yagis)
    sezon_sekli(sezonlar)
    print(metin)


if __name__ == "__main__":
    main()
