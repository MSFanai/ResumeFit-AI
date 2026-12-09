"""Local, evidence-grounded career preparation. No invented applicant facts."""
from . import matching
from .resume import blocks


def prepare(text,jd,role='',company=''):
    from .intelligence import opportunity,requirements
    target=opportunity(jd)
    role=(role.strip() or target['role'] or 'the advertised position')[:150]
    company=(company.strip() or target['company'] or 'your organization')[:150]
    parsed=list(blocks(text)); name=next((v for k,v in parsed if k=='name'),'')
    projects=[]; section=''; project=None; summary=[]
    for kind,value in parsed:
        if kind=='heading': section=value; project=None
        elif section in ('PROFILE','PROFESSIONAL SUMMARY') and kind=='body': summary.append(value)
        elif section=='PROJECTS' and kind=='title':
            project={'name':value,'bullets':[]}; projects.append(project)
        elif section=='PROJECTS' and kind=='bullet' and project is not None: project['bullets'].append(value)
    req=requirements(jd); terms=list(dict.fromkeys(req['required']+req['preferred']+req['unspecified']))
    known=set(matching.extract(matching.affirmative_text(text)))
    hits=[s for s in terms if s in known]
    projects.sort(key=lambda g:sum(matching.contains(g['name']+' '+' '.join(g['bullets']),s) for s in terms),reverse=True)
    paragraphs=[f'Dear Hiring Team,\n\nI am applying for {role} at {company}.']
    if hits: paragraphs.append('My documented background includes '+', '.join(hits[:6])+', which aligns with the skills described in the opportunity.')
    for g in projects[:2]:
        evidence=' '.join(g['bullets'][:2])
        paragraphs.append(f"My portfolio includes {g['name']}."+(' '+evidence if evidence else ''))
    paragraphs.append(f'I would welcome the opportunity to discuss how my background could contribute to the {role} opportunity. Thank you for considering my application.\n\nSincerely,\n'+(name or '[Your name]'))
    questions=[]
    def add(category,question,evidence): questions.append(dict(category=category,question=question,evidence=evidence))
    for g in projects[:3]:
        add('Project',f"Walk me through {g['name']}. What did you personally implement?",' | '.join(g['bullets'][:3]) or 'Use your actual project records.')
        add('Project',f"How did you evaluate {g['name']} and what limitations remain?",'Describe actual testing, results and limitations; do not invent metrics.')
    for term in terms[:10]:
        add('Technical',f'Explain {term} and how you would use it for this role.', 'Prepare an example from your documented work.' if term in known else 'Learning gap: explain the concept honestly; do not claim prior hands-on experience.')
    add('Technical','How would you test, debug and evaluate a solution before releasing it?','Describe an actual workflow or a proposed approach, clearly distinguishing the two.')
    add('HR',f'Why are you interested in {role} at {company}?','Use the actual job description and your career goals; verify company facts.')
    add('HR','Tell me about a challenge, your contribution and what you learned.','Use a real situation, action and outcome from your own experience.')
    add('HR','Which job requirements are you still developing?','Discuss gaps honestly and describe a realistic learning plan.')
    return {'cover_letter':'\n\n'.join(paragraphs),'questions':questions,'mode':'deterministic_evidence','review_required':True}
