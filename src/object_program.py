def make_header(program_name, start_address, program_length):
    name = program_name[:6].ljust(6)

    return (
        f"H^{name}"
        f"^{start_address:06X}"
        f"^{program_length:06X}"
    )


def make_text(start_address, object_codes):
    if not object_codes:
        return ""

    code = "".join(object_codes)

    return (
        f"T^{start_address:06X}"
        f"^{len(bytes.fromhex(code)):02X}"
        f"^{code}"
    )


def make_end(start_address):
    return f"E^{start_address:06X}"