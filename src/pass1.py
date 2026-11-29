
from optab import OPTAB
from parser import parse_line


DIRECTIVES = {
    "START",
    "END",
    "BYTE",
    "WORD",
    "RESB",
    "RESW",
    "BASE",
    "NOBASE",
    "LTORG"
}


def byte_length(operand):
    operand = operand.upper()

    if operand.startswith("C'") and operand.endswith("'"):
        return len(operand[2:-1])

    if operand.startswith("X'") and operand.endswith("'"):
        value = operand[2:-1]

        if len(value) % 2 != 0:
            raise ValueError("Hex BYTE must contain an even number of digits")

        return len(value) // 2

    raise ValueError(f"Invalid BYTE operand: {operand}")


def instruction_length(opcode):
    extended = opcode.startswith("+")
    opcode = opcode.upper().lstrip("+")

    if opcode not in OPTAB:
        raise ValueError(f"Invalid operation code: {opcode}")

    formats = OPTAB[opcode]["formats"]

    if extended:
        if 4 not in formats:
            raise ValueError(f"{opcode} cannot use format 4")
        return 4

    return min(formats)


def calculate_length(opcode, operand):
    opcode = opcode.upper()

    if opcode == "WORD":
        return 3

    if opcode == "BYTE":
        return byte_length(operand)

    if opcode == "RESW":
        count = int(operand)

        if count < 0:
            raise ValueError("RESW cannot have a negative value")

        return 3 * count

    if opcode == "RESB":
        count = int(operand)

        if count < 0:
            raise ValueError("RESB cannot have a negative value")

        return count

    if opcode in OPTAB or opcode.startswith("+"):
        return instruction_length(opcode)

    raise ValueError(f"Invalid operation code: {opcode}")


def literal_length(literal):
    value = literal.upper()

    if value.startswith("=C'") and value.endswith("'"):
        return len(value[3:-1])

    if value.startswith("=X'") and value.endswith("'"):
        hex_value = value[3:-1]

        if len(hex_value) % 2 != 0:
            raise ValueError("Hex literal must contain an even number of digits")

        return len(hex_value) // 2

    raise ValueError(f"Invalid literal: {literal}")


def pass1(lines):
    locctr = 0
    start_address = 0
    symtab = {}
    littab = {}
    intermediate = []

    started = False

    def allocate_literals():
        nonlocal locctr

        for literal in littab:
            if littab[literal] is None:
                littab[literal] = locctr

                if literal.upper().startswith("=C'"):
                    operand = literal[1:]
                else:
                    operand = literal[1:]

                intermediate.append({
                    "address": locctr,
                    "label": "*",
                    "opcode": "BYTE",
                    "operand": operand
                })

                locctr += literal_length(literal)

    for line in lines:
        parsed = parse_line(line)

        if parsed is None:
            continue

        label = parsed["label"]
        opcode = parsed["opcode"]
        operand = parsed["operand"]

        if opcode == "START":
            if started:
                raise ValueError("START must be the first statement")

            start_address = int(operand, 16)

            if not 0 <= start_address <= 0xFFFFF:
                raise ValueError("START address is out of range")

            locctr = start_address
            started = True

            intermediate.append({
                "address": locctr,
                "label": label,
                "opcode": opcode,
                "operand": operand
            })

            continue

        if not started:
            started = True

        current_address = locctr

        if label:
            if label in symtab:
                raise ValueError(f"Duplicate symbol: {label}")

            symtab[label] = locctr

        if operand.startswith("="):
            if operand not in littab:
                literal_length(operand)
                littab[operand] = None

        if opcode == "LTORG":
            intermediate.append({
                "address": current_address,
                "label": label,
                "opcode": opcode,
                "operand": operand
            })

            allocate_literals()
            continue

        if opcode not in {"END", "BASE", "NOBASE"}:
            locctr += calculate_length(opcode, operand)

        intermediate.append({
            "address": current_address,
            "label": label,
            "opcode": opcode,
            "operand": operand
        })

        if opcode == "END":
            allocate_literals()
            break

    if any(address is None for address in littab.values()):
        allocate_literals()

    program_length = locctr - start_address

    return {
        "start_address": start_address,
        "program_length": program_length,
        "symtab": symtab,
        "littab": littab,
        "intermediate": intermediate
    }
