# İlmek

**A textile pixel typeface: one pixel is one stitch.**

![İlmek Kanaviçe](documentation/ilmek-kanavice.png)

İlmek (Turkish for "stitch" or "loop") turns every pixel into a stitch. Embroidery and knitting charts have always been pixel grids, so the letters can be stitched straight from the font: each pixel is one cross on the canvas or one loop in the knit. The letters share the 16-pixel skeleton of [Modul](https://github.com/serkankosemek-maker/modul).

![İlmek Örgü](documentation/ilmek-orgu.png)

## Family

| Family | Styles | Stitch |
|---|---|---|
| **İlmek Kanaviçe** (`Ilmek Kanavice`) | Regular, Bold | cross-stitch: the crosses touch at their corners, ready to use as an embroidery chart |
| **İlmek Örgü** (`Ilmek Orgu`) | Regular, Bold | knit stitch: V-shaped loops that interlock row by row, for knitwear and jacquard |

The family names inside the fonts are ASCII (`Ilmek Kanavice`, `Ilmek Orgu`); the Turkish spellings are used in the descriptions.

![The family](documentation/ilmek-family.png)

## Specs

- Cap height 10 px, x-height 7 px, ascenders 11 px, descender 3 px; 1 pixel = 128 units of a 2048-unit em; default line height 1.25 em
- A display face: posters, packaging, textiles and charts
- Latin: Turkish and all Western, Central and Eastern European alphabets (GF Latin Core), 361 characters plus 14 combining marks
- OpenType: `kern`, `tnum` (tabular figures), `zero` (slashed zero), `ccmp`, `mark`, `mkmk`

## Building

The letters are defined pixel by pixel in Python (`sources/glifler.py`, `sources/genis.py`) and shared with Modul. `sources/ilmek.py` draws every pixel as a cross or a knit loop. Every build gives byte-identical fonts.

```
cd sources
pip install -r requirements.txt
python ilmek.py ../fonts   # writes fonts/ttf and fonts/woff2
```

### UFO sources

`sources/ufo/` holds editable UFO sources for all 4 fonts, for font editors and for the Google Fonts toolchain. They are generated from the Python sources by `sources/ufo.py`, which runs the build and exports every font with its exact OpenType feature code (`features.fea`), so the two never drift apart. Built with fontmake or gftools, the UFOs give the same glyphs, metrics, features and shaping as the Python build.

```
cd sources
python ufo.py ../fonts          # rebuilds the fonts and regenerates the UFO sources
gftools builder config.yaml     # builds the fonts from the UFO sources (Google Fonts toolchain)
```

## License

Copyright 2026 The Ilmek Project Authors. This Font Software is licensed under the SIL Open Font License, Version 1.1 (see `OFL.txt`). The license is also available with a FAQ at https://openfontlicense.org

## Author

Serkan KÖSEMEK, Istanbul. More: [barkodyap.com/font](https://barkodyap.com/font)

---

**Türkçe:** İlmek bir tekstil piksel fontudur: 1 piksel = 1 ilmek. İlmek Kanaviçe çarpı işi, İlmek Örgü örgü ilmeğidir; harfler şema olarak doğrudan işlenebilir. Ücretsizdir; SIL Open Font License 1.1 ile kişisel ve ticari işlerde kullanılabilir, değiştirilebilir ve dağıtılabilir.
