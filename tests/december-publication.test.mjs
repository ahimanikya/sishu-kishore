import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
const read=route=>fs.readFileSync('public'+route,'utf8');
const decode=s=>s.replace(/&#x([\da-f]+);|&#(\d+);|&(amp|lt|gt|quot|apos);/gi,(m,h,d,n)=>h?String.fromCodePoint(parseInt(h,16)):d?String.fromCodePoint(Number(d)):({amp:'&',lt:'<',gt:'>',quot:'"',apos:"'"})[n.toLowerCase()]);
const body=s=>decode(s.match(/<div class="literary-text">([\s\S]*?)<\/div>/)[1]);
const D='/editions/2026-12/';
test('December preserves all approved writing and order in twenty-one separate illustrated November-theme pages',()=>{
 const items=JSON.parse(read('/edition-reader.json'))[D].items;
 assert.equal(items.length,21);
 const expected=Array.from({length:22},(_,i)=>i+1).filter(n=>n!==13).map(n=>D+`article-${String(n).padStart(2,'0')}.html`);
 assert.deepEqual(items.map(item=>item.href),expected);
 const receipt=JSON.parse(fs.readFileSync('provenance/december-2026-publication.json'));
 for(const item of items){
  const html=read(item.href),source=read(item.href.replace(D,'/review/2026-12/'));
  assert.equal(body(html),body(source),item.href);
  assert.equal(crypto.createHash('sha256').update(body(html)).digest('hex'),receipt.body_sha256[item.href]);
  assert.match(html,/class="ia-article"/);assert.match(html,/class="ia-byline"><a href="\/writers\//);
  assert.ok(html.includes('/issue-layout.css'));assert.ok(html.includes('/edition-reader.js'));
  assert.match(html,/<figure class="ia-story-art"><img[^>]+src="\/editions\/2026-12\/assets\/articles\/article-/);
  assert.ok(!html.includes('/review/2026-12/'));
  assert.match(html,/<meta[^>]+content="\/editions\/2026-12\/assets\/articles\/article-[^"]+"[^>]+name="edition-preview"/);
  const image=html.match(/<meta[^>]+content="([^"]+)"[^>]+property="og:image"/)[1];
  assert.ok(fs.existsSync('public'+new URL(image).pathname));
  assert.ok(read('/reading-text/'+item.href.slice(1,-5).replaceAll('/','-')+'.txt').includes(item.href));
 }
});
test('December current entry, homepage and issue share current cover and public drawings while reviews remain unlisted',()=>{
 for(const route of ['/index.html','/current_issue.html',D+'index.html']){
  const html=read(route);assert.ok(html.includes('data-reading-issue="'+D+'"'));
  assert.ok(html.includes('class="mag-cover-date">ଡିସେମ୍ବର: ୨୦୨୬'));
  assert.ok(!html.includes('/review/2026-12/'));
  assert.ok(html.includes(D+'edition.css'));
 }
 assert.match(read('/review/2026-12/index.html'),/noindex, follow/);
 assert.ok(read('/old_issues.html').includes('/editions/2026-11/'));
 assert.ok(!read('/old_issues.html').includes('href="'+D+'"'));
});
test('central illustration credit and November archive labels survive the December promotion',()=>{
 const credits=read('/illustration-credits.html');assert.ok(credits.includes('Ahimanikya Satapathy'));assert.ok(credits.includes('(AI)'));assert.ok(!fs.existsSync('public/credits'));
 for(const route of ['/index.html','/current_issue.html',D+'index.html',...JSON.parse(read('/edition-reader.json'))[D].items.map(item=>item.href)])assert.ok(read(route).includes('href="/illustration-credits.html"'),route);
 const archive=read('/old_issues.html');const card=archive.match(/<a[^>]+href="\/editions\/2026-11\/"[\s\S]*?<\/a>/)[0];assert.ok(card.includes('<strong>ନଭେମ୍ବର: ୨୦୨୬</strong>'));assert.ok(!card.includes('ଅକ୍ଟୋବର: ୨୦୨୬'));
});
