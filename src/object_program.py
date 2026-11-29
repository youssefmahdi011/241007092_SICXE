
def make_header(program_name, start_address, program_length):
    name = program_name[:6].ljust(6)

    return (
        f"H^{name}"
        f"^{start_address:06X}"
        f"^{program_length:06X}"
    )


def make_text_records(object_codes):
    records = []
    current_codes = []
    current_start = None
    current_address = None
    current_length = 0

    for address, code in object_codes:
        if not code:
            continue

        code_length = len(code) // 2

        if (
            current_start is None
            or address != current_address
            or current_length + code_length > 30
        ):
            if current_codes:
                records.append(
                    f"T^{current_start:06X}"
                    f"^{current_length:02X}"
                    f"^" + "".join(current_codes)
                )

            current_codes = []
            current_start = address
            current_length = 0

        current_codes.append(code)
        current_length += code_length
        current_address = address + code_length

    if current_codes:
        records.append(
            f"T^{current_start:06X}"
            f"^{current_length:02X}"
            f"^" + "".join(current_codes)
        )

    return records


def make_modification_records(addresses):
    records = []

    for address in addresses:
        records.append(f"M^{address:06X}^05")

    return records


def make_end(start_address):
    return f"E^{start_address:06X}"
