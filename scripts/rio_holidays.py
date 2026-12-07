import json
from pathlib import Path
from html import escape
LABELS={'pt':('Feriados','Neste mês','Nesta semana','Nenhum feriado confirmado nesta semana.','Feriados nacionais, estaduais do RJ e municipais da cidade do Rio; não inclui pontos facultativos.','Calendário em preparação.'),'en':('Public holidays','This month','This week','No confirmed public holiday this week.','National, Rio state and Rio city holidays; excludes optional days off.','Calendar being prepared.'),'es':('Feriados','Este mes','Esta semana','Ningún feriado confirmado esta semana.','Feriados nacionales, del estado y de la ciudad de Río; no incluye días opcionales.','Calendario en preparación.')}
def render(lang):
 d=json.loads((Path(__file__).resolve().parents[1]/'data/rio-holidays.json').read_text());title,month,week,empty,note,pending=LABELS[lang]
 payload=escape(json.dumps(d,ensure_ascii=False),quote=True)
 return f'<section class="native-card rio-holidays" data-rio-holidays data-calendar="{payload}"><h2>{title}</h2><p class="holiday-month" data-holiday-month></p><ul data-holiday-list></ul><p class="holiday-week" data-holiday-week></p><small>{note}</small><noscript><p>{pending}</p></noscript></section>'
