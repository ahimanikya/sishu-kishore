"""Promote the editor-approved December contents using November's public theme.
One-time, explicit invocation only; review pages and literary text stay unchanged.
"""
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlsplit
import copy,json,shutil,hashlib
R=Path(__file__).resolve().parents[1];P=R/'public';ORIGIN='https://shishukishora.com'
DEC='/editions/2026-12/';NOV='/editions/2026-11/';REV='/review/2026-12/';TITLE='ଡିସେମ୍ବର: ୨୦୨୬'
def read(route):return BeautifulSoup((P/route.lstrip('/')).read_text(),'html.parser')
def write(route,s):
 p=P/route.lstrip('/');p.parent.mkdir(parents=True,exist_ok=True);p.write_text(str(s))
def fragment(s):return BeautifulSoup(s,'html.parser')
def metadata(s,route,title,description,image=None):
 s.title.string=title+' · ଶିଶୁ କିଶୋର';s.select_one('link[rel=canonical]')['href']=ORIGIN+route
 for e in s.select('#search-structured-data,link[data-search-discovery]'):e.decompose()
 for e in s.select('meta[name=robots]'):e['content']='index, follow, max-image-preview:large'
 for e in s.select('meta[name=description],meta[property="og:description"],meta[name="twitter:description"]'):e['content']=description
 for e in s.select('meta[property="og:title"],meta[name="twitter:title"]'):e['content']=title
 for e in s.select('meta[property="og:url"]'):e['content']=ORIGIN+route
 if image:
  for e in s.select('meta[property="og:image"],meta[property="og:image:secure_url"],meta[name="twitter:image"]'):e['content']=image
 s.body['data-reading-issue']=DEC
if (P/DEC.lstrip('/')).exists():raise SystemExit('December already exists; refusing overwrite.')
review=read(REV+'index.html');old=read(NOV+'index.html');dest=P/DEC.lstrip('/');dest.mkdir(parents=True)
shutil.copytree(P/REV.lstrip('/')/'assets',dest/'assets')
cover=copy.copy(review.select_one('.magazine-cover img'));cover['src']=cover['src'].replace(REV,DEC)
# Shared theme CSS is reused; only source line breaks need a small addition.
(dest/'edition.css').write_text('.december-edition .literary-text { white-space: pre-wrap; overflow-wrap: anywhere; }\n')
items=[];sources=[];profiles={}
for n in range(1,18):
 name=f'article-{n:02}.html';src=read(REV+name);sources.append(src)
 title=src.h1.get_text();byline=src.select_one('.byline');link=byline.select_one('a[href]')
 profile=urlsplit(link['href']).path if link else None
 profiles[name]=profile
 items.append({'title':title,'href':DEC+name,'byline':byline.get_text()})
# Existing public template, complete new contents in their approved order.
s=copy.deepcopy(old);metadata(s,DEC,TITLE,TITLE+' · ୧୭ଟି ଲେଖା · ପିଲାଙ୍କ ୩ଟି ଚିତ୍ର')
s.body['class']=list(dict.fromkeys(s.body.get('class',[])+['december-edition']))
for e in s.select('#birthdays,.ia-genre-nav'):e.decompose()
s.select_one('.mag-edition-copy h1').string=TITLE
s.select_one('.mag-edition-opening img').replace_with(copy.copy(cover))
for a in s.select('.ia-breadcrumb a[href],.mag-edition-actions a[href]'):
 if a['href'].startswith(NOV):a['href']=a['href'].replace(NOV,DEC)
 if a.get_text()=='ନଭେମ୍ବର: ୨୦୨୬':a.string=TITLE
contents=s.select_one('#edition-contents');contents.clear();section=s.new_tag('section',attrs={'class':'ia-genre','id':'genre-0'});heading=s.new_tag('h2');heading.string='ସୂଚୀପତ୍ର';section.append(heading);listing=s.new_tag('ol');section.append(listing);contents.append(section)
for item,source in zip(items,sources):
 li=s.new_tag('li',attrs={'class':'ia-article-card'});a=s.new_tag('a',href=item['href']);span=s.new_tag('span',attrs={'class':'ia-card-title'});span.string=item['title'];art=source.select_one('.article-art')
 if art:
  pic=s.new_tag('span',attrs={'class':'ia-card-picture'});pic.append(copy.copy(art));a.append(pic)
 a.append(span);li.append(a);small=s.new_tag('small',attrs={'class':'mag-card-byline'});small.extend(copy.copy(source.select_one('.byline')).contents);li.append(small);listing.append(li)
children=s.select_one('#children-art');newart=copy.copy(review.select_one('#children-art'))
for im in newart.select('img'):im['src']=im['src'].replace(REV,DEC)
children.replace_with(newart)
write(DEC+'index.html',s);write('/current_issue.html',s)
# Render every exact literary body in the same article shell used by November.
for i,(item,src) in enumerate(zip(items,sources)):
 a=read(NOV+'article-01.html');metadata(a,item['href'],item['title'],src.select_one('.literary-text').get_text()[:180],src.select_one('meta[property="og:image"]')['content'])
 a.body['class']=list(dict.fromkeys(a.body.get('class',[])+['december-edition']))
 a.head.append(a.new_tag('link',rel='stylesheet',href=DEC+'edition.css'))
 a.select_one('.ia-article')['id']=f'article-{i+1:02}'
 a.h1.string=item['title'];a.select_one('.ia-eyebrow').string=TITLE
 by=copy.copy(src.select_one('.byline'));by['class']=['ia-byline']
 for link in by.select('a[href]'):link['href']=urlsplit(link['href']).path
 a.select_one('.ia-byline').replace_with(by)
 for nav in a.select('.ia-breadcrumb,.mag-article-context'):
  for link in nav.select('a[href]'):
   if link['href'].startswith(NOV):link['href']=DEC;link.string=TITLE
  if nav.select_one('span:last-child') and 'ia-breadcrumb' in nav.get('class',[]):nav.select_one('span:last-child').string='ଲେଖା'
 figure=a.select_one('.ia-story-art');figure.clear();art=src.select_one('.article-art')
 if art:
  art=copy.copy(art);art['loading']='eager';art['fetchpriority']='high';figure.append(art)
 else:figure.decompose()
 prose=a.select_one('.ia-prose');prose.clear();prose.append(copy.copy(src.select_one('.literary-text')))
 nav=a.select_one('.mag-web-reading');nav.clear()
 for label,href in [('← ପୂର୍ବ ଲେଖା',items[i-1]['href'] if i else DEC),('ସୂଚୀପତ୍ର',DEC+'#edition-contents'),('ପର ଲେଖା →',items[i+1]['href'] if i+1<len(items) else DEC)]:
  link=a.new_tag('a',href=href);link.string=label;nav.append(link)
 write(item['href'],a)
# Shared reader catalogue supplies the same reader as November.
cat=json.loads((P/'edition-reader.json').read_text());cat={DEC:{'title':TITLE,'items':items},**cat};(P/'edition-reader.json').write_text(json.dumps(cat,ensure_ascii=False,separators=(',',':'))+'\n')
rc=json.loads((P/'reader-catalog.json').read_text());rc[0]['items'].insert(0,{'title':TITLE,'href':DEC+'#reader'});(P/'reader-catalog.json').write_text(json.dumps(rc,ensure_ascii=False,separators=(',',':'))+'\n')
# Current homepage preserves the established full shuffled contents design.
h=read('/index.html');h.body['data-reading-issue']=DEC;h.select_one('.ia-issue-intro h1').string=TITLE;h.select_one('.ia-issue-intro .ia-eyebrow').string='ତୃତୀୟ ବର୍ଷ, ଦ୍ୱାଦଶ ସଂଖ୍ୟା'
for link in h.select('.ia-issue-intro a[href]'):
 if link['href'].startswith(NOV):link['href']=link['href'].replace(NOV,DEC)
h.select_one('.ia-issue-intro .storybook-cover img').replace_with(copy.copy(cover));h.select_one('.mag-cover-date').string=TITLE
h.select_one('meta[name="edition-preview"]')['content']=cover['src']
listing=h.select_one('#issue-articles');listing.clear()
for card in s.select('#edition-contents .ia-article-card'):listing.append(copy.copy(card))
for birthday in h.select('#birthdays'):birthday.decompose()
h.select_one('.mag-home-jumps a[href="#home-articles"]').string='ସବୁ ଲେଖା · ୧୭ ↓'
write('/index.html',h)
# November stays intact and becomes newest past issue.
archive=read('/old_issues.html');preview=copy.copy(archive.select_one('a.issue-preview'));preview['href']=NOV
preview.select_one('figure').replace_with(copy.copy(old.select_one('.storybook-cover')))
preview.select_one(':scope > span > strong').string='ନଭେମ୍ବର: ୨୦୨୬'
if preview.select_one('small'):preview.select_one('small').string='ତୃତୀୟ ବର୍ଷ, ଏକାଦଶ ସଂଖ୍ୟା'
archive.select_one('#year-2026 .mag-issue-list').insert(0,preview);write('/old_issues.html',archive)
# Existing source drawings and credits become the December homepage selection.
p=R/'provenance/children-art/artworks.json';art=json.loads(p.read_text());art['homepage_issue']={'number':36,'edition_title':TITLE,'edition_route':DEC}
for f in reversed(newart.select('figure')):
 im=f.img;caption=f.figcaption.get_text('\n',strip=True);name=f.select_one('strong')
 art['artworks'].insert(0,{'source':'Editor-approved December 2026 drawing','name':name.get_text() if name else caption.split('\n')[0],'caption':caption,'issue':'( ସଂଖ୍ୟା - 36 ରେ ପ୍ରକାଶିତ )','local':im['src'],'width':int(im['width']),'height':int(im['height']),'sha256':hashlib.sha256((P/im['src'].lstrip('/')).read_bytes()).hexdigest(),'display_caption':im['alt'],'caption_provenance':'Approved December original credit retained.'})
p.write_text(json.dumps(art,ensure_ascii=False,indent=2)+'\n')
receipt={'issue':'2026-12','status':'publication-candidate','route':DEC,'source_revision':'fa6f82e003737e18de9b8e5f463eccf4560a89b3','authorization':'Publish the December issue now, then post its first article to the Facebook page with the preview image visible. Subsequent instruction cancels Facebook and requires November theme.','articles':17,'drawings':3,'body_sha256':{item['href']:hashlib.sha256(src.select_one('.literary-text').get_text().encode()).hexdigest() for item,src in zip(items,sources)},'limitations':['Sixteen writings have no article-specific illustration in approved source.','Two author rotation conflicts retained for explicit editor-approved December contents.']}
(R/'provenance/december-2026-publication.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print('December candidate created from exact reviewed contents in November public theme.')

# Connect source-backed identities and public contributions.
D=DEC
save=write
resolved={6:'/writers/arjun-charan-behera.html',8:'/writers/26f88a3357be.html',9:'/writers/e44ccf4a4e44.html'}
# Source-only identity record: no invented biography, likeness or alias merge.
s=read('/writers/26f88a3357be.html');name='ଅର୍ଜୁନ ଚରଣ ବେହେରା';route=resolved[6]
for e in s.select('.writer-introduction,.writer-photo'):e.decompose()
s.h1.string=name;s.select_one('.ia-breadcrumb span:last-child').string=name
s.select_one('.mag-contributions').clear();s.select_one('.contribution-heading span').string='୧ ଲେଖା'
s.title.string=name+' · ଶିଶୁ କିଶୋର';s.select_one('link[rel=canonical]')['href']='https://shishukishora.com'+route
for e in s.select('#search-structured-data'):e.decompose()
for e in s.select('meta[property="og:title"],meta[name="twitter:title"]'):e['content']=name
for e in s.select('meta[property="og:url"]'):e['content']='https://shishukishora.com'+route
for e in s.select('meta[name=description],meta[property="og:description"],meta[name="twitter:description"]'):e['content']=name+' · ପ୍ରକାଶିତ ଲେଖା'
# Reuse neutral magazine preview, not another author's portrait.
for e in s.select('meta[property="og:image"],meta[property="og:image:secure_url"],meta[name="twitter:image"]'):e['content']='https://shishukishora.com/social/4689eca84a95ed74.jpg'
for e in s.select('meta[property="og:image:alt"],meta[name="twitter:image:alt"]'):e['content']='ଶିଶୁ କିଶୋର · ଶୀତ ସକାଳର ଚିତ୍ର'
save(route,s)
directory=read('/writers.html');li=directory.new_tag('li',attrs={'data-writer':name});a=directory.new_tag('a',href=route,attrs={'class':'writer-card'});strong=directory.new_tag('strong');strong.string=name;a.append(strong);li.append(a);directory.select_one('.mag-writers').append(li)
items=json.loads((P/'edition-reader.json').read_text())[D]['items']
for i,item in enumerate(items,1):
 a=read(item['href']);by=a.select_one('.ia-byline')
 if i in resolved:
  text=by.get_text();by.clear();link=a.new_tag('a',href=resolved[i]);link.string=text;by.append(link);save(item['href'],a)
 profile=by.a['href'];writer=read(profile);ul=writer.select_one('.mag-contributions');li=writer.new_tag('li');link=writer.new_tag('a',href=item['href'],attrs={'class':'contribution-title'});link.string=item['title'];li.append(link);small=writer.new_tag('small');ed=writer.new_tag('a',href=D,attrs={'class':'contribution-edition'});ed.string=TITLE;small.append(ed);li.append(small);ul.insert(0,li)
 count=str(len(ul.select(':scope > li'))).translate(str.maketrans('0123456789','୦୧୨୩୪୫୬୭୮୯'));writer.select_one('.contribution-heading span').string=count+' ଲେଖା';save(profile,writer)
 card=directory.select_one('.mag-writers a[href="'+profile+'"]')
 if card and card.small:card.small.string=count+' ଲେଖା'
 for page in [D+'index.html','/current_issue.html','/index.html']:
  s=read(page);card=s.select_one('.ia-article-card a[href="'+item['href']+'"]');small=card.find_parent('li').select_one('small');small.clear();link=s.new_tag('a',href=profile);link.string=item['byline'];small.append(link);save(page,s)
save('/writers.html',directory)
