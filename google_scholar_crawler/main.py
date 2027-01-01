"""Read only the public profile. Refuse login pages, incomplete HTML and mismatched IDs."""
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen, Request
import json, re, sys

PROFILE = 'Kw0YJL8AAAAJ'
URL = f'https://scholar.google.com/citations?user={PROFILE}&hl=en'
IDS = {'Tyk-4Ss8FVUC', 'zYLM7Y9cAGgC', 'UeHWp8X0CEIC', '2osOgNQ5qMEC',
       'W7OEmFMy1HYC', 'd1gkVwhDpl0C', 'WF5omc3nYNoC'}


def parse(page):
    totals = re.findall(r'class="gsc_rsb_std">([0-9,]+)</td>', page)
    if len(totals) < 6 or not re.search('id="gsc_prf_in"[^>]*>Zhuohang Li<', page):
        raise ValueError('Scholar profile unavailable or not recognized')
    papers = {}
    for row in re.findall(r'<tr class="gsc_a_tr".*?</tr>', page, flags=re.S):
        pid = re.search(r'citation_for_view=' + PROFILE + r'(?::|%3A)([\w-]+)', row)
        count = re.search(r'class="gsc_a_ac[^"]*">([\d,]*)</a>', row)
        if pid and count:
            papers[pid[1]] = int(count[1].replace(',', '') or '0')
    total, h = [int(totals[i].replace(',', '')) for i in (0, 2)]
    if not IDS.issubset(papers) or not 0 < h <= total or max(papers.values()) > total:
        raise ValueError('Incomplete Scholar response. Keeping last published snapshot.')
    return dict(profile=PROFILE, citedby=total, hindex=h, papers=papers,
                updated=datetime.now(timezone.utc).date().isoformat())


def stamp(source, target, data):
    """Replace the dedicated Scholar text stream without rasterizing the CV."""
    from pypdf import PdfWriter
    from pypdf.generic import NameObject as N, DictionaryObject, DecodedStreamObject
    doc = PdfWriter(clone_from=source)
    label = f"{data['citedby']} citations | h-index {data['hindex']} | {data['updated']}"
    for page in doc.pages[:1]:
        ref, = [a.get_object() for a in page['/Annots']
                if PROFILE in a.get_object().get('/A', {}).get('/URI', '')]
        x = float(ref['/Rect'][2]) + 4
        y = float(ref['/Rect'][1]) + 3.8
        fonts = page['/Resources']['/Font']
        fonts[N('/FStats')] = DictionaryObject({N('/Type'):N('/Font'), N('/Subtype'):N('/Type1'),
                                                 N('/BaseFont'):N('/Times-Roman')})
        content = page.get_contents().get_data().split(b'% ScholarStats')[0]
        overlay = f'\n% ScholarStats\nq 0 g BT /FStats 9.8 Tf 1 0 0 1 {x:.2f} {y:.2f} Tm ({label}) Tj ET Q\n'
        stream = DecodedStreamObject()
        stream.set_data(content.rstrip() + overlay.encode('ascii'))
        page.replace_contents(stream.flate_encode())
    doc.write(target)


if __name__ == '__main__':
    if len(sys.argv) == 2:
        page = Path(sys.argv[1]).read_text(encoding='utf-8',errors='replace')
    else:
        with urlopen(Request(URL, headers={'Accept-Language':'en'}), timeout=30) as response:
            page = response.read().decode('utf-8', 'replace')
    data = parse(page)
    snapshot = Path('_data/scholar.json')
    old = json.loads(snapshot.read_text())
    keys = ('profile','citedby','hindex','papers')
    if all(old[k] == data[k] for k in keys):
        print('No citation changes',data)
        sys.exit(0)
    if any(old[k] != data[k] for k in ('citedby','hindex')):
        from pypdf import PdfReader
        for lang in ('EN','ZH'):
            target = Path('assets') / f'Zhuohang-Li-{lang}.pdf'
            temp = target.with_suffix('.new.pdf')
            with PdfReader(target) as original:
                page_count = len(original.pages)
            stamp(target, temp, data)
            with PdfReader(temp) as check:
                assert len(check.pages) == page_count
                assert check.pages[0].extract_text().count(str(data['citedby'])+' citations') == 1
            temp.replace(target)
    snapshot.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(data)
