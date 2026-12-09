"""Copy a legacy SQLite database without modifying it. Run before launching app."""
import argparse,sqlite3,json
from pathlib import Path
from resumefit import db
from main import ready

def migrate(source):
    source=Path(source).resolve(); target=db.DB.resolve()
    if not source.is_file(): raise ValueError('Source database does not exist')
    if source==target or target.exists(): raise ValueError('Destination already exists; move it to a backup first')
    target.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(source.as_uri()+'?mode=ro',uri=True) as src,sqlite3.connect(target) as dst: src.backup(dst)
    with sqlite3.connect(target) as c:
        current=c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='studio_records'").fetchone()
    ready()
    if current:
        print('Current database copied:',target); return
    with db.connect() as c:
        for kind,table in [('application','applications'),('version','versions'),('comparison','comparisons')]:
            for row in c.execute('SELECT * FROM '+table).fetchall():
                r=dict(row)
                if kind=='application': content={**r,'date':(r.get('created') or '')[:10]}; name=f"{r.get('company')} · {r.get('role')}"
                elif kind=='version': content={'text':r['content'],'role':r['role'],'template':{'Classic':'Executive Classic','Compact':'Compact ATS'}.get(r.get('template'),r.get('template') or 'Professional Navy'),'settings':{}};name=r['role'] or 'Imported resume'
                else: content={'files':[{'name':r['name'],'text':r['content']}],'jd':'','results':[]};name=r['name']
                c.execute('INSERT INTO studio_records(kind,name,content) VALUES(?,?,?)',(kind,name,json.dumps(content)))
    print('Migration complete:',target)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('source');migrate(parser.parse_args().source)
