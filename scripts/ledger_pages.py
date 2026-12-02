"""Render checked public records as accessible HTML with optional browser-side filters."""
from html import escape
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ORIGIN = 'https://coolcode.ca/fineprintledger/'
SOURCE = 'https://competition-bureau.canada.ca/en/deceptive-marketing-practices/cases-and-outcomes'
COURT = 'https://www.scc-csc.ca/cases-dossiers/search-recherche/42267/'


def load_records(data):
    index = json.loads((data/'index.json').read_text())
    reviews = json.loads((data/'reviews.json').read_text())
    if len(index) != len(reviews) or {r['signature'] for r in index} != set(reviews):
        raise ValueError('Source index and checked reviews differ')
    records = []
    for row in index:
        review = reviews[row['signature']]
        if row['name'] != review['name'] or not row['links']:
            raise ValueError('Case review or source missing')
        records.append({**row, **review})
    return records


def render_card(r):
    name, product, date, stage, topic, summary = (escape(r[k]) for k in ('name','product','date','stage','practice','summary'))
    primary = escape(r['links'][0],quote=True)
    return f'''<article class="case" data-case data-stage="{stage}" data-practice="{topic}" data-year="{date[:4]}">
    <div class="case-meta"><time datetime="{date}">{date}</time><span>{stage}</span></div>
    <h3><a href="{primary}">{name}</a></h3><p>{summary}</p>
    <div class="details">{product} · {topic}</div></article>'''


def options(records, key):
    return ''.join(f'<option>{escape(v)}</option>' for v in sorted({r[key] for r in records}))


def fill_index(html, records, status):
    return (html.replace('<!-- ledger-records -->','\n'.join(map(render_card,records)))
            .replace('<!-- stages -->',options(records,'stage')).replace('<!-- practices -->',options(records,'practice'))
            .replace('<!-- years -->',''.join(f'<option>{y}</option>' for y in sorted({r['date'][:4] for r in records},reverse=True)))
            .replace('<!-- count -->',str(len(records))).replace('<!-- reviewed -->',escape(status['reviewed_on'])))


def static_page(stage, path, title, desc, content):
    prefix='../'*len(path.strip('/').split('/'))
    folder=stage/path
    folder.mkdir(parents=True,exist_ok=True)
    url=ORIGIN+path
    (folder/'index.html').write_text(f'''<!doctype html><html lang="en-CA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Fine Print Ledger</title><meta name="description" content="{escape(desc,quote=True)}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(desc,quote=True)}"><meta property="og:url" content="{url}"><link rel="stylesheet" href="{prefix}style.css"></head>
<body><a href="#main" class="skip">Skip to record</a><header><a href="/">CoolCode.ca</a><a href="{prefix}">Fine Print Ledger</a></header><main id="main" class="story"><h1>{escape(title)}</h1><p class="lede">{escape(desc)}</p>{content}
<footer><a href="{prefix}">Search the case index</a><a href="{SOURCE}">Competition Bureau case index</a></footer></main></body></html>''')


def worked_pages(stage, records):
    paths=['cases/','cases/cineplex-online-booking/','cases/ticket-fees/']
    static_page(stage,paths[0],'Consumer pricing case guides','Follow public documents through a case or compare the outcomes for several ticket sellers.',
                '<ul><li><a href="cineplex-online-booking/">Cineplex booking fees from the initial application to the request for leave</a></li><li><a href="ticket-fees/">Compare the ticket pricing records for StubHub, Ticketmaster and TicketNetwork</a></li></ul>')
    cineplex=next(r for r in records if r['name']=='Cineplex')
    events=[
        ('2023-05-18','The Bureau files its case','The Bureau challenged the way Cineplex displayed ticket prices online. It alleged many buyers had to pay a $1.50 booking fee above the advertised price.','https://www.canada.ca/en/competition-bureau/news/2023/05/competition-bureau-sues-cineplex-for-allegedly-advertising-misleading-ticket-prices.html'),
        ('2024-09-23','The Tribunal finds drip pricing','The Tribunal found the pricing representations misleading and ordered an administrative monetary penalty of more than $38.9 million, plus legal costs.',cineplex['links'][1]),
        ('2026-01-21','The Federal Court of Appeal dismisses the appeal','The appellate decision upheld the Tribunal ruling. The Bureau published its statement on January 23, the date displayed in the case index.',cineplex['links'][0]),
        ('2026-03-23','Cineplex seeks leave to appeal','The Supreme Court of Canada docket records an application for leave under file 42267. This filing asks the Court for permission to hear an appeal.',COURT),
        ('2026-05-04','Cineplex files its reply','The docket records the applicant’s reply after the Commissioner filed a response on April 24. Consult the docket for subsequent proceedings.',COURT)]
    events_html=''.join(f'<li><time datetime="{d}">{d}</time><h2>{h}</h2><p>{s} <a href="{u}">Read the source</a>.</p></li>' for d,h,s,u in events)
    static_page(stage,paths[1],'What happened in the Cineplex online booking fee case?',
                'Follow five dated events from the Competition Bureau’s application to filings in Supreme Court of Canada file 42267.',
                f'<ol class="timeline">{events_html}</ol><p>Timeline reviewed December 2, 2026. The events establish the steps shown here. The court’s docket provides the record of any later disposition. <a href="{COURT}">Open file 42267</a>.</p>')
    cards=''.join(render_card(r) for r in records if r['name'] in {'Ticketmaster','StubHub','TicketNetwork'})
    static_page(stage,paths[2],'Three Canadian ticket pricing settlements',
                'Compare the Competition Bureau records for Ticketmaster, StubHub and TicketNetwork. Each entry links to the announcement for that seller.',
                '<p>These three sellers reached agreements over ticket advertising or fees. The Bureau pursued Cineplex through a contested proceeding. <a href="../cineplex-online-booking/">Follow the Cineplex case</a>.</p>'+cards)
    sm=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for p in ['',*paths]:
        ET.SubElement(ET.SubElement(sm,'url'),'loc').text=ORIGIN+p
    ET.ElementTree(sm).write(stage/'sitemap.xml',encoding='utf-8',xml_declaration=True)
