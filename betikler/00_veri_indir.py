"""Adim 0: BeachWatch ham dosyalarini ham/ klasorune indirir. Var olan dosyayi atlar.
Kaynak: California Open Data (data.ca.gov). NOAA yagis verisini bu betik indirmez.
Sonraki betiklerin yazdigi veri/ klasorunu de olusturur.
Kullanim: python betikler/00_veri_indir.py
"""
import os
import sys

import requests

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HAM = os.path.join(KOK, "ham")
TABAN = "https://publish.data.ca.gov/dataset/b9c8ce91-40ff-4ad3-8164-bc17c46afb44/resource"
DOSYALAR = [
    f"{TABAN}/7bd961cf-abe4-433b-8033-378161237ff3/download/beach-monitoring-results.csv",
    f"{TABAN}/98e628ff-d012-4982-ad32-b9f9ad8ab524/download/beach-monitoring-stations.csv",
    f"{TABAN}/d5cd6a23-829c-426d-a63e-689a55a3db9c/download/beach-advisories.csv",
    f"{TABAN}/fcbc9250-06e3-437d-b0c6-3cc5ddde93fc/download/beach-information-csv.csv",
    f"{TABAN}/4744ce19-b2e6-48cc-9fe5-95f460bee7e0/download/beach-watch-data-dictionary.pdf",
]


def indir(url, hedef):
    """Once .tmp dosyasina yazar; yarida kalan indirme tam dosya gibi gorunmez."""
    gecici = hedef + ".tmp"
    with requests.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        with open(gecici, "wb") as f:
            for parca in r.iter_content(1 << 20):
                f.write(parca)
    os.replace(gecici, hedef)


def main():
    os.makedirs(HAM, exist_ok=True)
    os.makedirs(os.path.join(KOK, "veri"), exist_ok=True)
    hatali = 0
    for url in DOSYALAR:
        ad = url.rsplit("/", 1)[1]
        hedef = os.path.join(HAM, ad)
        if os.path.exists(hedef):
            print(f"atlandi (zaten var): {ad}")
            continue
        print(f"indiriliyor: {ad} ...", flush=True)
        try:
            indir(url, hedef)
            print(f"  tamam: {os.path.getsize(hedef) / 1e6:.1f} MB")
        except (requests.RequestException, OSError) as e:
            hatali += 1
            print(f"  HATA: {ad} indirilemedi: {e}")
    if hatali:
        sys.exit(f"{hatali} dosya indirilemedi. Betigi yeniden calistirin.")


if __name__ == "__main__":
    main()
