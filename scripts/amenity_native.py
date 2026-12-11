"""Render amenity instructions as actual text beside authentic photographs."""
import json,re
from pathlib import Path
from html import escape,unescape
from guide_native import title_word_art
from site_components import LABELS,toolbar,pagination,whatsapp,dialogs,page_title,arrow
ROOT=Path(__file__).resolve().parents[1]
DATA=json.loads((ROOT/'data/amenity-native.json').read_text())

def e(v):return escape(str(v),quote=True)

def youtube_icon():
 return ('<svg class="youtube-icon" viewBox="0 0 24 24" width="18" height="18" '
         'style="width:18px;height:18px;flex:0 0 18px" aria-hidden="true">'
         '<rect x="1" y="4" width="22" height="16" rx="5" fill="#ff0000"/>'
         '<path d="m10 8 6 4-6 4z" fill="#fff"/></svg>')

def build_detail(page,photos):
 key=page['path'].split('/')[-2];detail=DATA[key];lang=page['lang'];title=detail['title'][lang]
 title_art=title_word_art(page['image']['src'])
 labels={'pt':('Como usar','Fotos de referência','Assista ao vídeo','Foto de referência'), 'en':('How to use','Reference photos','Watch the video','Reference photo'), 'es':('Cómo usar','Fotos de referencia','Ver el vídeo','Foto de referencia')}[lang]
 photo=detail['photo']
 if isinstance(photo,dict):
  src=photo['src'];width=photo['width'];height=photo['height']
 elif isinstance(photo,int):
  p=photos[photo];local=next((v for v in p.get('variants',[]) if v['src']==p.get('fallback_src')),p);src=local['src'];width=local['width'];height=local['height']
 elif photo=='lock':src='/assets/checkin/entrada-fechadura-original.jpg';width=2088;height=1418
 else:src='/assets/rules/edificio-copacabana.webp';width=1001;height=1570
 source='/comod-assets/pt-'+('lavabo' if key=='banheiro' else key)+'-1.jpg'
 figures=[]
 for i,(x,y,w,h) in enumerate(detail['references']):
  caption=detail['reference_captions'][lang][i]
  frame=detail.get('reference_frame',{'width':w,'height':h});fw=frame['width'];fh=frame['height']
  display_width=detail.get('reference_display_widths',[fw]*len(detail['references']))[i]
  figures.append(f'<figure class="technical-reference" ><svg style="max-width:{display_width}px;margin-inline:auto;aspect-ratio:{fw}/{fh}" viewBox="{x} {y} {w} {h}" width="{fw}" height="{fh}" preserveAspectRatio="{e(detail.get('reference_fit','xMidYMid slice'))}" role="img" aria-label="{e(caption)}"><defs><clipPath id="reference-{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs><image href="{source}" width="900" height="1350" clip-path="url(#reference-{i})"/></svg><figcaption>{e(caption)}</figcaption></figure>')
 if detail.get('reference_photos'):
  figures=[f'<figure class="technical-reference"><img src="{e(p["src"])}" width="{p["width"]}" height="{p["height"]}" alt="{e(detail["reference_captions"][lang][i])}"/><figcaption>{e(detail["reference_captions"][lang][i])}</figcaption></figure>' for i,p in enumerate(detail['reference_photos'])]
 items=''.join(f'<li>{e(t)}</li>' for t in detail['copy'][lang])
 instructions_title=detail.get('instructions_title',{}).get(lang,'')
 instruction_heading=f'<h2>{e(instructions_title)}</h2>' if instructions_title else ''
 copy=f'<section class="detail-instructions">{instruction_heading}<'+('ol' if detail['ordered'] else 'ul')+f' class="instruction-list">{items}</'+('ol' if detail['ordered'] else 'ul')+'></section>'
 urls=list(dict.fromkeys(unescape(u) for u in re.findall(r'href="([^"]+)"',page['source_text']) if u.startswith('http')))
 videos=''.join(f'<a class="native-link detail-video" href="{e(u)}" target="_blank" rel="noopener noreferrer">{youtube_icon()}<span>{labels[2]}</span></a>' for u in urls)
 columns=detail.get('reference_columns',len(figures))
 reference_class='reference-grid reference-grid--last-centered' if columns==2 and len(figures)==3 else 'reference-grid'
 if key in ('tabua','banheiro','lavabo'): reference_class+=' reference-grid--ironing'
 if key=='tabua': reference_class+=' reference-grid--board'
 if key in ('tvquarto','tvsala'): reference_class+=' reference-grid--tv'
 if key=='sofacama': reference_class+=' reference-grid--sofa'
 if key in ('fechadura','lixeira'): reference_class+=' reference-grid--lock'
 if detail.get('reference_layout')=='stacked':reference_class+=' reference-grid--stacked'
 refs=f'<section class="detail-references"><h2>{labels[1]}</h2><div class="{reference_class}" style="--reference-columns:{columns};--reference-max-width:{detail.get('reference_max_width',250)}px">{"".join(figures)}</div></section>' if figures else ''
 following_airport=detail.get('following_airport')
 following_steps=''.join(f'<li>{e(t)}</li>' for t in following_airport.get('copy',{}).get(lang,[])) if following_airport else ''
 following_section=(f'<section class="detail-instructions airport-followup"><h2>{e(following_airport["prefix"][lang])} {e(following_airport["name"][lang])} ({e(following_airport["code"])})</h2><ol class="instruction-list">{following_steps}</ol></section>') if following_airport else ''
 navigation=pagination(lang,page['previous'],page['next']) if page['previous'] or page['next'] else f'<a class="site-step" aria-label="{e(page["back"]["label"].removeprefix("← "))}" href="{e(page["back"]["href"])}">{arrow(True)}</a>'
 nav=toolbar(lang,page['languages'],home_href=page['back']['href'],home_label=page['back']['label'].removeprefix('← '))
 return f'''<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"/>
  <script src="/desktop-fit.js?v=20261208-tablet-home-flow"></script>
<title>{e(page_title(lang,title))}</title><meta name="description" content="{e(page['description'])}"/>
<link rel="stylesheet" href="/site-shell.css?v=20261210-clean-photos"/><link rel="stylesheet" href="/native-guide.css?v=20261210-amenity-instructions"/>
<link rel="stylesheet" href="/guide-titles.css?v=20261203-tablet-portrait-flow"/>
<script src="/site.js?v=20261211-tablet-orientation" defer></script><link rel="stylesheet" href="/theme.css?v=20261203-tablet-portrait-flow"/>
<script src="/theme.js?v=20261119-dashboard-toggle"></script>
<script src="/airbnb-rating.js?v=20261119-entry-refresh" defer></script>
<link rel="stylesheet" href="/icon-frames.css?v=20261203-tablet-portrait-flow"/>
<link rel="stylesheet" href="/desktop-layout.css?v=20261127-screen-fill"/>
<link rel="stylesheet" href="/responsive-layout.css?v=20261211-stacked-references"/>
</head>
<body class="site-page native-guide amenity-detail"><div class="site-frame"><main class="site-reading" aria-label="{LABELS[lang]['reading']}">
<section class="native-chapter"><div class="native-visual"><div class="native-photo"><img src="{e(src)}" width="{width}" height="{height}" alt="{e(title)}" fetchpriority="high" decoding="async" style="object-position:{e(photo.get('position','50% 50%') if isinstance(photo,dict) else '50% 50%')}"/></div></div>
<div class="native-panel"><div class="native-toolbar">{nav}</div><h1 class="native-title original-heading"><span class="native-title-text">{e(title)}</span>{title_art}</h1>{copy}{videos}{refs}{following_section}
<div class="native-actions"><nav class="site-pagination guide-pagination" aria-label="{LABELS[lang]['navigation']}">{navigation}</nav></div>
</div></section></main></div>{whatsapp(lang,page['path'])}{dialogs(lang)}</body></html>'''
