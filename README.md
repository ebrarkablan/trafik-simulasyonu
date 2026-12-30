# Trafik Simülasyonu: Arama Algoritmalarıyla Rota Bulma

Pygame ile yapılmış bir şehir içi trafik simülasyonu. Ana araç, seçilen arama algoritmasıyla hastaneye giden rotayı bulur; yoldaki engeller rotayı ve maliyeti etkiler.

![Simülasyon ekranı](docs/ekran.png)

## Algoritmalar

| Algoritma | Dosya |
|---|---|
| BFS, UCS | `sezgisel_olmayan.py` |
| DFS | `dfs.py` |
| A*, IDA* | `optimal_sezgisel.py` |
| Greedy | `greedy.py` |

## Özellikler

- Yol ağı 146 düğümlü yönlü bir graf olarak tutulur, araçlar sağ şeridi kullanır.
- Engeller: trafik ışığı, yaya geçidi, hız kesici, kaygan zemin ve yol çalışması.
- Diğer araçlar kendi rotalarında hareket eder.
- Algoritma, başlangıç noktası (A/B/C) ve hız limiti ekrandan seçilir.
- Sonuç panelinde adım sayısı, maliyet ve süre görünür.

## Çalıştırma

```
pip install -r requirements.txt
python main.py
```

Sağ alttaki panelden bir algoritma seçince araç yola çıkar. `D` tuşu düğümleri gösteren hata ayıklama modunu açar.

## Hakkında

Yapay zekâ dersi için grup ödevi olarak geliştirildi.