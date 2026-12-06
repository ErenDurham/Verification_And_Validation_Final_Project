# Verification plan — RV32I Single-Cycle Core

**Author:** Nicholas Wilson

**Spec version:** 1.0

**Date:** December 5th, 2026

## 1. Scope

**In scope:**
- Single-cycle functional execution of all 12 supported RV32I instructions against golden model
- Architectural integrity across 31 registers, 64-word data memory, active-low synchronous reset
- Hardwired zero behavior, immediate sign extension, branches, jumps, and word-aligned memory indexing
- Encodings outside the 12-instruction contract decode to a no-op with no architectural state change

**Out of scope:** 
- All RV32I instructions outside of the 12-instruction subset
- Synthesis, timing closure, power, and gate-level netlist simulation
- Multi-cycle memory stalls, bus protocols, and pipeline hazards

**Assumptions about the environment:** 
- The clock runs continuously with a 10 ns period; `rst_n` is active-low and synchronous
- `rv32i_top.sv`, `rv32i_imem.sv`, and `rv32i_dmem.sv` are trusted simulation harness components and are not mutated.
- `CoreEnv.load()` initializes all 32 registers, instruction memory, and data memory via back-door access so both RTL and ISS start from a clean, identical state.

## 2. Feature list

| ID | Feature | Req | Priority | How it is verified |
|----|---------|-----------------|----------|--------------------|
| F1 | `add rd, rs1, rs2`: `rd = rs1 + rs2` | Supported instruction subset | H | directed + CRV |
| F2 | `sub rd, rs1, rs2`: `rd = rs1 - rs2` | Supported instruction subset | H | directed + CRV |
| F3 | `and rd, rs1, rs2`: `rd = rs1 & rs2` | Supported instruction subset | H | directed + CRV |
| F4 | `or rd, rs1, rs2`: `rd = rs1 \| rs2` | Supported instruction subset | H | directed + CRV |
| F5 | `xor rd, rs1, rs2`: `rd = rs1 ^ rs2` | Supported instruction subset | H | directed + CRV |
| F6 | `addi rd, rs1, imm`: `rd = rs1 + sext(imm)` | Supported instruction subset | H | directed + CRV |
| F7 | `andi rd, rs1, imm`: `rd = rs1 & sext(imm)` | Supported instruction subset | H | directed + CRV |
| F8 | `ori rd, rs1, imm`: `rd = rs1 \| sext(imm)` | Supported instruction subset | H | directed + CRV |
| F9 | `lw rd, imm(rs1)`: `rd = DMEM[rs1 + sext(imm)]` | Supported instruction subset | H | directed + CRV |
| F10 | `sw rs2, imm(rs1)`: `DMEM[rs1 + sext(imm)] = rs2` | Supported instruction subset | H | directed + CRV |
| F11 | `beq rs1, rs2, imm`: if `rs1 == rs2`, `pc += sext(imm)`; else `pc += 4` | Supported instruction subset | H | directed + CRV |
| F12 | `jal rd, imm`: `rd = pc + 4; pc += sext(imm)` | Supported instruction subset | H | directed + CRV |
| F13 | Any encoding outside the 12-instruction table decodes to a NOP and advances `pc` by 4 | Supported instruction subset | M | directed |
| F14 | `x0` always reads `0` and ignores writes | Register model | M | CRV + directed |
| F15 | Memory index = `(addr >> 2) mod 64` (high bits ignored/aliased) | Memory map | M | directed + CRV |
| F16 | Active-low synchronous reset returns `pc` to `0` | Reset | M | directed |

## 3. Coverage model

Coverpoints and their bins. A cross earns its place only if the interaction is
where a bug would hide — say which bug.

| ID | Coverpoint | Bins | Why these bins |
|----|-----------|------|----------------|
| C1 | `rv.kind` | All 12 supported instructions | Ensures every row of the contract executes |
| C2 | `rv.dest` | `x0`, `other` | Separates `x0` behavior from other values. |
| C3 | `rv.beq_taken` | `taken`, `not taken` | Exercises both branch outcomes. |
| C4 | `rv.beq_dir` | `forward`, `backward` | Exercises both positive and negative branch behavior. |
| C5 | `rv.jal_dir` | `forward`, `backward` | Exercises both positive and negative jump behavior. |
| C6 | `rv.imm_sign` | `neg`, `zero`, `pos` | Exercises sign extension to ensure positive and negative numbers are used. |

**Crosses**

| ID | Cross | The interaction it is aimed at |
|----|-------|-------------------------------|
| X1 | `rv.kind_x_dest` | Every writeback instruction targeting both `x0` and `x1`–`x31`. |
| X2 | `rv.beq_taken_x_dir` | `beq` taken and not-taken in both directions to catch any branch behavior bugs. |

**Illegal / ignore bins:** In `rv.kind_x_dest`, the four cells crossing `sw` and `beq` with `x0` and `other` are ignored; S and B-type instructions have no `rd`. 

## 4. Test matrix

Every feature maps to at least one test; every test traces back to a feature.
An untraceable test is a test nobody can defend.

| Test | Features | Kind | Pass criterion |
|------|----------|------|----------------|
| `test_smoke` | F1–F12 | directed | Every register matches the ISS on each step. |
| `test_first_program` | F1, F6, F9, F10, F16 | directed | Every register matches the ISS on each step. |
| `test_random_programs` | F1–F12, F14, F15 | random | 30 constrained-random seeded programs match the ISS on each step. |
| `test_loop_backward` | F11 | directed | Backward `beq` taken then not-taken matches the ISS every cycle and ends at `HALT`. |
| `test_jal_backward` | F12 | directed | Backward `jal` matches the ISS every cycle. |
| `test_outside_the_table` | F13 | directed | All illegal opcode values leave registers and memory unchanged and advance `pc` by 4. |

## 5. Risk and spec ambiguity

| # | Ambiguity or risk | Where in the spec | How I resolved it | Residual |
|---|-------------------|-------------------|-------------------|----------|
| 1 | Register file has no reset; unread registers are `X` in Icarus and `0` in Verilator. | Reset | `CoreEnv.load()` initializes all 32 registers via back-door before releasing reset. | Power-on `X`-propagation on uninitialized reads is not verified. |
| 2 | Core executes the word at `pc` while `rst_n == 0`, which can alter state before the program starts. | Reset | `CoreEnv.load()` fills instruction memory with NOPs during reset before loading the program. | Non-NOP execution during an active reset pulse is not verified. |
| 3 | Memories wrap modulo 64; jumping past word 63 wraps to word 0. | Memory map | Force forward jumps to stop at word 63; data-memory wrap is exercised by random addresses. | Instruction-memory wrap-around past word 63 is not stressed in random programs. |

## 6. Closure criteria

- Functional coverage target: **100%** of the model in section 3
- Mutation target: **18/20** on the hidden pool
- Assertions: Not used
- What I will report as **not verified**:
This plan does not verify RV32I instructions outside the 12-instruction contract, memory accesses smaller than word, misaligned memory exceptions, power-on `X`-propagation in the unreset register file, execution of non-NOP instructions while `rst_n` is low, or exhaustive testing of all $2^{32}$ instruction encodings. It also does not verify synthesis, timing, or power.
