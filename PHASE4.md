# SkillGraph Phase 4 · How reliable is the shortlist?

## Decision

Keep direct coverage optimization as the descriptive default. It had the highest count in this historical benchmark. Do not promise a universal advantage over popular tools. The strongest contribution came from Software Engineer ads, and a budget of one tool favored popularity overall.

This is a sensitivity analysis of the existing holdout. The team has already seen its results. It cannot supply another independent validation. The original model and benchmark files remain unchanged.

## When the advantage changes

The comparison counts how many previously incomplete advertisements become fully covered when adding a portfolio. The four profiles and three budgets produce 12 scenarios per eligible ad. An advantage of 86 means 86 additional scenario matches, not 86 jobs.

| Check | Eligible ads | Popularity | Optimizer | Difference | Approx. 95% interval |
|---|---:|---:|---:|---:|---:|
| Original | 559 | 1,131 | 1,217 | +86 | +11 to +165 |
| Exclude Software Engineer | 406 | 1,090 | 1,115 | +25 | −14 to +67 |
| Remove Spark and Workday | 559 | 1,157 | 1,253 | +96 | +22 to +175 |
| Also remove Excel | 559 | 821 | 911 | +90 | +10 to +174 |
| Three narrow rule changes | 560 | 1,137 | 1,219 | +82 | +8 to +161 |

All intervals use paired resampling of eligible employer groups, 5,000 draws, seed 2026 and fixed fitted choices. They do not account for repeated exploration, refitting or uncertainty in the labels. The three rule changes were motivated by errors seen on this holdout.

- **Employer influence.** Leaving out any one test employer group kept the difference between +69 and +94. This checks score sensitivity with training fixed.
- **Occupation influence.** Removing any one role left between +25 and +94. The +25 case removes Software Engineer. Its interval includes zero. [Full breakdown](role_influence.csv)
- **Weighting.** The advantage is 1.28 percentage points when each scenario counts equally, 0.99 when each employer group counts equally, and 0.45 when each occupation counts equally. These use within-group gain divided by that group's eligible ad count times 12, then average across groups.
- **Budget.** With one, two and three slots, the pooled differences were −6, +40 and +52. Joint selection is most relevant when a learner can add more than one tool.

For label deletions, remove the tools from both development and evaluation, then rerun both strategies. Hold the original eligible test cohort fixed. Ads made empty cannot contribute new gains. These deliberately extreme checks also remove valid mentions. They change the target, so compare the two methods within a row.

The faster enumerator in robust4.py considers every feasible union of missing sets, filling unused slots by popularity. Every optimal set has such a union because tools outside all completed gaps make no contribution. It reproduced both tools and gains for all 384 original popularity and unrestricted optimizer rows. It was also compared with brute force on 180 synthetic queries.

## Extraction audit

### First-mention context review

I reviewed the first match of one randomly selected detected tool per ad for 60 sampled positive holdout ads, seed 404. This was an assistant review with tool names visible. It is neither independent annotation nor an estimate of corpus precision.

| First-context classification | Count | Sample IDs |
|---|---:|---|
| Technology or platform reference, including optional tools | 54 | All IDs outside the following groups |
| Ordinary language | 2 | 7, 59 |
| Employer name at first occurrence | 2 | 23, 32 |
| Certification reference | 2 | 9, 37 |

The Spark phrase in sample 7 referred to inspiration. Excel in sample 59 was a verb. Workday was the employer in the opening of samples 23 and 32. Later text in sample 32 also discussed a Workday product, so an incorrect first context need not imply an incorrect ad label. Samples 33, 41 and 58 illustrate how optional or preferred mentions can enter an all-tools objective. The current benchmark measures literal tool sets without establishing necessity.

### Missed mentions and rule probe

A targeted search also found a real Excel mention missed because the original exclusion for the word “in” consumed the start of “including”. Some listings used standalone JS. The separate probe adds a word boundary to the Excel exclusion, accepts uppercase JS outside dotted suffixes, and rejects a figurative Spark phrase. Development labels gained 12 JS and 12 Excel matches. Holdout labels gained three JS and one Excel match and lost one Spark match. The probe rebuilt both shortlists and eligibility. These are candidate corrections and have not been promoted to the default extractor. Concatenated words, ambiguous names, certification-only evidence and alternative requirements remain unresolved.

### Semantic labeling sensitivity

| Cosine cutoff | Task labels among 868 test descriptions |
|---|---:|
| 0.35 | 595 |
| 0.40 | 440 |
| 0.45 | 314 |
| 0.50 | 193 |
| 0.55 | 109 |

A 0.05 increase from the current cutoff suppresses 121 labels. These counts measure assignment volume. Choosing a threshold for precision or recall requires an independently annotated task set. The 20 semantic tasks differ from the 85 tool categories, so a shared F1 comparison between those systems would be invalid.

## Independent review status

The [review protocol](REVIEW_GUIDE.md) covers 200 role-balanced descriptions including 61 with no detected tools. The sample, blank reviewer forms, consensus form and scorer are ready locally. No independent reviewer labels were available. Tool precision, recall and F1 remain unmeasured. Results from this sample will describe a role-balanced review population, not prevalence-weighted accuracy across all postings.

[Related research](RELATED_WORK.md) · [Original study](RESEARCH_V3.md) · [Sensitivity data](robustness.json) · [Correction probe](probe4.json) · [Replication steps](STAGES.md)

