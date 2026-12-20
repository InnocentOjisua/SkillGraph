# SkillGraph · Focused literature review

This is a targeted review of directly relevant primary sources, not an exhaustive novelty search. Searches combined job-ad skill extraction, personalized skill recommendation, market demand, complementary skills, knowledge graphs and upskilling. The main question was which claims these studies would make unsafe to present as original.

| Prior work | Relevant contribution | Implication for SkillGraph |
|---|---|---|
| [Bayesian Multi-View Models for Member-Job Matching and Personalized Skill Recommendations](https://www.heinz.cmu.edu/~rtelang/IEEE_BigData.pdf) | SkillR combines member–job matching with demand-based skill ranking. | Personalization and demand weighting already have clear precedents. Report the exact joint portfolio objective and compare it against individual rankings. |
| [SkillSpan, NAACL 2022](https://aclanthology.org/2022.naacl-main.366/) | Provides annotated English job-posting data for extracting hard and soft skills. | Span detection requires labeled passages. A title match or a positive coverage result cannot validate extraction. Our 85-tool vocabulary measures a narrower construct. |
| [Building Knowledge Graphs and Recommender Systems for Suggesting Reskilling and Upskilling Options from the Web](https://www.mdpi.com/2078-2489/13/11/510) | Links education information and occupations, with separate extraction evaluation and expert review of recommendations. | Show evidence quality separately from recommendation usefulness. Our co-mention graph cannot establish prerequisite order or course quality. |
| [What is the price of a skill? The value of complementarity](https://www.sciencedirect.com/science/article/pii/S0048733323001828) | Investigates economic value in relation to combinations of skills. | Complementarity motivates studying sets. The outcome here is historical mention coverage. Wages and economic returns require separate evidence. |

## Defensible research position

The applied contribution is a reproducible comparison of joint tool selection, frequency and learned portfolio ranking under a common employer split. A useful empirical observation is that the advantage varies with occupation weighting and learning budget. This study has not established a new algorithm or a first use of knowledge graphs.

The next confirmatory study should specify one primary comparison before acquiring a fresh cohort. A candidate is complete-set optimization versus popularity at two slots, averaged equally over occupations, with reviewed requirement labels. Publish the choice of occupations, profile distribution, exclusion rules and evaluation date before scoring. Retain the three-slot and one-slot analyses as secondary outcomes. This proposed design was informed by the present results and needs new data.

