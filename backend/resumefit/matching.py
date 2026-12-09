import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from functools import lru_cache

SKILLS = 'Python|Java|C++|C#|SQL|JavaScript|TypeScript|HTML|CSS|React|Node.js|FastAPI|Flask|Django|Spring Boot|Git|Docker|Kubernetes|Linux|AWS|Azure|GCP|MongoDB|SQLite|MySQL|PostgreSQL|Pandas|NumPy|scikit-learn|TensorFlow|PyTorch|Keras|OpenCV|YOLO|NLP|LLM|RAG|LangChain|LangGraph|MLflow|Ollama|Sentence Transformers|Hugging Face|Machine Learning|Deep Learning|Computer Vision|Data Science|Data Analysis|Statistics|Prompt Engineering|Vector Database|REST API|CI/CD|MLOps|Generative AI|Transformers|Fine-tuning|Feature Engineering|Model Evaluation|Agentic AI|Redis|Spark|Airflow|Object-Oriented Programming|Data Structures and Algorithms|Software Testing'.split('|')

ALIASES={'NLP':['natural language processing'],'LLM':['large language models','large language model','LLMs'],'RAG':['retrieval augmented generation','retrieval-augmented generation'],'scikit-learn':['sklearn'],'Generative AI':['GenAI','Gen AI'],'JavaScript':['JS'],'PostgreSQL':['Postgres'],'REST API':['REST APIs','RESTful API'],'AWS':['Amazon Web Services'],'Machine Learning':['ML','machine-learning','AI/ML','AI / ML'],'Deep Learning':['deep-learning'],'Model Evaluation':['model testing','evaluation of models'],'Object-Oriented Programming':['OOP','object oriented programming'],'Data Structures and Algorithms':['DSA','data structures and algorithms']}
def contains(text,term):
    if any(re.search(r'(?<![\w])'+re.escape(a)+r'(?![\w])',text,re.I) for a in ALIASES.get(term,[])): return True
    return bool(re.search(r'(?<![\w])'+re.escape(term)+r'(?![\w])',text,re.I))

def extract(text, extra=()):
    terms={s.casefold():s for s in SKILLS}
    aliases={a.casefold():canonical for canonical,values in ALIASES.items() for a in values}
    for raw in extra:
        s=raw.strip(); canonical=aliases.get(s.casefold(),s)
        if canonical: terms.setdefault(canonical.casefold(),canonical)
    return sorted([s for s in terms.values() if contains(text,s)],key=str.casefold)

def eligible(row):
    return row['status']=='Completed' or (row['kind'] in ('Project','Experience','Education') and row['status']=='Ongoing')

def document(row):
    meta=row.get('meta') or {}
    return ' '.join([row.get('title',''),row.get('details',''),row.get('skills',''),*[str(meta.get(k,'')) for k in ('features','contributions','achievements','specialization','category')]])

def affirmative_text(text):
    # Conservative line-level exclusion, not a full linguistic entailment model.
    return '\n'.join(line for line in text.splitlines() if not re.search(r'\b(?:no experience|not familiar|not proficient|not yet|plan to learn|want to learn|learning goal|intend to learn|not experienced)\b',line,re.I))

def evidence_skills(row,extra=()):
    # Only user-maintained completed/ongoing evidence, never the job description.
    if not eligible(row): return []
    if row['kind'] in ('Skill','Project','Experience'):
        text=document(row)
    else:
        text=row.get('skills','')
    # Do not turn explicit learning plans or negated claims into evidence.
    text=affirmative_text(text)
    return extract(text,extra)


@lru_cache(maxsize=1)
def embedding_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', local_files_only=True)

@lru_cache(maxsize=512)
def embedding(text):
    return embedding_model().encode(text,normalize_embeddings=True)

class SemanticUnavailable(RuntimeError):
    pass

def similarities(query,docs,semantic=False):
    if not docs: return []
    try:
        x=TfidfVectorizer(ngram_range=(1,2), token_pattern=r'(?u)\b\w[\w+#.-]*').fit_transform([query,*docs])
        scores=cosine_similarity(x[:1],x[1:])[0]
    except ValueError:
        scores=[0.0]*len(docs)
    if semantic:
        try:
            q=embedding(query)
            scores=[.55*float(a)+.45*max(0,min(1,float(embedding(d)@q))) for a,d in zip(scores,docs)]
        except Exception as e:
            raise SemanticUnavailable('Local embedding inference failed') from e
    return list(scores)

def analyze(jd,rows,semantic=False,requirement_units=None):
    extras=[s.strip() for r in rows for s in r['skills'].split(',') if s.strip()]
    required=sorted({term for opt,_ in requirement_units for term in opt},key=str.casefold) if requirement_units is not None else extract(jd,extras)
    units=requirement_units if requirement_units is not None else [([term],1) for term in required]
    evidence=[r for r in rows if eligible(r)]
    # User-maintained positive evidence from eligible records only.
    known={s.casefold() for r in evidence for s in evidence_skills(r,extras)}
    matched=[s for s in required if s.casefold() in known]
    gaps=[s for s in required if s.casefold() not in known]
    ranked=[]
    active=[r for r in rows if eligible(r)]
    active_sims=iter(similarities(jd,[document(r) for r in active],semantic))
    for r in rows:
        sim=next(active_sims) if eligible(r) else 0.0
        evidence={t.casefold() for t in evidence_skills(r,extras)}
        hits=[s for s in required if s.casefold() in evidence]
        # Credential titles establish topic relevance, not hands-on skill evidence.
        topics=[s for s in required if contains(affirmative_text(document(r)),s)] if eligible(r) and r['kind'] in ('Certification','Badge') else []
        overlap=sum(w for opt,w in units if any(t in hits or t in topics for t in opt))/max(1,sum(w for _,w in units))
        ranked.append({**r,'relevance':round(100*(.40*sim+.60*overlap),1),'eligible':eligible(r),'matched_terms':hits,'topic_terms':topics})
    ranked.sort(key=lambda r:r['relevance'],reverse=True)
    return dict(required=required,matched=matched,gaps=gaps,match=round(100*len(matched)/len(required)) if required else None,ranked=ranked)
