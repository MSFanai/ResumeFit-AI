# Matching evaluation

Run `python benchmarks/run.py` from the project root. The eight hand-constructed cases are stored in `benchmarks/matching_cases.json`; each specifies an expected greater-than or equal relationship between two document coverage scores. These are deterministic test fixtures, not actual applicant resumes, employer evaluations or an independent held-out dataset.

| Case | A | B | Expected outcome |
|---|---:|---:|---|
| AI versus software role | 100 | 0 | A > B |
| Software versus AI role | 100 | 0 | A > B |
| Alternative framework | 100 | 100 | A = B |
| Required outweighs preferred | 67 | 33 | A > B |
| Negated skill | 100 | 0 | A > B |
| Exact token boundary | 100 | 0 | A > B |
| Equivalent acronyms | 100 | 100 | A = B |
| Education is not a technical skill | 100 | 0 | A > B |

All eight expected relationships passed in the delivery environment. Separate automated tests also check role-specific portfolio ranking, planned exclusion and credential-topic relevance. These results do not validate live MiniLM performance, broad job-description extraction accuracy, real-world hiring outcomes or resume quality. For an independent assessment, collect diverse job descriptions and anonymized resumes, label requirement groups and evidence with human reviewers, reserve a held-out evaluation set, and report requirement precision/recall, pairwise ranking agreement and top-k relevance. Do not tune against the held-out cases.
