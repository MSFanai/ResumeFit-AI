import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
import pytest,fitz
from fastapi.testclient import TestClient
from main import app,db
from resumefit import intelligence
@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setattr(db,'DB',tmp_path/'test.db')
    with TestClient(app) as c: yield c

def test_workflow(client):
    assert client.put('/api/profile',json={'name':'Example Candidate','email':'candidate@example.org','summary':'Academic Python project work.'}).status_code==200
    for title,skills,status in [('Python project','Python','Completed'),('SQL project','SQL','Completed'),('Planned cloud','AWS','Planned')]:
        assert client.post('/api/items',json={'kind':'Project','title':title,'skills':skills,'details':'- Implemented an academic prototype.','status':status}).status_code==200
    assert client.post('/api/items',json={'kind':'Project','title':'Python project'}).status_code==409
    a=client.post('/api/tailor',json={'jd':'Role: AI Engineer\nRequired: Python, SQL, AWS','semantic':False}).json()
    assert 'Planned cloud' not in a['text'] and len(a['selected'])==2 and 'AWS' in a['gaps']
    for template in ['Professional Navy','Modern Minimal','Executive Classic','Technical','Compact ATS']:
        r=client.post('/api/export/pdf',json={'text':a['text'],'template':template}); assert r.status_code==200
        with fitz.open(stream=r.content,filetype='pdf') as d: assert 'Example Candidate' in d[0].get_text()
    assert client.post('/api/export/docx',json={'text':a['text']}).content[:2]==b'PK'
    assert client.post('/api/records/version',json={'name':'Test','content':{'text':a['text']}}).status_code==200
    assert len(client.get('/api/records/version').json())==1
    assert client.post('/api/evaluate',json={'text':a['text'],'jd':'Required: Python'}).json()['match']==100

def test_apps(client):
    x={'name':'Acme · Intern','content':{'company':'Acme','role':'Intern','status':'Saved'}}
    r=client.post('/api/records/application',json=x); assert r.status_code==200
    assert client.post('/api/records/application',json=x).status_code==409
    i=r.json()['id'];x['content']['status']='Interview';assert client.put(f'/api/records/application/{i}',json=x).status_code==200
    assert 'Interview' in client.get('/api/applications.csv').text
    assert client.delete(f'/api/records/application/{i}').status_code==200

def test_import(client):
    text='Candidate\nPune | 1234567890 | c@example.org\nEngineer\n\nPROJECTS\nLong project title\ncontinued title\n• First bullet\nwrapped text.\n• Second bullet.\n\nCERTIFICATIONS\n• Course A\n• Course B'
    r=client.post('/api/import',files={'file':('r.txt',text.encode(),'text/plain')}).json()
    assert len(r['items'])==3 and all(x['status']=='Planned' for x in r['items']);assert 'continued title' in r['items'][0]['title']

def test_complementarity():
    def row(i,skills,score):return {'id':i,'kind':'Project','eligible':True,'skills':skills,'relevance':score}
    rows=[row(1,'Python',95),row(2,'Python',94),row(3,'SQL',65)]
    selected=intelligence.optimize(rows,{'required':['Python','SQL'],'preferred':[],'unspecified':[]},2)
    assert {r['id'] for r in selected}=={1,3}

def test_full_backup_restore(client):
    client.put('/api/profile',json={'name':'Test'})
    item=client.post('/api/items',json={'kind':'Skill','title':'Python','status':'Completed'}).json()['id']
    ver=client.post('/api/records/version',json={'name':'Resume','content':{'text':'Test'}}).json()['id']
    client.post('/api/records/application',json={'name':'Company','content':{'company':'Company','role':'Intern','status':'Saved','resume_id':ver}})
    client.post('/api/records/comparison',json={'name':'Analysis','content':{'files':[]}})
    b=client.get('/api/backup').json()
    client.delete(f'/api/items/{item}')
    r=client.post('/api/restore',json=b); assert r.status_code==200
    assert (db.DB.parent/r.json()['snapshot']).is_file()
    assert client.get('/api/backup').json()==b

def test_restore_rejects_invalid_and_rolls_back(client):
    client.post('/api/items',json={'kind':'Skill','title':'Python'})
    b=client.get('/api/backup').json()
    assert client.post('/api/restore',json={}).status_code==422
    invalid={**b,'items':b['items']*2}
    assert client.post('/api/restore',json=invalid).status_code==422
    assert client.get('/api/backup').json()==b

def test_current_migration_preserves_records(tmp_path,monkeypatch):
    from migrate import migrate
    from main import ready
    src=tmp_path/'original.db'; dst=tmp_path/'target.db'
    monkeypatch.setattr(db,'DB',src); ready()
    db.add_application('Legacy','Intern','Saved','')
    with db.connect() as c: c.execute("INSERT INTO studio_records(kind,name,content) VALUES ('application','Existing','{}')")
    before=src.read_bytes()
    monkeypatch.setattr(db,'DB',dst); migrate(src)
    with db.connect() as c: assert c.execute('SELECT count(*) FROM studio_records').fetchone()[0]==1
    assert src.read_bytes()==before

def test_legacy_migration(tmp_path,monkeypatch):
    from migrate import migrate
    src=tmp_path/'legacy.db'; dst=tmp_path/'target.db'
    monkeypatch.setattr(db,'DB',src); db.init(); db.add_application('Legacy','Intern','Saved',''); db.save_version('Engineer','Test resume')
    before=src.read_bytes(); monkeypatch.setattr(db,'DB',dst); migrate(src)
    with db.connect() as c: assert c.execute('SELECT count(*) FROM studio_records').fetchone()[0]==2
    assert src.read_bytes()==before
    with pytest.raises(ValueError): migrate(src)

def test_refinement_and_eligibility():
    from resumefit.editor import controls
    assert controls('compact, keep 2 certifications and 0 badges')=={'template':'Compact ATS','max_certifications':2,'max_badges':0}
    checks=intelligence.eligibility('2026 batch',{},[{'kind':'Education','status':'Completed','details':'2022–2026','meta':{'graduation_year':'2026'}}])
    assert checks[0]['status']=='Match'

def test_semantic_fallback(client,monkeypatch):
    from resumefit import matching
    def unavailable(): raise RuntimeError('not available')
    monkeypatch.setattr(matching,'embedding_model',unavailable)
    client.post('/api/items',json={'kind':'Project','title':'Python','skills':'Python','status':'Completed'})
    r=client.post('/api/tailor',json={'jd':'Required: Python','semantic':True}).json()
    assert r['semantic'] is False and r['warning']

def test_rewrite_review(client,monkeypatch):
    from resumefit import llm
    monkeypatch.setattr(llm,'suggest',lambda *a:'Built Python and AWS with 99% accuracy.')
    r=client.post('/api/rewrite',json={'text':'Built Python prototype.'}).json()
    assert r['blocked'] and r['review_required'] and 'AWS' in r['issues']['unverified skills']


def test_skill_evidence_and_or(client):
    client.post('/api/items',json={'kind':'Skill','title':'Programming','details':'Python, SQL, TensorFlow','status':'Completed'})
    r=client.post('/api/tailor',json={'jd':'Company: Example\nRole: Junior Engineer\nRequired: Python, SQL, TensorFlow or PyTorch','semantic':False}).json()
    assert r['role']=='Junior Engineer' and r['company']=='Example'
    assert r['match']==100 and not r['gaps']
    assert ['PyTorch','TensorFlow'] in r['alternatives']['required']


def test_import_protection(client):
    client.put('/api/profile',json={'name':'Existing Name','email':'existing@example.org'})
    assert client.post('/api/import',files={'file':('certificate.txt',b'Training completion certificate','text/plain')}).status_code==422
    payload={'profile':{'name':'Wrong Name','email':'wrong@example.org'},'items':[{'kind':'Skill','title':'Python','status':'Completed'}]}
    assert client.post('/api/import/reviewed',json=payload).json()['accepted']==1
    assert client.post('/api/import/reviewed',json=payload).json()['accepted']==0
    assert client.get('/api/portfolio').json()['profile']['name']=='Existing Name'


def test_protected_rewrite():
    from resumefit import resume
    source='Example Candidate\nc@example.org\n\nPROFILE\nBuilt Python applications.\n\nPROJECTS\nProject A\n- Built a prototype.\n\nCERTIFICATIONS\nCourse A'
    slots=resume.rewrite_slots(source)
    assert set(slots)=={4,8}
    candidate=resume.apply_rewrite(source,{'4':'**Developed Python applications.**'})
    assert candidate.startswith('Example Candidate\nc@example.org') and '**' not in candidate
    assert not resume.protected_changes(candidate,source)
    with pytest.raises(ValueError): resume.apply_rewrite(source,{'0':'Other name'})


def test_preview_and_optional_jd(client):
    source='Example Candidate\nc@example.org\n\nPROFILE\nPython developer.\n\nSKILLS\nPython'
    result=client.post('/api/render',json={'text':source}).json()
    assert result['pages']==1 and len(result['images'])==1
    result=client.post('/api/evaluate',json={'text':source,'jd':''}).json()
    assert result['match'] is None


def test_upload_fingerprint(client):
    data=b'Example Candidate\nSKILLS\nPython\nEDUCATION\nDegree'
    a=client.post('/api/upload',files={'file':('a.txt',data,'text/plain')}).json()
    b=client.post('/api/upload',files={'file':('b.txt',data,'text/plain')}).json()
    assert a['fingerprint']==b['fingerprint'] and a['resume_like']
