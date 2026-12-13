"""Adim 13: Istasyon tipi onerisi icin OpenStreetMap (OSM) verisini indirir ve kiyi cevresini ayiklar.
Okur : cikti/istasyon_tipi_kontrol.csv (istasyon konumlari), Geofabrik'in Kaliforniya dosyasi (~1,3 GB)
Yazar: ham/osm/california.osm.pbf, veri/osm_ogeler.parquet (yalniz istasyonlarin cevresindeki ogeler)
Kullanim: python betikler/13_osm_hazirla.py
Var olan dosya yeniden indirilmez: OSM her gun degisir, oneri ayni veriyle tekrar uretilebilmeli.
Neden Geofabrik: Yuzlerce istasyon icin Overpass API'ye sorgu gondermek halka acik sunucuyu yoruyor ve
erisim engeline yol aciyor. Tek dosya hem sunucuya saygili hem de tekrar uretilebilir.
Veri: (c) OpenStreetMap katkicilari, ODbL lisansi (openstreetmap.org/copyright)
Hangi etiketin neden secildigi 14_istasyon_tipi_oneri.py basinda yazili.
"""
import os

import numpy as np
import osmium
import pandas as pd
import requests
import shapely
from shapely import STRtree

from ayarlar import ACIKLIK_MENZIL_M
from ortak import kontrol_listesi_oku, parquet_yaz, yol

GEOFABRIK = "https://download.geofabrik.de/north-america/us/california-latest.osm.pbf"
PBF = yol("ham", "osm", "california.osm.pbf")
SU_YOLU_TURLERI = {"stream", "river", "canal", "drain", "ditch"}
METRE_DERECE = 90000                        # bu enlemlerde 1 derece boylam ~90 km; arama payini genis tutar
YAKIN_PAY = 1000 / METRE_DERECE             # dere ve alanlar icin arama payi (derece)
KIYI_PAYI = (ACIKLIK_MENZIL_M + 1000) / METRE_DERECE  # kiyi ve mendirekler isin menzili kadar uzaktan gerekir


def pbf_indir():
    """Geofabrik dosyasini bir kez indirir; yarida kalan indirme .tmp olarak kalir."""
    if os.path.exists(PBF):
        print("  atlandi (zaten var): california.osm.pbf")
        return
    os.makedirs(os.path.dirname(PBF), exist_ok=True)
    with requests.get(GEOFABRIK, stream=True, timeout=120) as yanit:
        yanit.raise_for_status()
        with open(PBF + ".tmp", "wb") as dosya:
            for parca in yanit.iter_content(1 << 20):
                dosya.write(parca)
    os.replace(PBF + ".tmp", PBF)


def oge_turu(etiketler):
    """OSM etiketlerinden ogenin bu projedeki turunu bulur; ilgisizse None."""
    if etiketler.get("natural") == "coastline":
        return "kiyi"
    if etiketler.get("man_made") == "breakwater":
        return "mendirek"
    if etiketler.get("man_made") == "outfall":
        return "desarj"
    if etiketler.get("waterway") in SU_YOLU_TURLERI:
        return "su_yolu"
    if (etiketler.get("leisure") == "marina" or etiketler.get("natural") == "bay"
            or etiketler.get("landuse") == "harbour" or etiketler.get("seamark:type") == "harbour"
            or etiketler.get("harbour", "no") != "no"):
        return "korunakli_alan"
    if etiketler.get("natural") == "water":
        return "su_alani"
    return None


def geometri_kur(oge, kurucu):
    """Nokta, cizgi veya alan geometrisini WKB olarak verir; bozuk geometride None."""
    try:
        if oge.is_node():
            return kurucu.create_point(oge)
        if oge.is_way():
            return kurucu.create_linestring(oge)
        if oge.is_area():
            return kurucu.create_multipolygon(oge)
    except (RuntimeError, osmium.InvalidLocationError):
        return None  # dosya sinirinda kesilen ogelerin bazi noktalari eksik
    return None


def ogeleri_ayikla(istasyon_noktalari):
    """Dosyayi tarar, istasyonlarin cevresindeki ilgili ogeleri toplar."""
    agac = STRtree(istasyon_noktalari)
    kurucu = osmium.geom.WKBFactory()
    suzgec = osmium.filter.KeyFilter("natural", "man_made", "waterway", "leisure", "landuse", "harbour", "seamark:type")
    tarama = osmium.FileProcessor(PBF).with_areas(suzgec).with_filter(suzgec)
    satirlar = []
    for oge in tarama:
        tur = oge_turu(oge.tags)
        if tur is None:
            continue
        # Kapali cizgiler hem cizgi hem alan olarak gelir: alan turlerinde cizgi, digerlerinde alan atlanir.
        # Iliskiden (relation) kurulan alanin cizgi karsiligi olmadigi icin o her zaman tutulur.
        alan_turu = tur in ("korunakli_alan", "su_alani")
        if (oge.is_area() and oge.from_way() and not alan_turu) or (oge.is_way() and alan_turu):
            continue
        ikili = geometri_kur(oge, kurucu)
        if ikili is None:
            continue
        geometri = shapely.from_wkb(ikili)
        pay = KIYI_PAYI if tur in ("kiyi", "mendirek") else YAKIN_PAY
        bati, guney, dogu, kuzey = geometri.bounds
        if len(agac.query(shapely.box(bati - pay, guney - pay, dogu + pay, kuzey + pay))) == 0:
            continue
        kimlik = oge.orig_id() if oge.is_area() else oge.id
        satirlar.append(dict(tur=tur, osm_id=kimlik, geometri_tipi=geometri.geom_type,
                             ad=oge.tags.get("name"), su_tipi=oge.tags.get("waterway") or oge.tags.get("water"),
                             wkt=shapely.to_wkt(geometri, rounding_precision=7)))
    return pd.DataFrame(satirlar)


def main():
    print("1/3 OpenStreetMap dosyasi...")
    pbf_indir()
    print("2/3 Istasyon cevresindeki ogeler ayiklaniyor (birkac dakika surer)...")
    istasyonlar = kontrol_listesi_oku()
    noktalar = shapely.points(np.column_stack([istasyonlar["boylam"], istasyonlar["enlem"]]))
    ogeler = ogeleri_ayikla(noktalar)
    print("3/3 Yaziliyor...")
    parquet_yaz(ogeler, "osm_ogeler.parquet", "tur, geometri_tipi, osm_id")
    print(ogeler.groupby(["tur", "geometri_tipi"]).size().to_string())


if __name__ == "__main__":
    main()
