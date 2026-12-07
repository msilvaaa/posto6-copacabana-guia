"""Prepare current and next month from statutory national, RJ state and Rio city holidays."""
from datetime import date,datetime,timedelta
from zoneinfo import ZoneInfo
from pathlib import Path
import json,argparse
ROOT=Path(__file__).resolve().parents[1]
def easter(y):
 a=y%19;b=y//100;c=y%100;d=b//4;e=b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30;i=c//4;k=c%4;l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451;n=h+l-7*m+114
 return date(y,n//31,n%31+1)
def holidays(y):
 names=[(1,1,'Confraternização Universal','New Year’s Day','Año Nuevo'),(4,21,'Tiradentes','Tiradentes Day','Día de Tiradentes'),(5,1,'Dia do Trabalho','Labour Day','Día del Trabajo'),(9,7,'Independência do Brasil','Brazilian Independence Day','Independencia de Brasil'),(10,12,'Nossa Senhora Aparecida','Our Lady of Aparecida','Nuestra Señora Aparecida'),(11,2,'Finados','All Souls’ Day','Día de los Difuntos'),(11,15,'Proclamação da República','Republic Proclamation Day','Proclamación de la República'),(11,20,'Dia Nacional de Zumbi e da Consciência Negra','Black Consciousness Day','Día de la Conciencia Negra'),(12,25,'Natal','Christmas','Navidad')]
 out=[{'date':date(y,m,d).isoformat(),'name':dict(zip(['pt','en','es'],labels)),'scope':'national'} for m,d,*labels in names]
 out += [{'date':(easter(y)-timedelta(days=47)).isoformat(),'name':{'pt':'Carnaval (terça-feira)','en':'Carnival Tuesday','es':'Martes de Carnaval'},'scope':'state'},{'date':date(y,4,23).isoformat(),'name':{'pt':'São Jorge','en':'Saint George’s Day','es':'San Jorge'},'scope':'state'}]
 out += [
  {'date':date(y,1,20).isoformat(),'name':{'pt':'São Sebastião','en':'Saint Sebastian’s Day','es':'San Sebastián'},'scope':'municipal'},
  {'date':(easter(y)-timedelta(days=2)).isoformat(),'name':{'pt':'Sexta-feira Santa','en':'Good Friday','es':'Viernes Santo'},'scope':'municipal'},
  {'date':(easter(y)+timedelta(days=60)).isoformat(),'name':{'pt':'Corpus Christi','en':'Corpus Christi','es':'Corpus Christi'},'scope':'municipal'}
 ]
 return sorted(out,key=lambda h:h['date'])
def build(today):
 current=today.replace(day=1);following=(current+timedelta(days=32)).replace(day=1)
 months=[current.strftime('%Y-%m'),following.strftime('%Y-%m')]
 events=[h for y in {current.year,following.year} for h in holidays(y) if h['date'][:7] in months]
 from optional_days import ROOT as OPTIONAL_ROOT
 optional=json.loads((OPTIONAL_ROOT/'data/rio-optional-days.json').read_text()) if (OPTIONAL_ROOT/'data/rio-optional-days.json').exists() else {'years':{}}
 dates={h['date'] for h in events}
 for year in {current.year,following.year}:
  for item in optional['years'].get(str(year),{}).get('entries',[]):
   if item['date'][:7] in months and item['date'] not in dates:events.append({**item,'kind':'optional','name':{'pt':item['name'],'en':'Optional public-service closure','es':'Día de cierre administrativo opcional'}})
 return {'optional_verified_years':sorted(optional['years']),'timezone':'America/Sao_Paulo','prepared_for':months,'prepared_on':today.isoformat(),'holidays':sorted(events,key=lambda h:h['date']),'scope':'national-rj-state-and-rio-city','sources':[{'label':'Lei federal 662/1949 e alterações (feriados nacionais)','url':'https://www.planalto.gov.br/ccivil_03/leis/l0662.htm'},{'label':'Lei federal 6.802/1980 (12 de outubro)','url':'https://www.planalto.gov.br/ccivil_03/leis/l6802.htm'},{'label':'Lei federal 14.759/2023 (20 de novembro)','url':'https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14759.htm'},{'label':'RJ: Leis estaduais 5.243/2008 (terça de Carnaval) e 5.198/2008 (São Jorge)','url':'https://www.alerj.rj.gov.br/'},{'label':'Calendário de feriados do Município do Rio de Janeiro (São Sebastião, Sexta-feira Santa e Corpus Christi)','url':'https://prefeitura.rio/'}]}
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--date');args=parser.parse_args();today=date.fromisoformat(args.date) if args.date else datetime.now(ZoneInfo('America/Sao_Paulo')).date();p=ROOT/'data/rio-holidays.json'
 from optional_days import refresh
 refresh({today.year,(today.replace(day=1)+timedelta(days=32)).year})
 new=build(today)
 if p.exists() and json.loads(p.read_text()).get('prepared_for')==new['prepared_for']:new['prepared_on']=json.loads(p.read_text())['prepared_on']
 p.write_text(json.dumps(new,ensure_ascii=False,indent=2)+'\n')
