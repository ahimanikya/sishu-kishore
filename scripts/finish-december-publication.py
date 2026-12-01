"""Integrate reviewed December illustrations and current-issue surfaces.
Run after publish-december-2026.py; --require-art rejects missing artwork.
"""
from pathlib import Path
from bs4 import BeautifulSoup
from PIL import Image,ImageOps
from urllib.parse import urlsplit
import argparse,hashlib,json,copy,shutil
R=Path(__file__).resolve().parents[1];P=R/'public';D='/editions/2026-12/';TITLE='ଡିସେମ୍ବର: ୨୦୨୬';ORIGIN='https://shishukishora.com'
parser=argparse.ArgumentParser();parser.add_argument('--require-art',action='store_true');args=parser.parse_args()
def read(route):return BeautifulSoup((P/route.lstrip('/')).read_text(),'html.parser')
def save(route,s):(P/route.lstrip('/')).write_text(str(s))
def preview(src):
 source=P/src.lstrip('/');digest=hashlib.sha256(source.read_bytes()+b'share-contain-v1').hexdigest()[:16];route='/social/'+digest+'.jpg';target=P/route.lstrip('/')
 if not target.exists():
  with Image.open(source) as im:
   im=ImageOps.exif_transpose(im).convert('RGBA');im.thumbnail((1160,590),Image.Resampling.LANCZOS);canvas=Image.new('RGB',(1200,630),(251,247,234));canvas.paste(im,((1200-im.width)//2,(630-im.height)//2),im);canvas.save(target,quality=88,optimize=True)
 return route
items=json.loads((P/'edition-reader.json').read_text())[D]['items'];artdir=P/D.lstrip('/')/'assets/articles';artdir.mkdir(exist_ok=True)
first=artdir/'article-01-v2.webp'
if not first.exists():shutil.copyfile(P/'editions/2026-11/assets/articles/article-16-v2.webp',first)
arts={};missing=[]
for n,item in enumerate(items,1):
 route=D+f'assets/articles/article-{n:02}-v'+('2' if n==1 else '1')+'.webp'
 if not (P/route.lstrip('/')).exists():missing.append(n);continue
 arts[item['href']]=route
if args.require_art and missing:raise SystemExit('Missing reviewed article illustrations: '+str(missing))
manifestpath=R/'provenance/social-previews.json';manifest=json.loads(manifestpath.read_text());changed={}
for item in items:
 if item['href'] not in arts:continue
 s=read(item['href']);route=arts[item['href']];w,h=Image.open(P/route.lstrip('/')).size
 figure=s.select_one('.ia-story-art')
 if not figure:figure=s.new_tag('figure',attrs={'class':'ia-story-art'});s.select_one('.ia-prose').insert_before(figure)
 figure.clear();im=s.new_tag('img',src=route,alt=item['title']+' — ଚିତ୍ର',width=w,height=h,loading='eager',fetchpriority='high',decoding='async');figure.append(im)
 share=preview(route)
 edition_preview=s.select_one('meta[name="edition-preview"]')
 if edition_preview:edition_preview['content']=route
 for meta in s.select('meta[property="og:image"],meta[property="og:image:secure_url"],meta[name="twitter:image"]'):meta['content']=ORIGIN+share
 for meta in s.select('meta[property="og:image:alt"],meta[name="twitter:image:alt"]'):meta['content']=item['title']+' — ଚିତ୍ର'
 changed[item['href']]={'page':item['href'],'url':ORIGIN+item['href'],'image':share,'source':route};save(item['href'],s)
cover=D+'assets/cover-art-v1.png';cover_share=preview(cover)
for page in [D+'index.html','/current_issue.html','/index.html']:
 s=read(page)
 for card in s.select('.ia-article-card'):
  link=card.select_one('a[href]');route=arts.get(link['href'])
  if not route:continue
  for picture in card.select('.ia-card-picture'):picture.decompose()
  span=s.new_tag('span',attrs={'class':'ia-card-picture'});w,h=Image.open(P/route.lstrip('/')).size;im=s.new_tag('img',src=route,alt=link.get_text(),width=w,height=h,loading='lazy',decoding='async');span.append(im);link.insert(0,span)
 for x in s.select('.mag-cover-date'):x.string=TITLE
 for x in s.select('[aria-label]'):
  if 'ନଭେମ୍ବର' in x['aria-label']:x['aria-label']=x['aria-label'].replace('ନଭେମ୍ବର','ଡିସେମ୍ବର')
 s.select_one('meta[name="edition-preview"]')['content']=cover
 for meta in s.select('meta[property="og:image"],meta[property="og:image:secure_url"],meta[name="twitter:image"]'):meta['content']=ORIGIN+cover_share
 for meta in s.select('meta[property="og:image:alt"],meta[name="twitter:image:alt"]'):meta['content']=TITLE+' · ପ୍ରଚ୍ଛଦ'
 canonical=ORIGIN+('/' if page=='/index.html' else D)
 for meta in s.select('meta[property="og:url"]'):meta['content']=canonical
 for meta in s.select('meta[property="og:title"],meta[name="twitter:title"]'):meta['content']=TITLE+' · ଶିଶୁ କିଶୋର'
 changed[page]={'page':page,'url':canonical,'image':cover_share,'source':cover}
 save(page,BeautifulSoup(str(s).replace('/review/2026-12/',D),'html.parser'))
manifest=[entry for entry in manifest if entry['page'] not in changed]+list(changed.values());manifestpath.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
receiptpath=R/'provenance/december-2026-publication.json';receipt=json.loads(receiptpath.read_text());receipt['illustrated_articles']=len(arts);receipt['limitations']=['Two author rotation conflicts retained for the explicitly approved December contents; future strict rotation unchanged.'];receipt['author_resolution']={'article-06':'Source-only new profile; no fabricated biography or portrait.','article-08':'Unique exact name and literary context match to existing26f88a3357be.','article-09':'Unique exact name and science context match to existinge44ccf4a4e44.'};receiptpath.write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
print(f'Integrated {len(arts)} article illustrations; missing: {missing}')

# Match November drawing treatment and preserve the reviewed orientation.
import re
for page in [D+'index.html','/current_issue.html','/index.html']:
 p=P/page.lstrip('/');s=BeautifulSoup(p.read_text(),'html.parser');s.body['class']=list(dict.fromkeys(s.body.get('class',[])+['december-edition']))
 if not s.select_one('link[href="'+D+'edition.css"]'):s.head.append(s.new_tag('link',rel='stylesheet',href=D+'edition.css'))
 section=s.select_one('#children-art')
 if section:
  section['class']=['ia-genre']
  grid=section.select_one('.art-grid')
  if grid:grid['class']=['nov-drawings']
  for h in section.select('figcaption h3'):h.name='strong'
 p.write_text(str(s))
review=BeautifulSoup((P/'review/2026-12/index.html').read_text(),'html.parser');p=R/'provenance/children-art/artworks.json';art=json.loads(p.read_text())
for n,f in enumerate(review.select('#children-art figure'),1):
 route=D+f'assets/child-art-{n}-original.png'
 for item in art['artworks']:
  if item['local']==route:item['name']=f.h3.get_text();item['caption']=f.figcaption.p.get_text('\n')
p.write_text(json.dumps(art,ensure_ascii=False,indent=2)+'\n')
css=(P/'review/2026-12/review.css').read_text();rules=re.findall(r'\.art-image(?:\.rotated)?(?: img)?\{[^}]*\}',css)
with (P/D.lstrip('/')/'edition.css').open('w') as f:
 f.write('.december-edition .literary-text { white-space: pre-wrap; overflow-wrap: anywhere; }\n')
 for rule in rules:f.write('.december-edition #children-art '+rule+'\n')
# One central disclosure; article pages retain their quiet reading layout.
credits=read('/whoweare.html');credits.main.clear();credits.main['class']=['ia-main'];credits.main['id']='main'
header=credits.new_tag('header',attrs={'class':'ia-page-head'});h=credits.new_tag('h1');h.string='ଚିତ୍ର ଓ ଶ୍ରେୟ';header.append(h);credits.main.append(header)
for text in ['ଡିସେମ୍ବର ୨୦୨୬ ସଂଖ୍ୟାର ଲେଖା ସହ ଥିବା ସହାୟକ ଚିତ୍ରଗୁଡ଼ିକ କୃତ୍ରିମ ବୁଦ୍ଧିମତ୍ତା (AI) ସହାୟତାରେ ତିଆରି କରାଯାଇଛି। ଲେଖାର ବିଷୟ ଅନୁସାରେ ଏହି ଚିତ୍ରଗୁଡ଼ିକୁ ଯାଞ୍ଚ କରାଯାଇଛି।','ପିଲାଙ୍କ ଚିତ୍ର ବିଭାଗରେ ସେମାନଙ୍କ ମୂଳ ଚିତ୍ର ଓ ନାମ ଦିଆଯାଇଛି। ମୂଳ ଲେଖା ଓ ଲେଖକଙ୍କ ଶ୍ରେୟ ଅପରିବର୍ତ୍ତିତ ରହିଛି।']:
 p=credits.new_tag('p');p.string=text;credits.main.append(p)
p=credits.new_tag('p');p.string='ଚିତ୍ର ନିର୍ଦ୍ଦେଶନା ଓ ଡିଜିଟାଲ୍‌ ଡିଜାଇନ୍‌: Ahimanikya Satapathy। ତାଙ୍କ ସୃଜନଶୀଳ ସମ୍ପାଦନା ଓ ନିର୍ଦ୍ଦେଶନାରେ AI ସହାୟକମାନେ ଚିତ୍ର ପ୍ରସ୍ତୁତି ଓ ୱେବ୍‌ ପ୍ରକାଶନରେ ସହଯୋଗ କରିଛନ୍ତି।';credits.main.append(p)
link=credits.new_tag('a',href=D);link.string='ଡିସେମ୍ବର ସଂଖ୍ୟାକୁ ଫେରନ୍ତୁ →';credits.main.append(link)
credits.title.string='ଚିତ୍ର ଓ ଶ୍ରେୟ · ଶିଶୁ କିଶୋର';credits.select_one('link[rel=canonical]')['href']=ORIGIN+'/illustration-credits.html'
for e in credits.select('#search-structured-data,meta[name="edition-preview"]'):e.decompose()
for e in credits.select('meta[property="og:url"]'):e['content']=ORIGIN+'/illustration-credits.html'
for e in credits.select('meta[property="og:title"],meta[name="twitter:title"]'):e['content']=credits.title.get_text()
for e in credits.select('meta[property="og:description"],meta[name="twitter:description"],meta[name=description]'):e['content']='ଶିଶୁ କିଶୋର · ଚିତ୍ର ପ୍ରସ୍ତୁତି ଓ ମୂଳ ଲେଖାର ଶ୍ରେୟ'
save('/illustration-credits.html',credits)
for route in [D+'index.html','/current_issue.html','/index.html','/illustration-credits.html',*[item['href'] for item in items]]:
 s=read(route);footer=s.select_one('footer nav') or s.select_one('footer')
 if not footer.select_one('a[href="/illustration-credits.html"]'):
  link=s.new_tag('a',href='/illustration-credits.html');link.string='ଚିତ୍ର ଓ ଶ୍ରେୟ';footer.append(link)
 save(route,s)
