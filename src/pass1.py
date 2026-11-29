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
        return len(operand[2:-1]) // 2

    return 1


def instruction_length(opcode):
    if opcode.startswith("+"):
        return 4

    opcode = opcode.upper()

    if opcode in OPTAB:
        formats = OPTAB[opcode]

        if 1 in formats:
            return 1

        if 2 in formats:
            return 2

        return 3

    return None


def calculate_length(opcode, operand):
    opcode = opcode.upper()

    if opcode == "WORD":
        return 3

    if opcode == "BYTE":
        return byte_length(operand)

    if opcode == "RESW":
        return 3 * int(operand)

    if opcode == "RESB":
        return int(operand)

    length = instruction_length(opcode)

    if length is not None:
        return length

    return 0


def pass1(lines):
    locctr = 0
    start_address = 0
    symtab = {}
    littab = {}
    intermediate = []

    started = False

    for line in lines:
        parsed = parse_line(line)

        if parsed is None:
            continue

        label = parsed["label"]
        opcode = parsed["opcode"]
        operand = parsed["operand"]

        if opcode == "START":
            start_address = int(operand, 16)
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
                littab[operand] = None

        if opcode == "LTORG":
            for literal in littab:
                if littab[literal] is None:
                    littab[literal] = locctr
                    locctr += literal_length(literal)

        elif opcode not in {"END", "BASE", "NOBASE"}:
            locctr += calculate_length(opcode, operand)

        intermediate.append({
            "address": current_address,
            "label": label,
            "opcode": opcode,
            "operand": operand
        })

        if opcode == "END":
            for literal in littab:
                if littab[literal] is None:
                    littab[literal] = locctr
                    locctr += literal_length(literal)

            break

    program_length = locctr - start_address

    return {
        "start_address": start_address,
        "program_length": program_length,
        "symtab": symtab,
        "littab": littab,
        "intermediate": intermediate
    }


def literal_length(literal):
    value = literal.upper()

    if value.startswith("=C'") and value.endswith("'"):
        return len(value[3:-1])

    if value.startswith("=X'") and value.endswith("'"):
        return len(value[3:-1]) // 2

    return 3