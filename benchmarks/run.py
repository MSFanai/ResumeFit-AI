"""Reproducible synthetic pairwise coverage checks. Not a real-world accuracy metric."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resumefit import intelligence,matching

def evaluate_case(case):
    groups=intelligence.requirements(case['jd']); alts=intelligence.alternatives(case['jd'],groups)
    def score(text):
        return intelligence.coverage(groups,{s.casefold() for s in matching.extract(matching.affirmative_text(text))},alts)
    a,b=score(case['better']),score(case['worse'])
    passed=a is not None and b is not None and (a>b if case['expected']=='greater' else a==b)
    return a,b,passed

def cases(): return json.loads(Path(__file__).with_name('matching_cases.json').read_text())

if __name__=='__main__':
    results=[]
    for case in cases():
        a,b,passed=evaluate_case(case); results.append(passed)
        print(f"{'PASS' if passed else 'FAIL'} {case['name']}: {a} vs {b}")
    print(f'{sum(results)}/{len(results)} synthetic pairwise expectations met')
    raise SystemExit(0 if all(results) else 1)
