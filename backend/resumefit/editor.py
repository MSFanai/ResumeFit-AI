"""Safe prompt controls: change layout/selection only, never invent facts."""
import re
from .matching import eligible

def controls(prompt):
    low=prompt.lower(); result={}
    # Do not turn explicit negated commands into destructive selections.
    low=re.sub(r"\b(?:do not|don't|never)\s+(?:hide|omit|remove|exclude|drop|delete|shorten|move|reorder)\b[^,.;\n]*",'',low)
    for word,number in [('zero',0),('one',1),('two',2),('three',3),('four',4),('five',5),('six',6)]:
        low=re.sub(r'\b'+word+r'\b(?=\s+(?:projects?|certifications?|badges?))',str(number),low)
    if re.search(r'\b(one|1|single)[ -]page\b|\bcompact\b',low): result['template']='Compact ATS'
    if 'classic' in low: result['template']='Executive Classic'
    if 'navy' in low: result['template']='Professional Navy'
    if re.search(r'\b(shorten|short|concise)\b.*\bsummary\b|\bsummary\b.*\b(shorten|short|concise)\b',low): result['short_summary']=True
    m=re.search(r'\b([0-4])\s+projects?\b',low)
    if m: result['max_projects']=int(m.group(1))
    for label,key in [('certifications','max_certifications'),('badges','max_badges')]:
        m=re.search(r'\b([0-6])\s+'+label,low)
        if m: result[key]=int(m.group(1))
    for kind in ('Badge','Certification','Experience','Project'):
        if re.search(r'\b(?:hide|omit|remove|exclude|drop|without|no)\s+(?:(?:all|the|my)\s+)?'+kind.lower()+r's?\b',low): result.setdefault('hide',[]).append(kind)
    names=r'(?:technical skills|skills|projects|experience|education|certifications|badges)'
    canon=lambda v: 'SKILLS' if v=='technical skills' else v.upper()
    for m in re.finditer(r'\b(?:put|move|place|show)\s+(?:the\s+)?('+names+r')\s+(?:section\s+)?(before|after)\s+(?:the\s+)?('+names+r')\b',low):
        if m[1]!=m[3]: result.setdefault('section_moves',[]).append([canon(m[1]),m[2],canon(m[3])])
    for m in re.finditer(r'\b(?:put|move|place|show)\s+(?:the\s+)?('+names+r')\s+(?:section\s+)?first\b',low):
        result.setdefault('section_moves',[]).append([canon(m[1]),'first',''])
    return result


def reorder(text,settings):
    """Explicit section moves preserve the header, profile and every line verbatim."""
    from .resume import HEADINGS
    lines=text.splitlines(); header=[]; parts=[]
    for line in lines:
        if line in HEADINGS: parts.append([line,[]])
        elif parts: parts[-1][1].append(line)
        else: header.append(line)
    def key(part): return 'SKILLS' if part[0]=='TECHNICAL SKILLS' else part[0]
    for name,action,target in settings.get('section_moves',[]):
        keys=[key(p) for p in parts]
        if name not in keys or (action!='first' and (target not in keys or name==target)): continue
        item=parts.pop(keys.index(name)); keys=[key(p) for p in parts]
        idx=next((i for i,k in enumerate(keys) if k not in ('PROFILE','PROFESSIONAL SUMMARY')),len(keys)) if action=='first' else keys.index(target)+(action=='after')
        parts.insert(idx,item)
    if not settings.get('section_moves'): return text
    sections=['\n'.join([heading,*body]).strip('\n') for heading,body in parts]
    return '\n\n'.join(['\n'.join(header).rstrip('\n'),*sections]).strip('\n')


def apply(profile,rows,settings):
    p=dict(profile); rows=[r for r in rows if eligible(r) and r['kind'] not in settings.get('hide',[])]
    if settings.get('short_summary'):
        # Preserve complete original sentence, no generated claims.
        p['summary']=re.split(r'(?<=[.!?])\s+',p.get('summary',''))[0]
    for kind,key in [('Project','max_projects'),('Certification','max_certifications'),('Badge','max_badges')]:
        if key in settings:
            keep=[r['id'] for r in rows if r['kind']==kind][:settings[key]]
            rows=[r for r in rows if r['kind']!=kind or r['id'] in keep]
    return p,rows

def evidence_lines(text):
    from .resume import blocks
    return [(i,kind,val) for i,(kind,val) in enumerate(blocks(text)) if kind in ('body','bullet','title')]

def select_evidence(text,ids):
    """Exact original wording only; arbitrary model text never enters output."""
    return '\n'.join(value for i,kind,value in evidence_lines(text) if i in set(ids))
