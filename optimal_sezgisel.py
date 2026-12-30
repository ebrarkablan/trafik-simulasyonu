# optimal_sezgisel.py
# -*- coding: utf-8 -*-

import math
import heapq
import time
import matplotlib.pyplot as plt
from typing import Dict, List, Optional, Set, Tuple

from engel import HizKesici, KayganZemin, TrafikIsigi, YayaGecidi, YolCalismasi


# ----------------------------------------------------------
#  H E U R I S T I K
# ----------------------------------------------------------
def _heuristik(harita, dugum_id: int, hedef_id: int) -> float:
    if hasattr(harita, "heuristik_136") and hedef_id == 136:
        tablo = harita.heuristik_136
        if dugum_id in tablo:
            return tablo[dugum_id]

    dugumler = harita.ikili_yol_dugumleri
    x1, y1 = dugumler[dugum_id]
    x2, y2 = dugumler[hedef_id]
    return math.hypot(x2 - x1, y2 - y1)

# ----------------------------------------------------------
#  E N G E L   C E Z A S I
# ----------------------------------------------------------
def _engel_cezasi(harita, engeller, a_id, b_id):
    dugumler = harita.ikili_yol_dugumleri
    p1 = dugumler[a_id]
    p2 = dugumler[b_id]

    uzunluk = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    adim = max(6, int(uzunluk / 20)) if uzunluk > 0 else 1

    toplam = 0
    yol_k = getattr(harita, "YOL_KALINLIK", 100)

    for i in range(adim + 1):
        oran = i / adim
        x = p1[0] + (p2[0] - p1[0]) * oran
        y = p1[1] + (p2[1] - p1[1]) * oran

        for e in engeller:
            icinde = False
            if hasattr(e, "icinde_mi"):
                icinde = e.icinde_mi(x, y)
            elif hasattr(e, "carpisti_mi"):
                icinde = e.carpisti_mi(x, y)

            if not icinde:
                continue

            if isinstance(e, YolCalismasi):
                return None
            if isinstance(e, TrafikIsigi):
                toplam += yol_k * 0.7
            if isinstance(e, HizKesici):
                toplam += yol_k * 0.6
            if isinstance(e, KayganZemin):
                toplam += yol_k * 0.4
            if isinstance(e, YayaGecidi):
                toplam += yol_k * 0.5

    return toplam


# ----------------------------------------------------------
#  K E N A R   M A L İ Y E T İ
# ----------------------------------------------------------
def _kenar_maliyeti(harita, graf, dugumler, a, b, engeller, yasaklar):
    kenar = tuple(sorted((a, b)))
    if kenar in yasaklar:
        return None

    w = graf[a].get(b)
    if w is None:
        ax, ay = dugumler[a]
        bx, by = dugumler[b]
        w = math.hypot(bx - ax, by - ay)

    ceza = _engel_cezasi(harita, engeller, a, b)
    if ceza is None:
        return None

    return w + ceza


# ----------------------------------------------------------
#  A* A L G O R İ T M A S I
# ----------------------------------------------------------
def astar_yol(harita, baslangic, hedef, engeller, yasaklar=None):
    yasaklar = yasaklar or set()

    graf = harita.ikili_yol_graf
    dugumler = harita.ikili_yol_dugumleri

    g = {baslangic: 0}
    parent = {baslangic: None}

    open_q = []
    heapq.heappush(open_q, (0 + _heuristik(harita, baslangic, hedef), baslangic))

    kapali = set()

    while open_q:
        _, u = heapq.heappop(open_q)
        if u in kapali:
            continue
        kapali.add(u)

        if u == hedef:
            break

        for v in graf[u].keys():
            km = _kenar_maliyeti(harita, graf, dugumler, u, v, engeller, yasaklar)
            if km is None:
                continue

            yeni_g = g[u] + km
            if yeni_g < g.get(v, float("inf")):
                g[v] = yeni_g
                parent[v] = u
                f = yeni_g + _heuristik(harita, v, hedef)
                heapq.heappush(open_q, (f, v))

    if hedef not in parent:
        return []

    yol = []
    n = hedef
    while n is not None:
        yol.append(n)
        n = parent[n]
    return yol[::-1]


# ----------------------------------------------------------
#  IDA*  A L G O R İ T M A S I
# ----------------------------------------------------------
def ida_star_yol(harita, baslangic, hedef, engeller, yasaklar=None):
    yasaklar = yasaklar or set()
    graf = harita.ikili_yol_graf
    dugumler = harita.ikili_yol_dugumleri

    yol = [baslangic]
    maliyet = {}  # kenar maliyetleri bir kez hesaplanır
    en_iyi_g = {}  # bu turda her düğüme ulaşılan en düşük maliyet

    def dfs(n, g, limit):
        f = g + _heuristik(harita, n, hedef)
        if f > limit:
            return f
        if n == hedef:
            return "OK"
        # Aynı düğüme daha ucuza gelindiyse bu dalı tekrar açma
        if g >= en_iyi_g.get(n, float("inf")):
            return float("inf")
        en_iyi_g[n] = g

        min_next = float("inf")

        for v in graf[n].keys():
            if v in yol:
                continue

            if (n, v) not in maliyet:
                maliyet[(n, v)] = _kenar_maliyeti(harita, graf, dugumler, n, v, engeller, yasaklar)
            km = maliyet[(n, v)]
            if km is None:
                continue

            yol.append(v)
            r = dfs(v, g + km, limit)
            if r == "OK":
                return "OK"
            if isinstance(r, float) and r < min_next:
                min_next = r
            yol.pop()

        return min_next

    limit = _heuristik(harita, baslangic, hedef)

    while True:
        en_iyi_g.clear()
        r = dfs(baslangic, 0, limit)
        if r == "OK":
            return yol.copy()
        if r == float("inf"):
            return []
        limit = r


# ----------------------------------------------------------
# Y O L   M A L İ Y E T   H E S A B I
# ----------------------------------------------------------
def yol_maliyeti(harita, rota, engeller):
    if not rota or len(rota) < 2:
        return 0
    toplam = 0
    graf = harita.ikili_yol_graf
    dugumler = harita.ikili_yol_dugumleri
    for i in range(len(rota)-1):
        km = _kenar_maliyeti(harita, graf, dugumler, rota[i], rota[i+1], engeller, set())
        if km is None:
            return float("inf")
        toplam += km
    return toplam


# =====================================================================
#                          TEST – ZAMAN + MALİYET
# =====================================================================
if __name__ == "__main__":
    # Dummy harita (Sende gerçek Harita sınıfın varsa bunu silersin)
    class Harita:
        def __init__(self):
            self.ikili_yol_dugumleri = {
                0: (0, 0), 1: (10, 10), 2: (20, 15), 3: (30, 20),
            }
            self.ikili_yol_graf = {
                0: {1: 15},
                1: {0: 15, 2: 12},
                2: {1: 12, 3: 14},
                3: {2: 14}
            }
            self.YOL_KALINLIK = 100

    harita = Harita()
    engeller = []
    yasak = set()

    BAS = 0
    HEDEF = 3
    TEKRAR = 10

    astar_time = []
    ida_time = []
    astar_cost = []
    ida_cost = []

    print("\nKarşılaştırma başlıyor...\n")

    for t in range(TEKRAR):
        # A*
        t0 = time.time()
        r1 = astar_yol(harita, BAS, HEDEF, engeller, yasak)
        t1 = time.time()
        astar_time.append(t1 - t0)
        astar_cost.append(yol_maliyeti(harita, r1, engeller))

        # IDA*
        t0 = time.time()
        r2 = ida_star_yol(harita, BAS, HEDEF, engeller, yasak)
        t1 = time.time()
        ida_time.append(t1 - t0)
        ida_cost.append(yol_maliyeti(harita, r2, engeller))

    # ---- Grafik 1: ZAMAN ----
    plt.figure(figsize=(10,5))
    plt.plot(astar_time, label="A* Süre")
    plt.plot(ida_time, label="IDA* Süre")
    plt.title("A* vs IDA* Zaman Karşılaştırması")
    plt.xlabel("Tekrar")
    plt.ylabel("Süre (sn)")
    plt.grid()
    plt.legend()
    plt.show()

    # ---- Grafik 2: MALİYET ----
    plt.figure(figsize=(10,5))
    plt.plot(astar_cost, label="A* Maliyet")
    plt.plot(ida_cost, label="IDA* Maliyet")
    plt.title("A* vs IDA* Maliyet Karşılaştırması")
    plt.xlabel("Tekrar")
    plt.ylabel("Maliyet")
    plt.grid()
    plt.legend()
    plt.show()
 