# PrestoCV site

The home, support and privacy pages of PrestoCV, the free CV and resume maker for iPhone and iPad, served at <https://prestocv.app>.

- `en/`, `de/`, `es/`, `fr/`, `it/` and `pt/`: the home page and the support page in each language, with `home.css`, `home.js` and the pictures in `img/`. What the app does comes first, with no "new" or "today" label. What is planned stays under "What's cooking" and "From the page to the interview", with no dates, and moves up when its version is released.
- `img/`: CVs of invented people, printed by the app's own PDF engine. `og-<language>.png` is the picture a shared link shows.
- `worker.js`: at <https://prestocv.app/> and <https://prestocv.app/support.html> it answers in the first language of the browser's `Accept-Language` header that the site has, and in English when it has none. Each language's own addresses always answer in that language. `node --test tests/` checks it, and `wrangler.jsonc` tells Cloudflare how to serve the site.
- `index.html` and `support.html`: the English pages again, for a host that does not run `worker.js`.
- `support.html`: how to write to support, and answers to common questions.
- `privacy.html`: the privacy policy.
- `source.html`: where the app's code is published, and under which licence.

To put a change online: merge it, update `main`, then run `npm run deploy`, which runs the tests first. Merging alone does not change <https://prestocv.app>.

The app's code lives in its own repository, <https://github.com/PigLardLord/PrestoCV>. "PrestoCV" and its icon are trademarks of Giovanni Trovato.
