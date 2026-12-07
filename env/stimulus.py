import random
import vsc
from models.rv32i_model import ADD, ADDI, AND, ANDI, BEQ, JAL, LW, OR, ORI, SUB, SW, XOR
from env.core_env import HALT

K_LW, K_SW, K_BEQ, K_JAL = 8, 9, 10, 11
LAST = 63

# Corner-case initial values 
VALUES = [0, 1, 2, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFE, 0xFFFFFFFF]


@vsc.randobj
class Instr:


    def __init__(self):
        self.kind = vsc.rand_uint8_t()
        self.rd = vsc.rand_bit_t(5)
        self.rs1 = vsc.rand_bit_t(5)
        self.rs2 = vsc.rand_bit_t(5)
        self.imm = vsc.rand_int16_t()
        self.hop = vsc.rand_int8_t()

        # State variables configured per slot before randomize()
        self.pool = vsc.uint8_t(32)
        self.left = vsc.uint8_t(LAST)

    @vsc.constraint
    def legal_c(self):
        self.kind < 12
        self.imm >= -2048
        self.imm <= 2047

    @vsc.constraint
    def shape_c(self):
        """Stimulus shaping for register reuse, immediate corners, and forward termination."""
        self.rd < self.pool
        self.rs1 < self.pool
        self.rs2 < self.pool

        # Weight immediate signs: negative, zero, positive (including boundaries)
        vsc.dist(self.imm, [
            vsc.weight(-2048, 10),
            vsc.weight(vsc.rng(-2047, -1), 30),
            vsc.weight(0, 20),
            vsc.weight(vsc.rng(1, 2046), 30),
            vsc.weight(2047, 10),
        ])

        # Forward branches/jumps only in CRV so every program terminates at LAST
        self.hop > 0
        self.hop <= self.left
        self.hop <= 4

    def word(self):
        k = int(self.kind)
        rd, rs1, rs2 = int(self.rd), int(self.rs1), int(self.rs2)
        imm, offset = int(self.imm), 4 * int(self.hop)

        if k < 5:
            return (ADD, SUB, AND, OR, XOR)[k](rd, rs1, rs2)
        if k < 8:
            return (ADDI, ANDI, ORI)[k - 5](rd, rs1, imm)
        if k == K_LW:
            return LW(rd, rs1, imm)
        if k == K_SW:
            return SW(rs2, rs1, imm)
        if k == K_BEQ:
            return BEQ(rs1, rs2, offset)
        return JAL(rd, offset)


def random_program(it, pool=32):
    words = []
    it.pool = pool
    for slot in range(LAST):
        it.left = LAST - slot
        it.randomize()
        words.append(it.word())
    return words + [HALT]


def random_state():
    return (
        [random.choice(VALUES) for _ in range(64)],
        [random.choice(VALUES) for _ in range(32)],
    )
