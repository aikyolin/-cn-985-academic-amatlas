"""Extract candidate-only academician links from CQU's saved public roster."""
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
from pathlib import Path
import argparse,json,re
BASE='https://www.cqu.edu.cn/jyjx/szdw/ysfc.htm'
class Roster(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.anchor=None;self.heading=False;self.rows={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='a':
            u=urlsplit(urljoin(BASE,a.get('href','')))
            if 'inner' in a.get('class','').split() and u.scheme=='https' and u.netloc=='www.cqu.edu.cn' and re.fullmatch(r'/info/1231/\d+\.htm',u.path) and not u.query and not u.fragment:
                self.anchor=(u.geturl(),[])
        if self.anchor and tag=='h4' and 'tit' in a.get('class','').split():self.heading=True
    def handle_data(self,d):
        if self.heading and self.anchor:self.anchor[1].append(d)
    def handle_endtag(self,tag):
        if tag=='h4':self.heading=False
        if tag=='a' and self.anchor:
            u,parts=self.anchor;self.anchor=None;self.heading=False
            name=''.join(''.join(parts).split())
            if re.fullmatch('[\u4e00-\u9fff]{2,5}',name):
                self.rows[(name,u)]={'name':name,'school_id':'cqu','profile_url':u,'roster_source':BASE,'status':'candidate_only'}
def parse(html):
    p=Roster();p.feed(html)
    if not p.rows:raise ValueError('No roster candidates')
    return list(p.rows.values())
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--html',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    rows=parse(a.html.read_text(encoding='utf-8-sig'));a.output.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n');print(len(rows))
if __name__=='__main__':main()
