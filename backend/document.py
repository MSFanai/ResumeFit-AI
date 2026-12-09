"""Render the actual downloadable PDF and share its effective layout with DOCX."""
from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, HRFlowable
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from resumefit.resume import blocks
import pymupdf as fitz
import re
import math

TEMPLATES={
    'Professional Navy':('Helvetica','#17365D',10.5,48,8,True),
    'Modern Minimal':('Helvetica','#334155',10.5,52,10,False),
    'Executive Classic':('Times','#222222',11,55,10,True),
    'Technical':('Helvetica','#154E70',10,45,7,False),
    'Compact ATS':('Helvetica','#222222',9.5,38,5,True),
}

def layout_settings(template,settings=None):
    s=settings or {}; font,color,size,margin,space,center=TEMPLATES.get(template,TEMPLATES['Professional Navy'])
    def bounded(k,default,low,high):
        try: value=float(s.get(k,default))
        except (TypeError,ValueError): value=default
        return max(low,min(high,value)) if math.isfinite(value) else default
    accent=s.get('color',color)
    return dict(family=font,color=accent if isinstance(accent,str) and re.fullmatch(r'#[0-9a-fA-F]{6}',accent) else color,
                font=bounded('font',size,9,13),margin=bounded('margin',margin,30,80),
                spacing=bounded('spacing',space,3,18),leading=bounded('leading',1.22,1.05,1.65),
                centered=center,onePage=bool(s.get('onePage',True)))

def make_pdf(text,s):
    font=s['family']; color=HexColor(s['color']); size=s['font']; margin=s['margin']; space=s['spacing']; leading=s['leading']
    b=BytesIO(); doc=SimpleDocTemplate(b,pagesize=A4,leftMargin=margin,rightMargin=margin,topMargin=margin,bottomMargin=margin)
    normal='Times-Roman' if font=='Times' else font; bold=font+'-Bold'; italic='Times-Italic' if font=='Times' else font+'-Oblique'; align=TA_CENTER if s['centered'] else TA_LEFT
    body=ParagraphStyle('body',fontName=normal,fontSize=size,leading=size*leading,spaceAfter=2.5)
    styles={'body':body,'name':ParagraphStyle('name',parent=body,fontName=bold,fontSize=22,leading=26,textColor=color,alignment=align,keepWithNext=True),'contact':ParagraphStyle('contact',parent=body,fontSize=9,leading=12,alignment=align,keepWithNext=True),'headline':ParagraphStyle('headline',parent=body,fontName=italic,alignment=align,keepWithNext=True),'heading':ParagraphStyle('heading',parent=body,fontName=bold,fontSize=max(11,size),leading=max(14,size*1.25),textColor=color,spaceBefore=space,spaceAfter=2,keepWithNext=True),'title':ParagraphStyle('title',parent=body,fontName=bold,spaceBefore=3,keepWithNext=True),'bullet':ParagraphStyle('bullet',parent=body,leftIndent=13,bulletIndent=2)}
    story=[]
    for kind,val in blocks(text):
        story.append(Paragraph(escape(val),styles[kind],bulletText='•' if kind=='bullet' else None))
        if kind=='heading':
            story.append(HRFlowable(width='100%',thickness=.55,color=color,spaceAfter=4)); story[-1].keepWithNext=True
    doc.build(story or [Paragraph(' ',body)]); return b.getvalue()

def metrics(data):
    with fitz.open(stream=data,filetype='pdf') as d:
        last=d[-1]; bottom=max((b[3] for b in last.get_text('blocks')),default=0)
        return len(d), bottom/last.rect.height

def render_with_layout(text,template='Professional Navy',settings=None):
    """Bounded layout fitting; never delete or rewrite text implicitly."""
    requested=settings or {}; s=layout_settings(template,requested); data=make_pdf(text,s); pages,fill=metrics(data)
    if s['onePage']:
        for _ in range(8):
            if pages<=1: break
            new={**s,'font':max(9,s['font']-.35),'margin':max(30,s['margin']-4),'spacing':max(3,s['spacing']-1),'leading':max(1.05,s['leading']-.025)}
            if new==s: break
            s=new; data=make_pdf(text,s); pages,fill=metrics(data)
        # A short resume benefits from slightly larger type; respect explicit user settings.
        if pages==1 and fill<.76 and not any(k in requested for k in ('font','spacing','leading','margin')) and template!='Compact ATS':
            for _ in range(4):
                new={**s,'font':min(12,s['font']+.3),'spacing':min(13,s['spacing']+1),'leading':min(1.35,s['leading']+.025)}
                trial=make_pdf(text,new); n,f=metrics(trial)
                if n>1 or f>.94 or new==s: break
                s,data,pages,fill=new,trial,n,f
                if fill>=.82: break
    return data,{**s,'pages':pages,'last_page_fill':round(fill,3)}

def render(text,template='Professional Navy',settings=None):
    return render_with_layout(text,template,settings)[0]

def page_images(data,limit=8):
    """Generate a light-weight in-app view from real PDF pages, no third-party JS viewer."""
    import base64
    with fitz.open(stream=data,filetype='pdf') as d:
        return [base64.b64encode(d[i].get_pixmap(matrix=fitz.Matrix(1.35,1.35),alpha=False).tobytes('png')).decode('ascii') for i in range(min(len(d),limit))]

def compact_content(text,jd,template,settings):
    """Propose removing whole low-relevance bullets, retaining identity, project titles,
    at least one bullet per project and every credential. Requires explicit approval."""
    from resumefit import matching
    lines=text.splitlines(); data,layout=render_with_layout(text,template,{**settings,'onePage':True}); removed=[]
    if layout['pages']<=1: return {'text':text,'removed':removed,'pages':layout['pages']}
    section=''; groups=[]; current=[]
    for i,line in enumerate(lines):
        value=line.strip()
        if value in ('PROFILE','PROFESSIONAL SUMMARY','SKILLS','TECHNICAL SKILLS','PROJECTS','EXPERIENCE','EDUCATION','CERTIFICATIONS','BADGES'):
            if current: groups.append(current); current=[]
            section=value; continue
        if section not in ('PROJECTS','EXPERIENCE') or not value: continue
        if value.startswith('- '): current.append(i)
        elif not line.startswith('  '):
            if current: groups.append(current); current=[]
    if current: groups.append(current)
    terms=matching.extract(jd)
    scores={i:sum(matching.contains(lines[i],t) for t in terms) for g in groups for i in g}
    candidates=sorted((i for g in groups if len(g)>1 for i in g),key=lambda i:(scores[i],-len(lines[i])))
    keep=set(range(len(lines)))
    for i in candidates[:24]:
        group=next(g for g in groups if i in g)
        if len(set(group)&keep)<=1: continue
        keep.remove(i); removed.append(lines[i]); revised='\n'.join(line for n,line in enumerate(lines) if n in keep)
        _,layout=render_with_layout(revised,template,{**settings,'onePage':True})
        if layout['pages']<=1: break
    return {'text':'\n'.join(line for n,line in enumerate(lines) if n in keep),'removed':removed,'pages':layout['pages']}
