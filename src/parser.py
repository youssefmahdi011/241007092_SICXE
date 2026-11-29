
def split_fields(line):
    fields = []
    current = ""
    quote = None

    for char in line:
        if char in ("'", '"'):
            if quote is None:
                quote = char
            elif quote == char:
                quote = None

            current += char

        elif char.isspace() and quote is None:
            if current:
                fields.append(current)
                current = ""

        else:
            current += char

    if current:
        fields.append(current)

    return fields


def parse_line(line):
    original = line.rstrip()

    if not original.strip():
        return None

    if original.lstrip().startswith("."):
        return None

    has_label = not original[0].isspace()
    parts = split_fields(original)

    if has_label:
        if len(parts) < 2:
            raise ValueError(f"Invalid assembly line: {original}")

        return {
            "label": parts[0],
            "opcode": parts[1].upper(),
            "operand": " ".join(parts[2:])
        }

    return {
        "label": "",
        "opcode": parts[0].upper(),
        "operand": " ".join(parts[1:])
    }
