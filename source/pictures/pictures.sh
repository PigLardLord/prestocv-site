#!/bin/bash
# pictures.sh <folder of PDFs> <out folder>: the site's CV pictures from the PDFs the tool drew.
set -e; in=$(realpath "$1"); mkdir -p "$2"; out=$(realpath "$2"); tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
for f in {oss,care,pflege,soignante,gerocultora,cuidadora}-{compact,minimal,modern,professional} {domicilio,homecare,ambulant,domicile,ayuda,domiciliar}-compact; do pdftoppm -r 200 -f 1 -l 1 -png -singlefile "$in/$f.pdf" "$tmp/$f"; done
python3 -I - "$tmp" "$out" <<'PY'
import sys
from PIL import Image
tmp, out = sys.argv[1:]
page = lambda n: Image.open(f'{tmp}/{n}.png').convert('RGB')
def save(i, w, n):
    i = i.resize((w, round(i.height * w / i.width)), Image.LANCZOS); i.save(f'{out}/{n}.webp', quality=88, method=6); print(n, *i.size)
for lang, first, second in (('it', 'oss', 'domicilio'), ('en', 'care', 'homecare'), ('de', 'pflege', 'ambulant'),
                            ('fr', 'soignante', 'domicile'), ('es', 'gerocultora', 'ayuda'), ('pt', 'cuidadora', 'domiciliar')):
    a = page(first + '-compact'); W, H = a.size
    save(a.crop((0, 0, W, int(H * .655))), 1200, f'{lang}-cv')
    for d in ('compact', 'professional', 'modern', 'minimal'): save(page(f'{first}-{d}'), 520, f'{lang}-{d}')
    for k, n in enumerate((first, second), 1): save(page(n + '-compact').crop((int(W * .06), int(H * .035), int(W * .94), int(H * .2885))), 1000, f'{lang}-version-{k}')
PY
