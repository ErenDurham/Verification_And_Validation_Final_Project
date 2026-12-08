# Contributions — Group 16 · RISC-V Core
> This file and the git history are cross-checked against each other, and
> against every member's confidential peer eval. Where the three disagree, the
> conversation happens *before* the Professionalism row is scored — so make
> them agree. A file written the night of M4 will not survive that check, and
> the way it fails is by being vague.
**Members:** <Aidan Bennett (ai400662) · Eren Durham (er103296)· Nicholas Wilson (ni571754)>
**Repo:** https://github.com/ErenDurham/Verification_And_Validation_Final_Project
**Track:** RV32I core
**Last updated:** 12/8/2026 · **through milestone:** M8
---
## How to read this file
Each milestone section lists what each member owned, with the commits, files, or
tags that show it. "Helped with the testbench" is not a contribution record.
"Wrote the constrained-random sequence and its coverage bins — `tb/seq_rw.py`,
commits `a1b2c3d`..`e4f5g6h`" is.
Work that is genuinely shared gets its own row and says how it was shared
(pairing, review, a split you can describe). Do not inflate, and do not
flatten real differences into a polite fiction — an honest record of an uneven
milestone reads far better than a uniform one nobody believes.
---
## Whole Project Summary
| Member | What they owned | Evidence (commits / files / PRs) | Approx. share |
|--------|-----------------|----------------------------------|---------------|
| Aidan Bennett | Constrained random variables, coverage, contributions | stimulus.py, coverage.py, CONTRIBUTIONS.md | 30% |
| Eren Durham | Closure, Findings, Report | closure.md, FINDINGS.md, REPORT.pdf | 40% |
 |Nicholas Wilson |Vplan, core environment, testbench | vplan.md, core_env.py, test_final.py | 40% |
 ---
**Shared or paired work:**
**What slipped, and who picked it up: Testbench (picked up by Nicholas Wilson), Report (picked up by Eren Durham), Contributions (picked up by Aidan Bennett)**
---
**The three things this team did that we would each defend in an interview:**
1. Ensured adequate coverage of corner case values within scope 
2. Demonstrated unexpected behavior for inputs outside tested scope
3. Adequately tested jal and beq cases due to constrained random stimulus limitations 
## Non-code contributions
Real work that leaves a thin git trace — and is graded all the same. Cite the
artifact where one exists.
---
| Member | Contribution | Where it shows |
|--------|--------------|----------------|
| Nicholas Wilson | vplan authorship | vplan.md |
---
## AI assistance
Consistent with the course policy and your `ctm` record: name where an assistant
was used on capstone work, and who verified the output. The verifier is a named
person, always.
| Where | Used for | Verified by | Where the verification shows |
|-------|----------|-------------|------------------------------|
| REPORT.md | Proofread and grammatical analysis | Eren Durham | Accuracy of verbage and syntax of report |
| REPORT.md | Assurance of achievement of all requirements in rubric | Eren Durham | Existence of all required files and functions |
