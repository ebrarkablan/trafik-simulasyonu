from __future__ import annotations
from typing import List, Optional, Tuple, Dict, Set
import heapq
import math
import time
import matplotlib.pyplot as plt

from harita import Harita
from dfs import _engel_cezasi as dfs_engel_cezasi


# ============================================================
#  SABİTLER
# ============================================================
HEDEF_ID = 136
TOLERANS = 0.25


# ============================================================
#  HEURİSTİK (h)
# ============================================================
def _heuristik(harita: Harita, dugum_id: int) -> float:
    tablo = getattr(harita, "heuristik_136", None)

    if isinstance(tablo, dict) and dugum_id in tablo:
        return float(tablo[dugum_id])

    dugumler = getattr(harita, "ikili_yol_dugumleri", [])
    if (
        isinstance(dugumler, list)
        and 0 <= dugum_id < len(dugumler)
        and 0 <= HEDEF_ID < len(dugumler)
    ):
        x1, y1 = dugumler[dugum_id]
        x2, y2 = dugumler[HEDEF_ID]
        return math.hypot(x2 - x1, y2 - y1)

    return float("inf")


# ============================================================
#  ENGEL CEZASI – Greedy (DFS cezasının 1/10'u)
# ============================================================
def _engel_cezasi_greedy(harita, engeller, a_id, b_id):
    ceza = dfs_engel_cezasi(harita, engeller, a_id, b_id)
    if ceza is None:
        return None
    return float(ceza) / 10.0


# ============================================================
#  GREEDY YOL (adım sayısı dönen versiyon)
# ============================================================
def greedy_yol_adimli(
    harita: Harita,
    baslangic_id: int,
    engeller: List,
    yasakli_kenarlar: Optional[Set[Tuple[int, int]]] = None,
):
    graf: Dict[int, Dict[int, float]] = getattr(harita, "ikili_yol_graf", {})
    dugumler = getattr(harita, "ikili_yol_dugumleri", [])
    yasakli_kenarlar = yasakli_kenarlar or set()

    visited = set()
    parent = {}

    acik = []
    ilk_h = _heuristik(harita, baslangic_id)
    heapq.heappush(acik, (ilk_h, baslangic_id))
    parent[baslangic_id] = None

    adim = 0
    max_gen = max(200, len(dugumler) * 3)

    while acik and adim < max_gen:
        _, simdiki = heapq.heappop(acik)

        if simdiki in visited:
            continue

        visited.add(simdiki)
        adim += 1

        if simdiki == HEDEF_ID:
            break

        for komsu in graf.get(simdiki, {}):
            if komsu in visited:
                continue

            h = _heuristik(harita, komsu)
            if h == float("inf"):
                continue

            ceza = _engel_cezasi_greedy(harita, engeller, simdiki, komsu)
            if ceza is None:
                continue

            toplam = h + ceza

            parent[komsu] = simdiki
            heapq.heappush(acik, (toplam, komsu))

    if HEDEF_ID not in visited:
        return [], adim

    rota = []
    cur = HEDEF_ID
    while cur is not None:
        rota.append(cur)
        cur = parent.get(cur)

    rota.reverse()
    return rota, adim


# ============================================================
#  KLASİK GREEDY (rota döner)
# ============================================================
def greedy_yol(
    harita: Harita,
    baslangic_id: int,
    engeller: List,
    yasakli_kenarlar: Optional[Set[Tuple[int, int]]] = None,
):
    rota, _ = greedy_yol_adimli(harita, baslangic_id, engeller, yasakli_kenarlar)
    return rota


# ============================================================
#  PERFORMANS TESTİ + ÇİZGİ GRAFİĞİ
# ============================================================
def greedy_test_grafik(
    harita: Harita,
    baslangic_id: int,
    engeller: List,
    tekrar=500
):
    sure_list = []
    adim_list = []
    index_list = list(range(tekrar))

    for _ in index_list:
        t1 = time.perf_counter()

        _, adim_sayisi = greedy_yol_adimli(harita, baslangic_id, engeller)

        t2 = time.perf_counter()

        sure_ms = (t2 - t1) * 1000
        sure_list.append(sure_ms)
        adim_list.append(adim_sayisi)

    # ============================
    #  Çizgi Grafik
    # ============================
    fig, ax1 = plt.subplots(figsize=(12, 6))

    # Süre (ms)
    ax1.plot(index_list, sure_list, linewidth=2)
    ax1.set_xlabel("Deneme Sayısı")
    ax1.set_ylabel("Süre (ms)")

    # Adım sayısı (ikinci eksen)
    ax2 = ax1.twinx()
    ax2.plot(index_list, adim_list, linewidth=2, linestyle="--")
    ax2.set_ylabel("Adım Sayısı")

    plt.title("Greedy Performans Analizi (Süre + Adım Sayısı)")
    plt.tight_layout()
    plt.show()
