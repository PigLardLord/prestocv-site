#!/bin/bash
# pictures.sh <folder of PDFs> <out folder>: the site's CV pictures from the PDFs the tool drew.
set -e; here=$(cd "$(dirname "$0")" && pwd); in=$(realpath "$1"); mkdir -p "$2"; out=$(realpath "$2"); tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
for f in {oss,care,pflege,soignante,gerocultora,cuidadora}-{compact,minimal,modern,professional} {domicilio,homecare,ambulant,domicile,ayuda,domiciliar}-compact; do echo "$f"; done | xargs -P 8 -I{} pdftoppm -r 290 -f 1 -l 1 -png -singlefile "$in/{}.pdf" "$tmp/{}"
python3 - "$here" "$tmp" "$out" <<'PY'
import sys
from multiprocessing import get_context
here, tmp, out = sys.argv[1:]; sys.path.insert(0, here); sys.dont_write_bytecode = True
from PIL import Image
from sheet import sheet
ANGLES = {'compact': -1.8, 'professional': 1.2, 'modern': -.9, 'minimal': 2}
page = lambda n: Image.open(f'{tmp}/{n}.png').convert('RGB')
def save(i, n): i.save(f'{out}/{n}.webp', quality=84, alpha_quality=90, method=6); print(n, *i.size, flush=True)
def language(names):
    lang, first, second = names; a = page(first + '-compact'); W, H = a.size
    save(sheet(a, 1400, 3.4), f'{lang}-cv')
    for d, angle in ANGLES.items(): save(sheet(page(f'{first}-{d}'), 600, angle, rim=.004), f'{lang}-{d}')
    for k, n in enumerate((first, second), 1):
        i = page(n + '-compact').crop((int(W * .06), int(H * .035), int(W * .94), int(H * .2885))); save(i.resize((1000, round(i.height * 1000 / i.width)), Image.LANCZOS), f'{lang}-version-{k}')
with get_context("fork").Pool(6) as pool: pool.map(language, (('it', 'oss', 'domicilio'), ('en', 'care', 'homecare'), ('de', 'pflege', 'ambulant'),
                                          ('fr', 'soignante', 'domicile'), ('es', 'gerocultora', 'ayuda'), ('pt', 'cuidadora', 'domiciliar')), 1)
PY
