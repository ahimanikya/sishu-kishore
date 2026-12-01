/** Narrow release authorization for the editor-approved December contents only. */
export function applyDecemberReleaseExceptions(report, candidate, previous) {
 const accepted=[];
 if(candidate.issue !== '2026-12' || previous.issue !== '2026-11') return {report,accepted};
 const exceptions=new Map([
  ['/writers/3bd88c1233b5.html',['/editions/2026-12/article-13.html','/editions/2026-11/article-08.html']],
  ['/writers/d86d9d088679.html',['/editions/2026-12/article-15.html','/editions/2026-11/article-17.html']],
 ]);
 let errors=[...report.errors];
 for(const conflict of report.rotation) {
  const exact=exceptions.get(conflict.author_profile);
  if(!exact || conflict.articles.length !== 1 || conflict.articles[0].id !== exact[0] || conflict.previous_articles.length !== 1 || conflict.previous_articles[0].id !== exact[1]) continue;
  const message=`${conflict.author_profile} also contributed to the previous issue.`;
  errors=errors.filter(error=>error!==message);
  accepted.push({author_profile:conflict.author_profile,article:exact[0],previous_article:exact[1]});
 }
 return {report:{...report,errors},accepted};
}
