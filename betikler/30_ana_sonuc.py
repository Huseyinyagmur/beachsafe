"""Adim 30 (Asama 4c, Gorev 3): Ana sonuc tablosu, istasyon tipi x yagis senaryosu.
Okur : veri/grup_toparlanma.parquet, cikti/asama4/g4c_ham_fark.csv, cikti/asama4/g4c_yakinlik.csv,
       cikti/asama4/g4c_olay_buyuklugu.csv (29)
Yazar: cikti/asama4/g4c_ana_sonuc.md, cikti/asama4/g4c_ana_sonuc.csv (harita uygulamasi bu CSV'yi okur)
Kullanim: python betikler/30_ana_sonuc.py   (once 29)

Her senaryo, 29'daki ham yagis miktari sinifina eslenir (5 mm -> 2,5-10 mm, 30 mm -> >=25 mm ...). Yalniz kis
(Kasim-Mart) satirlari. Kuru seviye: KURU_YONTEMI (her olcumun kendi istasyonunun kuru orani); tipin ortak kuru
orani (KURU_YONTEMI_DUYARLILIK) duyarlilik tablosunda.
Hucre degeri: grup egrisinin toparlanma gunu (ana olcu, fark < DELTA) ve %95 istasyon bootstrap araligi.
  Kaynak: ham veri. Grup ham veriyle sinanamiyorsa (29) ham veriye en yakin model; bu hucre "belirsiz" sayilir,
  cunku sonucu ham veri dogrulayamaz.
  Ana kural:
    72 saat yetiyor  : her mutlak esikte (DELTA ve DELTA_DUYARLILIK) butun veri gunu <= 3 ve ana esikte bootstrap
                       tekrarlarinin en az KESINLIK payi <= 3 (Asama 4'teki "guclu" tanimi).
    72 saat yetmiyor : ayni iki kosul, > 3 yonunde.
    belirsiz         : digerleri; sinif esige ya da istasyon ornekleme gore degisiyor.
  Kati kural (karsilastirma icin): her mutlak esikte bootstrap tekrarlarinin en az KESINLIK payi ayni yonde.
Goreli olcu (oran <= ORAN_ESIK) yalniz duyarlilik icindir; ayri sutunda verilir, sinifi degistirmez.
"""
import numpy as np
import pandas as pd

from ayarlar import DELTA, KESINLIK, KURAL_GUN, KURU_YONTEMI, KURU_YONTEMI_DUYARLILIK, ORAN_ESIK, SENARYOLAR
from ortak import (GRUP_TIPLERI, GUN_SAYISI, MIKTAR_ADLARI, esik_listesi, metin_yaz, miktar_sinifi,
                   sinanabilir_gruplar, sorgu, tablo_md, yol)

ILK_ADLARI = ["diger", "ilk yagis"]  # 29 ile ayni; SENARYOLAR'daki ilk yagis bayragi 0 ve 1
ANA_ESIK = f"fark < {DELTA:g}"
GORELI_ESIK = f"oran <= {ORAN_ESIK:g}"
KIS_NOTU = "Yalniz kis (Kasim-Mart) satirlari; yaz yagislari bu tabloda yok."


def senaryo_gruplari():
    """Her senaryonun eslendigi ham grup: (senaryo adi, miktar sinifi, ilk yagis adi)."""
    siniflar = miktar_sinifi(pd.Series([yagis_mm for _, yagis_mm, _ in SENARYOLAR])).astype(str)
    return [(ad, sinif, ILK_ADLARI[ilk]) for (ad, _, ilk), sinif in zip(SENARYOLAR, siniflar)]


def sutun_adlari():
    """Senaryo -> tablo basligi. Medyan olay buyuklugu 29'un olay tablosundan (butun tipler) okunur."""
    olaylar = pd.read_csv(yol("cikti", "asama4", "g4c_olay_buyuklugu.csv"))
    butun = olaylar[olaylar["tip"] == "butun tipler"].set_index(["miktar", "ilk"])["medyan_mm"]
    adlar = {}
    for senaryo, miktar, ilk in senaryo_gruplari():
        medyan = f"medyan ~{butun.loc[(miktar, ilk)]:.0f} mm"
        if miktar == MIKTAR_ADLARI[-1]:
            ek = ", sezonun ilk yagisi" if ilk == "ilk yagis" else ""
            adlar[senaryo] = f"buyuk yagis{ek} ({miktar}, {medyan})"
        else:
            adlar[senaryo] = f"{miktar} ({medyan})"
    return adlar


def en_yakin_model():
    """29'da, ana kuru yontemiyle ham fazla riske ortalama uzakligi en kucuk olan model."""
    yakinlik = pd.read_csv(yol("cikti", "asama4", "g4c_yakinlik.csv"))
    yakinlik = yakinlik[yakinlik["kuru_yontemi"] == KURU_YONTEMI]
    return yakinlik.loc[yakinlik["uzaklik_0_10"].idxmin(), "model"]


def gun_yaz(gun):
    """Toparlanma gunu metni; 10 gunde donmeyen grup 'donmedi'."""
    return "donmedi" if gun >= GUN_SAYISI else str(int(gun))


def hucre_ozeti(gunler, kaynak, tip, miktar, ilk):
    """Bir hucrenin her esikteki butun veri gunu ve 72 saati asan tekrar payi."""
    secili = gunler[(gunler["kaynak"] == kaynak) & (gunler["tip"] == tip) & (gunler["miktar"] == miktar) &
                    (gunler["ilk"] == ilk)]
    ozet = {}
    for esik_adi, _, _ in esik_listesi():
        esik = secili[secili["esik"] == esik_adi]
        butun = esik.loc[esik["tekrar"] == 0, "toparlanma_gunu"].iloc[0]
        tekrarlar = esik.loc[esik["tekrar"] > 0, "toparlanma_gunu"]
        ozet[esik_adi] = {"gun": butun, "sonra_payi": (tekrarlar > KURAL_GUN).mean(),
                          "alt": tekrarlar.quantile(0.025, interpolation="lower"),
                          "ust": tekrarlar.quantile(0.975, interpolation="higher")}
    return ozet


def mutlak_esikler():
    """Mutlak olcunun esik adlari (DELTA ve DELTA_DUYARLILIK)."""
    return [esik_adi for esik_adi, olcu, _ in esik_listesi() if olcu == "mutlak"]


def sinif_ver(ozet, ham_mi):
    """Ana kural: butun mutlak esiklerde ayni sinif ve ana esikte guclu bootstrap sonucu."""
    if not ham_mi:
        return "belirsiz"
    gunler = [ozet[esik_adi]["gun"] for esik_adi in mutlak_esikler()]
    ana_pay = ozet[ANA_ESIK]["sonra_payi"]
    # Esik belirsizligi nokta tahminleriyle, ornekleme belirsizligi ana esikteki bootstrap ile sinanir;
    # bootstrap'i her esikte istemek ayni belirsizligi iki kez saymak olur.
    if all(gun > KURAL_GUN for gun in gunler) and ana_pay >= KESINLIK:
        return "yetmiyor"
    if all(gun <= KURAL_GUN for gun in gunler) and ana_pay <= 1 - KESINLIK:
        return "yetiyor"
    return "belirsiz"


def kati_sinif_ver(ozet, ham_mi):
    """Ilk denenen kati kural: her mutlak esikte bootstrap tekrarlarinin en az KESINLIK payi ayni yonde."""
    if not ham_mi:
        return "belirsiz"
    paylar = [ozet[esik_adi]["sonra_payi"] for esik_adi in mutlak_esikler()]
    if all(pay >= KESINLIK for pay in paylar):
        return "yetmiyor"
    if all(pay <= 1 - KESINLIK for pay in paylar):
        return "yetiyor"
    return "belirsiz"


def ayrinti_tablosu(gunler, sinanabilir, yedek_model):
    """Her tip x senaryo hucresi icin kaynak, esik esik gun ve pay, iki kurala gore sinif."""
    satirlar = []
    for tip in GRUP_TIPLERI:
        for senaryo, miktar, ilk in senaryo_gruplari():
            ham_mi = bool(sinanabilir.loc[(tip, miktar, ilk)])
            kaynak = "ham" if ham_mi else yedek_model
            ozet = hucre_ozeti(gunler, kaynak, tip, miktar, ilk)
            satir = {"tip": tip, "senaryo": senaryo, "ham_grup": f"{miktar}, {ilk}", "kaynak": kaynak}
            for esik_adi, olcu, _ in esik_listesi():
                if olcu == "mutlak" or esik_adi == GORELI_ESIK:
                    satir[f"gun ({esik_adi})"] = gun_yaz(ozet[esik_adi]["gun"])
            for esik_adi in mutlak_esikler():
                satir[f"72 saat sonrasi payi ({esik_adi})"] = ozet[esik_adi]["sonra_payi"]
            ana = ozet[ANA_ESIK]
            satir["ana_metin"] = f"{gun_yaz(ana['gun'])} [{gun_yaz(ana['alt'])}-{gun_yaz(ana['ust'])}]"
            satir["ana_gun"] = ana["gun"]
            satir["ana_alt"] = ana["alt"]
            satir["ana_ust"] = ana["ust"]
            satir["sinif"] = sinif_ver(ozet, ham_mi)
            satir["kati_sinif"] = kati_sinif_ver(ozet, ham_mi)
            satirlar.append(satir)
    return pd.DataFrame(satirlar)


def pivot_tablo(ayrinti, degerler, adlar):
    """Satir tip, sutun senaryo (okunur basliklarla); hucre verilen degerler."""
    genis = ayrinti.assign(hucre=degerler).pivot(index="tip", columns="senaryo", values="hucre")
    genis = genis[[ad for ad, _, _ in SENARYOLAR]].rename(columns=adlar)
    return genis.reset_index()


def hucre_metni(ayrinti):
    """'gun [aralik], sinif'; model kaynakli hucreye * konur."""
    isaret = np.where(ayrinti["kaynak"] == "ham", "", "*")
    return ayrinti["ana_metin"] + isaret + ", " + ayrinti["sinif"]


def uygulama_tablosu(ayrinti, adlar):
    """Harita uygulamasinin okudugu makinece okunur ana sonuc: her tip x senaryo icin gun, aralik, sinif."""
    gruplar = pd.DataFrame(senaryo_gruplari(), columns=["senaryo", "miktar", "ilk"])
    tablo = ayrinti.merge(gruplar, on="senaryo", validate="many_to_one")
    tablo["baslik"] = tablo["senaryo"].map(adlar)
    sutunlar = ["tip", "senaryo", "baslik", "miktar", "ilk", "kaynak", "ana_gun", "ana_alt", "ana_ust",
                "ana_metin", "sinif"]
    return tablo[sutunlar].sort_values(["tip", "senaryo"]).reset_index(drop=True)


def degisen_hucreler(ana, duyarlilik, adlar):
    """Ana kuru yontemi ile tip kuru orani arasinda gunu, araligi ya da sinifi degisen hucreler."""
    birlesik = ana.merge(duyarlilik, on=["tip", "senaryo"], suffixes=("", "_tip"), validate="one_to_one")
    degisen = birlesik[(birlesik["ana_metin"] != birlesik["ana_metin_tip"]) |
                       (birlesik["sinif"] != birlesik["sinif_tip"])]
    return pd.DataFrame({
        "tip": degisen["tip"], "senaryo": degisen["senaryo"].map(adlar),
        f"kuru seviye: {KURU_YONTEMI} (ana)": degisen["ana_metin"] + ", " + degisen["sinif"],
        f"kuru seviye: {KURU_YONTEMI_DUYARLILIK}": degisen["ana_metin_tip"] + ", " + degisen["sinif_tip"],
        "sinif degisti": np.where(degisen["sinif"] != degisen["sinif_tip"], "evet", "hayir")})


def main():
    print("1/3 29'un ciktilari okunuyor...")
    gunler = sorgu(f"SELECT * FROM '{yol('veri', 'grup_toparlanma.parquet')}'")
    egriler = pd.read_csv(yol("cikti", "asama4", "g4c_ham_fark.csv"))
    yedek_model = en_yakin_model()
    adlar = sutun_adlari()
    print(f"   ham veriye en yakin model ({KURU_YONTEMI} yontemi): {yedek_model}")

    print("2/3 Hucreler siniflaniyor...")
    ayrintilar = {}
    for kuru_yontemi in [KURU_YONTEMI, KURU_YONTEMI_DUYARLILIK]:
        sinanabilir = sinanabilir_gruplar(egriler[egriler["kuru_yontemi"] == kuru_yontemi])
        ayrintilar[kuru_yontemi] = ayrinti_tablosu(gunler[gunler["kuru_yontemi"] == kuru_yontemi],
                                                   sinanabilir, yedek_model)
    ana = ayrintilar[KURU_YONTEMI]
    duyarlilik = ayrintilar[KURU_YONTEMI_DUYARLILIK]
    ana_sonuc = pivot_tablo(ana, hucre_metni(ana), adlar)
    kural_kiyasi = pivot_tablo(ana, ana["sinif"] + " / " + ana["kati_sinif"], adlar)
    duyarlilik_sonuc = pivot_tablo(duyarlilik, hucre_metni(duyarlilik), adlar)
    degisen = degisen_hucreler(ana, duyarlilik, adlar)
    print(tablo_md(ana_sonuc))
    print(ana["sinif"].value_counts().to_string())
    print(f"   kati kurala gore: {ana['kati_sinif'].value_counts().to_dict()}")
    sinifi_degisen = int((degisen["sinif degisti"] == "evet").sum())
    print(f"   tip kuru oraniyla degisen hucre: {len(degisen)}, sinifi degisen: {sinifi_degisen}")

    print("3/3 Rapor yaziliyor...")
    eslesme = pd.DataFrame(senaryo_gruplari(), columns=["senaryo", "ham miktar sinifi", "ilk yagis"])
    eslesme["baslik"] = eslesme["senaryo"].map(adlar)
    metin = (f"Ana olcu: fazla risk < {DELTA:g}. Kuru seviye: her olcumun kendi istasyonunun kis kuru orani. "
             "Hucre: toparlanma gunu [%95 istasyon bootstrap araligi], sinif. "
             f"* = grup ham veriyle sinanamadi, deger '{yedek_model}' modelinin ayni satirlardaki tahmini; bu hucre "
             f"belirsiz sayilir.\n\n### Ana sonuc\n\n" + tablo_md(ana_sonuc) + f"\n{KIS_NOTU}\n" +
             "\n### Siniflandirma kurali: ana kural / kati kural\n\n" + tablo_md(kural_kiyasi) +
             "\n### Duyarlilik: kuru seviye = tipin ortak kuru orani\n\n" + tablo_md(duyarlilik_sonuc) +
             "\n### Kuru seviye yontemine gore degisen hucreler\n\n" + tablo_md(degisen) +
             "\n### Senaryo ile ham grup eslesmesi\n\n" + tablo_md(eslesme))
    for kuru_yontemi, ayrinti in ayrintilar.items():
        gizli = ["ana_metin", "ana_gun", "ana_alt", "ana_ust"]
        metin += (f"\n### Ayrinti, kuru seviye: {kuru_yontemi}. Esik esik toparlanma gunu ve 72 saati asan "
                  "bootstrap tekrari payi\n\n" + tablo_md(ayrinti.drop(columns=gizli), 3))
    metin_yaz(yol("cikti", "asama4", "g4c_ana_sonuc.md"), metin)
    uygulama_tablosu(ana, adlar).to_csv(yol("cikti", "asama4", "g4c_ana_sonuc.csv"), index=False)
    print("   yazildi: cikti/asama4/g4c_ana_sonuc.csv")


if __name__ == "__main__":
    main()
