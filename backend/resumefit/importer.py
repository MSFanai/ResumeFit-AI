import re
from . import matching
HEADS={'profile':'summary','professional summary':'summary','summary':'summary','skills':'Skill','technical skills':'Skill','projects':'Project','education':'Education','experience':'Experience','work experience':'Experience','certifications':'Certification','badges':'Badge','achievements':'Achievement'}
def extract(text):
    p={}; rows=[]; groups={}; mode=None; header=[]
    for line in text.splitlines():
        line=line.strip(); h=line.strip(':').casefold()
        if h in HEADS: mode=HEADS[h]; groups.setdefault(mode,[])
        elif mode: groups[mode].append(line)
        elif line: header.append(line)
    if header: p['name']=header[0]
    email=re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',text); phone=re.search(r'(?<!\d)(?:\+\d{1,3}[ -]?)?\d{10}(?!\d)', ' '.join(header))
    if email:p['email']=email.group()
    if phone:p['phone']=phone.group()
    if len(header)>1 and '|' in header[1]:p['location']=header[1].split('|')[0].strip()
    if len(header)>2:p['headline']=header[2]
    if 'summary' in groups:p['summary']=' '.join(x for x in groups.pop('summary') if x)
    for kind,lines in groups.items():
        chunks=[]; current=[]; bullet=False
        for line in lines+['']:
            if not line:
                if current:chunks.append(current);current=[];bullet=False
                continue
            marked=bool(re.match(r'^[-•*]\s*',line))
            if kind in ('Skill','Certification','Badge','Achievement') and marked and current:chunks.append(current);current=[]
            if kind in ('Project','Experience') and not marked and bullet and current and not current[-1].endswith(('.', ';')): pass
            current.append(line);bullet=bullet or marked
        for ch in chunks:
            if kind in ('Skill','Certification','Badge','Achievement'):title=' '.join(ch).lstrip('•-* ');details=''
            else:
                first=next((i for i,x in enumerate(ch) if x.startswith(('•','-','*'))),1 if kind=='Education' else len(ch)); title=' '.join(ch[:first]); details='\n'.join(ch[first:])
            if title:rows.append(dict(kind=kind,title=title,details=details,skills=', '.join(matching.extract(' '.join(ch))),status='Planned',evidence='\n'.join(ch),meta={}))
    return p,rows


def normalized_title(title):
    import unicodedata
    return ' '.join(re.findall(r'[\w+#.]+',unicodedata.normalize('NFKC',title).casefold()))


def similar_titles(item,existing):
    from difflib import SequenceMatcher
    key=normalized_title(item['title'])
    return [r['title'] for r in existing if r['kind']==item['kind'] and key!=normalized_title(r['title']) and SequenceMatcher(None,key,normalized_title(r['title'])).ratio()>=.88]
