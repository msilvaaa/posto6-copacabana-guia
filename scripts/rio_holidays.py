import json
from pathlib import Path
from html import escape
LABELS={'pt':('Feriados','Neste mês','Nesta semana','Nenhum feriado confirmado nesta semana.','Nacionais e estaduais do RJ; não inclui pontos facultativos ou feriados municipais.','Calendário em preparação.'),'en':('Public holidays','This month','This week','No confirmed public holiday this week.','National and Rio state holidays; excludes optional days off and municipal holidays.','Calendar being prepared.'),'es':('Feriados','Este mes','Esta semana','Ningún feriado confirmado esta semana.','Feriados nacionales y del estado de Río; no incluye días opcionales ni feriados municipales.','Calendario en preparación.')}
def render(lang):
 d=json.loads((Path(__file__).resolve().parents[1]/'data/rio-holidays.json').read_text());title,month,week,empty,note,pending=LABELS[lang]
 payload=escape(json.dumps(d,ensure_ascii=False),quote=True)
 return f'<section class="native-card rio-holidays" data-rio-holidays data-calendar="{payload}"><h2>{title}</h2><p class="holiday-month" data-holiday-month></p><ul data-holiday-list></ul><p class="holiday-week" data-holiday-week></p><small>{note}</small><noscript><p>{pending}</p></noscript></section>'
