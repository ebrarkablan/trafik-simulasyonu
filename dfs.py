# dfs.py
import math
import time
import matplotlib.pyplot as plt

from engel import YolCalismasi, YayaGecidi, HizKesici, KayganZemin, TrafikIsigi
from harita import Harita

HEDEF_ID = 136

# Engel maliyetleri
SABIT_MALIYETLER = {
    "KIRMIZI_ISIK": 7.0,
    "YAYA_GECIDI": 6.0,
    "HIZ_KESICI": 5.0,
    "KAYGAN_ZEMIN": 4.0,
}

# Engel cezası hesaplama
def _engel_cezasi(harita, engeller, a, b):
    dugumler = harita.ikili_yol_dugumleri
    ax, ay = dugumler[a]
    bx, by = dugumler[b]

    gorulen = set()
    toplam = 0.0

    for i in range(20):
        t = i / 20.0
        x = ax * (1 - t) + bx * t
        y = ay * (1 - t) + by * t

        for e in engeller:

            if isinstance(e, YolCalismasi) and e.icinde_mi(x, y):
                return None

            temas = False
            if hasattr(e, "carpisti_mi") and e.carpisti_mi(x, y):
                temas = True
            elif hasattr(e, "icinde_mi") and e.icinde_mi(x, y):
                temas = True

            if not temas:
                continue

            eid = id(e)
            if eid in gorulen:
                continue
            gorulen.add(eid)

            if isinstance(e, TrafikIsigi):
                toplam += SABIT_MALIYETLER["KIRMIZI_ISIK"]
            elif isinstance(e, YayaGecidi):
                toplam += SABIT_MALIYETLER["YAYA_GECIDI"]
            elif isinstance(e, HizKesici):
                toplam += SABIT_MALIYETLER["HIZ_KESICI"]
            elif isinstance(e, KayganZemin):
                toplam += SABIT_MALIYETLER["KAYGAN_ZEMIN"]

    return toplam


# ================================
# DFS + ADIM + SÜRE ÖLÇÜMÜ
# ================================
def dfs_yol(harita, baslangic, engeller, yasakli=None):
    hedef = HEDEF_ID
    yasakli = yasakli or set()
    graf = harita.ikili_yol_graf

    ESIG = 17.0

    stack = [(baslangic, [baslangic])]
    visited = set()

    adim_sayisi = 0
    zaman_basla = time.time()

    while stack:
        dugum, yol = stack.pop()
        adim_sayisi += 1

        if dugum == hedef:
            sure = time.time() - zaman_basla
            return yol, adim_sayisi, sure

        visited.add(dugum)

        for komsu in graf.get(dugum, []):
            if komsu in visited:
                continue

            kenar = tuple(sorted((dugum, komsu)))
            if kenar in yasakli:
                continue

            ceza = _engel_cezasi(harita, engeller, dugum, komsu)

            if ceza is None:
                continue
            if ceza > ESIG:
                continue

            stack.append((komsu, yol + [komsu]))

    sure = time.time() - zaman_basla
    return [], adim_sayisi, sure


# ================================
# PROGRAM OTOMATİK ÇALIŞSIN
# ================================
if __name__ == "__main__":
    print("Harita yükleniyor...")
    harita = Harita()

    try:
        from engel import engelleri_yukle
        engeller = engelleri_yukle(harita)
    except:
        engeller = []

    BASLANGIC = 0

    adim_listesi = []
    sure_listesi = []

    print("DFS 10 kez çalıştırılıyor...\n")

    for i in range(10):
        yol, adim, sure = dfs_yol(harita, BASLANGIC, engeller)
        adim_listesi.append(adim)
        sure_listesi.append(sure)
        print(f"{i+1}. DFS → Adım: {adim}, Süre: {sure:.4f}s")

    # ================================
    # ÇİZGİ GRAFİĞİ OLUŞTUR
    # ================================
    plt.plot(sure_listesi, adim_listesi, marker='o')  # artık çizgi oluşur!
    plt.title("DFS Performans Çizgi Grafiği")
    plt.xlabel("Süre (saniye)")
    plt.ylabel("Adım Sayısı")
    plt.grid()
    plt.show()
