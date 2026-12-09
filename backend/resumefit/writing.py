"""Conservative local writing baseline; never invent technologies or achievements."""
import re
from . import matching

# These substitutions preserve the scope of the original claim.
RULES=(
 (r'\bHave worked on\b','Contributed to'),
 (r'\bmachine learning basics\b','machine learning fundamentals'),
 (r'\bWorked on\b','Contributed to'),
 (r'\bGained exposure to\b','Developed familiarity with'),
 (r'\bwith a working knowledge of\b','with foundational knowledge of'),
 (r'\bAcademic machine-learning project that combines\b','Academic machine-learning project combining'),
 (r'\bAcademic project that summarizes\b','Academic project for summarizing'),
 (r'\bLooking for an entry-level (.*?) role where I can learn from experienced teams and keep building my skills\.?','Seeking an entry-level \\1 role to apply and further develop these skills.'),
)
def polish_line(line):
    for pattern,replacement in RULES: line=re.sub(pattern,replacement,line,flags=re.I)
    return line

def summary(profile,rows,jd,short=False):
    original=' '.join(profile.get('summary','').split())
    # Keep saved prose as evidence; append only job-relevant skills in selected, eligible records.
    from .intelligence import requirements
    req=requirements(jd)
    terms=list(dict.fromkeys(req['required']+req['preferred']+req['unspecified']))
    known={t for row in rows if row.get('kind') in ('Skill','Project','Experience') for t in matching.evidence_skills(row,terms)}
    hits=[t for t in terms if t in known and not matching.contains(original,t)]
    result=polish_line(original)
    if short: return result
    if hits:
        # Documented technologies, not an inferred expertise level or employment claim.
        if result and result[-1] not in '.!?': result+='.'
        result=(' '.join(filter(None,[result,'Relevant documented skills include '+', '.join(hits[:4])+'.']))).strip()
    if not result:
        projects=[row['title'] for row in rows if row.get('kind')=='Project' and matching.eligible(row)]
        if projects: result='Project portfolio includes '+'; '.join(projects[:2])+'.'
    return result


def target_slots(source,instruction):
    """Scope a request to explicitly named writable sections, excluding safety disclaimers."""
    from .resume import HEADINGS,rewrite_slots
    slots=rewrite_slots(source)
    primary=re.split(r'(?i)\b(?:do not|don.t|never|without|preserve|keep all|maintain|avoid inventing)\b',instruction,maxsplit=1)[0].lower()
    summary=bool(re.search(r'\b(summary|profile|objective|introduction)\b',primary))
    projects=bool(re.search(r'\b(projects?|project descriptions?)\b',primary))
    experience=bool(re.search(r'\b(experience|work history)\b',primary))
    if not (summary or projects or experience): return slots
    allowed=set()
    if summary: allowed.update(('PROFILE','PROFESSIONAL SUMMARY'))
    if projects: allowed.add('PROJECTS')
    if experience: allowed.add('EXPERIENCE')
    section=''; selected={}
    for i,line in enumerate(source.splitlines()):
        if line.strip() in HEADINGS: section=line.strip()
        if i in slots and section in allowed: selected[i]=slots[i]
    return selected
