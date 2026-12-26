"""Extract candidates from Jilin University's official leadership list."""
import argparse,json,re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
BASE='https://www.jlu.edu.cn/xxgk/xrld.htm'
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.active=False;self.anchor=None;self.rows={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='ul' and {'list','fl'}<=set(a.get('class','').split()):self.active=True
        if self.active and tag=='a':self.anchor=[a.get('href',''),'']
    def handle_data(self,d):
        if self.anchor:self.anchor[1]+=d
    def handle_endtag(self,tag):
        if tag=='a' and self.anchor:
            href,raw=self.anchor;self.anchor=None
            u=urlsplit(urljoin(BASE,href))
            # Whitespace within names is allowed; the role starts with these titles.
            m=re.fullmatch(r'([\u4e00-\u9fff\s]{2,8}?)\s+(党委书记|校长|党委常委|党委副书记|副校长)([\u4e00-\u9fff、，]*)',raw.strip())
            if m and u.scheme=='https' and u.netloc=='www.jlu.edu.cn' and re.fullmatch(r'/info/1155/\d+\.htm',u.path) and not u.query and not u.fragment:
                name=''.join(m[1].split());role=m[2]+m[3]
                if not 2<=len(name)<=5:return
                if name in self.rows and self.rows[name]['role']!=role:raise ValueError('Conflicting roster role')
                self.rows[name]=dict(name=name,school_id='jlu',role=role,profile_url=u.geturl(),roster_source=BASE,status='candidate_only')
        if tag=='ul':self.active=False
def parse(html):
    p=Parser();p.feed(html)
    if not p.rows:raise ValueError('No candidates')
    return list(p.rows.values())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--html',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();r=parse(a.html.read_text(encoding='utf-8-sig'));a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(len(r))
