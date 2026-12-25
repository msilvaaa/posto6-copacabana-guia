"""Render readable guide chapters with HTML copy and independent photographs."""
from html import escape
import json
from pathlib import Path
from urllib.parse import urlencode
from guide_icons_3d import icon_3d

def sharp_symbol(name, paths):
    return icon_3d(name)
from site_components import LABELS, toolbar, pagination, whatsapp, dialogs, page_title, utilities, telephone_icon, app_icon, sun_times

ORIGINAL_ART = json.loads((Path(__file__).resolve().parents[1] / 'data/guide-original-art.json').read_text())


def artwork(source, rect, css=''):
    x,y,w,h=rect
    # The SVG viewport displays the original artwork without resampling or editing it.
    crop = f'art-crop-{x}-{y}-{w}-{h}'
    return (f'<svg class="original-art {e(css)}" viewBox="{x} {y} {w} {h}" style="max-width:{w}px" aria-hidden="true">'
            f'<defs><clipPath id="{crop}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath></defs>'
            f'<image href="{e(source)}" width="1537" height="{2592 if source.endswith("-12.jpg") else 1728 if source.endswith("-13.jpg") else 864}" clip-path="url(#{crop})"/></svg>')


def title_word_art(source):
    # Preserve the original lettering as resolution-independent outlines.
    name=source.lstrip('/').rsplit('.',1)[0].replace('/','--')+'.svg'
    path=Path(__file__).resolve().parents[1]/'assets/title-vectors'/name
    return path.read_text().replace('<svg ', '<svg class="compact-title-art" aria-hidden="true" ', 1)


def signature_art(lang):
    item = ORIGINAL_ART['_illustrations']['thanks' if lang == 'pt' else f'thanks-{lang}']
    x,y,w,h = item['ink']
    pad = h * .06
    # Paint only the lettering, excluding neighboring page rules and terminal punctuation.
    punctuation = ('<ellipse cx="1503" cy="780.5" rx="6" ry="6.5" fill="black"/>' if lang=='en' else
                   '<rect x="1465" y="754" width="12" height="13" fill="black"/>' if lang=='es' else '')
    return (f'<svg class="signature-lettering" viewBox="{x-pad:g} {y-pad:g} {w+2*pad:g} {h+2*pad:g}" '
            f'data-ink-height="{h}" aria-hidden="true">'
            f'<defs><mask id="signature-clean-{lang}" maskUnits="userSpaceOnUse" x="{x-2}" y="{y-2}" width="{w+4}" height="{h+4}">'
            f'<rect x="{x-2}" y="{y-2}" width="{w+4}" height="{h+4}" fill="white"/>{punctuation}</mask></defs>'
            f'<image href="{e(item["src"])}" width="1537" height="864" mask="url(#signature-clean-{lang})"/></svg>')


def illustration(name):
    return icon_3d(name)


def information_illustration(name):
    return sharp_symbol(name, PATHS)


def emergency_illustration(name):
    # Keep the original artwork size/position, removing only its surrounding ring.
    inner = icon_3d(name).replace('<svg ', '<svg x="10" y="10" width="58" height="58" ', 1)
    return ('<svg class="emergency-icon" viewBox="0 0 78 78" aria-hidden="true">' + inner + '</svg>')


def e(value):
    return escape(str(value), quote=True)


PATHS = {
    'pin': '<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
    'bank': '<path d="m2 8 10-6 10 6ZM3 21h18M5 9v9m7-9v9m7-9v9M3 18h18"/>',
    'money': '<rect x="2" y="5" width="20" height="14" rx="2"/><circle cx="12" cy="12" r="3"/><path d="M5 9v6m14-6v6"/>',
    'pencil': '<path d="m4 16 12-12 4 4L8 20l-5 1ZM14 6l4 4M4 16l4 4"/>',
    'mail': '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m3 6 9 7 9-7"/>',
    'case': '<rect x="3" y="6" width="18" height="15" rx="3"/><path d="M8 6V3h8v3M8 10v7m8-7v7"/>',
    'key': '<circle cx="8" cy="8" r="5"/><path d="m12 12 9 9m-5-5 3-3m0 6 3-3"/>',
    'wifi': '<path d="M2 7a17 17 0 0 1 20 0M5 11a12 12 0 0 1 14 0m-11 4a7 7 0 0 1 8 0"/><circle cx="12" cy="20" r="1"/>',
    'home': '<path d="m2 11 10-9 10 9M5 9v12h14V9M9 21v-8h6v8"/>',
    'bed': '<path d="M2 8v13m20-13v13M2 17h20M4 8V4h16v4M2 11h20v6H2Z"/>',
    'sofa': '<path d="M5 12V5h14v7M2 11h4v7h12v-7h4v10H2ZM5 21v2m14-2v2"/>',
    'water': '<path d="M12 2S4 11 4 16a8 8 0 0 0 16 0c0-5-8-14-8-14ZM8 16a4 4 0 0 0 4 4"/>',
    'kitchen': '<path d="M5 2v7m4-7v7M2 2v7c0 3 10 3 10 0V2M7 12v10m13 0V2c-7 2-7 13 0 13"/>',
    'car': '<path d="m3 10 2-6h14l2 6M2 10h20v9H2ZM5 19v3m14-3v3M5 14h2m10 0h2"/>',
    'bus': '<rect x="4" y="2" width="16" height="18" rx="3"/><path d="M4 11h16M8 2v9m8 4h1M7 15h1M7 20v2m10-2v2"/>',
    'transport': '<rect x="5" y="2" width="14" height="17" rx="4"/><path d="M5 11h14M9 2v9M8 15h1m6 0h1M8 19l-3 4m11-4 3 4M7 21h10"/>',
    'plane': '<path d="m2 15 8-5V3c0-2 4-2 4 0v7l8 5v3l-8-3v5l3 2H7l3-2v-5l-8 3Z"/>',
    'shield': '<path d="m12 2 9 4v6c0 6-9 10-9 10S3 18 3 12V6ZM8 12l3 3 5-6"/>',
    'people': '<circle cx="9" cy="7" r="4"/><path d="M2 22v-5a7 7 0 0 1 14 0v5M17 3a4 4 0 0 1 0 8m2 3c3 1 3 4 3 8"/>',
    'clock': '<circle cx="12" cy="12" r="10"/><path d="M12 5v7l5 3"/>',
    'check': '<rect x="3" y="3" width="18" height="18" rx="4"/><path d="m7 12 4 4 7-8"/>',
    'info': '<circle cx="12" cy="12" r="10"/><path d="M12 10v7m0-11v1"/>',
    'medical': '<path d="M8 2h8v6h6v8h-6v6H8v-6H2V8h6Z"/>',
    'fire': '<path d="M12 2c1 6 7 7 7 13a7 7 0 0 1-14 0c0-3 2-5 4-7-1 5 2 6 2 6s3-5 1-12Z"/>',
    'food': '<path d="M5 2v7m4-7v7M2 2v7c0 3 10 3 10 0V2M7 12v10m13 0V2c-7 2-7 13 0 13"/>',
    'coffee': '<path d="M3 7h14v8a6 6 0 0 1-6 6H9a6 6 0 0 1-6-6ZM17 8h2a3 3 0 0 1 0 6h-2M6 2v2m5-2v2m5-2v2"/>',
    'glass': '<path d="M5 2h14v6a7 7 0 0 1-14 0ZM12 15v7M6 22h12M5 7h14"/>',
    'leaf': '<path d="M20 3C3 1-1 17 8 21c8 4 13-6 12-18ZM4 22l12-14"/>',
    'cart': '<path d="M1 2h3l4 15h12l3-11H5M9 21h1m8 0h1"/>',
    'bag': '<path d="M4 7h16l2 15H2ZM8 8V6a4 4 0 0 1 8 0v2"/>',
    'bread': '<path d="M5 10a5 5 0 0 1 1-9 6 6 0 0 1 12 0 5 5 0 0 1 1 9v12H5Z"/>',
    'gift': '<path d="M2 8h20v5H2ZM4 13v9h16v-9M12 8v14m0-14S1 8 4 3s8 5 8 5 5-10 8-5-8 5-8 5Z"/>',
    'bike': '<circle cx="5" cy="17" r="4"/><circle cx="19" cy="17" r="4"/><path d="m5 17 5-10 6 10H5m10-14h3l1 14M8 7h5"/>',
    'fitness': '<path d="m3 8 13 13M8 3l13 13M2 10l8-8m4 20 8-8M6 6l12 12"/>',
    'landmark': '<path d="M3 22V8h4V4h3v4h4V4h3v4h4v14ZM9 22v-6h6v6"/>',
    'mountain': '<path d="m1 22 8-16 5 8 3-6 6 14ZM6 12l3 3 3-3"/>',
    'bin': '<path d="M3 5h18M9 5V2h6v3M5 5l1 17h12l1-17M10 9v9m4-9v9"/>',
    'tv': '<rect x="2" y="3" width="20" height="15" rx="2"/><path d="M8 22h8m-4-4v4"/>',
    'snow': '<path d="M12 1v22M2 6l20 12M2 18 22 6M8 3l4 4 4-4M8 21l4-4 4 4M3 10l5-1-1-5m10 16-1-5 5-1M3 14l5 1-1 5m10-16-1 5 5 1"/>',
    'fridge': '<rect x="5" y="1" width="14" height="22" rx="2"/><path d="M5 9h14M8 4v2m0 7v4"/>',
    'bulb': '<path d="M8 18c0-4-4-5-4-10a8 8 0 0 1 16 0c0 5-4 6-4 10ZM8 21h8M10 24h4"/>',
    'wash': '<rect x="3" y="1" width="18" height="22" rx="2"/><path d="M3 6h18M6 3h1m3 0h1"/><circle cx="12" cy="14" r="5"/>',
    'door': '<path d="M4 23V2h16v21M4 2l12 3v18H4ZM12 13h1"/>',
    'iron': '<path d="M2 19h20l-3-9H8c-4 0-6 5-6 9ZM10 6h6l3 4M5 22h14"/>',
    'lamp': '<path d="M8 2h8l5 12H3ZM12 14v8M7 22h10"/>',
    'safe': '<rect x="2" y="2" width="20" height="20" rx="2"/><rect x="5" y="5" width="14" height="14" rx="1"/><circle cx="13" cy="12" r="3"/><path d="M7 9v6"/>',
}


def icon(name):
    return icon_3d(name)


def photograph(page, chapter, upgrades, photos):
    image = page['image']
    upgrade = next((p for suffix, p in upgrades.items() if image['src'].endswith(suffix)), None)
    if upgrade and not upgrade.get('src'):
        upgrade = None
    if image['src'].endswith('-02.jpg') and upgrade is None:
        upgrade = photos[0]
    if upgrade:
        label = upgrade.get('alt', {})
        label = label.get(page['lang'], '') if isinstance(label, dict) else label
        if upgrade.get('crop'):
            viewport = ' '.join(str(value) for value in upgrade['crop'])
            return (f'<svg class="native-cropped-photo" viewBox="{viewport}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="{e(label)}">'
                    f'<image href="{e(upgrade["src"])}" width="{upgrade["width"]}" height="{upgrade["height"]}"/></svg>')
        variants = upgrade.get('variants', [])
        srcset = ' srcset="' + e(', '.join(f'{v["src"]} {v["width"]}w' for v in variants)) + '" sizes="(max-width:640px) 100vw, (max-width:1100px) and (orientation:portrait) 100vw, 50vw"' if variants else ''
        position=e(upgrade.get('position','50% 50%'))
        preserve_ratio=' data-preserve-ratio' if upgrade.get('preserve_ratio') else ''
        return f'<img src="{e(upgrade["src"])}" width="{upgrade["width"]}" height="{upgrade["height"]}" alt="{e(label)}" style="object-position:{position}"{srcset}{preserve_ratio}/>'
    # Crop only the photograph. The old text, icons and page seams are excluded.
    y = chapter.get('tile', 0) * 864 + 2
    return (f'<svg viewBox="2 {y} 1063 860" preserveAspectRatio="xMidYMid slice" '
            f'role="img" aria-label="{e(image["alt"])}">'
            f'<image href="{e(image["src"])}" width="{image["width"]}" height="{image["height"]}"/></svg>')


def wifi_access(lang, source):
    scan = {'pt': 'Aponte a câmera', 'en': 'Point your camera', 'es': 'Apunta la cámara'}[lang]
    network, password = {'pt': ('REDE', 'SENHA'), 'en': ('NETWORK', 'PASSWORD'), 'es': ('RED', 'CONTRASEÑA')}[lang]
    copy_password = {'pt':'Copiar senha','en':'Copy password','es':'Copiar contraseña'}[lang]
    return (f'<svg class="original-art wifi-monitor-art" viewBox="1173 180 268 224" role="img" aria-label="{e(LABELS[lang].get("wifi", "Wi-Fi"))}">'
            '<defs><clipPath id="wifi-screen-photo"><rect x="1183" y="193" width="248" height="139"/></clipPath></defs>'
            '<rect x="1173" y="182" width="268" height="173" rx="10" fill="#111"/>'
            '<g clip-path="url(#wifi-screen-photo)"><image class="wifi-original-screen-photo" href="/assets/wifi/bondinho-pao-de-acucar.webp" x="1183" y="193" width="248" height="139" preserveAspectRatio="xMidYMid slice"/></g>'
            '<path d="M1173 343h268v20q0 12-12 12h-244q-12 0-12-12Z" fill="#e7e7e7"/>'
            '<path d="M1280 375h54l8 23h-70Z" fill="#c8c8c8"/><path d="M1264 400h86" stroke="#bbb" stroke-width="3" stroke-linecap="round"/>'
            '<g class="wifi-screen-signal" aria-hidden="true">'
            '<g fill="none" stroke="white" stroke-width="2" stroke-linecap="round">'
            '<path class="wifi-signal-outer" d="M1393 216q11-10 22 0"/><path class="wifi-signal-inner" d="M1397 221q7-6 14 0"/>'
            '<path d="M1401 225q3-2 6 0"/></g><circle cx="1404" cy="229" r="1.5" fill="white"/></g>'
            '</svg><div class="wifi-connection">'
            f'<dl class="wifi-credentials"><dt>{network}</dt><dd>Marcus Silva</dd>'
            f'<dt>{password}</dt><dd class="wifi-password-value"><button class="wifi-copy-button" type="button" data-copy-wifi aria-label="{copy_password}" title="{copy_password}">'
            '<span data-wifi-password>braziliansoul</span><svg class="wifi-copy-glyph" viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="8" width="12" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M15 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h3" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
            '<svg class="wifi-copied-glyph" viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12 4 4 10-10" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
            '</button><span class="wifi-copy-status" data-wifi-copy-status role="status" aria-live="polite"></span></dd></dl>'
            '<div class="wifi-scan"><span class="wifi-scan-label">'
            '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h4l2-3h6l2 3h4v13H3Z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><circle cx="12" cy="13" r="4" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>'
            f'{scan}</span><div class="wifi-qr-frame">'
            '<img class="wifi-qr" src="/assets/quality/wifi-qr.svg" width="100" height="100" alt="QR Code Wi-Fi"/>'
            '</div></div></div>')


def native_rules(lang, section):
    symbols = ['moon', 'dog', 'people', 'smoke', 'shield', 'sofa']
    intro = {'pt':'Agradeço sua adesão às regras da casa, por favor', 'en':'Thank you for following the house rules', 'es':'Gracias por respetar las normas de la casa'}[lang]
    cards = ''.join(f'<li><span class="rule-number">{i+1:02d}</span><span class="rule-symbol">{sharp_symbol(symbols[i], PATHS)}</span><p>{e(item["text"][lang])}</p></li>' for i,item in enumerate(section['items'][1:]))
    return f'<section class="native-card native-house-rules"><h2>{intro}</h2><ol class="house-rules-grid">{cards}</ol></section>'


def sea_conditions(lang):
    title, waves, wind, gusts, loading, note = {
        'pt': ('Mar e ventos · Copacabana', 'Ondas', 'Vento', 'Rajadas', 'Consultando previsão…', 'Previsão regional para a orla. Siga a sinalização dos guarda-vidas.'),
        'en': ('Sea and wind · Copacabana', 'Waves', 'Wind', 'Gusts', 'Checking forecast…', 'Regional coastal forecast. Follow the lifeguards’ beach flags and instructions.'),
        'es': ('Mar y viento · Copacabana', 'Olas', 'Viento', 'Ráfagas', 'Consultando previsión…', 'Previsión regional para la costa. Sigue las banderas e indicaciones de los socorristas.'),
    }[lang]
    return (f'<section class="sea-conditions native-card" data-sea-conditions aria-labelledby="sea-title"><h2 id="sea-title">{e(title)}</h2>'
            f'<dl class="sea-values"><div><dt><span class="sea-condition-icon">{icon_3d("sea-wave")}</span><span>{e(waves)}</span></dt><dd><strong data-sea-value="waveHeight">-</strong> <small data-sea-period></small></dd></div>'
            f'<div><dt><span class="sea-condition-icon">{icon_3d("sea-wind")}</span><span>{e(wind)}</span></dt><dd><strong data-sea-value="windSpeed">-</strong> <small data-sea-direction></small></dd></div>'
            f'<div><dt><span class="sea-condition-icon">{icon_3d("sea-gust")}</span><span>{e(gusts)}</span></dt><dd><strong data-sea-value="windGusts">-</strong></dd></div></dl>'
            f'<p class="sea-status" data-sea-status role="status">{e(loading)}</p><p class="sea-note">{e(note)} '
            '<a href="https://open-meteo.com/" target="_blank" rel="noopener noreferrer">Open-Meteo</a></p></section>')


def local_clocks(lang):
    labels = {
        'pt': ('Horários locais', ['Brasil - Brasília', 'EUA - Washington, D.C.', 'Itália - Roma', 'Argentina - Buenos Aires', 'Singapura - Singapura', 'Reino Unido - Londres'], 'Ajuste automático de fuso e horário de verão por cidade.'),
        'en': ('Local times', ['Brazil - Brasília', 'USA - Washington, D.C.', 'Italy - Rome', 'Argentina - Buenos Aires', 'Singapore - Singapore', 'United Kingdom - London'], 'Time zones and daylight saving adjust automatically by city.'),
        'es': ('Horas locales', ['Brasil - Brasilia', 'EE. UU. - Washington, D. C.', 'Italia - Roma', 'Argentina - Buenos Aires', 'Singapur - Singapur', 'Reino Unido - Londres'], 'Zona horaria y horario de verano ajustados automáticamente por ciudad.'),
    }
    heading, cities, note = labels[lang]
    zones = ['America/Sao_Paulo', 'America/New_York', 'Europe/Rome', 'America/Argentina/Buenos_Aires', 'Asia/Singapore', 'Europe/London']
    flags = ['/assets/flags/pt.svg', '/assets/flags/en-round.png', '/assets/flags/it.svg', '/assets/flags/ar.svg', '/assets/flags/sg.svg', '/assets/flags/gb.svg']
    # Closest UTC-offset difference from Brasília first; flags stay paired with cities.
    clocks = ''.join(f'<div class="local-clock" data-time-zone="{zone}"><h3><img class="local-clock-flag" src="{flag}" alt="{e(city.split(" - ")[0])}" width="32" height="32"/><span>{e(city.split(" - ")[1])}</span></h3><time data-clock-time>--:--:--</time><span data-clock-date></span><small data-clock-offset></small></div>' for city, zone, flag in ((cities[i], zones[i], flags[i]) for i in [0, 3, 1, 5, 2, 4]))
    return f'<section class="native-card local-clocks" aria-labelledby="local-clocks-title"><h2 id="local-clocks-title">{e(heading)}</h2><div class="local-clocks-grid">{clocks}</div><p>{e(note)}</p></section>'


def airport_transfers(lang):
    labels = {
        'pt': ('Até Rua Raul Pompéia, 131 - Copacabana', 'Ver trajeto até o prédio', 'Consulte o tempo atual no Google Maps.', 'Aeroporto Santos Dumont - SDU', 'Aeroporto Internacional do Galeão - GIG'),
        'en': ('To Rua Raul Pompéia, 131 - Copacabana', 'View route to the building', 'Check the current travel time on Google Maps.', 'Santos Dumont Airport - SDU', 'Galeão International Airport - GIG'),
        'es': ('Hasta Rua Raul Pompéia, 131 - Copacabana', 'Ver trayecto hasta el edificio', 'Consulta el tiempo actual en Google Maps.', 'Aeropuerto Santos Dumont - SDU', 'Aeropuerto Internacional de Galeão - GIG'),
    }
    _destination, action, fallback, sdu, gig = labels[lang]
    airports = [('sdu', sdu, 'Aeroporto Santos Dumont (SDU), Rio de Janeiro, RJ, Brasil', 'https://maps.app.goo.gl/iq6CcoLazX9RHe7dA'), ('gig', gig, 'Aeroporto Internacional do Galeão (GIG), Terminal 2, Rio de Janeiro, RJ, Brasil', 'https://maps.app.goo.gl/fYKyHM98FECg4Rh37')]
    rows = []
    for airport_id, name, origin, place in airports:
        route = 'https://www.google.com/maps/dir/?' + urlencode({'api': '1', 'origin': origin, 'destination': 'Rua Raul Pompéia, 131, Copacabana, Rio de Janeiro, RJ, Brasil', 'travelmode': 'driving'})
        rows.append(f'<div class="airport-transfer"><a class="native-link" href="{place}" target="_blank" rel="noopener noreferrer">{icon("pin")}<span>{e(name)}</span></a><div class="airport-route-line"><a class="airport-route" href="{e(route)}" target="_blank" rel="noopener noreferrer">{e(action)}</a><output data-transfer-time="{airport_id}" aria-live="polite"></output></div><small class="transfer-query" data-transfer-checked="{airport_id}" hidden></small></div>')
    return f'<div class="airport-transfers" data-airport-transfers>{"".join(rows)}<p class="transfer-status" data-transfer-status>{e(fallback)}</p><p class="transfer-status" data-transfer-note></p></div>'


def exchange_rates(lang):
    labels = {
        'pt': ('Cotações', ['Dólar turismo', 'Peso argentino', 'Euro', 'Real'], 'Base: US$ 1. Dólar turismo; demais moedas pela cotação de compra comercial. IOF e tarifas podem variar.', 'Carregando cotações…', 'Fonte'),
        'en': ('Exchange rates', ['Tourist US dollar', 'Argentine peso', 'Euro', 'Brazilian real'], 'Base: US$ 1. Tourist dollar; other currencies use commercial buy rates. Taxes and fees may vary.', 'Loading exchange rates…', 'Source'),
        'es': ('Cotizaciones', ['Dólar turismo', 'Peso argentino', 'Euro', 'Real brasileño'], 'Base: US$ 1. Dólar turismo; otras monedas con cotización de compra comercial. Impuestos y comisiones pueden variar.', 'Cargando cotizaciones…', 'Fuente'),
    }
    heading, names, note, loading, source = labels[lang]
    ids = ['usd-tourism', 'ars', 'eur', 'brl']
    flags = ['/assets/flags/en-round.png', '/assets/flags/ar.svg', '/assets/flags/eu.svg', '/assets/flags/pt.svg']
    cards = ''.join(f'<div class="exchange-rate" data-exchange-id="{key}"><h4><img class="exchange-flag" src="{flag}" alt="{e(name)}" title="{e(name)}" width="28" height="28"/></h4><output>-</output><small data-exchange-unit></small><time></time></div>' for key, name, flag in zip(ids, names, flags))
    return f'<section class="exchange-rates" data-exchange-rates aria-labelledby="exchange-title"><h3 id="exchange-title">{e(heading)}</h3><div class="exchange-grid">{cards}</div><p data-exchange-status>{e(loading)}</p><p>{e(note)} <a href="https://docs.awesomeapi.com.br/api-de-moedas" target="_blank" rel="noopener noreferrer">{e(source)}: AwesomeAPI</a></p></section>'


def build_native(page, content, upgrades, photos):
    lang = page['lang']
    title = content['title'][lang]
    chapters = []
    for index, chapter in enumerate(content['chapters']):
        parts = []
        for section_index, section in enumerate(chapter['sections']):
            if not section['items'] and not section.get('heading_only'):continue
            if page['image']['src'].endswith('-05.jpg') and section_index<2:
                accessible=' '.join(e(item['text'][lang]) for item in section['items'])
                parts.append(f'<section class="native-card native-wifi-accessible"><h2>{e(section["title"][lang])}</h2><p>{accessible}</p></section>')
                continue
            if page['image']['src'].endswith('-06.jpg') and section_index==0:
                parts.append(native_rules(lang, section))
                continue
            if section.get('heading_only'):
                parts.append(f'<section class="native-card restaurant-category" style="margin-top:24px"><h2 style="font:600 16px/1.4 Arial,sans-serif">{e(section["title"][lang])} <span aria-hidden="true" style="font-size:20px;vertical-align:middle">🍦</span></h2></section>')
                continue
            # Primary guest instructions are body copy; venue notes remain captions.
            primary_copy = (page['image']['src'].endswith(('-02.jpg','-03.jpg','-05.jpg','-06.jpg'))
                            or (page['image']['src'].endswith('-07.jpg') and section_index==3)
                            or (page['image']['src'].endswith('-15.jpg') and section_index<2)
                            or section['title']['pt']=='Serviço de entrega')
            copy_class='native-body-copy' if primary_copy else 'native-description'
            nodes = []
            descriptions=[]
            for item in section['items']:
                text = e(item['text'][lang])
                if item.get('country_flag'):
                    text += f' <span style="display:inline-block;font:14px/1 Arial,sans-serif;text-decoration:none">{e(item["country_flag"])}</span>'

                if item.get('href'):
                    href = item.get('href_by_lang', {}).get(lang, item['href'])
                    external = ' target="_blank" rel="noopener noreferrer"' if href.startswith(('https://', 'http://')) else ''
                    location_count = f' data-location-count="{int(item["location_count"])}"' if item.get('location_count') else ''
                    full_label = item.get('full_label', {}).get(lang)
                    label_attributes = f' title="{e(full_label)}" aria-label="{e(full_label)}"' if full_label else ''
                    label_class = ' class="venue-name"' if item.get('single_line') else ''
                    mobile_label = item.get('mobile_location_label', '')
                    mobile_caption = f'<span class="phone-location-label" aria-hidden="true">{e(mobile_label)}</span>' if mobile_label else ''
                    nodes.append(f'<a class="native-link" href="{e(href)}"{location_count}{label_attributes}{external}>{telephone_icon() if href.startswith("tel:") else icon("pin") if href.startswith(("https://maps", "https://www.google.com/maps", "https://google.com/maps")) else app_icon() if href.startswith(("https://", "http://")) else ""}<span{label_class}>{text}</span>{mobile_caption}</a>')
                    caption = item.get('address')
                    if item.get('walking_caption'):
                        distance = json.loads((Path(__file__).resolve().parents[1] / 'data/walking-distances.json').read_text())['destinations'].get(href, {}).get('walking_m')
                        if isinstance(distance, (int, float)) and distance > 0:
                            metres = round(distance)
                            caption = {'pt':f'≈ {metres} m a pé','en':f'≈ {metres} m walk','es':f'≈ {metres} m a pie'}[lang]
                        else:
                            caption = None
                    if caption:
                        nodes[-1] = '<div class="venue-reference">' + nodes[-1] + f'<p class="native-description venue-address">{e(caption)}</p></div>'
                else:
                    walking_attr = f' data-walking-destination="{e(item["walking_destination"])}"' if item.get("walking_destination") else ""
                    description=f'<p class="{copy_class}"{walking_attr}>{text}</p>'
                    if item.get('hours24'):
                        hours={'pt':'24 horas','en':'24 hours','es':'24 horas'}[lang]
                        description=f'<p class="native-description venue-hours"><span class="service-hours">{icon("clock")}{hours}</span></p>'
                    nodes.append(description)
                    descriptions.append(description)
            if page['image']['src'].endswith('-09.jpg') and section_index == 0:
                link_count=sum(bool(item.get('href')) for item in section['items'])
                nodes = ['<div class="fort-links">' + ''.join(nodes[:link_count]) + '</div>', *nodes[link_count:]]
            if page['image']['src'].endswith('-09.jpg') and section_index == 2:
                nodes = ['<div class="bike-links">' + nodes[0] + nodes[1] + '</div>', *nodes[2:]]
            if page['image']['src'].endswith('-09.jpg') and section_index == 3:
                nodes = ['<div class="gym-links">' + ''.join(nodes[:2]) + '</div>', *nodes[2:]]
            if page['image']['src'].endswith('-14.jpg') and section_index == 3:
                nodes = ['<div class="pharmacy-links">' + ''.join([nodes[0], nodes[2], nodes[1]]) + '</div>']
                if section.get('delivery'):
                    delivery=section['delivery']
                    nodes.append(f'<section class="pharmacy-delivery"><h3>{illustration(delivery["icon"])}{e(delivery["title"][lang])}</h3>'+''.join(f'<p class="native-body-copy">{e(item["text"][lang])}</p>' for item in delivery['items'])+'</section>')
            if page['image']['src'].endswith('-10.jpg') and section_index == 0:
                nodes = ['<div class="bank-links">' + ''.join(nodes) + '</div>']
            if page['image']['src'].endswith('-10.jpg') and section_index == 4:
                nodes = ['<div class="agency-links"><div>' + ''.join(nodes[:3]) + '</div><div>' + ''.join(nodes[3:]) + '</div></div>']
            if page['image']['src'].endswith('-10.jpg') and section_index == 1:
                nodes.append(exchange_rates(lang))
            if page['image']['src'].endswith('-04.jpg') and section_index == 2:
                nodes = [airport_transfers(lang)]
            if page['image']['src'].endswith('-12.jpg') and any(item.get('href') for item in section['items']):
                links=''.join(node for node in nodes if node.startswith('<a '))
                flag = f' <span class="restaurant-country-flag" style="display:inline-block;font:14px/1 Arial,sans-serif;vertical-align:middle;margin-left:4px">{e(section.get("country_flag") or section["venue_symbol"])}</span>' if section.get("country_flag") or section.get("venue_symbol") else ""
                if flag:
                    links = links.replace('<a ', '<a style="text-decoration:none" ', 1)
                    links = links.replace('<span', '<span style="text-decoration:underline;text-underline-offset:3px"', 1)
                    links = links.replace("</a>", flag + "</a>", 1)
                if section.get('inline_hours24'):
                    links = links.replace('<a ', '<a data-hours-anchor style="position:relative" ', 1) if 'style="text-decoration:none"' not in links else links.replace('style="text-decoration:none"', 'style="text-decoration:none;position:relative"', 1)
                    open_label = {'pt':'24 horas','en':'24 hours','es':'24 horas'}[lang]
                    hours_clock = icon('clock').replace('<svg ', '<svg style="width:14px;height:14px;flex:0 0 14px" ', 1)
                    links = links.replace('</a>', f'<small class="restaurant-inline-hours" style="position:absolute;left:0;bottom:calc(100% - 8px);font:10px/1.2 Arial,sans-serif;white-space:nowrap;text-decoration:none;pointer-events:none;display:inline-flex;align-items:center;gap:3px">{hours_clock}<strong>{open_label}</strong></small></a>', 1)
                parts.append(f'<section class="native-card native-restaurant-card uniform-venue-labels"><h2 class="native-title-text">{e(section["title"][lang])}</h2>{links}{"".join(descriptions)}</section>')
                continue
            if page['image']['src'].endswith('-11.jpg') and section['icon']=='bread' and len(nodes)>1:
                bakery_items=[item for item in section['items'] if item.get('href')]
                bakery_nodes=[]
                for item_index,(item,node) in enumerate(zip(bakery_items,nodes)):
                    same_previous=item_index>0 and bakery_items[item_index-1]['text']==item['text']
                    same_next=item_index+1<len(bakery_items) and bakery_items[item_index+1]['text']==item['text']
                    if same_next:
                        bakery_nodes.append(node.replace('<a ', '<a style="grid-column:1" ',1))
                    elif same_previous:
                        bakery_nodes.append(node)
                    else:
                        bakery_nodes.append(f'<span class="phone-bakery-name">{e(item["text"][lang])}</span>'+node)
                nodes=['<div class="bakery-links">'+''.join(bakery_nodes)+'</div>']
            if page['image']['src'].endswith('-11.jpg'):
                card_class = ' single-line-venue-links' if section['title']['pt']=='Café da manhã' else ''
                marker = '<span aria-hidden="true">🥖</span> ' if section['icon']=='bread' else ''
                heading = '' if section.get('hide_heading') else f'<h2>{marker}{e(section["title"][lang])}</h2>'
                parts.append(f'<section class="native-card coffee-bars uniform-venue-labels{card_class}">{heading}<div class="native-card-copy">{"".join(nodes)}</div></section>')
                continue
            if section.get('hide_icon') and section.get('hide_heading'):
                parts.append(f'<section class="native-card venue-list"><div class="native-card-copy">{"".join(nodes)}</div></section>')
                continue
            name=section['icon']
            if page['image']['src'].endswith('-04.jpg'):
                name=['phone-map','plane-trail','plane'][section_index]
            elif page['image']['src'].endswith('-05.jpg'):
                name=['wifi','wifi-qr','info'][section_index]
            elif page['image']['src'].endswith('-07.jpg') and section_index==3:
                name='uber'
            elif page['image']['src'].endswith('-09.jpg'):
                name=['landmark','mountain','bike','fitness'][section_index]
            elif page['image']['src'].endswith('-13.jpg'):
                name=section['icon']
            elif page['image']['src'].endswith('-15.jpg'):
                name=['checkout-clock','checkout-check','checkout-luggage'][section_index]
            elif page['image']['src'].endswith('-14.jpg'):
                name=['samu','police-car','hospital','pharmacy','fire'][section_index]
            elif page['image']['src'].endswith('-06.jpg'):
                name=['rule','people'][section_index]
            elif page['image']['src'].endswith('-03.jpg') and section['title']['pt']=='Estacionamento':
                name='parking'
            room_index=None
            if page['image']['src'].endswith('-02.jpg'):
                room_index=[0,0,2,4,3][section_index]
            if room_index is not None:
                room=photos[room_index]
                image_src=next((v['src'] for v in room.get('variants',[]) if v['width']==720),room['src'])
                art=f'<img class="native-room-thumb" src="{e(image_src)}" alt="{e(section["title"][lang])}" width="100" height="100"/>'
            else:
                art=emergency_illustration(name) if page['image']['src'].endswith('-14.jpg') else information_illustration(name) if page['image']['src'].endswith('-10.jpg') else illustration(name)
                if page['image']['src'].endswith('-05.jpg') and section_index==2:
                    art=''
                if page['image']['src'].endswith('-03.jpg') and section['title']['pt']=='Check-in':
                    name='home'
                    art=icon_3d(name)
                elif page['image']['src'].endswith('-13.jpg') and index==0 and section['title']['pt']=='Lojas Americanas':
                    art=''
            if (page['image']['src'].endswith('-02.jpg') and section_index==0) or (page['image']['src'].endswith('-03.jpg') and section['title']['pt']=='Sua estadia no Rio de Janeiro'):
                art=''
            if page['image']['src'].endswith('-04.jpg') and section_index==1:
                art=''
            extra=''
            if page['image']['src'].endswith('-06.jpg') and section_index==0:
                extra=''
            heading = '' if section.get("hide_heading") else f'<h2>{e(section["title"][lang])}</h2>'
            if page['image']['src'].endswith('-14.jpg') and section_index == 0:
                art = ''
                hours = {'pt': '24 horas', 'en': '24 hours', 'es': '24 horas'}[lang]
                heading = f'<h2 class="samu-heading">{e(section["title"][lang])}<span class="service-hours">{icon("clock")}{hours}</span></h2>'

            if page['image']['src'].endswith('-09.jpg') and section_index in (0, 1):
                map_items = [item for item in section['items'] if item.get('href','').startswith(('https://maps.', 'https://www.google.com/maps'))]
                if len(map_items) == 1:
                    destination = map_items[0]['href']
                    map_link = f'<a class="native-link phone-activity-map" href="{e(destination)}" aria-label="{e(section["title"][lang])}" target="_blank" rel="noopener noreferrer">{icon("pin")}</a>'
                    heading = heading.replace('</h2>', map_link + '</h2>')
            if page['image']['src'].endswith('-09.jpg') and section_index == 0:
                weather = utilities(lang).replace('class="site-utilities"', 'class="activity-weather-container"').replace('</div>', sun_times(lang)+'</div>', 1)
                heading = f'<div class="native-heading-text">{heading}{weather}</div>'
            airport = page['image']['src'].endswith('-04.jpg') and section_index==2
            card_class = ' airport-card' if airport else ''
            if section['title']['pt']=='Sua estadia no Rio de Janeiro' or (page['image']['src'].endswith('-03.jpg') and section['title']['pt']=='Check-in'): card_class += ' centered-stay-copy'
            icon_markup = f'<span class="native-icon original-illustration {e(name)}">{art}</span>'
            if page['image']['src'].endswith('-04.jpg') and section_index==0:
                address = section['items'][0]
                icon_markup = (f'<a class="native-icon original-illustration {e(name)}" href="{e(address["href"])}" '
                               f'target="_blank" rel="noopener noreferrer" aria-label="{e(address["text"][lang])}">{art}</a>')
            if section.get('hide_icon'): icon_markup = ''
            delivery_spacing = ' style="margin-top:56px"' if page["image"]["src"].endswith("-12.jpg") and section["title"]["pt"] == "Serviço de entrega" else ""
            parts.append(f'<section class="native-card illustrated-card{card_class}"{delivery_spacing}>{extra}<div class="native-card-heading">{icon_markup}{heading}</div><div class="native-card-copy">{"".join(nodes)}</div></section>')
        if page['image']['src'].endswith('-10.jpg'):
            parts = [*parts[:2], '<div class="information-services">' + parts[3] + parts[2] + '</div>', *parts[4:]]
        if page['image']['src'].endswith('-14.jpg'):
            parts = ['<div class="emergency-services">' + parts[1] + parts[4] + '</div>', parts[0], *parts[2:4], sea_conditions(lang)]
        if page['image']['src'].endswith('-03.jpg'):
            from rio_holidays import render as holidays
            parts.append(holidays(lang))
        if page['image']['src'].endswith('-04.jpg'):
            parts.append(local_clocks(lang))
        if page['image']['src'].endswith('-06.jpg'):
            warning=chapter['sections'][0]['items'][0]['text'][lang]
            parts.append(f'<aside class="native-card house-ac-attention" role="note">{illustration("warning")}<p>{e(warning)}</p></aside>')
        navigation = ''
        if index == len(content['chapters']) - 1:
            navigation = f'<div class="native-actions"><nav class="site-pagination guide-pagination" aria-label="{LABELS[lang]["navigation"]}">{pagination(lang, page["previous"], None if page["image"]["src"].endswith("-15.jpg") else page["next"])}</nav></div>'
            if page['image']['src'].endswith('-15.jpg'):
                label = {'pt': 'Muito obrigado', 'en': 'Thank you very much', 'es': 'Gracias'}[lang]
                navigation=f'<div class="native-thanks signature-original" role="img" aria-label="{e(label)}">{signature_art(lang)}</div>'+navigation
        title_art = title_word_art(page['image']['src'])
        heading = f'<span class="native-title-text">{e(title)}</span>{title_art}'
        top = f'<div class="native-toolbar">{toolbar(lang, page["languages"])}</div><h1 class="native-title original-heading">{heading}</h1>' if index == 0 else ''
        if index==0 and page['image']['src'].endswith('-09.jpg'):
            top+=sea_conditions(lang)
        if index==0 and page['image']['src'].endswith('-05.jpg'):
            top+=f'<div class="native-wifi-access">{wifi_access(lang,page["image"]["src"])}</div>'
        if index==0 and page['image']['src'].endswith('-06.jpg'):
            pass
        subtitle = f'<h2 class="native-chapter-title">{e(chapter["title"][lang])}</h2>' if chapter.get('title') else ''
        chapter_content = ''.join(parts)
        if page['image']['src'].endswith('-04.jpg'):
            chapter_content = f'<div class="location-content">{chapter_content}</div>'
        chapters.append(f'<section class="native-chapter{ " activities-chapter" if page["image"]["src"].endswith("-09.jpg") else " checkin-chapter" if page["image"]["src"].endswith("-03.jpg") else "" }"><div class="native-visual"><div class="native-photo">{photograph(page, chapter, upgrades, photos)}</div></div><div class="native-panel">{top}{subtitle}{chapter_content}{navigation}</div></section>')
    clocks_script = '\n  <script src="/world-clocks.js?v=20261117-1" defer></script>\n  <script src="/airport-transfers.js?v=20261203-shared-route-consultation" defer></script>' if page['image']['src'].endswith('-04.jpg') else ''
    wifi_script = '\n  <script src="/wifi-copy.js?v=20261127-1" defer></script>' if page['image']['src'].endswith('-05.jpg') else ''
    exchange_script = '\n  <script src="/exchange-rates.js?v=20261119-entry-refresh-short-dash-20261201" defer></script>' if page['image']['src'].endswith('-10.jpg') else ''
    sun_script = '\n  <script src="/sun-times.js?v=20261123-1-short-dash-20261201" defer></script>' if page['image']['src'].endswith('-09.jpg') else ''
    sea_script = '\n  <script type="module" src="/sea-conditions.js?v=20261119-background-refresh-short-dash-20261201"></script>' if page['image']['src'].endswith(('-09.jpg','-14.jpg')) else ''
    native_style = '20261205-furniture-rule' if page['image']['src'].endswith('-09.jpg') else '20261123-information-reframe' if page['image']['src'].endswith(('-10.jpg','-14.jpg')) else '20261119-theme'
    if page['image']['src'].endswith('-06.jpg'):
        native_style = '20261205-furniture-rule'
    if page['image']['src'].endswith('-11.jpg'):
        native_style = '20261205-furniture-rule'
    if page['image']['src'].endswith('-04.jpg'):
        native_style = '20261205-furniture-rule'
    if page['image']['src'].endswith('-14.jpg'):
        native_style = '20261205-furniture-rule'
    if page['image']['src'].endswith('-15.jpg'):
        native_style = '20261205-furniture-rule'
    if page['image']['src'].endswith(('-10.jpg','-14.jpg','-09.jpg','-04.jpg')): native_style += '-captions-9px-20261130'
    native_style += '-desktop-reference-20261126'
    if page['image']['src'].endswith('-04.jpg'):
        native_style += '-compact-clocks-20261126'
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"/>
  <script src="/desktop-fit.js?v=20261208-tablet-home-flow"></script>
  <title>{e(page_title(lang,title))}</title>
  <meta name="description" content="{e(page['description'])}"/>
  <link rel="stylesheet" href="/site-shell.css?v=20261210-clean-photos"/>
  <link rel="stylesheet" href="/native-guide.css?v=20261215-pharmacy"/>
  <link rel="stylesheet" href="/guide-titles.css?v=20261203-tablet-portrait-flow"/>
  <script src="/site.js?v=347f1f16e48b" defer></script>{wifi_script}{clocks_script}{exchange_script}{sea_script}{sun_script}
<link rel="stylesheet" href="/theme.css?v=20261215-light-opening"/>
<script src="/theme.js?v=20261215-light-opening"></script>
<script src="/airbnb-rating.js?v=20261119-entry-refresh" defer></script>
<link rel="stylesheet" href="/icon-frames.css?v=20261203-tablet-portrait-flow"/>
<link rel="stylesheet" href="/desktop-layout.css?v=20261127-screen-fill"/>
<link rel="stylesheet" href="/responsive-layout.css?v=6375b172bf0a"/>
</head>
<body class="site-page native-guide">
  <div class="site-frame"><main class="site-reading" aria-label="{LABELS[lang]['reading']}">{''.join(chapters)}</main></div>
  {whatsapp(lang,page['path'])}
  {dialogs(lang)}
</body>
</html>
'''
