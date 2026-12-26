"""Extract candidates from the public USTC leadership directory table."""
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
BASE = 'https://ustc.edu.cn/xxgk/xrld.htm'
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.row = None
        self.cell = None
        self.rows = {}
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'tr':
            self.row = []
        if self.row is None:
            return
        if tag == 'td':
            self.cell = {'class': a.get('class',''), 'text': '', 'url': None}
        if tag == 'a' and self.cell is not None:
            self.cell['url'] = urljoin(BASE,a.get('href',''))
    def handle_data(self, data):
        if self.cell is not None:
            self.cell['text'] += data
    def handle_endtag(self, tag):
        if tag == 'td' and self.cell is not None and self.row is not None:
            self.row.append(self.cell); self.cell = None
        if tag == 'tr' and self.row is not None:
            cells = self.row; self.row = None
            if len(cells) != 3 or 'style3' not in cells[1]['class'].lower().split():
                return
            role = ''.join(cells[1]['text'].split())
            name = ''.join(cells[2]['text'].split())
            u = urlsplit(cells[2]['url'] or '')
            if (not re.fullmatch(r'[\u4e00-\u9fff]{2,5}',name) or
                not re.fullmatch(r'[\u4e00-\u9fff、]{2,70}',role) or
                u.scheme!='https' or u.netloc!='ustc.edu.cn' or
                not re.fullmatch(r'/info/1007/\d+\.htm',u.path) or u.query or u.fragment):
                return
            record = {'name':name,'role':role,'profile_url':u.geturl(),'roster_source':BASE,'status':'candidate_only'}
            if name in self.rows and self.rows[name] != record:
                raise ValueError('Conflicting directory rows; manual review required')
            self.rows[name]=record
def parse(html):
    p=Parser();p.feed(html)
    if not p.rows: raise ValueError('No valid roster candidates')
    return list(p.rows.values())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--html',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();records=parse(a.html.read_text(encoding='utf-8-sig'))
    a.output.write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    print(len(records))
