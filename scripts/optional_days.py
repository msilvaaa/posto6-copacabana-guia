"""Read only explicitly published federal optional days; never extrapolate years."""
from pathlib import Path
from html import unescape
from datetime import date
import json,re,urllib.request
ROOT=Path(__file__).resolve().parents[1]
MONTHS={'janeiro':1,'fevereiro':2,'março':3,'abril':4,'maio':5,'junho':6,'julho':7,'agosto':8,'setembro':9,'outubro':10,'novembro':11,'dezembro':12}
def parse(text,year):
 text=unescape(re.sub('<[^>]+>',' ',text));text=re.sub(r'\s+',' ',text)
 entries=[]
 pattern=r'(?:I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|XIII|XIV|XV|XVI|XVII|XVIII|XIX|XX)\s*[-–]\s*(\d{1,2})(?:º|°)?\s+de\s+([a-zç]+)([^;]*)(?:;|\.)'
 for day,month,rest in re.findall(pattern,text):
  if 'ponto facultativo' not in rest.lower() or month not in MONTHS:continue
  d=date(year,MONTHS[month],int(day));hours='after13' if re.search(r'ap[oó]s as 13',rest) else 'until14' if re.search(r'at[eé] as 14',rest) else 'all-day'
  name=rest.split('(')[0].strip(' ,.–-') or 'Ponto facultativo'
  entries.append({'date':d.isoformat(),'name':name,'hours':hours,'scope':'federal'})
 if len(entries)<2 or not any(e['date'].endswith('-12-24') for e in entries):raise ValueError('Incomplete official calendar')
 return entries
def refresh(years):
 p=ROOT/'data/rio-optional-days.json';data=json.loads(p.read_text()) if p.exists() else {'years':{}}
 for year in years:
  url=f'https://www.gov.br/gestao/pt-br/assuntos/noticias/{year-1}/dezembro/confira-o-calendario-oficial-de-feriados-nacionais-e-pontos-facultativos-em-{year}'
  try:
   request=urllib.request.Request(url,headers={'User-Agent':'Posto6Guide/1.0'})
   text=urllib.request.urlopen(request,timeout=12).read().decode();entries=parse(text,year)
   data['years'][str(year)]={'source':url,'entries':entries}
  except Exception as e:print(f'Optional days {year}: retained prior verified data ({type(e).__name__})')
 p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
 return data
