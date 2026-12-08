# Coverage closure — RV32I Core · Aidan Bennett, Eren Durham, Nicholas Wilson

> Coverage is a measure of what you *looked at*, never of what is *correct*.
> A closed model with a weak checker reports 100% and proves nothing. This file
> is the argument that your number means something — and the honest list of
> what it still cannot mean.

## 1. The number

| | |
|---|---|
| Coverpoints closed | 6 / 6 |
| Cross `rv.kind_x_dest` closed | 20 / 20 bins (4 ignored) |
| Cross `rv.beq_taken_x_dir` closed | 4 / 4 bins |
| Target declared in my vplan | 100% |
| Reached | 100% (47 / 47 bins) |
| Vectors to closure | 802 instructions (program 15) |
| Vectors soaked past closure | 826 instructions (seed 0xC0FFEE) |

**How the report was produced:**

```bash
source ~/.venvs/craft/bin/activate
cd craft-vv-student/code
export PYTHONPATH="$PWD/lib"
make -s -C capstone/riscv SIM=icarus
```

## 2. The convergence argument

**Shape of the curve:** `rv.kind_x_dest` hit 95% by program 5, then sat there until (add, x0) at program 15. `rv.beq_taken_x_dir` stuck at 50%, random programs only branch forward.

| Programs | Instructions | kind_x_dest % | beq_taken_x_dir % |
|---------:|-------------:|--------------:|------------------:|
| 1 | 54 | 55 | 25 |
| 3 | 161 | 85 | 50 |
| 4 | 213 | 90 | 50 |
| 5 | 274 | 95 | 50 |
| 14 | 758 | 95 | 50 |
| 15 | 807 | 100 | 50 |
| 30 | 1,628 | 100 | 50 |

beq_taken_x_dir goes to 100% after the random test, from test_loop_backward.

**The last bins to close, and what it took:**

| Bin | Why it was rare | What I changed to hit it |
|-----|-----------------|--------------------------|
| (add, x0) | 1 of 12 kinds and 1 of 32 rd | Na |
| backward beq, taken and not taken | Random hops are always forward | test_loop_backward |
| rv.jal_dir backward | Same, jal only hops forward | test_jal_backward |

**Why I stopped where I stopped:** 30 programs runs in 7.15 s against 180 s, and gives 826 instructions of soak.

## 3. Bin justification

Every `illegal` and `ignore` bin is a claim about the design. Each one needs an
authority — a line of the spec, or an argument you would defend.

| Bin | illegal / ignore | The claim | Authority (spec line, or the argument) |
|-----|------------------|-----------|----------------------------------------|
| (sw, x0), (sw, other), (beq, x0), (beq, other) | ignore | No rd to cross | SPEC.md table, Type column: S and B have no rd |

Not sampled: HALT (a testbench stop marker that would add a fake (taken, forward) hit every program), and words outside the table (checked by test_outside_the_table instead).

**Corner bins that are legal and must be covered, not excluded:**

(kind, x0) for every writeback kind, backward beq taken and not taken, negative and zero immediates. 

## 4. What the cross is aimed at

A cross earns its place only if the interaction is where a bug would hide.

**The bug `rv.kind_x_dest` is aimed at:** The `reg_write && (rd != 5'd0)` gate, a kind that writes x0 or fails to write back

**A bug it would *not* see, even fully closed:** add_becomes_sub, the bin closes whether the result is right or wrong

## 5. Coverage vs. correctness — the blind spots

My model is closed and my suite is green. That still establishes nothing about:

1. **Out-of-table encodings on a table opcode** — not sampled, 46 of 53 changed state and the model still reads 100%
2. **Operand values and addresses** — no bins on values or addresses past word 63, a bug can hide in a closed bin
3. **Instruction memory wrap and reset** — no bin for pc past word 63 or running during reset

**Transients in particular:** Bins and checks run once per instruction, so a wrong value that never commits is not seen. A per-clock assertion in rv32i_core would see it.

## 6. Correlation with mutation

Cross-reference `FINDINGS.md`. The interesting case is divergence.

| | found / total |
|---|---|
| Before closing holes | 8/8 released |
| After closing holes | 8/8 released, 17/20 hidden |

**Did closing holes raise the score?**

- **No** on the released pool, smoke already found all 8. Hidden survivors are not named. The out-of-table decode is *observability*, reached and logged but no check fails

---

- [x] Every `illegal` and `ignore` bin in section 3 cites an authority.
- [x] Section 5 names blind spots of this design, not of coverage in general.
- [x] The numbers here agree with `coverage.yml` and `FINDINGS.md`.
