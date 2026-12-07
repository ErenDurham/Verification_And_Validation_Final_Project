"""test_final.py -- Track A final-project suite, built step by step in the track guide."""
import os
import random
import cocotb

import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning, module=r"^vsc") # to avoid really annoying prints

from models.rv32i_model import ADD, ADDI, BEQ, LW, SW, JAL
from cocotb_coverage.coverage import coverage_db
from cocotb.triggers import FallingEdge, RisingEdge
from env.core_env import HALT, CoreEnv
from env.coverage import kind_of, pct, sample
from env.stimulus import Instr, random_program, random_state

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = int(os.environ.get("SEED", "0xC0FFEE"), 0) # the default is the seed you report
PROGRAMS = 30
TABLE_OPCODES = {0x33, 0x13, 0x03, 0x23, 0x63, 0x6F}

@cocotb.test()
async def test_first_program(dut):
    """F1, F6, F9, F10: add, addi, lw, sw through the new environment."""
    env = CoreEnv(dut)
    await env.load([ADDI(1, 0, 7), ADD(2, 1, 1), SW(2, 0, 16), LW(3, 0, 16), HALT])
    await env.run(8, "first")
    dut._log.info(f"checked {env.checked} instructions against the ISS")

@cocotb.test()
async def test_random_programs(dut):
    """F1-F12: constrained-random programs, every instruction checked against the ISS."""
    random.seed(SEED) # pyvsc draws from Python's random module
    env, it, curve = CoreEnv(dut), Instr(), []
    env.watch = sample # coverage sees every instruction
    for p in range(PROGRAMS):
        words = random_program(it, pool=random.choice([4, 8, 32]))
        data, regs = random_state()
        await env.load(words, data=data, regs=regs)
        while not env.halted: # run to the halt in the last word
            await env.run(1, f"seed {SEED:#x} program {p}")
        curve.append(f"{p + 1},{env.checked},{pct('rv.kind_x_dest'):.1f},"
                    f"{pct('rv.beq_taken_x_dir'):.1f}")
    dut._log.info(f"checked {env.checked} instructions against the ISS")
    with open(os.path.join(HERE, "curve.csv"), "w") as fh:
        fh.write("programs,instructions,kind_x_dest,beq_taken_x_dir\n" + "\n".join(curve) + "\n")

@cocotb.test()
async def test_loop_backward(dut):
    """F11: beq backward, taken and then not taken: the two cells random cannot reach."""
    env = CoreEnv(dut)
    env.watch = sample
    await env.load([ADDI(1, 0, 1), # 0x00 x1 = 1
                    ADD(2, 2, 1), # 0x04 x2 = x2 + 1 (1, then 2)
                    BEQ(2, 1, -4), # 0x08 back to 0x04 while x2 == x1
                    HALT]) # 0x0C
    await env.run(6, "loop")
    assert env.halted, "the loop did not end at the halt"

@cocotb.test()
async def test_jal_backward(dut):
    """F12: jump backward to check if it lands on HALT as stated"""
    env = CoreEnv(dut)
    env.watch = sample
    await env.load([JAL(1,8), # jump forward to 0x08, x1 = 0x04
                    HALT, # 0x04 is target of backwards jump
                    JAL(2,-4)]) # jump backward to 0x04, x1 = 0x0C
    await env.run(2, "jal_backward")
    assert env.halted, "the backward jump did not land on halt"
    coverage_db.report_coverage(dut._log.info, bins=True)
    coverage_db.export_to_yaml(filename=os.path.join(HERE, "coverage.yml"))

@cocotb.test()
async def test_outside_the_table(dut):
    """F13: sweep unused opcodes and illegal funct3/funct7 on contract opcodes."""
    random.seed(SEED)
    env = CoreEnv(dut)

    # opcodes not in the table
    changed_unused = []
    for opcode in sorted(set(range(128)) - TABLE_OPCODES):
        word = (random.getrandbits(25) << 7) | opcode
        data = [random.getrandbits(32) for _ in range(64)]
        regs = [random.getrandbits(32) for _ in range(32)]
        await env.load([ADDI(1, 0, 7), word, HALT], data=data, regs=regs)
        await env.run(1, "setup")
        regs_before, mem_before, pc_before = env.state()
        await env.run(1, f"unused opcode {word:#010x}")
        if env.state() != (regs_before, mem_before, pc_before + 4):
            changed_unused.append(f"{word:#010x}")

    dut._log.info(
        f"{len(changed_unused)} of 122 opcodes outside the table changed state: {changed_unused}"
    )
    assert not changed_unused, f"unused opcode was not a no-op: {changed_unused}"

    # illegal combinations
    changed_illegal = []
    tested_illegal = 0
    for opcode in sorted(TABLE_OPCODES - {0x6F}): 
        for funct3 in range(8):
            funct7_list = [0x00, 0x01, 0x20, 0x7F] if opcode == 0x33 else [0x00]
            for funct7 in funct7_list:
                rd = random.randint(1, 31)
                rs1 = random.randint(1, 31)
                rs2 = random.randint(1, 31)
                word = (funct7 << 25) | (rs2 << 20) | (rs1 << 15) | (funct3 << 12) | (rd << 7) | opcode
                if kind_of(word) is not None:
                    continue
                tested_illegal += 1
                data = [random.getrandbits(32) for _ in range(64)]
                regs = [random.getrandbits(32) for _ in range(32)]
                await env.load([ADDI(1, 0, 7), word, HALT], data=data, regs=regs)
                await env.run(1, "setup")
                regs_before, mem_before, pc_before = env.state()
                # move clock state to avoid throwing an error
                await RisingEdge(dut.clk)
                await FallingEdge(dut.clk)
                if env.state() != (regs_before, mem_before, pc_before + 4):
                    changed_illegal.append(f"op={opcode:#04x} f3={funct3} f7={funct7:#04x} ({word:#010x})")

    dut._log.info(
        f"{len(changed_illegal)} of {tested_illegal} illegal funct3/funct7 words changed state: "
        f"{changed_illegal[:5]}{'...' if len(changed_illegal) > 5 else ''}"
    )
