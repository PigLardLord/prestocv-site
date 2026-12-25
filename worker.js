// Picks the page's language the way HTTP defines it (RFC 9110, section 12.5.4; lookup as in RFC 4647, section 3.4):
// "/" and "/support.html" answer in the first language of Accept-Language the site has, and in English when it has none.
// Each language also has its own addresses (/it/, /it/support.html...), which always answer in that language.
const LANGUAGES = ['en', 'de', 'es', 'fr', 'it', 'pt'];
const DEFAULT = 'en';

export function language(header) {
  const wanted = (header ?? '').split(',').flatMap(part => {
    const match = /^\s*([a-z]{1,8}(?:-[a-z0-9]{1,8})*|\*)\s*(?:;\s*q=(0(?:\.\d{0,3})?|1(?:\.0{0,3})?)\s*)?$/i.exec(part);
    return match ? [{ tag: match[1].toLowerCase(), weight: Number(match[2] ?? 1) }] : [];
  }).filter(({ weight }) => weight > 0).sort((a, b) => b.weight - a.weight);
  for (const { tag } of wanted) {
    if (tag === '*') return DEFAULT;
    const [base] = tag.split('-');
    if (LANGUAGES.includes(base)) return base;
  }
  return DEFAULT;
}

// The other files are served before this runs; only "/", "/support.html", the language folders and unknown addresses arrive here.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.protocol === 'http:' || url.hostname.startsWith('www.')) {
      url.protocol = 'https:'; url.hostname = url.hostname.replace(/^www\./, '');
      return Response.redirect(url, 301);
    }
    const [, folder, slash, page] = /^(?:\/([a-z]{2}))?(\/?)(support\.html)?$/.exec(url.pathname) ?? [];
    if (folder ? !LANGUAGES.includes(folder) || page && !slash : !slash) return new Response('Not found', { status: 404 });
    if (folder && !slash) { url.pathname += '/'; return Response.redirect(url, 301); }
    const chosen = folder ?? language(request.headers.get('Accept-Language'));
    const file = await env.ASSETS.fetch(new Request(new URL(`/${chosen}/${page ?? 'index.html'}`, url), request));
    const answer = new Response(file.body, file);
    answer.headers.set('Content-Language', chosen);
    if (!folder) { answer.headers.set('Content-Location', `/${chosen}/${page ?? ''}`); answer.headers.append('Vary', 'Accept-Language'); }
    return answer;
  },
};
