import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';

const december = '/review/2026-12/';
const january = '/review/2027-01/';
const read = route => fs.readFileSync('public/' + route.replace(/^\//, ''), 'utf8');
const poems = [
  { prefix: december, slug: 'shita-ra-parashe', title: 'ଶୀତ ର ପରଶେ ଜଗତ ହସେ', author: '/writers/57b2cccb4266.html', november: 'article-16', hash: 'e46d771c209f67e8b62ad500a49cebc880a1fd8c481ce654bbcb837624a7802b' },
  { prefix: january, slug: 'tiki-bachhuri', title: 'ଟିକି ବାଛୁରୀ', author: '/writers/b98810c4015c.html', november: 'article-14', hash: '72798ebe692e7f025f13f7fe886e8a858b97a421dc33c098b955d8f59b07ddd9' },
  { prefix: january, slug: 'chaiti-khara', title: 'ଚଇତି ଖରା', author: '/writers/9b2a83434590.html', november: 'article-09', hash: 'd3843b527cbfbfc77e283f8919b8e8e3427404bb77132850a6853ec3b0f45414' },
  { prefix: january, slug: 'jahnmamu', title: 'ଜହ୍ନମାମୁ', author: '/writers/fb5e637ed769.html', november: 'article-20', hash: '3dd26a0531718d0b45c4de387e7cd332039cfacc04daa89dbb10bfa20fe5244a' },
];

test('December and January drafts retain original poems with independent navigation', () => {
  assert.equal((read(january+'index.html').match(/class="ia-article-card"/g)||[]).length,4);
  for (const route of [december+'index.html',january+'index.html',...poems.map(p=>p.prefix+p.slug+'.html')]) {
    const html=read(route);
    assert.match(html, /<html lang="or"/);
    assert.match(html, /<meta[^>]*content="noindex, follow"[^>]*name="robots"|<meta[^>]*name="robots"[^>]*content="noindex, follow"/);
    if(route !== december+'index.html')assert.match(html, /ସମ୍ପାଦକୀୟ ସମୀକ୍ଷା ଓ ଅନୁମୋଦନ ଅପେକ୍ଷାରେ/);
    assert.doesNotMatch(html, /data-reading-issue|data-reader-article|data-quiet-reader|editorial-private/);
    assert.doesNotMatch(html, /<a[^>]+href="\/editions\/2026-11\//);
  }
  for (const poem of poems) {
    const prefix = poem.prefix;
    const landing=read(prefix+'index.html');
    const route = prefix + poem.slug + '.html';
    const html = read(route);
    if(prefix===january)assert.ok(landing.includes('href="' + route + '"'));
    else assert.ok(landing.includes('href="article-01.html"'));
    assert.ok(landing.includes(poem.author));
    assert.ok(html.includes('<h1>' + poem.title + '</h1>'));
    assert.ok(html.includes('href="' + poem.author + '"'));
    assert.ok(html.includes('href="' + prefix + '"'));
    const prose = html.match(/<div class="ia-prose nov-poem">[\s\S]*?<\/div>/)?.[0];
    assert.ok(prose);
    assert.equal(crypto.createHash('sha256').update(prose).digest('hex'), poem.hash);
  }
});

// Text is read from public review copies; no private Studio export is needed in CI.
const decode = text => text.replace(/&#x([\da-f]+);|&#(\d+);|&(amp|lt|gt|quot|apos);/gi,
  (match,hex,decimal,named) => hex ? String.fromCodePoint(parseInt(hex,16)) : decimal ? String.fromCodePoint(Number(decimal)) : ({amp:'&',lt:'<',gt:'>',quot:'"',apos:"'"})[named.toLowerCase()]);
const literaryBodies = html => [...html.matchAll(/<div class="literary-text">([\s\S]*?)<\/div>/g)].map(match=>decode(match[1]));

test('December review contains all twenty-one writings in order and three original drawings', () => {
  const landing=read(december+'index.html'),reader=read(december+'reader.html');
  const expected=Array.from({length:22},(_,i)=>i+1).filter(n=>n!==13).map(n=>`article-${String(n).padStart(2,'0')}.html`);
  const entries=[...landing.matchAll(/<a\b[^>]*>/g)].map(m=>m[0]).filter(tag=>/class="content-title"/.test(tag)).map(tag=>tag.match(/href="([^"]+)"/)[1]);
  assert.deepEqual(entries,expected,'Contents must retain all twenty-one entries and their editorial order');
  assert.doesNotMatch(landing + reader, /class="draft-label"|class="review-note"/);
  const bodies=[];
  for(const filename of expected){
    const page=read(december+filename),body=literaryBodies(page);
    assert.equal(body.length,1,filename+' must have one complete literary body');
    assert.ok(body[0].trim(),filename+' must not be an empty placeholder');
    bodies.push(body[0]);
    assert.match(page,/<h1 class="entry-title">[\s\S]+?<\/h1>/);
    assert.match(page,/<p class="byline">[\s\S]+?<\/p>/);
  }
  assert.deepEqual(literaryBodies(reader),bodies,'Continuous reader must preserve every full text in contents order');
  for(const filename of ['index.html','reader.html',...expected]){
    const page=read(december+filename);
    assert.match(page,/<meta[^>]*(?:name="robots"[^>]*content="noindex, follow"|content="noindex, follow"[^>]*name="robots")/);
    assert.doesNotMatch(page,/editorial-private|editorial-notes\.html|editorial-audit|studio-revision|review-checks/);
    assert.doesNotMatch(page,/data-reading-issue|data-reader-article|data-quiet-reader/);
  }
  const first=read(december+expected[0]),original=read(december+'shita-ra-parashe.html');
  assert.match(first,/<h1 class="entry-title">ଶୀତ ର ପରଶେ ଜଗତ ହସେ<\/h1>/);
  assert.match(first,/<p class="byline"><a href="https:\/\/shishukishora\.com\/writers\/57b2cccb4266\.html">ପ୍ରଫୁଲ୍ଲ କୁମାର ସାହୁ<\/a><\/p>/);
  const sourceLines=[...original.matchAll(/<p class="subject">([\s\S]*?)<\/p>/g)].map(m=>decode(m[1]).trimEnd());
  assert.deepEqual(bodies[0].split('\n').map(line=>line.trimEnd()),sourceLines,'Review entry must retain the original winter poem and stanza breaks');
  const drawingHashes=['4b7c95fc57936a146e5ab259def1cc6dedc963b587286ce3d5748c3b4442616f','65df5e95c4ab191c037c5a7b5197fe06765e792049df70be31b38a67ffbdf078','c555d678438a36c736b8401de1c9431dbd4a14b9f80c08ed24fe42c97712c5a2'];
  for(const page of [landing,reader]){
    const images=[...page.matchAll(/<img\b[^>]*src="([^"]*child-art-[123]-original\.png)"/g)].map(m=>m[1]);
    assert.deepEqual(images,drawingHashes.map((_,i)=>december+`assets/child-art-${i+1}-original.png`));
  }
  for(const [i,hash] of drawingHashes.entries()){
    const bytes=fs.readFileSync('public'+december+`assets/child-art-${i+1}-original.png`);
    assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),hash,'Child artwork original must remain unchanged');
  }
});

test('deferred poems are excluded from public author contributions and issue discovery', () => {
  for (const poem of poems) {
    const author = read(poem.author);
    for(const prefix of [december,january])assert.ok(!author.includes(prefix), poem.author + ' must not list draft pages');
    assert.ok(!author.includes('/editions/2026-11/' + poem.november + '.html'), poem.author + ' must not list a deferred November poem');
  }
  for (const route of ['index.html', 'current_issue.html', 'old_issues.html', 'edition-reader.json', 'reader-catalog.json', 'content-index.json', 'sitemap.xml']) {
    for(const prefix of [december,january])assert.ok(!read(route).includes(prefix), route + ' must not list the draft');
  }
});
