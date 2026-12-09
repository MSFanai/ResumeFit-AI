import json, re, sqlite3, csv, io, os, base64, hashlib, threading
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from resumefit import db, matching, intelligence, resume, importer, editor, llm, preparation, writing
from document import render,render_with_layout,page_images,compact_content
import pymupdf as fitz

@asynccontextmanager
async def lifespan(app):
    ready(); yield
app=FastAPI(title='ResumeFit AI',lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=['http://localhost:5173','http://127.0.0.1:5173'],allow_methods=['*'],allow_headers=['*'])
KINDS=['Project','Certification','Badge','Skill','Education','Experience','Achievement','Link']
STATUSES=['Completed','Ongoing','Planned']
APPST=['Saved','Applied','Assessment','Interview','Offer','Rejected','Withdrawn']
class Item(BaseModel):
    kind:str; title:str=Field(min_length=1,max_length=500); details:str=''; skills:str=''; status:str='Planned'; meta:dict=Field(default_factory=dict)
class Record(BaseModel):
    name:str=Field(min_length=1); content:dict
class Job(BaseModel):
    jd:str=Field(default='',max_length=40000); role:str=''; company:str=''; semantic:bool=True; count:int=Field(default=3,ge=2,le=4); ids:list[int]|None=None; instruction:str=''
class Draft(BaseModel):
    text:str=Field(max_length=100000); template:str='Professional Navy'; settings:dict=Field(default_factory=dict); jd:str=Field(default='',max_length=40000); instruction:str=Field(default='',max_length=4000)
    role:str=''; company:str=''
def init_extra():
    with db.connect() as c:
        c.execute('CREATE TABLE IF NOT EXISTS studio_records (id INTEGER PRIMARY KEY, kind TEXT, name TEXT, content TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)')
        if 'meta' not in {r[1] for r in c.execute('PRAGMA table_info(items)')}: c.execute("ALTER TABLE items ADD COLUMN meta TEXT DEFAULT '{}'")
# Init lazily also for test clients.
_initialized=set(); _init_lock=threading.Lock()
def ready():
    path=db.DB.resolve()
    with _init_lock:
        if path not in _initialized or not path.exists():
            db.init(); init_extra(); _initialized.add(path)
def rows():
    ready(); return [{**r,'meta':json.loads(r.get('meta') or '{}')} for r in db.items()]
@app.get('/api/portfolio')
def portfolio():
    items=rows(); return {'profile':db.profile(),'items':items}
@app.put('/api/profile')
def profile(p:dict):
    ready(); db.save_profile({k:str(v) for k,v in p.items() if isinstance(v,str)}); return {'ok':True}
@app.post('/api/items')
@app.put('/api/items/{id}')
def save_item(x:Item,id:int|None=None):
    ready()
    if x.kind not in KINDS or x.status not in STATUSES or not x.title.strip(): raise HTTPException(422,'Invalid category, status or title')
    with db.connect() as c:
        if any(importer.normalized_title(r['title'])==importer.normalized_title(x.title) for r in c.execute('SELECT title FROM items WHERE kind=? AND id!=?',(x.kind,id or -1))): raise HTTPException(409,'Duplicate portfolio entry; edit the existing record instead.')
        args=(x.kind,x.title.strip(),x.details,x.skills,x.status,json.dumps(x.meta))
        if id is None: id=c.execute('INSERT INTO items(kind,title,details,skills,status,meta) VALUES (?,?,?,?,?,?)',args).lastrowid
        elif not c.execute('UPDATE items SET kind=?,title=?,details=?,skills=?,status=?,meta=? WHERE id=?',(*args,id)).rowcount: raise HTTPException(404,'Not found')
    return {'id':id}
@app.delete('/api/items/{id}')
def delete_item(id:int): ready(); db.delete_item(id); return {'ok':True}
@app.get('/api/backup')
def backup():
    ready()
    with db.connect() as c:
        return {'format':'ResumeFit AI','profile':db.profile(), 'items':[dict(r) | {'meta':json.loads(r['meta'] or '{}')} for r in c.execute('SELECT * FROM items')], 'records':[dict(r) | {'content':json.loads(r['content'])} for r in c.execute('SELECT * FROM studio_records') ]}
@app.post('/api/restore')
def restore(p:dict):
    ready()
    try:
        items=[(int(r['id']) if 'id' in r else None,Item(**r)) for r in p['items']]; prof=p['profile']
        recs=p.get('records'); assert isinstance(prof,dict) and all(isinstance(v,str) for v in prof.values())
        assert all(x.kind in KINDS and x.status in STATUSES and x.title.strip() for _,x in items)
        if recs is not None:
            assert p.get('format')=='ResumeFit AI' and isinstance(recs,list)
            for r in recs:
                assert type(r['id']) is int and r['kind'] in ('version','comparison','application') and isinstance(r['content'],dict) and isinstance(r['name'],str) and isinstance(r['created'],str)
    except (KeyError,TypeError,ValueError,AssertionError): raise HTTPException(422,'Invalid backup')
    from datetime import datetime,timezone
    snapshot=db.DB.with_name('pre-restore-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f')+'.db')
    with db.connect() as src,sqlite3.connect(snapshot) as dst: src.backup(dst)
    try:
        with db.connect() as c:
            c.execute('DELETE FROM items'); c.execute('INSERT OR REPLACE INTO profile VALUES(1,?)',(json.dumps(prof),))
            c.executemany('INSERT INTO items(id,kind,title,details,skills,status,meta) VALUES(?,?,?,?,?,?,?)',[(i,x.kind,x.title,x.details,x.skills,x.status,json.dumps(x.meta)) for i,x in items])
            if recs is not None:
                c.execute('DELETE FROM studio_records')
                c.executemany('INSERT INTO studio_records(id,kind,name,content,created) VALUES(?,?,?,?,?)',[(r['id'],r['kind'],r['name'],json.dumps(r['content']),r['created']) for r in recs])
    except sqlite3.IntegrityError: raise HTTPException(422,'Duplicate IDs in backup; restore rolled back')
    return {'ok':True,'snapshot':snapshot.name}
@app.post('/api/import')
async def import_resume(file:UploadFile=File(...)):
    data=await read_file(file)
    if not resume.resume_like(data['text']): raise HTTPException(422,'This document does not appear to be a resume. Add certificate or other evidence manually in My Portfolio; your profile has not changed.')
    p,items=importer.extract(data['text']); existing=rows()
    for item in items:
        item['duplicate']=next((x['id'] for x in existing if x['kind']==item['kind'] and importer.normalized_title(x['title'])==importer.normalized_title(item['title'])),None)
        item['similar_titles']=importer.similar_titles(item,existing)
    return {**data,'profile':p,'items':items}

class ReviewedImport(BaseModel):
    profile:dict=Field(default_factory=dict)
    items:list[Item]=Field(default_factory=list)

@app.post('/api/import/reviewed')
def save_import(x:ReviewedImport):
    """Atomic save, never silently replace existing profile fields or portfolio items."""
    ready(); accepted=0; skipped=[]
    if any(i.kind not in KINDS or i.status not in STATUSES or not i.title.strip() for i in x.items): raise HTTPException(422,'Invalid imported record')
    with db.connect() as c:
        saved=c.execute('SELECT payload FROM profile WHERE id=1').fetchone()
        current=json.loads(saved[0]) if saved else {}
        for k,v in x.profile.items():
            if k in ('name','email','phone','location','linkedin','github','website','headline','summary') and isinstance(v,str) and v.strip() and not current.get(k): current[k]=v.strip()
        c.execute('INSERT OR REPLACE INTO profile VALUES(1,?)',(json.dumps(current),))
        keys={(r['kind'],importer.normalized_title(r['title'])) for r in c.execute('SELECT kind,title FROM items')}
        for i in x.items:
            key=(i.kind,importer.normalized_title(i.title))
            if key in keys: skipped.append(i.title); continue
            c.execute('INSERT INTO items(kind,title,details,skills,status,meta) VALUES(?,?,?,?,?,?)',(i.kind,i.title.strip(),i.details,i.skills,i.status,json.dumps(i.meta)))
            keys.add(key); accepted+=1
    return {'accepted':accepted,'skipped':skipped,'profile_policy':'Existing nonempty fields preserved'}
async def read_file(file):
    data=await file.read(12*1024*1024+1)
    if len(data)>12*1024*1024: raise HTTPException(413,'Maximum file size is 12 MB')
    ext=Path(file.filename or '').suffix.lower()
    try:
        if ext=='.pdf':
            with fitz.open(stream=data,filetype='pdf') as d: text='\n\n'.join(p.get_text(sort=True) for p in d); pages=len(d)
        elif ext=='.docx':
            from docx import Document
            d=Document(io.BytesIO(data)); text='\n'.join(p.text for p in d.paragraphs); pages=None
        elif ext=='.txt': text=data.decode('utf-8-sig'); pages=None
        else: raise ValueError('Choose PDF, DOCX or TXT')
    except Exception as e: raise HTTPException(422,str(e))
    if not text.strip(): raise HTTPException(422,'No extractable text; scanned documents require OCR')
    return {'name':file.filename,'fingerprint':hashlib.sha256(data).hexdigest(),'text':text,'pages':pages,'pdf':base64.b64encode(data).decode() if ext=='.pdf' else None,'resume_like':resume.resume_like(text),'warning':'' if resume.resume_like(text) else 'This document may not be a resume. Scores are not reliable for non-resume documents.'}
@app.post('/api/tailor')
def tailor(j:Job):
    ready(); r=rows(); p=db.profile(); warning=''; semantic=j.semantic
    try: a=intelligence.analyze(j.jd,r,p,semantic)
    except matching.SemanticUnavailable:
        semantic=False; warning='Local embedding model unavailable; using lexical matching.'; a=intelligence.analyze(j.jd,r,p,False)
    role=j.role.strip() or intelligence.opportunity(j.jd)['role']
    company=j.company.strip() or intelligence.opportunity(j.jd)['company']
    settings=editor.controls(j.instruction); ranked=a['ranked']; eligible=[x for x in ranked if x['eligible']]; relevant=lambda x: bool(x.get('matched_terms') or x.get('topic_terms')) or x['relevance']>=8
    projects=intelligence.optimize(ranked,a['groups'],settings.get('max_projects',j.count),a['alternatives'])
    chosen=projects+[x for x in eligible if x['kind'] in ('Education','Experience')]+[x for x in eligible if x['kind']=='Skill' and (relevant(x) or not a['required'])][:12]+[x for x in eligible if x['kind']=='Certification' and relevant(x)][:settings.get('max_certifications',4)]+[x for x in eligible if x['kind']=='Badge' and relevant(x)][:settings.get('max_badges',2)]
    if j.ids is not None: chosen=[x for x in eligible if x['id'] in j.ids]
    p,chosen=editor.apply(p,chosen,settings)
    p['summary']=writing.summary(p,chosen,j.jd,short=bool(settings.get('short_summary')))
    # Render category-specific evidence, not arbitrary metadata or inferred skills.
    chosen=[{**x,'details':'\n'.join(filter(None,[x['details'], *[str(x.get('meta',{}).get(k,'')) for k in {'Education':['institution','specialization','graduation_year','cgpa'],'Experience':['company','position','start_date','end_date','achievements'],'Project':['contributions','achievements'],'Certification':['issuer'],'Badge':['issuer']}.get(x['kind'],[])]]))} for x in chosen]
    chosen=[{**x,'details':'\n'.join(writing.polish_line(line) for line in x['details'].splitlines())} if x['kind'] in ('Project','Experience') else x for x in chosen]
    text=editor.reorder(resume.build(p,chosen,role,p.get('headline','')),settings)
    score,checks=intelligence.audit(text); known=intelligence.known_skills(chosen)
    coverage=intelligence.per_group(a['groups'],known,a['alternatives'])
    return {**a,'role':role,'company':company,'text':text,'selected':[x['id'] for x in chosen], 'evidence':[{ 'id':x['id'],'title':x['title'],'status':x['status'],'details':x['details'],'skills':x['skills']} for x in chosen],'ats':score,'checks':checks,'coverage':coverage,'selected_match':intelligence.coverage(a['groups'],known,a['alternatives']),'semantic':bool(semantic and any(matching.eligible(x) for x in r)),'matching_model':'all-MiniLM-L6-v2 + TF-IDF' if semantic and any(matching.eligible(x) for x in r) else 'TF-IDF (lexical)','warning':warning,'template':settings.get('template','Professional Navy'),'applied_controls':settings,'selection_counts':{k:{'eligible':sum(x['kind']==k for x in eligible),'selected':sum(x['kind']==k for x in chosen),'total':sum(x['kind']==k for x in ranked)} for k in ('Project','Skill','Certification','Badge')}}
@app.post('/api/render')
def preview(d:Draft):
    data,layout=render_with_layout(d.text,d.template,d.settings); return {'pdf':base64.b64encode(data).decode(),'pages':layout['pages'],'layout':layout,'images':page_images(data)}
@app.post('/api/export/{fmt}')
def export(fmt:str,d:Draft):
    if fmt=='pdf': b=render(d.text,d.template,d.settings); mime='application/pdf'
    elif fmt=='docx':
        _,layout=render_with_layout(d.text,d.template,d.settings); b=resume.export_docx(d.text,d.template,layout); mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    elif fmt=='txt': b=d.text.encode(); mime='text/plain'
    else: raise HTTPException(404,'Unknown format')
    return Response(b,media_type=mime,headers={'Content-Disposition':f'attachment; filename="resume.{fmt}"'})
@app.post('/api/compact')
def compact(d:Draft): return compact_content(d.text,d.jd,d.template,d.settings)

@app.post('/api/repair-header')
def repair_header(d:Draft):
    ready()
    try: return {'text':resume.restore_header(d.text,db.profile())}
    except ValueError as e: raise HTTPException(422,str(e))

@app.post('/api/prepare')
def prepare(d:Draft): return preparation.prepare(d.text,d.jd,d.role,d.company)

@app.post('/api/rewrite')
def rewrite(d:Draft):
    try: suggestion=llm.suggest(d.text,d.jd,d.instruction or 'Improve wording, preserve sections and facts.')
    except ValueError: raise HTTPException(422,'AI returned an invalid structured suggestion. Original resume was preserved; try again with a shorter request.')
    except Exception: raise HTTPException(503,'Ollama is unavailable or the request failed. Start Ollama and ensure qwen2.5:3b is installed. Original resume was preserved.')
    candidate=suggestion['text'] if isinstance(suggestion,dict) else suggestion
    trace=suggestion.get('trace',{}) if isinstance(suggestion,dict) else {}
    issues=resume.validate(candidate,d.text)
    return {'explanation':suggestion.get('explanation','Review suggested changes against your evidence.') if isinstance(suggestion,dict) else '', 'text':candidate,'issues':issues,'blocked':any(issues.values()),'review_required':True,'model':trace.get('model','qwen2.5:3b'),'mode':'deterministic_fallback' if trace.get('provider')=='Deterministic fallback' else 'safe_controls_required' if trace.get('provider')=='Safe controls' else 'local_ollama','trace':trace,'changed':candidate!=d.text}
@app.post('/api/evaluate')
def evaluate(d:Draft):
    score,checks=intelligence.audit(d.text); extras=[s.strip() for r in rows() for s in r['skills'].split(',') if s.strip()]
    groups=intelligence.requirements(d.jd,extras); alts=intelligence.alternatives(d.jd,groups)
    known={s.casefold() for s in matching.extract(matching.affirmative_text(d.text),extras)}; missing=intelligence.gaps(groups,known,alts)
    suggestions=intelligence.suggestions(checks,missing)
    return {'ats':score,'checks':checks,'match':intelligence.coverage(groups,known,alts),'missing':missing,'matched':[ ' or '.join(opt) for _,opts in intelligence.units(groups,alts) for opt in opts if any(t.casefold() in known for t in opt)],'coverage':intelligence.per_group(groups,known,alts),'similarity':round(100*matching.similarities(d.jd,[d.text])[0],1) if d.jd else None,'suggestions':suggestions,'resume_like':resume.resume_like(d.text),'warning':'' if resume.resume_like(d.text) else 'This may not be a resume. Review document type before interpreting scores.'}
@app.post('/api/upload')
async def upload(file:UploadFile=File(...)): return await read_file(file)
@app.get('/api/records/{kind}')
def records(kind:str):
    ready();
    with db.connect() as c: return [{**dict(r),'content':json.loads(r['content'])} for r in c.execute('SELECT * FROM studio_records WHERE kind=? ORDER BY id DESC',(kind,))]
@app.post('/api/records/{kind}')
@app.put('/api/records/{kind}/{id}')
def record(kind:str,x:Record,id:int|None=None):
    ready();
    if kind not in ('version','comparison','application'): raise HTTPException(422,'Invalid record type')
    with db.connect() as c:
        if kind=='application':
            if not all(str(x.content.get(k,'')).strip() for k in ('company','role')) or x.content.get('status') not in APPST: raise HTTPException(422,'Company, role and valid status required')
            key=lambda a:tuple(str(a.get(k,'')).strip().casefold() for k in ('company','role','link'))
            if any(key(r['content'])==key(x.content) and r['id']!=id for r in records(kind)): raise HTTPException(409,'Duplicate application')
        if id is None: id=c.execute('INSERT INTO studio_records(kind,name,content) VALUES(?,?,?)',(kind,x.name,json.dumps(x.content))).lastrowid
        elif not c.execute('UPDATE studio_records SET name=?,content=? WHERE id=? AND kind=?',(x.name,json.dumps(x.content),id,kind)).rowcount: raise HTTPException(404,'Record not found')
    return {'id':id}
@app.delete('/api/records/{kind}/{id}')
def delete_record(kind:str,id:int):
    ready();
    with db.connect() as c: c.execute('DELETE FROM studio_records WHERE kind=? AND id=?',(kind,id))
    return {'ok':True}
@app.get('/api/applications.csv')
def applications_csv():
    fields=['company','role','status','link','date','deadline','follow_up','location','work_mode','type','salary','notes','jd','resume_id']; b=io.StringIO(); w=csv.DictWriter(b,fields,extrasaction='ignore'); w.writeheader()
    for r in records('application'): w.writerow({k: "'"+str(v) if str(v).startswith(('=','+','-','@','\t','\r')) else v for k,v in r['content'].items()})
    return Response(b.getvalue(),media_type='text/csv')

@app.get('/api/health')
def health():
    ready()
    with db.connect() as c: integrity=c.execute('PRAGMA quick_check').fetchone()[0]
    return {'database':integrity,'model':'qwen2.5:3b','semantic_model':'all-MiniLM-L6-v2'}
