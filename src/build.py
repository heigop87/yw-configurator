"""Build fjord-440-configurator.html from the template. Run: python3 build.py"""
import base64, io, json, os, re
from PIL import Image

B = "../dl_broch/im/i-%s.jp2"
FJ = ". Shown with options. Image: Fjord"
GAL = [  # key, file in fjord_img/, caption, fit (contain on white)
    ("hero", B % "000", "Fjord 440 open in white" + FJ, 0),
    ("hero2", B % "059", "Painted hull, shown in blue" + FJ, 0),
    ("bow", "heigo-deck.webp", "Deck from above, at anchor. Shown with options. Photo: Fjord", 1),
    ("cabin", "fjord-440-scheme1_fwdcabin_2.jpg", "Forward cabin, render" + FJ, 0),
    ("helm", "heigo-helm.webp", "Helm with Garmin displays. Shown with options. Photo: Fjord", 1),
    ("deck_std", "../pdf/deck_std.jpg", "Deck plan, standard layout D1, E1, F1", 1),
    ("deck_d2", "../pdf/deck_d2.jpg", "Deck plan with module D2", 1),
    ("deck_d3f2", B % "046", "Deck with modules D3 and F2, render" + FJ, 1),
    ("low_a1", B % "037", "Lower deck, layout A1, render. Image: Fjord", 1),
    ("low_a2", B % "055", "Lower deck, layout A2, render. Image: Fjord", 1),
    ("low_a3", B % "052", "Lower deck, layout A3, render. Image: Fjord", 1),
    ("low_a4", B % "049", "Lower deck, layout A4, render. Image: Fjord", 1),
]

def uri(im, fmt, **kw):
    b = io.BytesIO(); im.save(b, fmt, **kw)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(b.getvalue()).decode()

def load(f):
    im = Image.open("fjord_img/" + f).convert("RGB")
    m = re.match(r"(.*i-)(\d{3})\.jp2$", f)  # brochure cut-outs: the next image is the PDF soft mask
    p = m and "fjord_img/%s%03d.png" % (m[1], int(m[2]) + 1)
    if p and os.path.exists(p):
        a = Image.open(p).convert("L")
        if a.size == im.size:
            im = Image.composite(im, Image.new("RGB", im.size, "white"), a)
    return im

gal = {}
for k, f, cap, fit in GAL:
    im = load(f)
    if k.startswith("low_a"):  # Heigo: show only the drawn cabin part, the aft 40% of the render is empty hull
        im = im.crop((int(im.width * .4), 0, im.width, im.height))
    if im.height > im.width:  # deck plans lie bow to the right, like the lower deck renders
        im = im.rotate(-90, expand=True)
    im.thumbnail((1600, 1600))
    gal[k] = {"src": uri(im, "JPEG", quality=76), "cap": cap, "fit": fit}

FEAT = {  # option code -> (file, caption, contain). One picture per option; CODE_2 is a second one.
    "XB3502": (B % "012", "Bathing platform lowered, with ladder, render" + FJ, 0),
    "XV2036": (B % "007", "Electric bimini extended aft with the side sun protection lowered, render" + FJ, 0),
    "XE5006": (B % "009", "TV lowered from the T-Top, render" + FJ, 0),
    "XM8007": (B % "015", "Rear bench turned to face aft, render" + FJ, 0),
    "XM8006": (B % "016", "Aft sunpad and rear bench, render" + FJ, 0),
    "XL2002": (B % "020", "Guest cabin with sofa and wardrobe, render" + FJ, 0),
    "XU5020": (B % "018", "Cabin in baltic blue and nordic oak, render" + FJ, 0),
    "XU6018": (B % "017", "Lower deck lobby with oak floorboard, render" + FJ, 0),
    "XC2010": ("../dl_mk/volvo/f.png", "Volvo Penta D6 with DPI drive. Volvo Penta shows one picture for the D6 DPI range. Image: Volvo Penta", 1),
    "XD3300": ("../dl_mk/seakeeper/f.png", "Seakeeper 5. Image: Seakeeper", 1),
    "XD3001": ("../dl_mk/panda/im/i-000.jpg", "Fischer Panda 10000i generator. Image: Fischer Panda", 1),
    "XN2001": ("../dl_mk/fantom/f.jpg", "Garmin Fantom 18 radar dome. Image: Garmin", 1),
    "XN3700": ("../dl_mk/gsd25/f.jpg", "Garmin GSD 25 sonar module. Image: Garmin", 1),
    "XN3810": ("../dl_mk/surround/f.jpg", "Garmin Surround View camera system. Image: Garmin", 1),
    # Photos Heigo supplied, shown whole (contain), never cropped.
    "XB4036": ("heigo-anchor.webp", "Slide-out anchor system, extended at the bow. Photo: Fjord", 1),
    "XU1050": ("heigo-bow1.webp", "Bow sunpad with the backrest lifted. Photo: Fjord", 1),
    "XU1050_2": ("heigo-bow2.webp", "Bow sunpad with the backrest lifted, under way. Photo: Fjord", 1),  # second picture of XU1050
    "XD4011": ("heigo-uwlights.webp", "Underwater lights on the transom. Photo: Fjord", 1),
    "XB3502_2": ("heigo-platform.webp", "Bathing platform lowered into the water, with the integrated ladder. Photo: Fjord", 1),
    "XB3101": ("heigo-hatch.webp", "T-Top with the ventilation hatch open. Photo: Fjord", 1),
}
data = json.load(open("fjord_data.json"))
codes = {i["code"] for s in data for i in s["items"]}
assert not {c.split("_")[0] for c in FEAT} - codes
assert len({v[0] for v in FEAT.values()}) == len(FEAT), "a picture is used on two options"
for c, (f, cap, fit) in FEAT.items():
    im = Image.open("fjord_img/" + f).convert("RGBA")
    bg = Image.new("RGB", im.size, "white"); bg.paste(im, mask=im.split()[3])  # cut-outs sit on white
    bg.thumbnail((1100, 1100))
    gal["f_" + c] = {"src": uri(bg, "JPEG", quality=76), "cap": cap, "fit": fit}

# Customer wording. Every option the customer sees needs a title; the dealer keeps builder names.
copy = json.load(open("copy.json"))
cust = {i["code"] for s in data if s["name"] != "Shipping and documents" for i in s["items"]}
assert not set(copy) - codes, set(copy) - codes
assert not cust - set(copy), cust - set(copy)

lg = Image.open("logo_img.png").convert("RGBA")
fonts = {f: base64.b64encode(open("fonts/" + f, "rb").read()).decode()  # embedded for the Build Sheet PDF
         for f in ("Figtree-Regular.ttf", "Figtree-SemiBold.ttf", "Poppins-SemiBold.ttf")}

# Factory sheet for the Excel export: the browser sets Selection (R), Feature (O) and the header cells.
import zipfile
src = zipfile.ZipFile("factory.xlsx")  # copy of ~/Downloads/440 open offer sheet.xlsx
x = src.read("xl/worksheets/sheet1.xml").decode()
mast = {m[1]: m[2] for m in re.finditer(r'<f t="shared" ref="[^"]+" si="(\d+)">(.*?)</f>', x)}
def unshare(m):  # column R only: write each shared formula out, so setting one Selection cell never breaks its neighbours
    r, si = m[1], re.search(r'si="(\d+)"', m[2])[1]
    f = mast[si]
    assert re.fullmatch(r'\$R\$\d+|IF\(P\d+="standard","1",0\)', f), f
    return '<c r="R%s"%s><f>%s</f>' % (r, m[3], re.sub(r'P\d+', 'P' + r, f))
x = re.sub(r'<c r="R(\d+)"([^>]*)><f t="shared"([^>]*?)(?:/>|>.*?</f>)', lambda m: unshare((m[0], m[1], m[3], m[2])), x)
assert 't="shared"' not in "".join(re.findall(r'<c r="R\d+"[^>]*>.{0,40}', x)), "R still shared"
def ftext(c):
    f = re.search(r'<f([^>]*)(?:/>|>(.*?)</f>)', c)
    return "" if not f else f[2] or mast[re.search(r'si="(\d+)"', f[1])[1]]
xrow = {}
for r, b in re.findall(r'<row [^>]*r="(\d+)"[^>]*>(.*?)</row>', x, re.S):
    m = re.search(r'<c r="B%s"[^>]*>.*?<v>(X[A-Z]\d{4})</v>' % r, b, re.S)
    if not m: continue
    R = re.search(r'<c r="R%s"[^>]*?(?:/>|>.*?</c>)' % r, b, re.S)[0]
    if "$R$" in ftext(R): continue  # package contents follow the package row
    assert ':' not in (re.search(r'ref="([^"]+)"', R) or [0, ''])[1], r  # replacing R never breaks a shared range
    assert '<c r="O%s"' % r in b, r
    xrow[m[1]] = int(r)
assert set(xrow) == codes, set(xrow) ^ codes
for c in ("C3", "C6", "C9", "V7"): assert '<c r="%s"' % c in x, c
b = io.BytesIO(); out = zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED)
for n in src.namelist():
    if n == "xl/calcChain.xml": continue  # Excel rebuilds it; a stale chain reads as a damaged file
    d = src.read(n)
    if n == "[Content_Types].xml": d = re.sub(rb'<Override PartName="/xl/calcChain.xml"[^>]*/>', b"", d)
    if n == "xl/_rels/workbook.xml.rels": d = re.sub(rb'<Relationship [^>]*calcChain[^>]*/>', b"", d)
    if n == "xl/worksheets/sheet1.xml": d = x.encode()
    if n == "xl/workbook.xml":
        d, k = re.subn(rb"<calcPr ", b'<calcPr fullCalcOnLoad="1" ', d); assert k == 1
    out.writestr(n, d)
out.close()

t = open("configurator.tpl.html").read()
# today's ECB euro reference rate, baked in as the fallback for the page's live fetch
import re, urllib.request, datetime
x = urllib.request.urlopen("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml", timeout=20).read().decode()
rate, day = re.search(r"currency='USD' rate='([0-9.]+)'", x).group(1), re.search(r"time='([0-9-]+)'", x).group(1)
assert 0.5 < float(rate) < 2, rate
t = t.replace("/*RATE*/", rate).replace("/*RATEDAY*/", datetime.date.fromisoformat(day).strftime("%-d %b %Y"))
for ph, val in (("/*DATA*/", open("fjord_data.json").read().replace("</", "<\\/")),
                ("/*COPY*/", json.dumps(copy).replace("</", "<\\/")),
                ("/*LOGO*/", uri(lg, "PNG")), ("/*GAL*/", json.dumps(gal)), ("/*FONTS*/", json.dumps(fonts)),
                ("/*XLSX*/", base64.b64encode(b.getvalue()).decode()), ("/*XROW*/", json.dumps(xrow))):
    assert t.count(ph) == 1, ph
    t = t.replace(ph, val)
open("fjord-440-configurator.html", "w").write(t)
print("built", len(t) // 1024, "KB")
