# Builds portfolio pictures for logodizy.
# Single logos (from coverplace.ru/logos) -> public/works/<slug>{-lg,,-md,-sm}.webp, square centre crops.
# Branding cases (Desktop folder) -> public/cases/<brand>-<n>{,-md}.webp keeping their own proportions,
# plus src/cases.json with sizes for width/height attributes.
# usage: python scripts/logo-works.py <coverplace-dir> <branding-dir>
import sys, os, json
from PIL import Image
cp, br = sys.argv[1], sys.argv[2]
LOGOS = [('e22bf80bfa8f','kustom-kafe'),('6223c0fc5041','aero'),('5ad8b67c1600','watch-boss'),('e20a880b1a8b','eria'),
 ('3a255c2791d6','star'),('de797181a171','helium'),('51c648a9c546','overtype'),('336598694bc2','wise-creative'),
 ('91379c7cc71e','znak-molniya'),('a30641360684','hype'),('57dad992ac5a','neo'),('cb6d607e57d5','znak-z'),
 ('96248d7dc5ad','liquid'),('f954239010c5','znak-r'),('cef8270a67b9','graffiti'),('18481724bc8d','birka'),
 ('6f044a384f7e','znak-zvezda'),('dac616f3ab72','znak-k'),('5ff63c8c6f07','motion-picture')]
os.makedirs('public/works', exist_ok=True); os.makedirs('public/cases', exist_ok=True)
def square(im):
  w, h = im.size; s = min(w, h); return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))
for h, slug in LOGOS:
  im = square(Image.open(os.path.join(cp, h + '.webp')).convert('RGB'))
  for suf, size in [('-lg', min(im.width, 1080)), ('', 400), ('-md', 240), ('-sm', 96)]:
    im.resize((size, size), Image.LANCZOS).save(f'public/works/{slug}{suf}.webp', quality=86 if suf != '-lg' else 88)
CASES = {
 'tochka': ('точка', ['0356404a509065491a8be3f5e1505dd7', '1', '0ca27e5d342ea18d46922ea50fe91d5b', '177f7d124aa30bd38714303ff3c74538', '663328d656328a77c5c8b5049b2cf5a0', '7638c94f783564f0208826fe1c12c223', 'bd5b98bb02ac3fc52a79f06414874c37', 'f249940a61ff2aa7a649d15138438b7c']),
 'kofaradi': ('Новая папка', ['9bc8682b798826b7e97f94dccd4321ce', '3ce004811efba05bb57bf50b71d17114', '6d4cfc95f10ab77d3aa3e08b8053e947', 'b39b0eff6936dabd48b0ec1f931d6941', 'b8b0a76441002f2efcea7bbee326fd52']),
 'painpain': ('Новая папка (5)', ['7feef2356cc941e3a08684e5f3051805', '4410e855e6af1486550ae62a1b23f49a', '445020ab58ccd68890c6073873ebc8e8', '9374a4ca969f70fd623516dcbcce6e76', 'f09c1d619896ccfcf76ac3761063d4d2', 'da5f5fbf92a6ee45d04db5071079afa4', 'c5b0c277ce498cfc5cafb5d7c3147ea4', 'b3185a3d8cfb2990520871ddbc1109a4']),
 'charuche': ('Новая папка (2)', ['09a3cb8d19e5b86b819d141f7071dd5c', '2a65dd495c5a1f3eefe6f46359cfe153', '2c60933e87c28f1d261a8d1a33b552ca', '7218d7bdc28f9306e22613a3a6594201', '7ad396c7a612ba326413e508920e6a03', 'afb0ea9ed7f68c37c3bcbfdd236cba50', 'b8142866ae2d64819eadb05a40f38fea', 'ebee4d6e091f3112e2648287dab673b0', '5884937be78a881fcc64d5aa24cf826e']),
 'nocaff': ('Новая папка (4)', ['284e03ec5d7bd430762c8945e1bab5aa', '34bcdcad6c85e335a381ea21392b423c', '498b95239d764d16307b65fee937aeef', '76844ceb2b7975604d7103220be4c6cb', 'e0a9914fd7a06b250022cad1284db2f5']),
 'melabody': ('Новая папка (3)', ['5de1d697f1d522923887f6cfc12753ef', '5d8b492d9de2e7487cceeddfaa1f68a7', '63a2d2b5917bfc825ecdb26155ad05a7', '6ba2ef54aa31b5ec99596daa6ad69e11', 'cb3828755cf915cd87b06c5ba0cfa961', 'd4a2d865976941c7aced139452dfdfd4']),
}
def trim_white(im, name):
  # cut off light frames around collages: edge rows/columns where almost every pixel is near-white,
  # (frames only: at most 5% per side, so light backgrounds inside the picture stay), plus a few pixels more
  # so no light hairline is left; nothing changes on photos without a frame
  g = im.convert('L'); w, h = g.size; px = g.load()
  def light(line): return sum(1 for v in line if v > 240) >= len(line) * 0.97
  def row(y): return [px[x, y] for x in range(0, w, 2)]
  def col(x): return [px[x, y] for y in range(0, h, 2)]
  t = 0
  while t < h // 20 and light(row(t)): t += 1
  b = h
  while b > h - h // 20 and light(row(b - 1)): b -= 1
  l = 0
  while l < w // 20 and light(col(l)): l += 1
  r = w
  while r > w - w // 20 and light(col(r - 1)): r -= 1
  if sum([t > 0, b < h, l > 0, r < w]) < 2: return im  # a frame has light edges on two sides at least
  pad = 4
  box = (l + pad if l else 0, t + pad if t else 0, r - pad if r < w else w, b - pad if b < h else h)
  print('trim', name, im.size, '->', box)
  return im.crop(box)
sizes = {}
for brand, (folder, files) in CASES.items():
  sizes[brand] = []
  for n, f in enumerate(files, 1):
    im = trim_white(Image.open(os.path.join(br, folder, f + '.jpg')).convert('RGB'), f'{brand}-{n}')
    for suf, H in [('', 720), ('-md', 420)]:
      W = round(im.width * H / im.height)
      im.resize((W, H), Image.LANCZOS).save(f'public/cases/{brand}-{n}{suf}.webp', quality=84)
    # -lg for the photo viewer: long side up to 1600 px, never upscaled
    k = min(1, 1600 / max(im.size))
    im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(f'public/cases/{brand}-{n}-lg.webp', quality=86)
    sizes[brand].append([round(im.width * 720 / im.height), 720])
json.dump(sizes, open('src/cases.json', 'w'), indent=1)
print('ok')
