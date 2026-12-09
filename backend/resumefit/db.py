import sqlite3, json
from contextlib import contextmanager
from pathlib import Path
DB = Path(__file__).resolve().parents[2] / 'data' / 'portfolio.db'

@contextmanager
def connect():
    DB.parent.mkdir(parents=True,exist_ok=True)
    con = sqlite3.connect(DB,timeout=30)
    con.row_factory = sqlite3.Row
    try:
        with con: yield con
    finally: con.close()

def init():
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS profile (id INTEGER PRIMARY KEY, payload TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS items (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL, details TEXT NOT NULL, skills TEXT NOT NULL, status TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS applications (id INTEGER PRIMARY KEY, company TEXT, role TEXT, status TEXT, link TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS versions (id INTEGER PRIMARY KEY, role TEXT, content TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP);''')
    migrate()

def profile():
    with connect() as c:
        row=c.execute('SELECT payload FROM profile WHERE id=1').fetchone()
        return json.loads(row[0]) if row else {}

def save_profile(data):
    with connect() as c: c.execute('INSERT OR REPLACE INTO profile VALUES (1,?)',(json.dumps(data),))

def items():
    with connect() as c: return [dict(r) for r in c.execute('SELECT * FROM items ORDER BY id')]

def save_item(kind,title,details,skills,status,id=None):
    if not title.strip(): raise ValueError('Title required')
    with connect() as c:
        if id is None: c.execute('INSERT INTO items(kind,title,details,skills,status) VALUES (?,?,?,?,?)',(kind,title,details,skills,status))
        else: c.execute('UPDATE items SET kind=?,title=?,details=?,skills=?,status=? WHERE id=?',(kind,title,details,skills,status,id))

def delete_item(id):
    with connect() as c: c.execute('DELETE FROM items WHERE id=?',(id,))

def add_application(company,role,status,link):
    with connect() as c: c.execute('INSERT INTO applications(company,role,status,link) VALUES (?,?,?,?)',(company,role,status,link))

def update_application(id,status):
    with connect() as c: c.execute('UPDATE applications SET status=? WHERE id=?',(status,id))

def history(kind):
    if kind not in ('applications','versions'): raise ValueError('Invalid table')
    with connect() as c: return [dict(r) for r in c.execute(f'SELECT * FROM {kind} ORDER BY id DESC')]

# Additive migration; existing v0.2 data remains readable.
def migrate():
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS comparisons (id TEXT PRIMARY KEY, name TEXT NOT NULL, content TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, role TEXT NOT NULL, description TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP);''')
        cols={r[1] for r in c.execute('PRAGMA table_info(applications)')}
        for col in ('notes','deadline','work_mode','salary','follow_up'):
            if col not in cols: c.execute(f"ALTER TABLE applications ADD COLUMN {col} TEXT DEFAULT ''")
        cols={r[1] for r in c.execute('PRAGMA table_info(versions)')}
        if 'template' not in cols: c.execute("ALTER TABLE versions ADD COLUMN template TEXT DEFAULT 'Professional Navy'")

def save_application(company,role,status,link='',notes='',deadline='',work_mode='',salary='',follow_up='',id=None):
    if not company.strip() or not role.strip(): raise ValueError('Company and role required')
    with connect() as c:
        args=(company.strip(),role.strip(),status,link.strip(),notes,deadline,work_mode,salary,follow_up)
        if id is None:
            existing=c.execute('SELECT id FROM applications WHERE lower(trim(company))=lower(?) AND lower(trim(role))=lower(?) AND lower(trim(coalesce(link,\'\')))=lower(?)', (args[0],args[1],args[3])).fetchone()
            if existing: raise ValueError(f'Duplicate application (ID {existing[0]}). Edit the existing record instead.')
            c.execute('INSERT INTO applications(company,role,status,link,notes,deadline,work_mode,salary,follow_up) VALUES (?,?,?,?,?,?,?,?,?)',args)
        else: c.execute('UPDATE applications SET company=?,role=?,status=?,link=?,notes=?,deadline=?,work_mode=?,salary=?,follow_up=? WHERE id=?',(*args,id))

def delete_application(id):
    with connect() as c: c.execute('DELETE FROM applications WHERE id=?',(id,))

def save_comparison(id,name,content):
    with connect() as c: c.execute('INSERT OR IGNORE INTO comparisons(id,name,content) VALUES (?,?,?)',(id,name,content))

def comparisons():
    with connect() as c: return {r['id']:{'name':r['name'],'text':r['content']} for r in c.execute('SELECT * FROM comparisons ORDER BY created,id')}

def delete_comparison(id=None):
    with connect() as c:
        if id is None: c.execute('DELETE FROM comparisons')
        else: c.execute('DELETE FROM comparisons WHERE id=?',(id,))

def save_job(role,description):
    with connect() as c: c.execute('INSERT INTO jobs(role,description) VALUES (?,?)',(role,description))

def jobs():
    with connect() as c: return [dict(r) for r in c.execute('SELECT * FROM jobs ORDER BY id DESC')]

def delete_job(id):
    with connect() as c: c.execute('DELETE FROM jobs WHERE id=?',(id,))

def delete_version(id):
    with connect() as c: c.execute('DELETE FROM versions WHERE id=?',(id,))

def save_version(role,content,template='Professional Navy'):
    with connect() as c: c.execute('INSERT INTO versions(role,content,template) VALUES (?,?,?)',(role,content,template))
