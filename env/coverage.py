from cocotb_coverage.coverage import CoverCross, CoverPoint, coverage_db
from env.core_env import HALT

R_TYPE = {
    (0, 0x00): "add",
    (0, 0x20): "sub",
    (7, 0x00): "and",
    (6, 0x00): "or",
    (4, 0x00): "xor",
}
OTHERS = {
    (0x13, 0): "addi",
    (0x13, 7): "andi",
    (0x13, 6): "ori",
    (0x03, 2): "lw",
    (0x23, 2): "sw",
    (0x63, 0): "beq",
}
NAMES = list(R_TYPE.values()) + list(OTHERS.values()) + ["jal"]
NO_DEST = ["sw", "beq"]
IMM_INSTRS = {"addi", "andi", "ori", "lw", "sw"}


def kind_of(word):
    opcode = word & 0x7F
    funct3 = (word >> 12) & 0x7
    funct7 = (word >> 25) & 0x7F
    if opcode == 0x33:
        return R_TYPE.get((funct3, funct7))
    if opcode == 0x6F:
        return "jal"
    return OTHERS.get((opcode, funct3))


def imm_sign_of(kind, word):
    """Classify immediate sign ('neg', 'zero', 'pos') for I-type and S-type instructions."""
    if kind == "sw":
        imm12 = (((word >> 25) & 0x7F) << 5) | ((word >> 7) & 0x1F)
    else:
        imm12 = (word >> 20) & 0xFFF
    if imm12 & 0x800:
        return "neg"
    return "zero" if imm12 == 0 else "pos"


# C1, C2, X1: Instruction kind x Destination register (x0 vs x1-x31)
@CoverPoint("rv.kind", xf=lambda kind, word: kind, bins=NAMES)
@CoverPoint(
    "rv.dest",
    xf=lambda kind, word: ((word >> 7) & 0x1F) == 0,
    bins=[True, False],
    bins_labels=["x0", "other"],
)
@CoverCross(
    "rv.kind_x_dest",
    items=["rv.kind", "rv.dest"],
    ign_bins=[(k, d) for k in NO_DEST for d in ("x0", "other")],
)
def sample_instr(kind, word):
    pass


# C3, C4, X2: BEQ outcome x Branch direction
@CoverPoint(
    "rv.beq_taken",
    xf=lambda taken, back: taken,
    bins=[True, False],
    bins_labels=["taken", "not taken"],
)
@CoverPoint(
    "rv.beq_dir",
    xf=lambda taken, back: back,
    bins=[True, False],
    bins_labels=["backward", "forward"],
)
@CoverCross("rv.beq_taken_x_dir", items=["rv.beq_taken", "rv.beq_dir"])
def sample_beq(taken, back):
    pass


# C5: JAL direction
@CoverPoint(
    "rv.jal_dir",
    xf=lambda back: back,
    bins=[True, False],
    bins_labels=["backward", "forward"],
)
def sample_jal(back):
    pass


# C6: Immediate sign extension
@CoverPoint(
    "rv.imm_sign",
    xf=lambda sign: sign,
    bins=["neg", "zero", "pos"],
)
def sample_imm(sign):
    pass


def sample(word, iss):
    kind = kind_of(word)
    if kind is None or word == HALT:
        return

    sample_instr(kind, word)

    if kind == "beq":
        rs1, rs2 = (word >> 15) & 0x1F, (word >> 20) & 0x1F
        taken = iss.reg(rs1) == iss.reg(rs2)
        back = bool((word >> 31) & 1)
        sample_beq(taken, back)
    elif kind == "jal":
        back = bool((word >> 31) & 1)
        sample_jal(back)
    elif kind in IMM_INSTRS:
        sample_imm(imm_sign_of(kind, word))


def pct(name):
    return coverage_db[name].cover_percentage
