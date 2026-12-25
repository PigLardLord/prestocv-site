// node --test tests/ : the language the server picks, on the real pages of this folder.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import worker, { language } from '../worker.js';

const root = new URL('../', import.meta.url);
const ASSETS = { async fetch(request) {
  const path = new URL(request.url).pathname;
  try { return new Response(await readFile(new URL('.' + path, root)), { headers: { 'Content-Type': 'text/html; charset=utf-8', ETag: `"${path}"` } }); }
  catch { return new Response('Not found', { status: 404 }); }
} };
const get = (path, accept, host = 'https://prestocv.app') => worker.fetch(new Request(host + path, { headers: accept === undefined ? {} : { 'Accept-Language': accept } }), { ASSETS });

test('the language follows Accept-Language, with English as the default', () => {
  for (const [header, expected] of [
    [null, 'en'], ['', 'en'], ['*', 'en'], ['pl', 'en'], ['ja,zh;q=0.8', 'en'], ['nonsense;;q=,,', 'en'],
    ['it', 'it'], ['it-IT,it;q=0.9,en-US;q=0.8,en;q=0.7', 'it'], ['de-AT', 'de'], ['DE-ch', 'de'], ['fr-CA,fr;q=0.8', 'fr'],
    ['es-419,es;q=0.9', 'es'], ['pt-BR', 'pt'], ['pt-PT', 'pt'], ['zh-Hant-TW,es;q=0.3', 'es'],
    ['ca,es;q=0.9,en;q=0.8', 'es'],                       // a language we lack, then the next choice
    ['en;q=0.5,it;q=0.9', 'it'], ['en, it', 'en'], ['it;q=0.8, fr;q=0.8', 'it'],
    ['it;q=0,de;q=0.4', 'de'], ['it;q=0', 'en'], ['*;q=0.5,fr;q=0.2', 'en'], ['de ; Q=0.7 , it ; q=0.3', 'de'],
    ['item', 'en'], ['it;q=9', 'en'],                     // not a prefix match, and not a valid weight
  ]) assert.equal(language(header), expected, String(header));
});

test('the address / answers in the language of the browser, in place', async () => {
  for (const [accept, lang] of [['it-IT,it;q=0.9,en;q=0.8', 'it'], ['de', 'de'], ['fr', 'fr'], ['es-MX', 'es'], ['pt-BR', 'pt'], ['en-GB', 'en'], ['pl', 'en'], [undefined, 'en']]) {
    const answer = await get('/', accept);
    assert.equal(answer.status, 200);
    assert.equal(answer.headers.get('Content-Language'), lang);
    assert.equal(answer.headers.get('Content-Location'), `/${lang}/`);
    assert.match(answer.headers.get('Vary'), /accept-language/i);
    assert.match(await answer.text(), new RegExp(`<html lang="${lang}`));
  }
});

test('the support address answers in the language of the browser too, with a way to write to us', async () => {
  for (const [accept, lang] of [['it-IT,it;q=0.9', 'it'], ['de-AT', 'de'], ['pl', 'en'], [undefined, 'en']]) {
    const answer = await get('/support.html', accept);
    assert.equal(answer.status, 200);
    assert.equal(answer.headers.get('Content-Language'), lang);
    assert.equal(answer.headers.get('Content-Location'), `/${lang}/support.html`);
    assert.match(answer.headers.get('Vary'), /accept-language/i);
    const text = await answer.text();
    assert.match(text, new RegExp(`<html lang="${lang}`));
    assert.match(text, /class="button" href="mailto:support@prestocv\.app\?/);
  }
  const own = await get('/fr/support.html', 'it');
  assert.equal(own.headers.get('Content-Language'), 'fr'); assert.equal(own.headers.get('Vary'), null);
});

test('every page has a link to support in its own language', async () => {
  for (const lang of ['en', 'de', 'es', 'fr', 'it', 'pt']) for (const page of ['', 'support.html'])
    assert.ok((await (await get(`/${lang}/${page}`)).text()).includes(`href="/${lang}/support.html"`), `${lang}/${page}`);
});

test('a language address always answers in that language, whatever the browser says', async () => {
  for (const lang of ['en', 'de', 'es', 'fr', 'it', 'pt']) {
    const answer = await get(`/${lang}/`, 'it');
    assert.equal(answer.status, 200);
    assert.equal(answer.headers.get('Content-Language'), lang);
    assert.equal(answer.headers.get('Vary'), null);
    assert.match(await answer.text(), new RegExp(`<html lang="${lang}`));
  }
});

test('a page the browser already has is not sent again', async () => {
  const answer = await worker.fetch(new Request('https://prestocv.app/', { headers: { 'Accept-Language': 'it' } }), { ASSETS: { fetch: async () => new Response(null, { status: 304, headers: { ETag: '"x"' } }) } });
  assert.equal(answer.status, 304); assert.match(answer.headers.get('Vary'), /accept-language/i);
});

test('other addresses: the slash, www and http move, the rest is not found', async () => {
  for (const [path, host, to] of [['/it', 'https://prestocv.app', 'https://prestocv.app/it/'], ['/?a=1', 'https://www.prestocv.app', 'https://prestocv.app/?a=1'], ['/', 'http://prestocv.app', 'https://prestocv.app/']]) {
    const answer = await get(path, 'de', host);
    assert.equal(answer.status, 301); assert.equal(answer.headers.get('Location'), to);
  }
  assert.equal((await get('/nothing', 'it')).status, 404);
  for (const path of ['/pl/', '/pl/support.html', '/itsupport.html', '//']) assert.equal((await get(path, 'it')).status, 404, path);
});
