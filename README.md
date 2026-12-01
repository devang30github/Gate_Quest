# GATE QUEST — DA 2027

A static, dependency-free study game for short, interruptible learning sessions. Version 1.5. All practice questions are original, not official GATE PYQs. There is no backend, no API key and no build step required to run the site.

## Run and publish

1. Extract the ZIP into a folder named `gate-quest`.
2. For local use, open `index.html` in Chrome, Edge or Firefox. If your browser blocks local storage on file URLs, run `python -m http.server 8000` in the folder and open `http://localhost:8000` instead.
3. On GitHub, create a new public repository called `gate-quest`. Upload **the contents** of the extracted folder, with `index.html` at the repository root. Or run these commands from that folder (replace YOUR_USERNAME):

```bash
git init
git add .
git commit -m "GATE Quest v1"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/gate-quest.git
git push -u origin main
```

4. Go to repository **Settings → Pages → Build and deployment → Deploy from a branch → main → /(root) → Save**. GitHub will display the published URL. Open that URL from your phone or laptop. No extra service or subscription is needed for a public GitHub Pages repository.

## Study features

- Choose any individual subject and topic, all subjects, or any custom subset.
- Searchable concept and formula library with definitions, conditions, recognition cues, misconceptions and worked examples.
- Concept recall, formula forge (self-graded with math-symbol keyboard), pattern recognition, true/false traps, guided problems with two progressive hints, independent practice, mixed sessions and weakness review.
- MCQ, MSQ and numerical answer practice; tests hide feedback until submission, support skipping and revisiting questions, optional countdown, and GATE-style negative marking. These custom tests are not calibrated full GATE mocks.
- Save and resume a session; local XP, due dates, error notebook, subject/topic progress and recent session history.
- Correct unaided answers use a 1/3/7/14-day review interval. Incorrect answers are eligible for immediate weak-item review and become due in ten minutes. Correct hinted answers are due after one day. The algorithm is a simple heuristic, not a proven mastery estimator.
- Export/import a JSON progress backup. Data is stored in your browser, not on a server. **Laptop and phone do not sync automatically.** Transfer backups manually; different origins (local vs Pages) also have separate storage. Don't commit your personal backup to a public repo.

## Content inventory

| Subject | Concept/formula cards | Original objective problems |
|---|---:|---:|
| Probability and Statistics | 56 | 226 |
| Linear Algebra | 71 | 236 |
| Calculus and Optimization | 54 | 249 |
| Programming, DSA | 110 | 411 |
| DBMS and Warehousing | 128 | 478 |
| Machine Learning | 83 | 313 |
| Artificial Intelligence | 77 | 294 |
| General Aptitude | 96 | 457 |
| **Total** | **675** | **2664** |

Each card also powers concept recall, rule recall, method identification and two true/false prompts (positive and misconception). These are derived activities, not additional unique independent problems. Many numerical exercises are parameterized variants of the same method. Probability, Linear Algebra, Calculus, Machine Learning and AI cover all major named topic groups in the official syllabus. Programming and DSA also covers every named syllabus group. DBMS and Warehousing now also represents every major named syllabus group, including SQL and data transformation. General Aptitude now represents all four named syllabus sections (verbal, quantitative, analytical and spatial). Version 1.5 adds 80 cards and 432 questions to General Aptitude only, including 52 original visual questions; all v1.4 IDs and records are unchanged. This is NOT an exhaustive list of every possible theorem, formula, question pattern or GO Classes-level exercise. Some areas (e.g., advanced inference, complex graph/SQL problems, more varied spatial diagrams, multi-concept questions) need deeper banks. Pattern items ask for the best available method; some problems have multiple legitimate solution approaches. Self-graded recall does not prove mastery. All keys are authored or calculated; the entire bank has not received independent expert review.

## Source and syllabus alignment

Official IIT Madras GATE 2027 syllabus checked on 30 Nov 2026 (IST):
- DA: https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/DA_GATE2027_Syllabus.pdf
- GA: https://gate2027.iitm.ac.in/static/doc/GATE2027_Syllabus/GA_GATE2027_Syllabus.pdf
- Official paper/answer-key archive (2026): https://gate2026.iitg.ac.in/QPs-answer-keys.html
- Official 2024/2025 papers and keys: https://gate2026.iitg.ac.in/download.html

Further study resources (not claimed as line-by-line source verification): OpenStax Introductory Statistics 2e, MIT OCW 18.06 Linear Algebra, UC Berkeley CS188 textbook. Links are available in the app. GO Classes subscription content has not been accessed or copied. Official paper links are provided in lieu of an integrated, tagged PYQ bank.

## Recommended usage

At permitted office downtime, open Quick Play for 5 or 10 items. For focused study, choose Probability & Statistics → a topic → Formula Forge or Guided Problems. At home, attempt independent practice and official or GO Classes questions without hints. Use mistakes to identify what to revisit. For actual timed mocks use the official papers/keys or your existing course.

## Files and editing

- `index.html`, `css/style.css`, `js/app.js`: app shell, responsive interface, session and progress logic.
- `data/*.txt`: human-editable source banks, pipe-separated fields; section headers start with `# `. The advanced bank has separate format documented in its header.
- `tools/build_data.py`: standard-library Python compiler and parameterized exercise generator. Run `python tools/build_data.py` after updating the source banks. It checks unique IDs, option structures and numerical keys and writes `data/content.js`.
- `data/content.js`: generated browser bundle; committed so GitHub Pages needs no build step.
- `data/ga-figures/*.svg`: original generated charts, maps, plots, nets and spatial diagrams. The compiler generates these assets; keep them with the bundle.
- Stable IDs depend on subject/card title. Avoid renaming existing titles when expanding content, or previously saved progress will no longer match those cards.

## Verification scope

Version 1.5 preserves all v1.4 records exactly; GA prompt and global ID uniqueness, question schema, SVG XML parsing, JavaScript syntax and archive integrity were checked. A targeted 360px Chromium test passed for subject navigation, image display, answer feedback, results and mistake review using inlined assets and simulated storage because ordinary navigation is blocked. Live hosting, relative image loading in the actual deployment and real persistent browser storage remain untested. The authored material has not been independently expert-reviewed.

Version 1.4 passed schema/uniqueness checks, JavaScript syntax checks and exact record comparison against v1.3. 131 new SQL questions were executed in SQLite and independently checked with Python calculations. No new browser end-to-end test was performed. Version 1.3 passed schema/uniqueness checks, JavaScript syntax checks and exact record comparison against v1.2. 120 generated Python output questions were executed to verify the expected values. Generated weighted-graph shortest-path keys were cross-checked with independent relaxation algorithms. No new browser smoke test was run for v1.3. In the original version, an inline Chromium smoke test passed for dashboard, formula recall, symbol keyboard, pause/resume, mistake tracking, mixed-subject test scoring, progress, library search and 360px mobile layout. The execution environment blocks normal local/loopback navigation, so the browser test used in-memory simulated local storage. Real storage across reloads and GitHub deployment were not tested. Test those in your own browser after extraction. The source files are included for easy corrections and expansion.
