# Verification_And_Validation_Final_Project

RV32I core, Track A. Final Project Group 16

**Run it** (from `code/`, files in `capstone/riscv`, `MODULE = test_smoke,test_final` in its Makefile):

```bash
source ~/.venvs/craft/bin/activate
cd craft-vv-student/code
export PYTHONPATH="$PWD/lib"
make -s -C capstone/riscv SIM=icarus
python -m craft_mutate.mutate --tb capstone/riscv --sim icarus \
    --pool capstone/riscv/mutants_released.yaml --dut-dir capstone/riscv
cd capstone/riscv && verilator --lint-only -Wall --top-module rv32i_top lint_waivers.vlt \
    rv32i_core.sv rv32i_top.sv rv32i_imem.sv rv32i_dmem.sv 2>&1 | tee lint.log
```

**Default seed:** 0xC0FFEE

**Files from the guide:**

| File | Kept / changed / new |
|------|----------------------|
| test_smoke.py | kept |
| env/__init__.py | kept |
| env/core_env.py | changed, scoreboard also checks data memory and pc |
| env/stimulus.py | changed, more start values, imm weighted to -2048, 0, 2047 |
| env/coverage.py | changed, added rv.jal_dir and rv.imm_sign |
| test_final.py | changed, added test_jal_backward and the funct3/funct7 sweep in test_outside_the_table |
| lint_waivers.vlt | kept, the two address waivers |
| probe.py, mutants_mine.yaml | not used |

**Lint:** 2 warnings left in lint.log. mem_read is never used. funct7[6,4:0] unused is the decode gap in FINDINGS.md
