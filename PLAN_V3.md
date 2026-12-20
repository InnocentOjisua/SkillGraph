# Frozen evaluation plan

Hold out employer components with hash modulo 5 equal to zero. Use other components for fitting only. Split independently of content scores. Do not tune on the test set. Use only ads with tracked tools for coverage. The original seven roles and their matched employers and descriptions are excluded.

Compare role popularity, exact coverage, a pairwise linear ranker and the same ranker without semantic features. Primary metric is additional complete ad matches pooled over the original four profiles and budgets 1–3. Primary contrast is semantic ranker minus popularity. Also compare semantic to ablated ranker. Report employer cluster intervals and all methods. Skill task labels are separate hypotheses and cannot supply their own ground truth. No claims of temporal generalization.

