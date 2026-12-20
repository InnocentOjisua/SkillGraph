[See the separate expanded study and independent employer test](RESEARCH_V3.md)

# SkillGraph research report

## Do strongly connected tools make better shortlists?

**Exploratory study · April 2024 LinkedIn posting sample**

For a user who already knows a set of tools, we asked how many additional advertisements would have all detected tool mentions covered by learning up to three more. A graph based on tool co-occurrence fell below a simple frequency ranking in all 12 aggregate comparisons. Direct coverage optimization beat frequency in three, tied in four and fell behind in five. These findings support showing users the evidence behind a shortlist. They do not establish a generally superior recommendation method.

## Motivation and related work

A popular tool can appear primarily in ads with many other missing tools. A less common pair can complete more sets. Conversely, frequently connected tools can belong to complex stacks that remain out of reach within three slots.

[Giabelli et al., Skills2Job, Applied Soft Computing (2021)](https://doi.org/10.1016/j.asoc.2020.107049) used a graph database and embeddings for job recommendations from skills. Here the decision is which tools to add to a given set. We compare a deterministic graph score with counting and direct enumeration. This is an applied benchmark. We claim no new algorithm or first use of graph methods.

## Data and measurement

The local postings file yielded 1,867 distinct nonempty descriptions across selected title phrases from April 5–20, 2024. The dictionary in build.py found at least one recognized tool in 1,500. Excluding the remaining 367 prevents empty sets from appearing fully covered. It also biases the sample toward tool-specific ads.

| Role | Distinct descriptions | Scored |
|---|---:|---:|
| Data Engineer | 331 | 321 |
| Business Analyst | 531 | 321 |
| Data Analyst | 329 | 289 |
| Machine Learning Engineer | 79 | 71 |
| Financial Analyst | 353 | 269 |
| Business Intelligence Analyst | 28 | 28 |
| Data Scientist | 216 | 201 |

Rules match case-insensitive words. SQL includes MySQL and PostgreSQL, Spark includes PySpark. Ambiguous terms such as Excel and SAP may generate false matches. Optional tools, alternatives and requirements are treated alike. One ad mentioning either Tableau or Power BI counts as needing both. A covered ad says nothing about education, experience or actual hiring.

## Methods

Let A be the detected set in an ad, U the starting set and S the proposed additions. The missing set is G = A ∖ U. An ad contributes one unit of gain when G is nonempty and G ⊆ S. Sum these units across ads. This is a count of newly covered ads. It is stricter than counting individual skill matches.

For each role, candidates are observed training tools outside U. Choose up to k tools. All scores are nondecreasing as tools are added, so testing full-size sets suffices. Equal scores favor the first combination ordered by descending mention count then alphabetical name.

1. **Frequency** takes the k most common candidates, counting once per ad.
2. **Coverage** enumerates candidate sets and maximizes training gain exactly. The interface removes unused slots from the headline shortlist.
3. **Graph** builds a weighted undirected projection of the ad–tool graph. For tools i and j the edge weight is their shared ad count divided by the square root of the product of their individual ad counts. Maximize the sum over candidate pairs and candidate-to-known pairs. Absent edges score zero. This is cosine similarity of binary incidence columns. The visual explorer displays raw counts for readability.

The graph retains pair counts while coverage uses whole sets. Two tools can share many ads that also require a third or fourth tool. Pairwise similarity alone cannot distinguish all such cases.

## Evaluation

Assign each trimmed lowercase company name to SHA-256 modulo five. Missing names share one fold. For each role, train on four folds and score the remaining one, rotating through all five. Graph weights, candidate lists and popularity are recomputed inside training. Industry filters apply only to the live explorer. The benchmark pools industries and sums held-out gains across roles, giving larger roles more influence.

The same 1,500 ads recur across scenarios. The four profiles are synthetic and the Excel + SQL outcome was explored previously. This is exploratory cross-validation without an untouched final test set, confidence intervals or significance tests. Employer aliases and near-duplicate descriptions may cross folds.

## Results

Each cell counts additional held-out ads across all seven roles. Higher is better within a row.

| Known tools | Slots | Frequency | Coverage | Graph |
|---|---:|---:|---:|---:|
| Excel + SQL | 1 | 201 | 201 | 114 |
| Excel + SQL | 2 | 290 | 290 | 193 |
| Excel + SQL | 3 | 379 | 395 | 326 |
| Python + SQL | 1 | 299 | 296 | 229 |
| Python + SQL | 2 | 447 | 451 | 254 |
| Python + SQL | 3 | 566 | 557 | 466 |
| Excel | 1 | 179 | 173 | 140 |
| Excel | 2 | 341 | 341 | 266 |
| Excel | 3 | 427 | 427 | 304 |
| Python | 1 | 265 | 258 | 139 |
| Python | 2 | 449 | 446 | 284 |
| Python | 3 | 576 | 582 | 279 |

For Excel + SQL at three slots, coverage gained 16 more ads than frequency, or 1.07 percentage points of the 1,500-ad sample. For Python + SQL at the same budget, coverage lost nine. Training optimality does not guarantee better transfer. The interface uses coverage for its specific in-sample objective and retains the graph as an explanation of associations.

See [fold-level output](results.csv) for selected tools and gains, [engine.py](engine.py) for scores and [experiment.py](experiment.py) for splits.

## Next experiment

1. Have two reviewers independently annotate a stratified sample of 20 descriptions per role for required, optional and alternative tools. Resolve disagreements and measure extraction precision and recall.
2. Freeze the dictionary, profiles and primary metric before scoring a later independent posting sample. Compare against frequency and direct coverage again.
3. Retain employer group identifiers locally for paired employer-level bootstrap intervals. Report role-specific results and an equal-role average alongside the pooled count.
4. Collect learning-time estimates before introducing cost-weighted portfolios. A study of learner outcomes would require separate consented outcome data.

This benchmark cannot establish a learning sequence, local demand in Nigeria, current vacancies or employment probability.


## Follow-up study · Combining popularity and coverage

We kept the original folds, seven roles, four profiles, budgets and complete-match outcome. Each ad appears in 12 scenarios. The pooled metric counts gains over the starting set across 18,000 repeated cases. Previously reported results informed the study design. No independent new dataset was used.

For each candidate set define C as newly complete ads, M as the sum of ad counts for the proposed tools and F as the sum of the fraction of each nonempty missing set covered. A single ad may contribute several mentions to M but at most one point to F.

| Method | Training objective | Pooled gain | Difference vs frequency |
|---|---|---:|---:|
| Light prior | C + 0.1 M | 4,447 | +28 |
| Balanced | C + F | 4,445 | +26 |
| Fractional | F | 4,429 | +10 |
| Nested selection | Inner validation gain | 4,427 | +8 |
| Frequency | M | 4,419 | 0 |
| Strong prior | C + 0.5 M | 4,419 | 0 |
| Coverage | C | 4,417 | −2 |
| Graph | Pairwise cosine sum | 2,994 | −1,425 |

Light prior beat frequency in six scenarios, tied in three and lost in three. Its largest improvement was 16 cases for Excel + SQL with three slots. It lost three cases for Python + SQL with three slots. Picking the highest pooled result after looking at this table can overstate expected gains.

### Model selection and uncertainty

For each of five outer employer folds, exclude it and run four-fold validation inside the remaining folds. Select a single strategy maximizing total gain over all scenarios, breaking ties by method insertion order. Refit on the four training folds and evaluate on the excluded employers. In fold order the choices were Balanced, Strong prior, Light prior, Strong prior and Fractional. This instability limits confidence in any one formula.

Using 1,021 normalized employer names as clusters, resample whole clusters with replacement 5,000 times with seed 123. Keep paired predictions and every scenario for each cluster together. Approximate 95% percentile intervals for gains over frequency were −39 to +94 for Light prior and −46 to +64 for nested selection. Both include zero. These intervals condition on fitted predictions and omit refitting variability and post-selection adjustment.

The nested gain equals 0.044 percentage points across repeated cases. Keep Coverage for maximizing matches in the visible sample. Treat Light prior as experimental. Reserve a new time period for a frozen comparison before claiming better performance.

[Detailed predictions](comparison.csv) · [Nested evaluation](compare.py) · [Cluster bootstrap](uncertainty.py)
