import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

test('November publication preserves the October archive and review boundaries',()=>{
 const read=p=>fs.readFileSync('public/'+p,'utf8');
 const route='/editions/2026-11/';
 const catalog=JSON.parse(read('edition-reader.json'));
 assert.equal(catalog[route].items.length,24);
 assert.ok(!catalog[route].items.some(item=>item.href===route+'article-16.html'));
 assert.ok(!fs.existsSync('public/'+route+'article-16.html'));
 assert.ok(!read('writers/57b2cccb4266.html').includes(route+'article-16.html'));
 assert.ok(!read('writers/57b2cccb4266.html').includes('/editorial-private/')); 

 for(const [id,profile] of [['09','9b2a83434590'],['14','b98810c4015c'],['20','fb5e637ed769']]){
  assert.ok(!catalog[route].items.some(item=>item.href===route+'article-'+id+'.html'));
  assert.ok(!fs.existsSync('public'+route+'article-'+id+'.html'));
  assert.ok(!read('writers/'+profile+'.html').includes(route+'article-'+id+'.html'));
 }
 assert.ok(catalog[route].items.some(item=>item.href===route+'article-11.html'));
 assert.ok(catalog[route].items.some(item=>item.href===route+'article-18.html'));
 assert.ok(catalog[route].items.some(item=>item.href===route+'article-19.html'));
 assert.equal(catalog['/editions/2026-10/'].items.length,25);
 const home=read('index.html'),current=read(route.slice(1)+'index.html');
 assert.equal((home.match(/id="home-art"/g)||[]).length,1);
 assert.match(current,/data-reading-issue="\/editions\/2026-11\/"/);
 for(const item of catalog[route].items){
  assert.ok(read('old_issues.html').includes(route));
  assert.ok(current.includes(item.href));
  const page=read(item.href.slice(1));
  assert.ok(!page.includes('Editorial approval pending'));
  assert.ok(read('sitemap.xml').includes('https://shishukishora.com'+item.href));
 }
 for(const item of catalog['/editions/2026-10/'].items){
  assert.ok(read(item.href.slice(1)).includes('data-reading-issue="/editions/2026-10/"'));
 }
 assert.ok(read('old_issues.html').includes('/editions/2026-10/'));
 assert.ok(read('old_issues.html').includes(route));
 for(const page of [home,current,read('sitemap.xml')])assert.ok(!page.includes('/review/'));
 assert.ok(read('review/2026-11/index.html').includes('noindex, follow'));
});
