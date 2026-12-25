#!/bin/bash
# og.sh <site folder>: the 1200x630 picture a shared link shows, per language (snap Firefox: no profile under /tmp).
set -e; site=$(realpath "$1"); cd "$(dirname "$0")"; t="$PWD/og-tmp"; trap 'rm -rf "$t"' EXIT; mkdir -p "$t/ff"; cp -r "$site/img" "$site/fonts" "$site/icon.svg" "$t/"
make() {
  sed "s|@H1@|$2|; s|@P@|$3|; s|@L@|$1|" og.html > "$t/og.html"
  timeout 60 firefox --headless --no-remote --profile "$t/ff" --window-size=1200,630 --screenshot "$t/og-$1.png" "file://$t/og.html" >/dev/null 2>&1
  python3 -I -c "import sys; from PIL import Image; i=Image.open(sys.argv[1]).convert('RGB'); assert i.size==(1200,630); i.save(sys.argv[2],optimize=True)" "$t/og-$1.png" "$site/og-$1.png"
}
make it 'Il tuo curriculum in PDF, dal telefono' 'Gratis e senza registrarti.<br>Per iPhone e iPad.'
make en 'Your CV as a PDF, from your phone' 'Free, with no sign-up.<br>For iPhone and iPad.'
make de 'Ihr Lebenslauf als PDF, direkt vom Handy' 'Kostenlos und ohne Anmeldung.<br>Für iPhone und iPad.'
make fr 'Votre CV en PDF, depuis votre téléphone' 'Gratuit et sans inscription.<br>Pour iPhone et iPad.'
make es 'Tu currículum en PDF, desde el teléfono' 'Gratis y sin registrarte.<br>Para iPhone y iPad.'
make pt 'Seu currículo em PDF, direto do celular' 'Grátis e sem cadastro.<br>Para iPhone e iPad.'
