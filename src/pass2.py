
from optab import OPTAB, REGISTERS


def register_number(register):
    register = register.upper()

    if register not in REGISTERS:
        raise ValueError(f"Invalid register: {register}")

    return REGISTERS[register]


def is_number(value):
    try:
        int(value)
        return True
    except ValueError:
        return False


def get_value(operand, symtab, littab=None):
    if is_number(operand):
        return int(operand)

    if operand in symtab:
        return symtab[operand]

    if littab is not None and operand in littab:
        if littab[operand] is None:
            raise ValueError(f"Literal has no address: {operand}")

        return littab[operand]

    raise ValueError(f"Undefined symbol or literal: {operand}")


def make_word(operand):
    value = int(operand)

    if value < 0:
        value &= 0xFFFFFF

    if not 0 <= value <= 0xFFFFFF:
        raise ValueError("WORD value is out of range")

    return f"{value:06X}"


def make_byte(operand):
    operand = operand.upper()

    if operand.startswith("C'") and operand.endswith("'"):
        text = operand[2:-1]
        return "".join(f"{ord(char):02X}" for char in text)

    if operand.startswith("X'") and operand.endswith("'"):
        value = operand[2:-1]

        if len(value) % 2 != 0:
            raise ValueError("Hex BYTE must contain an even number of digits")

        return value

    raise ValueError(f"Invalid BYTE operand: {operand}")


def make_format2(opcode, operand):
    opcode_value = int(OPTAB[opcode]["opcode"], 16)
    operands = [item.strip().upper() for item in operand.split(",")]

    if opcode in {"CLEAR", "TIXR"}:
        if len(operands) != 1:
            raise ValueError(f"{opcode} requires one register")

        r1 = register_number(operands[0])
        r2 = 0

    elif opcode in {"SHIFTL", "SHIFTR"}:
        if len(operands) != 2:
            raise ValueError(f"{opcode} requires a register and shift count")

        r1 = register_number(operands[0])
        count = int(operands[1])

        if not 1 <= count <= 16:
            raise ValueError("Shift count must be between 1 and 16")

        r2 = count - 1

    elif opcode == "SVC":
        if len(operands) != 1:
            raise ValueError("SVC requires one service number")

        number = int(operands[0])

        if not 0 <= number <= 15:
            raise ValueError("SVC number must be between 0 and 15")

        r1 = number
        r2 = 0

    else:
        if len(operands) != 2:
            raise ValueError(f"{opcode} requires two registers")

        r1 = register_number(operands[0])
        r2 = register_number(operands[1])

    code = (opcode_value << 8) | (r1 << 4) | r2

    return f"{code:04X}"


def split_operand(operand):
    mode = "simple"

    if operand.startswith("#"):
        mode = "immediate"
        operand = operand[1:]

    elif operand.startswith("@"):
        mode = "indirect"
        operand = operand[1:]

    indexed = False

    if operand.upper().endswith(",X"):
        indexed = True
        operand = operand[:-2]

    return mode, operand, indexed


def make_format3(opcode, operand, address, symtab, base, littab=None):
    mode, operand, indexed = split_operand(operand)

    opcode_value = int(OPTAB[opcode]["opcode"], 16)

    if mode == "simple":
        n, i = 1, 1
    elif mode == "immediate":
        n, i = 0, 1
    else:
        n, i = 1, 0

    x = 1 if indexed else 0
    b = 0
    p = 0
    e = 0

    value = get_value(operand, symtab, littab)

    if mode == "immediate" and is_number(operand):
        disp = value

    else:
        next_address = address + 3
        disp = value - next_address

        if -2048 <= disp <= 2047:
            p = 1

        elif base is not None:
            disp = value - base

            if 0 <= disp <= 4095:
                b = 1
            else:
                raise ValueError(
                    f"Value cannot be represented in format 3: {operand}"
                )

        else:
            raise ValueError(
                f"PC-relative and BASE-relative addressing failed: {operand}"
            )

    if not (-2048 <= disp <= 4095):
        raise ValueError(f"Invalid displacement: {disp}")

    if disp < 0:
        disp &= 0xFFF

    first = (opcode_value & 0xFC) | (n << 1) | i

    second = (
        (x << 7)
        | (b << 6)
        | (p << 5)
        | (e << 4)
        | ((disp >> 8) & 0x0F)
    )

    third = disp & 0xFF

    return f"{first:02X}{second:02X}{third:02X}"


def make_format4(opcode, operand, symtab, littab=None):
    mode, operand, indexed = split_operand(operand)

    opcode_value = int(OPTAB[opcode]["opcode"], 16)

    if mode == "simple":
        n, i = 1, 1
    elif mode == "immediate":
        n, i = 0, 1
    else:
        n, i = 1, 0

    x = 1 if indexed else 0
    b = 0
    p = 0
    e = 1

    value = get_value(operand, symtab, littab)

    if not 0 <= value <= 0xFFFFF:
        raise ValueError("Format 4 address is out of range")

    first = (opcode_value & 0xFC) | (n << 1) | i

    second = (
        (x << 7)
        | (b << 6)
        | (p << 5)
        | (e << 4)
        | ((value >> 16) & 0x0F)
    )

    third = (value >> 8) & 0xFF
    fourth = value & 0xFF

    return f"{first:02X}{second:02X}{third:02X}{fourth:02X}"


def generate_object_code(opcode, operand, address, symtab, base, littab=None):
    if opcode == "WORD":
        return make_word(operand)

    if opcode == "BYTE":
        return make_byte(operand)

    extended = opcode.startswith("+")

    if extended:
        opcode = opcode[1:]

    if opcode == "RSUB":
        return "4F0000"

    if opcode not in OPTAB:
        raise ValueError(f"Invalid operation code: {opcode}")

    formats = OPTAB[opcode]["formats"]

    if 1 in formats:
        if extended:
            raise ValueError(f"{opcode} cannot use format 4")
        if operand:
            raise ValueError(f"{opcode} does not take an operand")
        return OPTAB[opcode]["opcode"]

    if 2 in formats:
        if extended:
            raise ValueError(f"{opcode} cannot use format 4")
        return make_format2(opcode, operand)

    if extended:
        return make_format4(opcode, operand, symtab, littab)

    return make_format3(
        opcode,
        operand,
        address,
        symtab,
        base,
        littab
    )
