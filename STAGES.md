# SkillGraph development log

Run commands from the project root with the environment activated. Each stage names its output and a check.

## 01 · Frame the decision

Input is a target occupation, optional industry, known tools and a budget of one to three new tools. Output is an unordered set. Current occupation is omitted because a title cannot establish proficiency. All tools count equally toward the budget.

## 02 · Rebuild the local sample

Run `python build.py` with companies/postings.csv and template.html present. The existing prototype builder also regenerates Compass.html. Both Compass.html and sample.json contain excerpts and should stay local.

The first matching role phrase determines the label. Dates use listed_time in UTC. Discard empty descriptions and retain the first globally unique lowercased, whitespace-normalized description. Check the console for 1,867 distinct descriptions and 1,500 containing recognized tools.

## 03 · Join and minimize

Run `python prepare.py`. Map job_id through companies/job_industries.csv and companies/industries.csv. Preserve multiple sectors without duplicating ads. Expect 1,488 ads with at least one industry. The other 12 remain in all-industry views.

Each records.json array contains role, employer fold, unique tool names and industry names. The export omits job IDs, employer names, descriptions and URLs. The application reads only this export and results.csv.

## 04 · Model tool relationships

engine.py constructs a posting-to-tool incidence representation and projects each posting onto unordered pairs. Inspect the graph for co-mentions. Calculate three candidate sets from the same ads. See RESEARCH.md for the scoring rules.

## 05 · Evaluate

Run `python experiment.py` after every data or scoring change. This rewrites results.csv. Expect 1,260 data rows from 4 profiles × 3 budgets × 7 roles × 5 folds × 3 strategies. Compare totals with the report. Do not treat repeated uses of the same ads as independent observations.

## 06 · Exercise the interface

Run `python -m unittest -v test_skillgraph` after installing requirements. Tests cover complementary tools, complete coverage, record integrity, role switching and skill selection. Run `python -m streamlit run app.py`. Manually check graph labels, narrow industry warnings, the download and phone layout before presenting.

## 07 · Release

Follow README.md for deployment. Record the Git commit, installed versions, source license and release URL when publishing. Keep new model evaluations separate from the current exploratory results.


Local verification used Python 3.12.14, Streamlit 1.68.0 and graphviz 0.21. All four automated tests passed. All 12 aggregate rows matched results.csv.

## 08 · Compare alternatives

Run python compare.py to rebuild comparison.csv from records.json. Expect 3,360 rows. Run python uncertainty.py with the original local sample.json to check profile totals and paired employer intervals. The raw sample is excluded from the shared package. Results for the original methods remain in results.csv. See the follow-up study in RESEARCH.md.

## 09 ? Define a separate cohort

Read PLAN_V3.md before running the extension. Use Python 3.12 in the project environment. The commands below are for research replication. Only requirements.txt is needed for the prepared app.

    python -m pip install -r requirements-research.txt
    python expand.py
    python labels_v3.py

The input is companies/postings.csv. The local cohort excludes original title matches, normalized duplicates and identifiable shared employer components. Expect 4,394 descriptions, including 3,526 in development. The tool cache is built from 85 explicit labels. Keep local_* files private.

## 10 ? Build language features

    python fetch_v3.py
    python semantic.py

The first command requires internet and verifies the pinned public model against SHA-256 digests. The second runs locally on CPU. Expect 20 reference vectors and development and holdout matrices with 384 columns. The script stores embeddings and a description key locally. The app uses only derived features.

## 11 ? Fit without the holdout

    python fit_v3.py

This uses only local_train.json, local_train.npz and anchors.npy. Verify 52,509 sampled preference pairs in this run. The resulting model_v3.json contains weights, detected tool lists, rounded role similarities and reference tasks. No raw passages or employer identifiers are needed to serve it.

## 12 ? Evaluate and audit

    python evaluate_v3.py
    python audit_v3.py
    python -m unittest -v test_skillgraph test_v3

Evaluation checks employer and description disjointness. holdout.csv has 960 rows, from 16 roles ? four profiles ? three budgets ? five strategies. summary_v3.json contains the holdout counts and bootstrap bounds. The audit script creates a separate local review CSV with excerpts. Never publish that file. The extension report records how the predictions were checked. Running the same test again does not create an independent data sample.

## 13 ? Release checks

All eight tests passed locally across both studies. The release omits original data, excerpts, embeddings, virtual environments and the model download. See README.md for the required deployment files. Automated Streamlit AppTest checks widget behavior, not pixel layout.

## 14 ? Phase 4 extraction review

After the extension rebuild, run python spot4.py locally to reproduce the 60 first contexts. Run python review4.py to prepare the 200-ad independent review set. Existing annotation forms are preserved. Follow REVIEW_GUIDE.md for the two-reader workflow. The documents and forms remain local. See PHASE4.md for the assistant review and separate human review status.

## 15 ? Robustness and sensitivity

Run python robust4.py and python probe4.py using the original extension caches. The former verifies the original decisions, writes robustness.json and role_influence.csv, and reports task label counts at five thresholds. The latter writes probe4.json. Neither updates the v3 model. Use the original input order for deterministic sampling. The new summary JSON files are required by the app.

## 16 ? Verification and release

Run python -m unittest -v test_phase4 test_v3 test_skillgraph. All 11 automated tests passed on this workspace. Review RELATED_WORK.md before making novelty claims. Use the Phase 4 source package to reproduce the analysis or the smaller Streamlit archive to run the prepared interface.

## 17 - Phase 5 planner

The default planner uses the existing full coverage algorithm. For each selected tool the solo count is the number of ads missing exactly that tool. Joint counts include every newly covered missing set containing that tool and another new tool. These counts overlap. The unique total is the sum over distinct missing sets weighted by the number of ads. The graph shows unnormalized pair counts. Both the graph and the Markdown export use the current filters.

Run python -m unittest -v test_planner test_phase4 test_v3 test_skillgraph. Planner tests cover overlapping contributions, empty and fully known profiles, industry filtering, report content and graph controls. Use the sidebar for the original and expanded benchmark views.

## 18 - Simple planner

The initial screen collects answers and only calculates a recommendation on submission. Edit my answers restores the previous inputs. The research views have separate navigation. The report downloads as plain text. This supersedes the navigation and Markdown download described in stage 17. The ranking logic and data are unchanged.

## 19 - Wide planner layout

The desktop form uses two columns. The layout stacks on phones. Header artwork is decorative. Ranking and the submission flow are unchanged. Verified at desktop and phone widths and ran all 13 tests.

## 20 - Standard layout

Restored Streamlit centered sizing and removed the main container width and padding overrides.

## 21 - Data analysis

The planner header links to descriptive charts for all 23 roles. Each bar counts eligible ads, with one vote per ad for each tool or pair. The industry breakdown is available for the original study. Expanded roles exclude held-out employers.

## 22 - Compact results

Move edit and download beside the job title, combine shared evidence and use a two-sided network. Checked the Banking Data Scientist example at 1280 by 528 CSS pixels. Content wraps on smaller devices.

## 23 - Compact first page

The industry field and tool count now share a row on desktop. Verified the Banking example with four tools and the full footer at 1280 by 528.

## 24 - Navigation

Home returns from all results and research views to the saved form. Research also offers Back to my plan after submission. The analysis selector remembers its own role for the session.

## 25 - Data and logic verification

The planner uses the stored CSV-derived records and exact portfolio optimization. Only the expanded research view runs the trained rankers. MiniLM similarities are precomputed. User inputs are matched against tracked mentions, so tools outside the selected sample cannot affect the objective.

Run python verify_sources.py in the research environment after generating the local caches. It rebuilds the labels, employer splits and industry links from CSV, refits with the existing embeddings, and checks the exported model and evaluation files in an isolated folder. The --scores-only option checks just the final evaluation. This run matched the source exports, model, summary and predictions. The embeddings themselves were reused.

Run python verify_logic.py for the independent portfolio and benchmark checks. It requires local_test.json. The audit covered 1,572 scenarios over 455 role and industry selections, 3,360 cross-validation rows and 960 holdout rows. All scores matched. Fifteen application tests passed, including a check that deleting the one relevant ad from a temporary Banking example changes the answer. Neither check establishes extraction accuracy or hiring outcomes.

## 26 - Three main sections

Career Planner handles personal decisions. Market Insights shows descriptive counts. Research & Validation starts with the employer test and keeps both detailed experiments accessible through their own buttons. Run python -m unittest test_planner test_phase4 test_v3 test_skillgraph to check the routes and calculations.

## 27 - Plain-language results

My plan shows a suggested set and a short reason. Other tools are frequent mentions outside the known and proposed sets. How we chose holds profile details and counts. The ranking algorithm remains unchanged.

## 28 - Related tools chart

The planner shows up to eight related tools sorted by shared ad count. Columns switch to horizontal bars in narrow containers. Ties use alphabetical order. The selected tool and minimum count filters remain interactive.

## 29 - Market Insights charts

All four tabs use vertical columns. Labels show counts and shares of ads in the selected role. Hover or focus to read full names. Narrow screens use rows of up to five columns with a shared scale.
