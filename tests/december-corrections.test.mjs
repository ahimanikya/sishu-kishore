import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import crypto from 'node:crypto';
const read=path=>fs.readFileSync('public'+path,'utf8');
const D='/editions/2026-12/',V='/review/2026-12/',J='/review/2027-01/';
test('Nirupama original moves intact to January and December no longer lists it',()=>{
 const january=read(J+'eiti-ama-ghara.html');
 assert.match(january,/noindex, follow/);assert.match(january,/ନିରୁପମା କବି/);
 const body=january.match(/<div class="literary-text">([\s\S]*?)<\/div>/)[1];
 assert.equal(crypto.createHash('sha256').update(body).digest('hex'),'786b7f795a84c5e16855a8f30eeb98ef9e7e0a548291dd071281a975357ded10');
 for(const route of [D+'index.html','/current_issue.html','/index.html',V+'index.html',V+'reader.html','/writers/3bd88c1233b5.html']) assert.ok(!read(route).includes('article-13.html'),route);
 for(const route of [D+'article-13.html',V+'article-13.html']){assert.match(read(route),/noindex, follow/);assert.ok(read(route).includes(J+'eiti-ama-ghara.html'));assert.ok(!read(route).includes('class="literary-text"'));}
});
test('December birthdays retain all supplied dates without invented profile links',()=>{
 const data=JSON.parse(fs.readFileSync('data/author-birthdays.json','utf8'));
 assert.deepEqual(data.unlinked.map(x=>[x.day,x.month,x.year]),[[5,12,1957],[9,12,1946]]);
 const b=data.authors['/writers/d4a1c781b77f.html'];assert.deepEqual([b.day,b.month,b.year],[13,12,1963]);
 for(const route of [D+'index.html','/current_issue.html','/index.html',V+'index.html',V+'reader.html']){
  const html=read(route),block=html.match(/<section[^>]*id="birthdays"[\s\S]*?<\/section>/)[0];
  for(const name of ['ଚାରୁଲତା ସ୍ୱାଇଁ','ଯୁଗଳ କିଶୋର ଷଡ଼ଙ୍ଗୀ','ପ୍ରଶାନ୍ତ କୁମାର ଦାଶ'])assert.ok(block.includes(name),route+' '+name);
  assert.equal((block.match(/<li /g)||[]).length,3);assert.equal((block.match(/<a /g)||[]).length,1);
  for(const year of ['୧୯୫୭','୧୯୪୬','୧୯୬୩'])assert.ok(block.includes(year));
 }
});
