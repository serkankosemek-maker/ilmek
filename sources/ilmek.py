"""İlmek ailesini üretir: python ilmek.py ../fonts  →  fonts/ttf ve fonts/woff2 (4 font)

Tekstil pikseli: 1 piksel = 1 ilmek. İki aile, aynı harf iskeleti (Modul ile ortak: glifler.py, genis.py):
  Ilmek Kanavice  çarpı işi; iki çapraz kol tek çokgen, çarpılar köşelerinden birbirine değer (nakış şeması)
  Ilmek Orgu      örgü ilmeği; iki ayrı bacaktan V, alt alta ilmekler iç içe geçer (triko, jakar)
Regular tek, Bold iki piksel kalınlığındaki iskeleti (build_pro.embolden) kullanır. kern, tnum, zero, ccmp, mark, mkmk
ve GDEF build_pro.make_fea'dan gelir. İç adlar ASCII'dir (Google Fonts kuralı); herkese açık yazım "İlmek Kanaviçe",
"İlmek Örgü"."""
import math, unicodedata, os, sys
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables import ttProgram
from build import pixels, PX
from genis import full_set, compose, MARKS
import build_pro as bp

FAMILY = 'Ilmek'   # proje adı (telif satırı); aile adları STYLES'ta
VERSION = '1.000'  # Google Fonts en az 1.000 ister; herkese açık ad yalnızca "İlmek"
REPO = 'https://github.com/serkankosemek-maker/ilmek'
UPM = 2048
LINE_ASC, LINE_DESC = 15 * PX, -5 * PX   # satır aralığı 20 px = 1,25 em (Google Fonts en az 1,2 ister)
DESC = ('Ilmek: a textile pixel typeface. One pixel is one stitch: cross-stitch (Kanavice) and knit (Orgu), '
        'ready for embroidery, knitwear and jacquard charts.')


def cross(pen, px):
    """Kanaviçe: çarpı işi; iki çapraz kol tek bir çokgen."""
    a, t = PX * 0.66, PX * 0.135
    local = [(-t, a), (t, a), (t, t), (a, t), (a, -t), (t, -t), (t, -a), (-t, -a), (-t, -t), (-a, -t), (-a, t), (-t, t)]
    c45 = math.cos(math.pi / 4)
    for (x, y) in px:
        cx, cy = (x + 0.5) * PX, (y + 0.5) * PX
        pts = [(round(cx + (u - v) * c45), round(cy + (u + v) * c45)) for (u, v) in local]
        area = sum(pts[i][0] * pts[(i + 1) % 12][1] - pts[(i + 1) % 12][0] * pts[i][1] for i in range(12))
        if area > 0: pts.reverse()
        pen.moveTo(pts[0]); [pen.lineTo(q) for q in pts[1:]]; pen.closePath()


def knit(pen, px):
    """Örgü: iki ayrı bacaktan oluşan V ilmeği; alt alta ilmekler iç içe geçer."""
    m, t, g, drop = PX * 0.0, PX * 0.30, PX * 0.03, PX * 0.30
    for (x, y) in px:
        x0, x1, y0, y1 = x * PX + m, (x + 1) * PX - m, y * PX - drop, (y + 1) * PX
        cx = (x + 0.5) * PX
        legs = [[(x0, y1), (x0 + t, y1), (cx - g, y0 + t * 0.9), (cx - g, y0), (cx - g - t * 0.5, y0)],
                [(x1 - t, y1), (x1, y1), (cx + g + t * 0.5, y0), (cx + g, y0), (cx + g, y0 + t * 0.9)]]
        for L in legs:
            pts = [(round(a), round(b)) for a, b in L]
            n = len(pts); area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))
            if area > 0: pts.reverse()
            pen.moveTo(pts[0]); [pen.lineTo(q) for q in pts[1:]]; pen.closePath()


# (aile, stil, ağırlık, iki piksellik iskelet, çizici)
STYLES = [('Ilmek Kanavice', 'Regular', 400, False, cross), ('Ilmek Kanavice', 'Bold', 700, True, cross),
          ('Ilmek Orgu', 'Regular', 400, False, knit), ('Ilmek Orgu', 'Bold', 700, True, knit)]


def skeleton(bold):
    G, _ = full_set()
    if not bold: return G
    BG = {}
    for ch, tr in G.items():
        dec = unicodedata.decomposition(ch)
        if ch not in bp.BOLD_OVR and len(dec.split()) == 2 and not dec.startswith('<'): continue
        BG[ch] = bp.BOLD_OVR.get(ch) or bp.embolden(*tr)[0]
    for ch in G:
        if ch not in BG:
            r = compose(ch, BG, bp.bold_acc)
            BG[ch] = r if r else bp.embolden(*G[ch])[0]
    return {ch: BG[ch] for ch in G}


def build(family, style, weight, bold, drawer, path):
    G = skeleton(bold)
    order = ['.notdef', 'space']; cmap = {32: 'space', 0xA0: 'space'}; glyphs = {}; adv = {}
    pen = TTGlyphPen(None)
    pen.moveTo((128, 0)); pen.lineTo((128, 1280)); pen.lineTo((768, 1280)); pen.lineTo((768, 0)); pen.closePath()
    pen.moveTo((256, 128)); pen.lineTo((640, 128)); pen.lineTo((640, 1152)); pen.lineTo((256, 1152)); pen.closePath()
    glyphs['.notdef'] = pen.glyph(); adv['.notdef'] = 896
    glyphs['space'] = TTGlyphPen(None).glyph(); adv['space'] = (4 + (1 if bold else 0)) * PX
    # names: karakter → glif adı; döşemeler (ch, i) anahtarıyla eklenir ki make_fea onları GDEF ve mark'a katsın
    names = {}; geom = {}

    def add(name, top, rows, seed, mark=False):
        px, w = pixels(top, rows)
        a = (w + 1) * PX; sx = 0
        if mark:  # sıfır genişlik; önceki küçük harfin ortasına denk gelecek kadar sola (Modul ile aynı kural)
            sx = -4 - (w - 1) // 2 - (1 if w % 2 == 0 else 0)
            px = [(x + sx, y) for x, y in px]; a = 0
        p = TTGlyphPen(None); drawer(p, px)
        glyphs[name] = p.glyph(); order.append(name); adv[name] = a
        geom[name] = (w, top, top - len(rows), sx)

    for ch, (top, rows) in G.items():
        name = bp.gname(ch); names[ch] = name; cmap[ord(ch)] = name
        if ch == '-': cmap[0x2010] = name; cmap[0x2011] = name
        add(name, top, rows, f'{ch}-0', mark=ch in MARKS)
    digits = '0123456789'
    tw = max(len(G[d][1][0]) for d in digits)
    zs = bp.BOLD_OVR['zero.slash'] if bold else bp.SLASH_ZERO
    extra = {bp.gname(d) + '.tf': bp.tab(G[d], tw) for d in digits}
    extra['zero.slash'] = zs; extra['zero.slash.tf'] = bp.tab(zs, max(tw, len(zs[1][0])))
    for n, (top, rows) in extra.items(): add(n, top, rows, n)

    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyphs)
    hm = {}
    for n in order:
        g = fb.font['glyf'][n]; g.recalcBounds(fb.font['glyf'])
        hm[n] = (adv[n], g.xMin if g.numberOfContours else 0)
    fb.setupHorizontalMetrics(hm)
    gl = [fb.font['glyf'][n] for n in order if fb.font['glyf'][n].numberOfContours]
    ymax, ymin = max(g.yMax for g in gl), min(g.yMin for g in gl)
    assert ymax <= LINE_ASC and ymin >= LINE_DESC, (ymax, ymin)
    fb.setupHorizontalHeader(ascent=LINE_ASC, descent=LINE_DESC, lineGap=0)
    ribbi = style in ('Regular', 'Bold', 'Italic', 'Bold Italic')
    ps = family.replace(' ', '') + '-' + style
    nt = {'copyright': f'Copyright 2026 The {FAMILY} Project Authors ({REPO})',
          'familyName': family if ribbi else f'{family} {style}', 'styleName': style if ribbi else 'Regular',
          'uniqueFontIdentifier': f'{VERSION};BKYP;{ps}', 'fullName': f'{family} {style}',
          'version': f'Version {VERSION}', 'psName': ps,
          'manufacturer': 'barkodyap.com', 'designer': 'Serkan KÖSEMEK', 'description': DESC,
          'vendorURL': REPO, 'designerURL': 'https://barkodyap.com',
          'licenseDescription': 'This Font Software is licensed under the SIL Open Font License, Version 1.1. '
                                'This license is available with a FAQ at: https://openfontlicense.org',
          'licenseInfoURL': 'https://openfontlicense.org'}
    if not ribbi: nt['typographicFamily'] = family; nt['typographicSubfamily'] = style
    fb.setupNameTable(nt, mac=False)
    fb.setupOS2(version=4, usWeightClass=weight, usWidthClass=5, fsType=0, achVendID='BKYP',
                fsSelection=(0x20 if style == 'Bold' else 0x40) | 0x80,
                sTypoAscender=LINE_ASC, sTypoDescender=LINE_DESC, sTypoLineGap=0,
                usWinAscent=max(LINE_ASC, ymax), usWinDescent=max(-LINE_DESC, -ymin),
                sxHeight=7 * PX, sCapHeight=10 * PX, usDefaultChar=0, usBreakChar=32,
                panose={'bFamilyType': 2, 'bSerifStyle': 11, 'bWeight': 8 if style == 'Bold' else 5, 'bProportion': 3,
                        'bContrast': 2, 'bStrokeVariation': 2, 'bArmStyle': 3, 'bLetterForm': 2, 'bMidline': 2, 'bXHeight': 4})
    fb.setupPost(isFixedPitch=0, underlinePosition=-2 * PX, underlineThickness=PX)
    fb.setupHead(unitsPerEm=UPM, fontRevision=float(VERSION), macStyle=1 if style == 'Bold' else 0)
    prep = newTable('prep'); prep.program = ttProgram.Program()
    prep.program.fromAssembly(['PUSHW[ ]', '511', 'SCANCTRL[ ]', 'PUSHB[ ]', '4', 'SCANTYPE[ ]']); fb.font['prep'] = prep
    gasp = newTable('gasp'); gasp.version = 1; gasp.gaspRange = {0xFFFF: 0x000F}; fb.font['gasp'] = gasp

    fea = bp.make_fea(G, names, geom)
    # ccmp: i/j üstüne aksan gelince noktasız biçime geç (hazır harfi olmayan birleşimler için)
    top_marks = [names[m] for m in MARKS if ord(m) not in (0x0326, 0x0327, 0x0328)]
    if 'ı' in names and 'ȷ' in names:
        fea += (f"lookup DOTLESS {{ sub {names['i']} by {names['ı']}; sub {names['j']} by {names['ȷ']}; }} DOTLESS;\n"
                f"feature ccmp {{ sub [{names['i']} {names['j']}]' lookup DOTLESS [{' '.join(top_marks)}]; }} ccmp;\n")
    addOpenTypeFeaturesFromString(fb.font, fea)
    os2 = fb.font['OS/2']; os2.recalcUnicodeRanges(fb.font); os2.recalcCodePageRanges(fb.font)
    os2.usFirstCharIndex = min(cmap); os2.usLastCharIndex = max(c for c in cmap if c < 0x10000)
    fb.font['head'].created = fb.font['head'].modified = 0x0000_0000_E3C2_5A80
    fb.save(path)
    f = TTFont(path, recalcTimestamp=False); f.flavor = 'woff2'; f.save(path.replace('/ttf/', '/woff2/').replace('.ttf', '.woff2'))
    return len(order)


if __name__ == '__main__':
    # feaLib tabloları kümelerin sırasına göre yerleştirir; sabit hash tohumu her derlemede bayt bayt aynı dosyayı verir
    if os.environ.get('PYTHONHASHSEED') != '0':
        os.environ['PYTHONHASHSEED'] = '0'; os.execv(sys.executable, [sys.executable] + sys.argv)
    out =sys.argv[1] if len(sys.argv) > 1 else '../fonts'
    os.makedirs(out + '/ttf', exist_ok=True); os.makedirs(out + '/woff2', exist_ok=True)
    for family, style, weight, bold, drawer in STYLES:
        ps = family.replace(' ', '') + '-' + style
        n = build(family, style, weight, bold, drawer, f'{out}/ttf/{ps}.ttf')
        print(ps, n, 'glif')
