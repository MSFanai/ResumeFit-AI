import re
from io import BytesIO
from .matching import eligible, extract

HEADINGS = {'PROFILE','PROFESSIONAL SUMMARY','SKILLS','TECHNICAL SKILLS','PROJECTS','EDUCATION','EXPERIENCE','CERTIFICATIONS','BADGES'}

def build(profile, rows, role, headline=''):
    rows=[r for r in rows if eligible(r)]
    lines=[profile.get('name','').strip(), ' | '.join(profile.get(k,'').strip() for k in ('location','phone','email','linkedin','github') if profile.get(k,'').strip())]
    if headline.strip(): lines.append(headline.strip().replace('\n',' '))
    if profile.get('summary','').strip(): lines += ['', 'PROFILE', ' '.join(profile['summary'].split())]
    for kind,heading in [('Skill','SKILLS'),('Project','PROJECTS'),('Experience','EXPERIENCE'),('Education','EDUCATION'),('Certification','CERTIFICATIONS'),('Badge','BADGES')]:
        group=[r for r in rows if r['kind']==kind]
        if not group: continue
        lines += ['',heading]
        for r in group:
            title=r['title'].strip()+(' (Ongoing)' if r['status']=='Ongoing' else '')
            details=detail_lines(r['details'])
            if kind in ('Skill','Certification','Badge'):
                details=[re.sub(r'^'+re.escape(title)+r'\s*:\s*','',x,flags=re.I) for x in details]
                value='; '.join(dict.fromkeys(x for x in ['; '.join(details),r['skills'].strip() if kind=='Skill' and r['skills'].strip()!=title and r['skills'].casefold() not in '; '.join(details).casefold() else ''] if x))
                lines.append('- '+title+(': '+value if value else ''))
            else:
                lines.append(title)
                lines.extend(('- ' if kind in ('Project','Experience') else '  ')+x for x in details)
                if r['skills'].strip(): lines.append('  Skills: '+r['skills'].strip())
    return '\n'.join(lines).rstrip()

def detail_lines(value):
    # Explicit bullet markers define boundaries; wrapped continuation lines join the previous bullet.
    lines=[x.strip() for x in value.splitlines() if x.strip()]
    explicit=any(re.match(r'^[-•]\s+',x) for x in lines)
    out=[]
    for line in lines:
        marked=bool(re.match(r'^[-•]\s+',line))
        line=re.sub(r'^[-•]\s+','',line)
        if explicit and not marked and out: out[-1]+=' '+line
        else: out.append(line)
    return out

def blocks(text):
    section=''; header=0; after_heading=False
    for line in text.splitlines():
        if not line.strip(): continue
        val=line.strip()
        if val in HEADINGS:
            section=val; after_heading=True; yield 'heading',val
        elif not section:
            yield ('name' if header==0 else 'contact' if header==1 else 'headline'),val; header+=1
        elif val.startswith('- '): yield 'bullet',val[2:]; after_heading=False
        elif section in ('PROJECTS','EXPERIENCE','EDUCATION') and not line.startswith('  '): yield 'title',val; after_heading=False
        else: yield 'body',val; after_heading=False

def ats(text):
    checks={'Contact email':bool(re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',text)), 'Education heading':bool(re.search(r'(?im)^\s*(?:education|academic qualifications|academic background)\s*:?\s*$',text)), 'Skills heading':bool(re.search(r'(?im)^\s*(?:technical skills|skills|technical expertise|technologies)\s*:?\s*$',text)), 'Projects or experience heading':bool(re.search(r'(?im)^\s*(?:projects|academic projects|personal projects|experience|work experience|professional experience)\s*:?\s*$',text)), 'Readable text':len(text.split())>=50, 'No replacement characters': '\ufffd' not in text, 'No obvious table markers':not bool(re.search(r'(?m)^\s*\|',text))}
    return round(100*sum(checks.values())/len(checks)),checks

def read_upload(file):
    name=file.name.lower(); data=BytesIO(file.getvalue())
    if name.endswith('.pdf'):
        from pypdf import PdfReader
        return '\n'.join(p.extract_text() or '' for p in PdfReader(data).pages)
    if name.endswith('.docx'):
        from docx import Document
        return '\n'.join(p.text for p in Document(data).paragraphs)
    return data.read().decode('utf-8-sig',errors='replace')

def export_docx(text,template='Classic',layout=None):
    from docx import Document
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    d=Document(); sec=d.sections[0]; sec.page_width=Inches(8.27); sec.page_height=Inches(11.69)
    layout=layout or {}; margin=layout.get('margin',48)
    sec.top_margin=sec.bottom_margin=sec.left_margin=sec.right_margin=Pt(margin)
    normal=d.styles['Normal']; normal.font.name='Times New Roman' if layout.get('family')=='Times' else 'Arial'; normal.font.size=Pt(layout.get('font',10 if template=='Compact' else 10.5))
    normal.paragraph_format.space_after=Pt(2.5); normal.paragraph_format.line_spacing=layout.get('leading',1.22)
    color=layout.get('color','#1B365D' if template!='Classic' else '#222222').lstrip('#')
    for kind,val in blocks(text):
        p=d.add_paragraph(); f=p.paragraph_format; run=p.add_run(val)
        if kind in ('name','contact','headline'):
            p.alignment=WD_ALIGN_PARAGRAPH.CENTER if layout.get('centered',True) else WD_ALIGN_PARAGRAPH.LEFT; f.space_after=Pt(2); f.keep_with_next=True
            run.font.size=Pt(23 if kind=='name' else 10); run.bold=kind=='name'; run.italic=kind=='headline'
            if kind!='contact': run.font.color.rgb=RGBColor.from_string(color)
        elif kind=='heading':
            run.bold=True; run.font.size=Pt(12); run.font.color.rgb=RGBColor.from_string(color)
            f.space_before=Pt(layout.get('spacing',9 if template=='Compact' else 13)); f.space_after=Pt(4); f.keep_with_next=True
            border=OxmlElement('w:pBdr'); bottom=OxmlElement('w:bottom')
            for k,v in {'val':'single','sz':'5','space':'3','color':color}.items(): bottom.set(qn('w:'+k),v)
            border.append(bottom); p._p.get_or_add_pPr().append(border)
        elif kind=='title': run.bold=True; f.space_before=Pt(4); f.keep_with_next=True
        elif kind=='bullet':
            run.text='•\t'+val; f.left_indent=Inches(.16); f.first_line_indent=Inches(-.16); f.tab_stops.add_tab_stop(Inches(.16))
    b=BytesIO(); d.save(b); return b.getvalue()

def export_pdf(text,template='Classic'):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, HRFlowable, KeepTogether
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.enums import TA_CENTER
    from xml.sax.saxutils import escape
    from pathlib import Path
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    font='Helvetica'; bold='Helvetica-Bold'; italic='Helvetica-Oblique'
    win=Path('C:/Windows/Fonts')
    if all((win/x).exists() for x in ('arial.ttf','arialbd.ttf','ariali.ttf')):
        for n,x in [('ResumeArial','arial.ttf'),('ResumeArialBold','arialbd.ttf'),('ResumeArialItalic','ariali.ttf')]: pdfmetrics.registerFont(TTFont(n,str(win/x)))
        font,bold,italic='ResumeArial','ResumeArialBold','ResumeArialItalic'
    color=HexColor('#1B365D' if template!='Classic' else '#222222')
    b=BytesIO(); doc=SimpleDocTemplate(b,pagesize=A4,leftMargin=60,rightMargin=60,topMargin=50,bottomMargin=45)
    compact=template=='Compact'; body=ParagraphStyle('body',fontName=font,fontSize=10 if compact else 10.5,leading=13 if compact else 14.5,spaceAfter=3.5)
    styles={'body':body,'name':ParagraphStyle('name',parent=body,fontName=bold,fontSize=23,leading=27,alignment=TA_CENTER,textColor=color,keepWithNext=True), 'contact':ParagraphStyle('contact',parent=body,fontSize=9.5,leading=12,alignment=TA_CENTER,keepWithNext=True), 'headline':ParagraphStyle('headline',parent=body,fontName=italic,alignment=TA_CENTER,textColor=color,keepWithNext=True), 'heading':ParagraphStyle('heading',parent=body,fontName=bold,fontSize=12,leading=15,textColor=color,spaceBefore=9 if compact else 13,spaceAfter=2,keepWithNext=True), 'title':ParagraphStyle('title',parent=body,fontName=bold,spaceBefore=4,keepWithNext=True), 'bullet':ParagraphStyle('bullet',parent=body,leftIndent=14,firstLineIndent=0,bulletIndent=1)}
    story=[]
    for kind,val in blocks(text):
        p=Paragraph(escape(val),styles[kind],bulletText='•' if kind=='bullet' else None)
        story.append(p)
        if kind=='heading': story.append(HRFlowable(width='100%',thickness=.6,color=color,spaceAfter=6)); story[-1].keepWithNext=True
    doc.build(story or [Paragraph(' ',body)]); return b.getvalue()

def validate(draft,source):
    # Heuristic only; not proof of factual accuracy.
    new_skills=sorted(set(extract(draft))-set(extract(source)))
    numbers=lambda t:{re.sub(r'\s+','',n).replace(',','') for n in re.findall(r'(?<![\w])\d+(?:,\d{3})*(?:\.\d+)?(?:\s*%)?',t)}
    oldslots=rewrite_slots(source); newslots=rewrite_slots(draft)
    # Check each editable line separately: facts elsewhere cannot authorize a new claim here.
    for i,old in oldslots.items():
        if i in newslots: new_skills.extend(set(extract(newslots[i]))-set(extract(old)))
    risky=[]
    for i,old in oldslots.items():
        new=newslots.get(i,'')
        claims=r'\b(?:led|managed|architected|deployed|production|expert|award(?:ed)?|increased|reduced|improved|optimized|certified|achieved|professional experience)\b'
        if {x.casefold() for x in re.findall(claims,new,re.I)}-{x.casefold() for x in re.findall(claims,old,re.I)} or numbers(new)-numbers(old): risky.append(f'Line {i+1}: potential unsupported achievement or metric')
        if numbers(old)-numbers(new) or set(extract(old))-set(extract(new)): risky.append(f'Line {i+1}: documented metric or skill removed')
        for qualifier in (r'\b(?:not|never|no|without)\b',r'\b(?:basic|basics|fundamentals|foundational|beginner|working knowledge|familiarity|exposure)\b',r'\b(?:academic|coursework)\b',r'\bprototype\b',r'\b(?:ongoing|in progress)\b',r'\b(?:assisted|supported|contributed|worked on)\b'):
            if re.search(qualifier,old,re.I) and not re.search(qualifier,new,re.I): risky.append(f'Line {i+1}: qualification or limitation may have changed'); break
    return {'unverified skills':sorted(set(new_skills)),'unverified numbers':sorted(numbers(draft)-numbers(source)), 'protected structure':protected_changes(draft,source), 'potential claim changes':risky}


def rewrite_slots(text):
    """Only summary prose and project/experience bullets may be rewritten."""
    section=''; slots={}
    for i,line in enumerate(text.splitlines()):
        val=line.strip()
        if val in HEADINGS: section=val; continue
        if not val: continue
        if section in ('PROFILE','PROFESSIONAL SUMMARY') or (section in ('PROJECTS','EXPERIENCE') and val.startswith('- ')):
            slots[i]=val[2:] if val.startswith('- ') else val
    return slots


def apply_rewrite(source,replacements):
    slots=rewrite_slots(source); lines=source.splitlines()
    if not isinstance(replacements,dict): raise ValueError('Expected indexed rewrite object')
    for key,value in replacements.items():
        if not str(key).isdigit() or int(key) not in slots or not isinstance(value,str): raise ValueError('Unexpected rewrite field')
        i=int(key); value=re.sub(r'\*\*|__|`','',value).strip(); value=re.sub(r'^[-•]\s+','',value)
        if not value or '\n' in value or '\r' in value or len(value)>max(500,len(slots[i])*2): raise ValueError('Invalid rewrite length or structure')
        if value.upper() in HEADINGS: raise ValueError('Invalid rewrite heading')
        lines[i]=('- ' if lines[i].strip().startswith('- ') else '')+value
    return '\n'.join(lines)


def protected_changes(draft,source):
    old=source.splitlines(); new=draft.splitlines(); slots=rewrite_slots(source)
    if len(old)!=len(new): return ['Resume line structure changed']
    return [f'Protected line {i+1} changed' for i,line in enumerate(old) if i not in slots and line!=new[i]]


def resume_like(text):
    """Conservative document warning, not a definitive resume classifier."""
    headings=sum(bool(re.search(r'(?im)^\s*'+re.escape(h)+r'\s*:?\s*$',text)) for h in HEADINGS)
    contact=bool(re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|(?<!\d)\d{10}(?!\d)',text))
    return headings>=2 or (headings>=1 and contact)


def restore_header(text,profile):
    lines=text.splitlines(); start=next((i for i,line in enumerate(lines) if line.strip() in HEADINGS),None)
    if start is None or not profile.get('name','').strip(): raise ValueError('Set your correct name in My Portfolio and use a resume with recognized headings.')
    head=build(profile,[],'',profile.get('headline','')).splitlines()
    head=head[:next((i for i,line in enumerate(head) if line.strip() in HEADINGS),len(head))]
    return '\n'.join(head).rstrip()+'\n\n'+'\n'.join(lines[start:])
