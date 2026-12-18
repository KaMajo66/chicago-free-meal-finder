"""Public-source change detection. Only review.json is written."""
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.request import Request, urlopen

def read(name):
    return json.loads(Path(name).read_text())

meals = read('meals.json')
excluded = read('exclusions.json')
county = next(x['source'] for x in meals if x['id']=='united')
cassidy = next(x['extra'] for x in meals if x['id']=='ubc')
church = 'https://www.uptownbaptistchurch.com/inchicago'

def key(s):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFKD',s.lower()))

def street(s):
    s = re.split(r',|\b60\d{3}\b',s.lower())[0]
    s = re.sub(r'\b(north|south|east|west)\b',lambda m:m[0][0],s)
    return key(re.sub(r'\b(street|st|avenue|ave|road|rd|drive|dr|boulevard|blvd|parkway|pkwy|place|pl)\.?\s*$','',s))

def digest(s):
    return sha256(s.encode()).hexdigest()

class Page(HTMLParser):
    def __init__(self,html):
        super().__init__()
        self.lines,self.rows,self.skip=[],[],0
        self.row,self.cell=None,None
        self.feed(html)
        self.text=' '.join(self.lines)
    def handle_starttag(self,t,attrs):
        if t in ('script','style','noscript','svg'): self.skip+=1
        if t=='tr': self.row=[]
        if t in ('th','td'): self.cell=[]
    def handle_endtag(self,t):
        if t in ('script','style','noscript','svg'): self.skip=max(0,self.skip-1)
        if t in ('th','td') and self.row is not None:
            self.row.append(' '.join(self.cell or []))
            self.cell=None
        if t=='tr' and self.row:
            self.rows.append(self.row)
            self.row=None
    def handle_data(self,s):
        s=' '.join(s.split())
        if self.skip or not s: return
        self.lines.append(s)
        if self.cell is not None: self.cell.append(s)

evanston=next(r['source'] for r in meals if r['id']=='ev-paul')
# Interfaith Action lists recurring meals in a Sunday-first calendar.
sites={'Second Baptist':'1717 Benson Ave','Ebenezer AME':'1109 Emerson St',
       'First Congregational':'1417 Hinman Ave','First Presbyterian':'1427 Chicago Ave',
       'Hemenway United Methodist':'933 Chicago Ave','First United Methodist':'516 Church St'}

def candidates(url,page):
    if url==evanston:
        rows=[r for r in page.rows if len(r)==8 and key(r[0]) in ('lunch','dinner')]
        if len(rows)<2 or not any(len(r)==8 and key(r[1])=='sunday' for r in page.rows):
            raise ValueError('Evanston calendar unavailable')
        for name,addr in sites.items():
            windows=[]
            for r in rows:
                for day,cell in zip('Sun Mon Tue Wed Thu Fri Sat'.split(),r[1:]):
                    match=re.search(re.escape(name)+r'\s*([0-9: .–—-]+(?:[ap]\.?m\.?)(?:\s*[-–—]\s*[0-9: ]+[ap]\.?m\.?)?)',cell,re.I)
                    if match: windows.append(day+' '+match[1])
            if windows: yield name,addr+', Evanston, IL','', ' / '.join(windows)
        return
    if url==county:
        if not any(len(r)>=9 and r[2].lower()=='chicago' for r in page.rows):
            raise ValueError('County table unavailable')
        for r in page.rows:
            if len(r)>=9 and r[2].lower()=='evanston' and (not r[4] or r[4].startswith('602')):
                yield r[0],r[1]+', Evanston, IL',r[5], ' '.join(r[7:9])
            if len(r)>=9 and r[2].lower()=='chicago':
                if r[4] and not r[4].startswith(('606','60707','60827')): continue
                if key(r[0])=='ststanislauskoska' and street(r[1])=='1351wevergreen': continue
                yield r[0],r[1],r[5], ' '.join(r[7:9])
    elif url==cassidy:
        if 'Community Meal' not in page.text: raise ValueError('Meal section unavailable')
        for i,line in enumerate(page.lines):
            if not re.search(r'community meal|soup kitchen',line,re.I): continue
            following=' '.join(page.lines[i+1:i+6])
            m=re.match(r'(\d{2,5} [^,]{3,65}),? Chicago\b',following,re.I)
            if m: yield line,m[1],'',following[len(m[0]):][:130]

def discover(pages):
    found={}
    for url,p in pages.items():
        for name,address,phone,hours in candidates(url,p):
            ev='Evanston, IL' in address
            k=street(address)
            if not re.match(r'^\d+(?:-\d+)?\s',address) or not k: continue
            if re.search('pantry|grocery',name,re.I) and not re.search('meal|soup kitchen',name,re.I): continue
            if any(('Evanston, IL' in r['address'])==ev and (k==street(r['address']) or key(name)==key(r['name'])) for r in meals+excluded): continue
            if ev: k='ev-'+k
            number=re.sub(r'\D','',phone)[-10:]
            if len(number)==10 and any(number==re.sub(r'\D','',r['phone'])[-10:] for r in meals): continue
            found.setdefault(k,dict(id=digest(k)[:16],name=name,address=address if ev else address+', Chicago, IL',
                phone=phone,hours=hours,source=url,status='Verify free prepared meals, eligibility and hours'))
    return found

def download(url):
    request=Request(url,headers={'User-Agent':'ChicagoMealDirectory/2.0 (+https://github.com/KaMajo66/chicago-free-meal-finder)'})
    with urlopen(request,timeout=15) as res:
        if res.headers.get_content_type()!='text/html': raise ValueError('Not HTML')
        body=res.read(6000001)
        if len(body)>6000000: raise ValueError('Page too large')
        p=Page(body.decode(res.headers.get_content_charset() or 'utf-8','replace'))
        if len(p.text)<120 or re.search('verify you are human|just a moment\\.\\.\\.|captcha challenge',p.text,re.I):
            raise ValueError('Page unavailable')
        return p

def run(weekly,fetch=download):
    previous=read('review.json') if Path('review.json').exists() else {}
    now=datetime.now(timezone.utc).isoformat(timespec='minutes')
    state=previous.get('sources',{})
    urls={church:['ubc']}
    for r in meals:
        for u in (r['source'],r.get('extra')):
            if u and u.startswith('https://'): urls.setdefault(u,[]).append(r['id'])
        if r['id'] in ('harvest','kostka','ravens','care-lp','thomas'):
            urls.setdefault(county,[]).append(r['id'])
    state={u:v for u,v in state.items() if u in urls}
    leads=previous.get('leads',{})
    for url,ids in urls.items():
        item=state.setdefault(url,{})
        item.update(attempt=now,programs=ids)
        try:
            p=fetch(url)
            if url in (county,cassidy,evanston):
                list(candidates(url,p))
                if weekly:
                    fresh=discover({url:p})
                    leads={k:v for k,v in leads.items() if v['source']!=url}
                    leads.update(fresh)
            if url==county:
                text=' '.join(' '.join(r) for r in p.rows if len(r)>=9 and r[2].lower() in ('chicago','evanston'))
            elif url==evanston:
                text=' '.join(' '.join(r) for r in p.rows if len(r)==8 and key(r[0]) in ('lunch','dinner'))
            else:
                text=' '.join(x for x in p.lines if re.search(
                    r'meal|soup|serving|clos|cancel|holiday|breakfast|lunch|supper|dinner|\d[:.]\d\d|\d\s*[ap]\.?m|\d{3}[-.) ]|\b(mon|tues|wed|thurs|fri|sat|sun)day',x,re.I))
            if len(text)<12: raise ValueError('Insufficient meal information')
            fingerprint=digest(text)
            snippets=re.findall(r'.{0,28}\b(?:\d{1,2}(?::\d{2})?\s*[ap]\.?m|\d{1,2}:\d{2}|closed|cancelled|holiday)\b.{0,32}',text,re.I)[:80]
            if item.get('hash') and item['hash']!=fingerprint:
                item['changed']=now
                prior=item.get('snippets',[])
                item['before']=' · '.join(x for x in prior if x not in snippets)[:320]
                item['after']=' · '.join(x for x in snippets if x not in prior)[:320]
            item['snippets']=snippets
            item.update(hash=fingerprint,success=now,error=None)
        except Exception as exc:
            item['error']=str(exc)[:140]
    return dict(checked=now,discoveryAttempt=now if weekly else previous.get('discoveryAttempt'),
                sources=state,leads=leads)

if __name__=='__main__':
    report=run('--discover' in sys.argv)
    Path('review.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    failed=sum(bool(x['error']) for x in report['sources'].values())
    print(len(report['sources']),'sources,',failed,'unavailable,',len(report['leads']),'leads')
    if failed: print('::warning::Some sources unavailable. See review.json.')

