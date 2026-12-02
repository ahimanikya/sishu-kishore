import test from 'node:test';
import assert from 'node:assert/strict';
import {validateAuthorSelection} from '../scripts/editorial/author-selection.mjs';
import {applyDecemberReleaseExceptions} from '../scripts/editorial/december-release-exceptions.mjs';
const author='/writers/d86d9d088679.html';
const record=(issue,id,profile=author)=>({issue,articles:[{id,title:'Source title',author_profiles:[profile]}]});
const candidate=()=>record('2026-12','/editions/2026-12/article-15.html');
const previous=()=>record('2026-11','/editions/2026-11/article-17.html');
function check(c,p){return applyDecemberReleaseExceptions(validateAuthorSelection(c,p),c,p);}
test('explicit December exception leaves original strict finding intact',()=>{
 const c=candidate(),p=previous(),strict=validateAuthorSelection(c,p);
 assert.equal(strict.errors.length,1);const result=applyDecemberReleaseExceptions(strict,c,p);
 assert.equal(result.report.errors.length,0);assert.equal(result.accepted.length,1);assert.equal(strict.errors.length,1);
});
test('exception cannot permit a different issue, article, previous article, identity or duplicate',()=>{
 for(const [c,p] of [
  [record('2027-01','/editions/2026-12/article-15.html'),record('2026-12','/editions/2026-11/article-17.html')],
  [record('2026-12','/editions/2026-12/article-12.html'),previous()],
  [candidate(),record('2026-11','/editions/2026-11/article-07.html')],
  [record('2026-12','/editions/2026-12/article-15.html','/writers/other.html'),record('2026-11','/editions/2026-11/article-17.html','/writers/other.html')],
 ]){const r=check(c,p);assert.ok(r.report.errors.length);assert.equal(r.accepted.length,0);}
 const c=candidate();c.articles.push({...c.articles[0],id:'/editions/2026-12/article-18.html'});
 assert.ok(check(c,previous()).report.errors.length);
});
test('additional unapproved rotation conflict remains a release failure',()=>{
 const c=candidate(),p=previous();c.articles.push(record('2026-12','/editions/2026-12/article-18.html','/writers/other.html').articles[0]);p.articles.push(record('2026-11','/editions/2026-11/article-28.html','/writers/other.html').articles[0]);
 const r=check(c,p);assert.equal(r.accepted.length,1);assert.equal(r.report.errors.length,1);
});

test('Nirupama Kabi no longer has a December rotation exception after deferral',()=>{
 const c=record('2026-12','/editions/2026-12/article-13.html','/writers/3bd88c1233b5.html');
 const p=record('2026-11','/editions/2026-11/article-08.html','/writers/3bd88c1233b5.html');
 const result=check(c,p);assert.equal(result.accepted.length,0);assert.equal(result.report.errors.length,1);
});
