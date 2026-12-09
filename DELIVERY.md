# ResumeFit AI — final consolidated source delivery

Foundation: the previous corrected ResumeFit AI source package, incorporating the user's Windows TypeScript/Vite fixes. The four-page React/FastAPI interface, local SQLite schema, Vite 6.4.6 lockfile and installed-model compatibility are retained. No personal records, database, virtual environment, installed model or node_modules are included.

## Latest six improvement areas

1. Opportunity extraction: explicit company/role labels, common job title headings and prose (including the supplied Honeywell and AI/ML internship examples); uncertain names remain blank for manual confirmation. Requirements parsing separates inline required/preferred headings, ignores common marketing/benefit sections and avoids treating education lists as technical skills.
2. Resume writing: conservative wording improvements at tailoring time, an evidence-based summary using relevant selected qualifications, and more focused local Qwen instructions. AI cannot edit identity, credential names, education, skills or section headings through the wording endpoint.
3. Prompt handling: supports scoped prose refinement, explicit section moves, project/credential counts, section exclusions and layout instructions. Unrecognized structural requests preserve the current frontend draft. Structural-only prompts receive guidance to use safe controls. This is not unrestricted natural-language document editing.
4. Transparency: AI review shows the actual provider, changes, rejected edit counts, fallback and no-change explanations. Independent line checks reject detected unsupported metrics, skills, protected-field edits and certain claim/limitation changes. Human review is still required; these heuristics cannot establish factual correctness.
5. Matching: more weight on documented skill overlap; planned records do not influence eligible similarity; credential topic relevance is distinguished from skill evidence. Analyzer shows matched requirements as well as gaps. Added a reproducible synthetic pairwise benchmark.
6. Career preparation: personalized role/company cover-letter drafts with selected skill and project evidence; technical, project and HR interview questions and answer guidance. This uses deterministic local evidence, not an external generative service.

Prior corrections retained: safe profile import and duplicate checks, planned qualification exclusion, backup and restore, integrated rendered PDF preview, DOCX export and layout controls, non-resume document warnings, application tracking, four-page navigation and light/dark themes.

## Executed checks in delivery environment

- `python -m pytest -q tests`: **32 passed** (16 previous tests + 16 new test cases), temporary SQLite databases and mocked model responses where applicable.
- `python benchmarks/run.py`: **8/8 synthetic pairwise expectations met**. See EVALUATION.md; not a real-world accuracy percentage.
- TypeScript transpile/syntax check: zero errors. This is not full type checking.
- Existing lockfile retained. No additional dependencies or schema changes.

## Remaining release verification

Full frontend type checking and Vite production build could not be executed: the exact npm dependencies are not cached in the delivery environment. Run npm ci and npm run build locally. The new live Ollama wording pipeline and MiniLM ranking must be checked on the user's installed models; mocked and lexical tests do not establish live-model quality. Verify the existing database and document exports after local upgrade. Previous Windows test/build/audit results do not automatically establish the new source's results.

Limitations: job descriptions with ambiguous company/title wording or complex Boolean requirements can need manual correction; no real-world labeled corpus validates scoring or ranking; coverage and ATS checks are heuristics, not employer scores. AI edits are constrained and require human review. Local rule fallback handles limited phrases, not arbitrary rewriting. DOCX pagination may differ from PDF; PDF preview uses rendered page images, not PDF.js. No new database migration is necessary for the current installed React/FastAPI project. This is the final consolidated source candidate, not a claim of completed live release acceptance or every previously discussed optional feature.
