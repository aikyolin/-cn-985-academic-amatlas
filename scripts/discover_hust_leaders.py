"""Discover public HUST leadership roster candidates, including unlinked names."""
import argparse
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin,urlsplit
BASE='https://hust.edu.cn/xxgk/xrld.htm'
class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth=0;self.mode='';self.role='';self.anchor=None;self.rows={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='div':
            if self.depth:self.depth+=1
            elif 'ldlist' in a.get('class','').split():self.depth=1
            if self.depth and 'tit' in a.get('class','').split():self.role='';self.mode='role'
            elif self.depth and 'names' in a.get('class','').split():self.mode='names'
        if self.depth and self.mode=='names' and tag=='a':
            u=urlsplit(urljoin(BASE,a.get('href','')))
            url=u.geturl() if u.scheme=='https' and u.netloc=='hust.edu.cn' and re.fullmatch(r'/info/1005/\d+\.htm',u.path) and not u.query and not u.fragment else None
            self.anchor=(url,[])
        if self.mode=='role' and tag=='br':self.role+='、'
    def handle_data(self,d):
        if self.mode=='role':self.role+=d
        if self.anchor:self.anchor[1].append(d)
    def handle_endtag(self,tag):
        if tag=='a' and self.anchor:
            url,parts=self.anchor;self.anchor=None
            name=''.join(''.join(parts).split())
            role=''.join(self.role.split())
            if re.fullmatch(r'[\u4e00-\u9fff]{2,5}',name) and re.fullmatch(r'[\u4e00-\u9fff、]{2,70}',role):
                r=self.rows.setdefault(name,{'name':name,'school_id':'hust','status':'candidate_only','roster_source':BASE,'roles':[],'profile_urls':[]})
                if role not in r['roles']:r['roles'].append(role)
                if url and url not in r['profile_urls']:r['profile_urls'].append(url)
        if tag=='div' and self.depth:
            self.depth-=1
            if self.depth<=1:self.mode=''
def parse(html):
    p=Parser();p.feed(html)
    if not p.rows:raise ValueError('No roster candidates')
    return list(p.rows.values())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--html',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();r=parse(a.html.read_text(encoding='utf-8-sig'));a.output.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n');print(len(r))
