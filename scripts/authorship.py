"""Shared source identification; third-party rights and credits remain unchanged."""
from html import escape
COPY={
'pt':('Autoria e origem','Guia original: Posto6 Copacabana — posto6copacabana.com.br. Toda reprodução autorizada deve identificar claramente esta origem.','Textos próprios e composição original: reprodução sujeita à autorização do titular. Fotografias, marcas, ícones e dados de terceiros permanecem sujeitos aos direitos, créditos e licenças dos respectivos autores.'),
'en':('Authorship and source','Original guide: Posto6 Copacabana — posto6copacabana.com.br. All authorized reproductions must clearly identify this source.','Original text and composition: reproduction requires permission from the rights holder. Third-party photographs, trademarks, icons and data remain subject to their respective rights, credits and licenses.'),
'es':('Autoría y origen','Guía original: Posto6 Copacabana — posto6copacabana.com.br. Toda reproducción autorizada debe identificar claramente este origen.','Textos propios y composición original: su reproducción requiere autorización del titular. Las fotografías, marcas, iconos y datos de terceros conservan sus respectivos derechos, créditos y licencias.')}
def notice(lang):
 title,source,rights=COPY[lang]
 return f'<section class="guide-authorship"><h3>{escape(title)}</h3><p>{escape(source)}</p><p>{escape(rights)}</p></section>'
