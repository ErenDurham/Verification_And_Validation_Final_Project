# FINDINGS — RV32I Core Final Project · Aidan Bennett, Eren Durham, Nicholas Wilson

> The number is the start of the argument, not the end of it. This file is
> where you say what the number means and what it does not cover.

## Score

| Pool | found | total | % |
|------|------:|------:|--:|
| released (practice) | 8 | 8 | 100 |
| hidden (reported at grading) | 17 | 20 | 85 |

**Command run:**

```bash
source ~/.venvs/craft/bin/activate
cd craft-vv-student/code
export PYTHONPATH="$PWD/lib"
make -s -C capstone/riscv SIM=icarus
python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
    --pool capstone/riscv/mutants_released.yaml --dut-dir capstone/riscv
```

Output:
```
make -s -C capstone/riscv SIM=icarus
** test_smoke.test_smoke               PASS         343.00           0.00
** test_final.test_first_program       PASS         105.00           0.00
** test_final.test_random_programs     PASS       16875.00           6.62
** test_final.test_loop_backward       PASS          75.00           0.00
** test_final.test_jal_backward        PASS          35.00           0.00
** test_final.test_outside_the_table   PASS        6995.00           0.17
** TESTS=6 PASS=6 FAIL=0 SKIP=0                   24428.01           7.15
```

```
python -m craft_mutate.mutate --tb capstone/riscv --sim icarus ...
[baseline] running clean rv32i_core.sv through riscv ...
  clean RTL: 6 tests passed.

  [found  ] add_becomes_sub      (test-failed)  -- ALU ADD subtracts (breaks add/addi and all address arithmetic)
  [found  ] and_becomes_or       (test-failed)  -- ALU AND behaves like OR (and/andi wrong)
  [found  ] or_becomes_and       (test-failed)  -- ALU OR behaves like AND (or/ori wrong)
  [found  ] xor_becomes_and      (test-failed)  -- ALU XOR behaves like AND
  [found  ] beq_polarity         (test-failed)  -- BEQ branches on not-equal instead of equal
  [found  ] jal_link_wrong       (test-failed)  -- JAL writes the ALU result instead of the return address (pc+4)
  [found  ] pc_increment_2       (test-failed)  -- PC advances by 2 instead of 4 (instruction stream misaligns)
  [found  ] load_writeback_addr  (test-failed)  -- LW writes back the effective address instead of the loaded word

==== found/total = 8/8  =  100.0%  (threshold 90%) ====
```

Default seed is 0xC0FFEE 

## Survivors

One row per mutant your suite did not find. `Reachable?` is the important
column: a survivor you never reached is a *stimulus* problem, a survivor you
reached but did not notice is a *checking* problem, and they have different
fixes.

| Mutant | What it changes | Reachable by my stimulus? | Observable by my checks? | Why it survived |
|--------|-----------------|---------------------------|--------------------------|-----------------|
| released | — | — | — | All 8 released mutants were found |
| hidden mutant 13 (hard) | | | | Hidden ; cannot classify |
| hidden mutant 18 (very hard) | | | | Hidden ; cannot classify |
| hidden mutant 19 (very hard) | | | | Hidden ; cannot classify |

## What I changed, and what it bought

| Change | Score before | Score after | Which survivors it caught |
|--------|-------------:|------------:|---------------------------|
| test_random_programs, 30 programs from seed 0xC0FFEE, 1,628 instructions checked against the ISS | 8/8 | 8/8 | none |
| test_loop_backward and test_jal_backward for the backward beq and jal bins random cannot reach | 8/8 | 8/8 | none |
| test_outside_the_table, 122 unused opcodes and 53 illegal funct3/funct7 words | 8/8 | 8/8 | none |

## Residual risk

What this suite still cannot catch, stated plainly. Name a fault class, not a
mutant id — the pool is a sample, not the population.

1. Observability - A word with a table opcode but a funct3/funct7 no row lists (lb, bne, funct7 = 0x01) runs as add, lw, sw, or beq instead of a NOP. 46 of 53 changed state. The ISS decodes them the same way, so the scoreboard never objects, and test_outside_the_table only logs the count
2. Reachability - Random programs only jump forward and stop at word 63, so instruction memory wrapping past word 63 is never run

**If I had another day:** I would make test_outside_the_table fail when an illegal funct3/funct7 word changes state, since it only logs the count.
