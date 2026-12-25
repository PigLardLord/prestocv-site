# PrestoCV site

The home, support and privacy pages of PrestoCV, the free CV and resume maker for iPhone and iPad, served at <https://prestocv.app>.

- `source/`: the texts of the home and support pages in each language and the template around them. `build.py` holds the template with the Italian and English home texts, `words.py` the other four languages, `support.py` the support pages. What the app does comes first, with no "new" or "today" label. What is planned stays under "What's cooking" and "From the page to the interview", with no dates, and moves up when its version is released.
- `en/`, `de/`, `es/`, `fr/`, `it/`, `pt/`, `index.html` and `support.html`: written by `npm run build`, so they are not in Git. They use `home.css`, `home.js`, the pictures in `img/` and the typeface in `fonts/`.
- `fonts/`: Besley, served from here so that a visit asks nothing of other sites. Its licence, the SIL Open Font License, is in `fonts/OFL.txt`.
- `img/`: CVs of invented people, printed by the app's own PDF engine. `og-<language>.png` is the picture a shared link shows. `source/pictures/` makes them again: `printer/` prints the CVs of `cv/` on a Mac, `pictures.sh` cuts the pictures and turns the sheets with `sheet.py`, `og.sh` draws the shared-link ones.
- `worker.js`: at <https://prestocv.app/> and <https://prestocv.app/support.html> it answers in the first language of the browser's `Accept-Language` header that the site has, and in English when it has none. Each language's own addresses always answer in that language. `npm test` checks it, and `wrangler.jsonc` tells Cloudflare how to serve the site.
- `privacy.html`: the privacy policy.
- `source.html`: where the app's code is published, and under which licence.

## Changing the site

Edit the files, look at the result with `npm run dev`, and open a pull request. **A merge to `main` puts the site online:** Cloudflare builds the pages, runs the tests and publishes. If a page or a test fails, nothing changes online.

`npm run deploy` does the same from a computer signed in to Cloudflare. To go back to an earlier version: `npx wrangler rollback`.

The app's code lives in its own repository, <https://github.com/PigLardLord/PrestoCV>. "PrestoCV" and its icon are trademarks of Giovanni Trovato.
