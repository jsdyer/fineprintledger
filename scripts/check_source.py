"""Compare the published case index with the last editorially reviewed edition."""
from datetime import date, datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = 'https://competition-bureau.canada.ca/en/deceptive-marketing-practices/cases-and-outcomes'
HEADERS = ['Date', 'Product/Service', 'Company/Individual', 'Issue', 'Status/Outcome', 'Hidden Search Terms']


class IndexTable(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.rows = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'table' and 'wb-tables' in attrs.get('class', '').split():
            self.active = True
        if not self.active:
            return
        if tag == 'tr':
            self.row = []
        elif tag in ('td', 'th'):
            self.cell = {'text': [], 'links': []}
        elif self.cell is not None:
            if tag in ('br', 'p', 'li'):
                self.cell['text'].append(' ')
            if tag == 'a' and attrs.get('href'):
                url = urljoin(SOURCE, attrs['href'])
                if urlsplit(url).scheme in ('https', 'http'):
                    self.cell['links'].append(url)

    def handle_data(self, data):
        if self.cell is not None:
            self.cell['text'].append(data)

    def handle_endtag(self, tag):
        if not self.active:
            return
        if tag in ('td', 'th') and self.cell is not None:
            self.cell['text'] = ' '.join(''.join(self.cell['text']).split())
            self.row.append(self.cell)
            self.cell = None
        elif tag == 'tr' and self.row:
            self.rows.append(self.row)
            self.row = None
        elif tag == 'table':
            self.active = False


def extract(html):
    parser = IndexTable()
    parser.feed(html)
    if not parser.rows or [c['text'] for c in parser.rows[0]] != HEADERS:
        raise ValueError('Case index columns changed')
    result = []
    for cells in parser.rows[1:]:
        if len(cells) != len(HEADERS):
            raise ValueError('Incomplete case record')
        day = re.search(r'\d{4}-\d{2}-\d{2}', cells[0]['text'])
        label, product = cells[2]['text'], cells[1]['text']
        if not day or not label or not product:
            raise ValueError('Missing case date, subject or product')
        day = date.fromisoformat(day[0]).isoformat()
        links = list(dict.fromkeys(cells[2]['links']+cells[3]['links']+cells[4]['links']))
        # Hash all visible columns and their document links. Hidden search keywords change independently.
        signature = sha256(json.dumps(cells[:5], ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        result.append({'name':label,'product':product,'date':day,'links':links,'signature':signature})
    if not result:
        raise ValueError('Case index is empty')
    return sorted(result,key=lambda r:(r['date'],r['name']),reverse=True)


def fetch():
    req = Request(SOURCE, headers={'User-Agent':'CoolCode Fine Print Ledger public source review'})
    with urlopen(req, timeout=40) as response:
        raw = response.read(4_000_001)
    if len(raw)>4_000_000:
        raise ValueError('Source index exceeds expected size')
    return extract(raw.decode('utf-8'))


def verify(rows, approved):
    if rows != approved:
        previous={r['signature'] for r in approved}
        changed=[r['name'] for r in rows if r['signature'] not in previous]
        raise ValueError(f'Editorial review needed. Received {len(rows)} rows, previously {len(approved)}. Changed or new: {changed}')


if __name__ == '__main__':
    data = ROOT/'web/data'
    rows = fetch()
    verify(rows,json.loads((data/'index.json').read_text()))
    status=json.loads((data/'status.json').read_text())
    status['checked_at'] = datetime.now(timezone.utc).isoformat(timespec='seconds')
    (data/'status.json').write_text(json.dumps(status,indent=2)+'\n')
