# 🌳 Fractal Tree Generator

Özyinelemeli (recursive) algoritmalar ve **L-sistemleri** kullanarak
fraktal ağaçlar, eğreltiotu ve doğal bitki desenleri üreten araç.
Çıktı, tarayıcıda açılabilen vektörel bir `.svg` dosyasıdır.

![tree](examples/tree-example.svg)

## Özellikler

- 🌲 Klasik özyinelemeli fraktal ağaç (ayarlanabilir derinlik, açı, rastgelelik)
- 🌿 L-sistem tabanlı eğreltiotu (fern) ve Barnsley-benzeri bitki desenleri
- 🎨 Özelleştirilebilir dal/yaprak renkleri (gövdeden uca renk geçişi)
- 📐 Otomatik ölçekleme — desen her zaman canvas'a tam sığar
- 🚫 Harici bağımlılık yok, sadece Python standart kütüphanesi

## Kurulum

Sadece Python standart kütüphanesi kullanılır, kurulum gerekmez.

## Kullanım

```bash
# Varsayılan fraktal ağaç
python3 fractal_tree.py

# Daha derin, daha düzenli bir ağaç
python3 fractal_tree.py --depth 12 --angle 18 --randomness 0.1 --seed 7

# Eğreltiotu deseni
python3 fractal_tree.py --style fern --output egreltiotu.svg

# Barnsley-benzeri bitki
python3 fractal_tree.py --style fractal_plant

# Özel renkler
python3 fractal_tree.py --branch-color "#4a3728" --leaf-color "#ff6b9d"
```

| Parametre | Açıklama | Varsayılan |
|---|---|---|
| `--style` | `tree`, `fern`, `fractal_plant` | tree |
| `--depth` | Özyineleme derinliği (sadece `tree`) | 10 |
| `--angle` | Dallanma açısı (derece) | 22.0 |
| `--randomness` | 0.0-1.0 arası rastgelelik | 0.25 |
| `--width` / `--height` | Canvas boyutu (piksel) | 900 / 900 |
| `--branch-color` / `--leaf-color` | Hex renk kodları | kahverengi / yeşil |
| `--output` | Çıktı dosya adı | `{style}.svg` |
| `--seed` | Rastgelelik seed değeri | rastgele |

Üretilen `.svg` dosyasını herhangi bir tarayıcıda veya görüntüleyicide
açabilir, ya da [CairoSVG](https://cairosvg.org/) gibi bir araçla PNG'ye
dönüştürebilirsiniz:

```bash
pip install cairosvg
python3 -c "import cairosvg; cairosvg.svg2png(url='tree.svg', write_to='tree.png')"
```

## Nasıl çalışır?

**Özyinelemeli ağaç:** Her dal, biraz kısalmış ve açısı değiştirilmiş iki
(bazen üç) alt dala bölünür. Bu işlem `depth` kadar tekrarlanır. Her
seviyede küçük rastgele sapmalar eklenerek doğal/organik bir görünüm
sağlanır.

**L-sistemleri (Lindenmayer Systems):** Bir başlangıç sembolünden
(axiom) başlayarak, üretim kurallarına (rules) göre sembol dizisi
tekrar tekrar genişletilir. Sonuçtaki dizi, bir "kaplumbağa grafiği"
(turtle graphics) yorumlayıcısı ile çizime dönüştürülür — `F` ileri
git, `+`/`-` dön, `[`/`]` durumu kaydet/geri yükle. Bu basit kurallar,
doğada görülen birçok bitki yapısını şaşırtıcı bir gerçekçilikle taklit
edebilir.

## Lisans

MIT


---

> Made in [discord.gg/codeshare](https://discord.gg/codeshare) · [astra-dev.com.tr](https://astra-dev.com.tr)
