def parse_line(line):
    original = line.rstrip()

    if not original.strip():
        return None

    if original.lstrip().startswith("."):
        return None

    parts = original.split()

    if len(parts) == 1:
        return {
            "label": "",
            "opcode": parts[0].upper(),
            "operand": ""
        }

    if len(parts) == 2:
        return {
            "label": "",
            "opcode": parts[0].upper(),
            "operand": parts[1]
        }

    return {
        "label": parts[0],
        "opcode": parts[1].upper(),
        "operand": " ".join(parts[2:])
    }