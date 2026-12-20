# SkillGraph

## Three ways to use SkillGraph

- **Career Planner** is the home page. Choose a job and your existing tools. Set a limit of one to three additions and select **Show my recommendations**. Edit your answers or download a plain text plan.
- **Market Insights** shows which tools occur in ads for 23 occupations. Explore common pairs, the number of tools per ad and available industry labels. The default role is Data Analyst. This filter is separate from your plan.
- **Research & Validation** summarizes results, methods and limitations. **Compare ranking methods** opens the seven-role experiment. **Test on unseen employers** opens the 16-role study and the analysis of how sensitive the result is to the selected sample.

**Home** restores the form with your answers intact. **Back to my plan** returns to your existing recommendations during the session.

[Research report](RESEARCH_V3.md) | [Sensitivity checks](PHASE4.md) | [Literature review](RELATED_WORK.md) | [Annotation protocol](REVIEW_GUIDE.md) | [Stage log](STAGES.md)

## Run locally

From this folder in PowerShell with Python 3.12 installed, run the following. Skip environment creation if .sg already exists.

    py -3.12 -m venv .sg
    .\.sg\Scripts\python.exe -m pip install -r requirements.txt
    .\.sg\Scripts\python.exe -m streamlit run app.py

The prepared records and benchmark are included. No API token, database or raw CSV is needed to run the demo.

## A 60-second demonstration

1. Select Data Engineer, all industries, Excel and SQL. Set a budget of three. Read the before and after counts. Point to the missing sets behind the gain.
2. Reduce the budget to one. Explain why a pair can cover an ad when neither tool alone does.
3. Inspect one tool in Related tools. Each bar counts ads mentioning both tools. It cannot tell us which to learn first.
4. Under Research & Validation, open Compare ranking methods. In Research results, select Excel SQL and three slots. Coverage gains 395 ads versus 379 for frequency and 326 for the graph. Switch to Python SQL. Frequency wins. Explain why the best method depends on the starting profile.

## Host on Streamlit Community Cloud

Use a GitHub repository containing app.py, navigation.py, analysis_view.py, engine.py, lab.py, planner.py, .streamlit/config.toml, ranker.py, records.json, comparison.csv, results.csv, requirements.txt, model_v3.json, summary_v3.json, holdout.csv, robustness.json, probe4.json in its root. Check permission to redistribute derived data before public release. Keep the original CSVs, sample.json, prototype HTML with excerpts and virtual environments local. The included Git ignore rules allow only named project files.

Connect the repository in [Community Cloud](https://share.streamlit.io/), choose Create app, select the repository and branch, set app.py as the entry point, select Python 3.12 in advanced settings and deploy. Follow the [official deployment guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy). Repeat the demo after deployment.

## Reproduce and review

- [Stage log and rebuild commands](STAGES.md)
- [Research report and limitations](RESEARCH.md)
- [Per-fold results](results.csv)

Use this as a research demonstration. It cannot predict hiring, measure competence or prescribe a learning sequence.


