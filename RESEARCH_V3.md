# SkillGraph · Do description embeddings help choose tools?

## Finding

On 559 eligible ads from 425 employer groups withheld during training, the text ranker added 28 complete matches over popularity. Its interval includes zero. Adding language features to an otherwise identical ranker changed the pooled gain by only four. The strongest result came from optimizing complete tool sets directly.

These are 6,708 repeated ad and profile scenarios, drawn from 559 ads × four starting profiles × three budgets. A gain means an ad whose detected tools were previously incomplete became fully covered. The numbers do not count vacancies, interviews or people hired.

| Method | Additional matches | Difference from popularity |
|---|---:|---:|
| Full coverage | 1,217 | +86 |
| Coverage within 12 candidates | 1,201 | +70 |
| Rank + text | 1,159 | +28 |
| Rank only | 1,155 | +24 |
| Popularity | 1,131 | 0 |

The primary comparison was Rank + text against popularity. The approximate 95% paired employer bootstrap interval for the difference was −23 to +83. Against Rank only it was −8 to +16. Against Coverage within 12 it was −85 to −1. The data give little reason to use the learned model for recommendations yet.

The secondary full-coverage comparison gained 86 over popularity, or 1.28 percentage points of all scenarios. The interval was +11 to +165. Treat this comparison as exploratory. It was highlighted after viewing the results and the intervals have no multiple-comparison adjustment.

| Budget | Full coverage minus popularity |
|---|---:|
| One | −6 |
| Two | +40 |
| Three | +52 |

The optimizer beat popularity in seven occupations, tied in six and lost in three. Software Engineer contributed 61 of the 86 extra matches. Database Administrator lost eight. With just two eligible Web Developer test ads and five UX Designer ads, role-level estimates can be unstable. The same four starting profiles are used across occupations, even where Python, SQL and Excel may be atypical.

## Cohort and independence

The [evaluation plan](PLAN_V3.md) fixed the primary contrast before test scoring. Source data came from the existing postings.csv. The extension cohort includes 16 title families selected by regular expressions. Retain the first match per normalized nonempty description, requiring a nonempty employer name and company ID. Exclude descriptions matched by any original title pattern and employer groups linked to a legacy name or ID. Employer groups are connected components of case-folded names and IDs. Namesakes can merge and completely unrelated aliases can remain separate.

An employer component hash with remainder zero modulo five assigns the whole group to testing. The split predates training. The run checked zero shared employer group keys and zero shared normalized description hashes between partitions. There is no guarantee against near-duplicates, shared recruiters, or unlinked parent companies. This tests unseen employers from the same historical CSV. An external source and a future time period remain untested.

| Stage | Development | Held out |
|---|---:|---:|
| Distinct descriptions | 3,526 | 868 |
| With tracked tool mentions | 2,266 | 559 |
| Assigned one semantic task | 1,284 | 314 |

Task assignments and tool mentions overlap. Tool coverage uses the second row only. Across both studies the app now offers 23 occupation choices. Do not pool the original and extension benchmarks because the occupation mix, dictionary and split differ.

## What the language model does

We used [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) with quantized ONNX weights. Revision and hashes are pinned in fetch_v3.py. Each passage starts at a sentence selected for action verbs and length. The encoder receives up to 96 tokens from that passage. Masked mean pooling and normalization yield a 384-dimensional vector. This represents a slice of the description. Important requirements later in an ad may be missed.

For semantic extraction, compare each passage to 20 written task prototypes using cosine similarity. Return one nearest candidate only when cosine is at least 0.45. This is a heuristic cutoff, not a calibrated probability. Inferred tasks are distinct from the 85 dictionary labels for explicit tools. 84 tools appeared in eligible development ads. Task assignments never determine the coverage outcome.

### Qualitative check

A seeded review of 20 assigned holdout excerpts found several clear matches, including deployment automation and financial reporting. Sample 12 illustrates an error. The passage describes general accounting and reporting, but the closest label was Audit. Sample 19 illustrates ambiguity between delivery automation and cloud migration. These examples were reviewed with the predictions visible. This is a spot check, not a blinded accuracy estimate. The sample excludes abstentions. Independent annotation including abstentions and multi-label tasks is required for precision and recall.

## Learning to rank

Each query consists of role, known tools and budget. Use Excel and SQL, Python and SQL, Excel alone, or Python alone. For the learned models and restricted optimizer enumerate candidate sets from the 12 most frequent missing tools. The unrestricted optimizer can use any detected tool in that role. Candidates contain up to three tools. No sequence is implied.

We form four inner employer folds inside development. For each source split compute tool counts, complete matches, fractional gap coverage, single-tool completions and the least frequent tool count in each candidate. Rank + text adds mention and completion counts weighted by each ad's cosine to the source role centroid. Features are divided by query-specific maxima. No held-out passage enters the source centroid. The two models share the same 52,509 sampled preference pairs. A pair is ordered by higher complete-match gain on the corresponding inner validation fold. Each query contributes at most 100 sampled pairs. Ties are skipped. The pairs are dependent.

Fit a global linear score using pairwise logistic loss with L2 regularization 0.02, 120 gradient steps of size 0.5 and seed 2026 for pair sampling. Use all development ads for the final query features. Rank only uses five features and Rank + text uses seven. The personalization comes from known tools and the target role. No candidate histories or observed learning outcomes were available.

## Uncertainty and next decision

Resample 425 eligible employer groups with replacement 5,000 times using seed 2026, keeping model predictions and all scenarios together within each group. Report empirical percentile bounds for count differences. These intervals condition on fitted models and the observed sample. They exclude refitting variability.

Use full coverage for describing this sample. Keep inferred tasks available as exploratory evidence. Before making stronger claims, freeze a new benchmark with representative starting profiles, verified tool requirements and a later independent cohort. Do not retune against this holdout.

[Predictions and gains](holdout.csv) · [Summary](summary_v3.json) · [Training](fit_v3.py) · [Evaluation](evaluate_v3.py) · [Rebuild guide](STAGES.md)

