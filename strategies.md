# Strategies: RV32I core, Final Project Group 16

## Strategy 1: Reference model

**What it is, and why here.** The core is compared with the ISS after every instruction. Called for by F1–F12.

**What we did.** `check()` in `env/core_env.py`, used by `test_random_programs`, `test_first_program`, `test_loop_backward`, and `test_jal_backward`.

**What it showed.** 1,628 random instructions match the ISS on x1–x31, all 64 dmem words, and pc. Released 8/8.

```text
checked 1628 instructions against the ISS
==== found/total = 8/8  =  100.0%  (threshold 90%) ====
```

**What it cannot show.** Bugs the ISS has with the core. It only checks once per instruction, so a wrong value that never commits is missed.

## Strategy 2: Sweep of the encodings

**What it is, and why here.** Run every illegal encoding and check that state does not change

**What we did.** `test_outside_the_table` in `test_final.py`. 122 unused opcodes, one random word each, and 53 table-opcode words with an unlisted funct3/funct7.

**What it showed.** Unused opcodes are NOPs, but 46 of 53 illegal funct3/funct7 words change state (lb runs as lw, bne as beq).

```text
0 of 122 opcodes outside the table changed state: []
46 of 53 illegal funct3/funct7 words changed state
```

**What it cannot show.** Only one random word per encoding. The funct3/funct7 part only logs the count

## What each one found that the other could not

Strategy 1 checked 1,628 instructions but never saw the decode bug, since the ISS runs those words as real instructions too. Strategy 2 found it in 46 of 53 words, but does not check that the 12 instructions compute the right values.
