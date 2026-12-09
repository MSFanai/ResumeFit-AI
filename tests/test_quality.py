import json,sys
from pathlib import Path
import pytest,requests
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resumefit import intelligence,editor,writing,llm,resume,matching,preparation
from test_api import client

SOURCE='Candidate\nc@example.org\n\nPROFILE\nHave worked on academic Python projects.\n\nSKILLS\n- Python\n\nPROJECTS\nProject A\n- Worked on a Python prototype.\n\nEDUCATION\nDegree\n\nCERTIFICATIONS\n- Course A'

@pytest.mark.parametrize('jd,company,role',[
 ('About Us\nHoneywell Technologies is a global, pure-play automation company.','Honeywell Technologies',''),
 ('We are looking for a passionate and curious AI / ML Intern who is eager to learn.','','AI / ML Intern'),
 ('At Example Technologies, we build software.\nJunior Software Engineer','Example Technologies','Junior Software Engineer'),
 ('We are looking for someone to work alongside a senior software engineer.','',''),
 ('Company: Acme\nRole: Engineer','Acme','Engineer'),
])
def test_opportunity(jd,company,role):
    assert intelligence.opportunity(jd)==dict(company=company,role=role)

def test_structure_preserves_evidence():
    settings=editor.controls('Do not remove badges. Move projects before skills and keep two projects.')
    assert 'hide' not in settings and settings['max_projects']==2
    result=editor.reorder(SOURCE,settings)
    assert result.index('PROJECTS')<result.index('SKILLS')
    assert result.startswith('Candidate\nc@example.org')
    assert sorted(result.split())==sorted(SOURCE.split())

def test_summary_grounded():
    rows=[{'kind':'Skill','title':'Python','skills':'Python','details':'','status':'Completed'},{'kind':'Skill','title':'AWS','skills':'AWS','details':'','status':'Planned'}]
    result=writing.summary({'summary':'Computer Engineering graduate.'},rows,'Required: Python, AWS')
    assert 'Python' in result and 'AWS' not in result

def test_model_edits_scoped_and_filtered(monkeypatch):
    class Reply:
        def raise_for_status(self): pass
        def json(self): return {'model':'qwen2.5:3b','response':json.dumps({'replacements':{'4':'Contributed to academic Python projects.','11':'Deployed Python on AWS with 99% accuracy.','0':'Wrong name'}})}
    monkeypatch.setattr(llm.requests,'post',lambda *a,**kw:Reply())
    result=llm.suggest(SOURCE,'Required: Python','Improve only my summary.')
    assert 'Contributed to academic Python projects.' in result['text']
    assert 'Worked on a Python prototype.' in result['text'] and 'AWS' not in result['text']
    assert not resume.protected_changes(result['text'],SOURCE)
    assert '2 model edit(s) rejected' in result['explanation']

def test_fallback_transparent(client,monkeypatch):
    def offline(*a,**kw): raise requests.ConnectionError('offline')
    monkeypatch.setattr(llm.requests,'post',offline)
    r=client.post('/api/rewrite',json={'text':SOURCE,'instruction':'Improve professional wording'}).json()
    assert r['mode']=='deterministic_fallback' and not r['blocked'] and r['changed']
    assert 'Ollama unavailable' in r['explanation']
    assert not resume.protected_changes(r['text'],SOURCE)

def test_no_change_explained(monkeypatch):
    class Reply:
        def raise_for_status(self): pass
        def json(self): return {'response':'{"replacements":{}}'}
    monkeypatch.setattr(llm.requests,'post',lambda *a,**kw:Reply())
    source=SOURCE.replace('Have worked on academic Python projects.','Academic Python project experience.').replace('Worked on a Python prototype.','Python prototype.')
    r=llm.suggest(source,'','Polish wording')
    assert r['text']==source and 'No safe wording change' in r['explanation']

def test_structural_prompt_redirect(monkeypatch):
    def must_not_call(*a,**kw): pytest.fail('Structural-only request called Ollama')
    monkeypatch.setattr(llm.requests,'post',must_not_call)
    r=llm.suggest(SOURCE,'','Move projects before skills')
    assert r['text']==SOURCE and 'Apply safe controls' in r['explanation']

def test_career_personalization():
    r=preparation.prepare(SOURCE,'Company: Acme\nRole: Junior Engineer\nRequired: Python, AWS')
    assert 'Acme' in r['cover_letter'] and 'Junior Engineer' in r['cover_letter'] and 'Python' in r['cover_letter']
    assert 'AWS' not in r['cover_letter']
    assert {q['category'] for q in r['questions']}=={'Technical','Project','HR'}

def test_role_specific_ranking():
    rows=[{'id':1,'kind':'Project','title':'AI classifier','skills':'Python, Machine Learning','details':'Academic classifier','status':'Completed'}, {'id':2,'kind':'Project','title':'Java API','skills':'Java, Spring Boot, SQL','details':'Academic API','status':'Completed'}, {'id':3,'kind':'Project','title':'Planned cloud project','skills':'AWS','details':'AWS','status':'Planned'}]
    assert intelligence.analyze('Required: Python, Machine Learning',rows,{},False)['ranked'][0]['id']==1
    assert intelligence.analyze('Required: Java, Spring Boot, SQL',rows,{},False)['ranked'][0]['id']==2
    assert intelligence.analyze('Required: AWS',rows,{},False)['match']==0

def test_api_target_and_manual_override(client):
    r=client.post('/api/tailor',json={'jd':'About Us\nHoneywell Technologies is a global automation company.\nWe are hiring an AI Engineer.','semantic':False}).json()
    assert r['company']=='Honeywell Technologies' and r['role']=='AI Engineer'
    r=client.post('/api/tailor',json={'jd':'Company: Acme\nRole: Engineer','company':'Manual Company','role':'Manual Role','semantic':False}).json()
    assert r['company']=='Manual Company' and r['role']=='Manual Role'

def test_credential_topic_not_skill_credit(client):
    client.post('/api/items',json={'kind':'Certification','title':'Fundamentals of Deep Learning','status':'Completed'})
    r=client.post('/api/tailor',json={'jd':'Required: Deep Learning','semantic':False}).json()
    assert 'Fundamentals of Deep Learning' in r['text']
    assert r['match']==0 and 'Deep Learning' in r['gaps']
    assert r['ranked'][0]['topic_terms']==['Deep Learning'] and not r['ranked'][0]['matched_terms']

def test_ignore_company_marketing_and_inline_groups():
    req=intelligence.requirements('About Us\nOur products use React and Docker.\nRequired: Python; Preferred: SQL\nBenefits\nAWS training is provided.')
    assert req=={'required':['Python'],'preferred':['SQL'],'unspecified':[]}
