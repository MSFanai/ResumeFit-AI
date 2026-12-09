"""Explainable heuristics. No hiring probability or employer ATS claims."""
import re,itertools
from . import matching

def requirements(jd,extra=()):
    required=set(); preferred=set(); unspecified=set(); mode='unspecified'; education_list=False
    # Explicit inline headings such as "Required: Python; Preferred: Docker" are separate groups.
    jd=re.sub(r'(?i)(?<!\n)([;][ \t]*)(?=(?:required(?: skills| qualifications)?|preferred(?: skills| qualifications)?|nice to have|mandatory|optional)[ \t]*:)',r'\n',jd)
    for line in jd.splitlines():
        low=line.lower().strip().lstrip('-• ').strip()
        if not low: continue
        if re.match(r'^(?:about (?:us|the company)|company overview|our mission|benefits|what we offer|equal opportunity)\b',low):
            mode='ignore'; education_list=False; continue
        if re.search(r'\b(?:degree in|degree from|graduates? from|graduates? in|field of study)\b',low) and not re.search(r'\b(?:skills?|knowledge of|proficien|experience with|familiar)\b',low):
            education_list=True; continue
        if education_list:
            if re.fullmatch(r'(?:computer (?:science|engineering)|artificial intelligence|data science|information technology|machine learning|electronics(?: engineering)?|related (?:field|discipline)|(?:or )?a related field)[.,; ]*',low): continue
            education_list=False
        if re.match(r'^(?:preferred|nice to have|desirable|bonus|optional|good to have)\b',low): mode='preferred'
        elif re.match(r'^(?:required|requirements|must have|mandatory|minimum qualifications|essential|qualifications)\b',low): mode='required'
        elif re.match(r'^(?:responsibilities|duties|about the role|what you will do|technical skills|key skills|skills|job description|about the job)\b',low): mode='unspecified'
        if mode=='ignore' or re.match(r'^(?:company|employer|job title|role|position)\s*[:–-]',low): continue
        if re.search(r'\b(?:degree in|graduates? in|graduation in|graduated in|years? of experience)\b',low) and not re.search(r'\b(?:skills?|knowledge of|proficien|experience with|familiar)\b',low): continue
        if re.search(r'\b(?:not required|no experience required)\b',low): continue
        found=set(matching.extract(line,extra))
        local_mode='preferred' if re.search(r'\b(?:preferred|nice to have|desirable|a plus|optional)\b',low) else 'required' if re.search(r'\b(?:must have|mandatory|required)\b',low) else mode
        {'required':required,'preferred':preferred,'unspecified':unspecified}[local_mode].update(found)
    return {'required':sorted(required),'preferred':sorted(preferred-required),'unspecified':sorted(unspecified-required-preferred)}


def known_skills(rows):
    extra=[s.strip() for r in rows for s in r['skills'].split(',') if s.strip()]
    return {s.casefold() for r in rows for s in matching.evidence_skills(r,extra)}

def alternatives(jd,groups):
    """Recognize explicit A or B alternatives within one requirement group."""
    out={k:[] for k in groups}
    for group,terms in groups.items():
        for line in jd.splitlines():
            for left,right in itertools.combinations(terms,2):
                names=lambda t: '(?:'+ '|'.join(re.escape(x) for x in [t,*matching.ALIASES.get(t,[])])+')'
                a,b=names(left),names(right)
                if re.search(r'(?<!\w)(?:'+a+r'\s+or\s+'+b+'|'+b+r'\s+or\s+'+a+r')(?!\w)',line,re.I):
                    pair={left,right}; overlapping=[x for x in out[group] if set(x)&pair]
                    for x in overlapping: pair.update(x); out[group].remove(x)
                    out[group].append(sorted(pair))
    return out

def units(groups,alts=None):
    alts=alts or {}
    for group,terms in groups.items():
        options=alts.get(group,[]); used={s for opt in options for s in opt}
        yield group, [[s] for s in terms if s not in used]+options

def coverage(groups,known,alts=None):
    weights={'required':3,'preferred':1,'unspecified':2}; total=0; got=0
    for group,opts in units(groups,alts):
        total+=weights[group]*len(opts); got+=weights[group]*sum(any(s.casefold() in known for s in opt) for opt in opts)
    return round(100*got/total) if total else None

def per_group(groups,known,alts=None):
    return {k:round(100*sum(any(s.casefold() in known for s in opt) for opt in opts)/len(opts)) if opts else None for k,opts in units(groups,alts)}

def gaps(groups,known,alts=None):
    return [' or '.join(opt) for _,opts in units(groups,alts) for opt in opts if not any(s.casefold() in known for s in opt)]

def display_groups(groups,alts=None):
    return {k:[' or '.join(opt) for opt in opts] for k,opts in units(groups,alts)}

def optimize(ranked,groups,n=3,alts=None):
    pool=[r for r in ranked if r['kind']=='Project' and r['eligible'] and (r.get('matched_terms') or r['relevance']>=8)]
    # Bounded exact search among 18 strongest candidates; avoids combinatorial explosion.
    pool=pool[:18]; n=min(n,len(pool))
    if not n: return []
    terms={s.casefold():w for group,w in [('required',3),('preferred',1),('unspecified',2)] for s in groups[group]}
    def covered(r): return {s.casefold() for s in matching.extract(matching.affirmative_text(matching.document(r)),[t for vals in groups.values() for t in vals]) if s.casefold() in terms}
    def objective(combo):
        union=set().union(*(covered(r) for r in combo)); cov=(coverage(groups,union,alts) or 0)/100
        return .70*cov+.30*sum(r['relevance'] for r in combo)/(100*len(combo))
    return list(max(itertools.combinations(pool,n),key=objective))

def eligibility(jd,profile,rows):
    """Only explicit narrow requirements are classified; everything else needs review."""
    checks=[]; years=set()
    for r in rows:
        if r['kind']=='Education' and r['status']=='Completed':
            explicit=str(r.get('meta',{}).get('graduation_year',''))
            years.update(re.findall(r'\b20\d{2}\b',explicit) or re.findall(r'\b20\d{2}\b',r['details'])[-1:])
    for line in jd.splitlines():
        if re.search(r'\b(batch|graduation year|graduating|graduates? of|graduated in|pass.?out|graduates?)\b',line,re.I):
            expected=set(re.findall(r'\b20\d{2}\b',line))
            if expected:
                uncertain=bool(re.search(r'\b(before|after|since|onward|between|to|or later|or earlier|preferred)\b',line,re.I)) or bool(re.search(r'20\d{2}\s*[-–]\s*20\d{2}',line))
                state='Review' if uncertain or not years else ('Match' if expected & years else 'Review mismatch')
                checks.append({'requirement':line.strip(),'status':state,'evidence':', '.join(sorted(years)) or 'No saved graduation year'})
        if re.search(r'\b(degree|b\.?tech|bachelor|master|computer engineering|computer science)\b',line,re.I):
            edu=' '.join(matching.document(r) for r in rows if r['kind']=='Education' and r['status']=='Completed')+' '+profile.get('summary','')
            field=next((f for f in ('computer engineering','computer science','information technology') if f in line.lower()),None)
            degree=bool(re.search(r'\b(?:b\.?tech|bachelor|b\.?e\.?)\b',edu,re.I))
            ok=bool(field and field in edu.lower()) or (not field and degree and not re.search(r'\b(master|phd)\b',line,re.I))
            checks.append({'requirement':line.strip(),'status':'Match' if ok else 'Review','evidence':'Saved education/profile evidence' if ok else 'Confirm degree and specialization.'})
        if re.search(r'\b(experience|work authorization|visa|onsite|hybrid|remote|location)\b',line,re.I):
            checks.append({'requirement':line.strip(),'status':'Review','evidence':'Confirm exact experience or work eligibility; absence of a record is not proof of zero experience.'})
    return checks

def analyze(jd,rows,profile,semantic=False):
    extras=[s.strip() for x in rows for s in x['skills'].split(',') if s.strip()]
    groups=requirements(jd,extras); known=known_skills(rows)
    alts=alternatives(jd,groups)
    weights={'required':3,'preferred':1,'unspecified':2}
    r=matching.analyze(jd,rows,semantic,[(opt,weights[k]) for k,opts in units(groups,alts) for opt in opts])
    r.update(match=coverage(groups,known,alts),groups=groups,alternatives=alts,display_groups=display_groups(groups,alts),gaps=gaps(groups,known,alts),weighted=coverage(groups,known,alts),eligibility=eligibility(jd,profile,rows))
    return r

def audit(text):
    from .resume import ats
    _,checks=ats(text)
    checks.update({'Phone-like contact':bool(re.search(r'(?<!\d)(?:\+\d{1,3}[ -]?)?\d[\d -]{8,13}\d(?!\d)',text)), 'No placeholder text':not bool(re.search(r'\b(lorem ipsum|your name|example@example\.com|\[insert[^]]*\])',text,re.I)), 'No very long lines':max(map(len,text.splitlines()),default=0)<=350})
    return round(100*sum(checks.values())/len(checks)),checks


def opportunity(jd):
    """Conservative labeled, heading and prose extraction; leave ambiguous fields blank."""
    def labeled(labels):
        matches=re.findall(r'(?im)^[ \t]*(?:'+labels+r')[ \t]*[:–-][ \t]*([^\r\n]+)$',jd)
        unique=list(dict.fromkeys(v.strip() for v in matches if v.strip()))
        return unique[0][:150] if len(unique)==1 else ''
    role=labeled('job title|role|position|title')
    company=labeled('company|employer|organization')
    if not company:
        proper=r'[A-Z][\w&.\-]*(?:[ \t]+[A-Z][\w&.\-]*){0,6}'
        candidates=re.findall(r'(?m)^[ \t]*('+proper+r')[ \t]+(?:is|are)[ \t]+(?:a|an|the)[ \t]+(?:global|leading|multinational|technology|software|engineering|provider|company|automation|digital|international|innovative|product|startup|fast-growing)',jd)
        candidates+=re.findall(r'(?m)^[ \t]*At[ \t]+('+proper+r'),[ \t]+(?:we|our)\b',jd)
        candidates=[c.strip() for c in candidates if c not in ('This','It','We','Our Company','The Company','Our Team')]
        if len(set(candidates))==1: company=candidates[0]
    if not role:
        suffix=r'(?:engineer|developer|analyst|scientist|intern|specialist|architect|trainee|researcher)'
        candidates=re.findall(r'(?i)\b(?:looking for|seeking|hiring|recruiting)[ \t]+(?:an?[ \t]+)?[\w /-]{0,80}?\b'+suffix+r'\b',jd)
        cleaned=[]
        for candidate in candidates:
            candidate=re.sub(r'(?i)^(?:looking for|seeking|hiring|recruiting)[ \t]+(?:an?[ \t]+)?','',candidate).strip()
            candidate=re.sub(r'(?i)^(?:(?:passionate|curious|talented|motivated|experienced|skilled|enthusiastic|highly|and)\s+)+','',candidate)
            if not re.search(r'\b(?:someone|person|candidate|individual|team|work|alongside|to|with|for|as|join)\b',candidate,re.I) and len(candidate.split())<=8: cleaned.append(candidate)
        if len({x.casefold() for x in cleaned})==1: role=cleaned[0]
        elif not cleaned:
            m=re.search(r'(?im)^[ \t]*((?:(?:junior|senior|associate|graduate|entry.level|AI|ML|AI/ML|AI / ML|software|data|machine learning|artificial intelligence|full.stack|backend|frontend|computer vision|NLP|research|generative AI|cloud|Python)\s+){1,7}'+suffix+r'(?:\s+[IVX]+)?)[ \t]*$',jd)
            if m: role=m.group(1).strip()
    return {'role':role[:150],'company':company[:150]}


def suggestions(checks,missing):
    advice={
      'Contact email':'Add your professional email in the contact header.',
      'Phone-like contact':'Include a valid contact number if appropriate.',
      'Education heading':'Use a clear EDUCATION heading followed by your degree, institution and graduation year.',
      'Skills heading':'Use a SKILLS or TECHNICAL SKILLS heading; group technologies by category.',
      'Projects or experience heading':'Use PROJECTS or EXPERIENCE and describe your actual contributions in bullets.',
      'Readable text':'Check text extraction and add meaningful evidence if the resume is too short.',
      'No replacement characters':'Replace unsupported characters or export from a text-based source.',
      'No obvious table markers':'Use a simple single-column text layout for reliable parsing.',
      'No placeholder text':'Replace template placeholders with verified details.',
      'No very long lines':'Break long paragraphs into concise readable bullets.'}
    result=[advice.get(k,k) for k,v in checks.items() if not v]
    if missing: result.append('Review missing requirements: '+', '.join(missing)+'. Add them only if you have verified evidence; otherwise treat them as learning gaps.')
    if not result: result.append('Basic document checks passed. Review clarity, factual accuracy and role relevance manually.')
    return result
