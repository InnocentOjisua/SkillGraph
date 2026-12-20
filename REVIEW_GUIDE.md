# Independent tool review · Local only

This exercise measures explicit technology mentions under the 85-label dictionary. It does not evaluate the separate 20-task semantic model. The passages are derived from local descriptions. Check rights and privacy before sharing any text. The project archive excludes passages and annotation forms.

## Assignment

Two independent readers use local_passages.txt and their respective local_reviewer_A.csv or local_reviewer_B.csv. Each passage has an ID. Both readers review every passage separately without seeing predictions, results, or the other reader's form. Use [the label list](TOOL_LABELS.md). A role-balanced round-robin draw with seed 404 selects 200 holdout descriptions, including previously unscored ads. Each role is represented, with smaller roles capped by available descriptions.

1. Read the full description. Tag explicit role-related technology mentions, even when optional. Ignore figurative words, employer branding, application portals and unrelated boilerplate. Ignore a certification name alone unless the text also identifies a technology the candidate will use.
2. Normalize aliases to the canonical spelling. For example, PostgreSQL and MySQL map to SQL, PySpark to Spark, React.js to React and Amazon Web Services to AWS. Record standalone JS as JavaScript when unambiguous. Do not infer JavaScript from Node.js alone.
3. Enter each canonical tool once in a status column. Separate multiple names with a vertical bar. Preserve C++ and C#. Use Required for explicit mandatory requirements, Preferred for desired or advantageous skills, Optional for expressly optional tools, and Unspecified for a role-related mention without a clear requirement. Mark alternative sets in Notes and use Unspecified for tools that are individually substitutable. If a status conflicts, note the conflict for adjudication.
4. Mark Reviewed as yes even if no tools appear. Keep all four status columns empty for that case. Put doubts and tools outside the dictionary in Notes. Avoid copying personal details.
5. Compare the forms with the command below. Resolve disagreements by rereading the source, record adjudicated labels for all 200 IDs in local_reviewer_consensus.csv and document uncertain choices.

        python review4.py local_reviewer_A.csv local_reviewer_B.csv
        python review4.py local_reviewer_consensus.csv

The first command reports exact per-ad status agreements and disagreements. The second scores pooled ad–tool pairs against the existing predictions. Precision is TP/(TP+FP), recall is TP/(TP+FN) and F1 is 2TP/(2TP+FP+FN). Undefined rates return None. The extractor does not classify status, so the scorer combines all four columns. It rejects incomplete forms, repeated labels, unknown labels and ID errors. Do not present these scores as required-skill accuracy or population-level estimates.

