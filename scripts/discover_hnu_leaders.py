"""Extract only named school leaders in the official HNU role tables."""
import argparse,json,re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit
BASE='https://www.hnu.edu.cn/hdgk/xrld.htm'
ROLES={'党委书记','党委副书记','纪委书记','党委常委','校长','副校长','校长助理'}
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.row=None;self.cell=-1;self.anchor=None;self.bold=False;self.rows={}
    def handle_starttag(self,tag,attrs):
        if tag=='tr':self.row={'role':'','links':[]};self.cell=-1
        if self.row is None:return
        if tag=='td':self.cell+=1
        if tag=='strong' and self.cell==0:self.bold=True
        if tag=='a' and self.cell==1:self.anchor=[dict(attrs).get('href',''),'']
    def handle_data(self,d):
        if self.row and self.bold:self.row['role']+=d
        if self.anchor:self.anchor[1]+=d
    def handle_endtag(self,tag):
        if tag=='strong':self.bold=False
        if tag=='a' and self.anchor and self.row:
            self.row['links'].append(self.anchor);self.anchor=None
        if tag=='tr' and self.row:
            role=''.join(self.row['role'].split())
            if role in ROLES:
                for href,name in self.row['links']:
                    name=''.join(name.split());u=urlsplit(urljoin(BASE,href))
                    if not re.fullmatch(r'[\u4e00-\u9fff]{2,5}',name) or u.scheme!='https' or u.netloc!='www.hnu.edu.cn' or not re.fullmatch(r'/info/1038/\d+\.htm',u.path) or u.query or u.fragment:continue
                    x=self.rows.setdefault(name,dict(name=name,school_id='hnu',status='candidate_only',roster_source=BASE,roles=[],profile_urls=[]))
                    if role not in x['roles']:x['roles'].append(role)
                    if u.geturl() not in x['profile_urls']:x['profile_urls'].append(u.geturl())
            self.row=None;self.cell=-1;self.bold=False;self.anchor=None
def parse(html):
    p=Parser();p.feed(html)
    if not p.rows:raise ValueError('No qualifying roster candidates')
    return list(p.rows.values())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--html',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();r=parse(a.html.read_text(encoding='utf-8-sig'));a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(len(r))
