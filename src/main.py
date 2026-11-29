
import sys
import os

from pass1 import pass1
from pass2 import generate_object_code
from object_program import (
    make_header,
    make_text_records,
    make_modification_records,
    make_end
)


def main():
    if len(sys.argv) != 2:
        print("Usage: python src/main.py <file.asm>")
        return

    filename = sys.argv[1]

    try:
        with open(filename, "r") as file:
            lines = file.readlines()

        result = pass1(lines)

        start_address = result["start_address"]
        program_length = result["program_length"]
        symtab = result["symtab"]
        littab = result["littab"]

        program_name = "PROGRAM"
        end_address = start_address

        for line in result["intermediate"]:
            if line["opcode"] == "START":
                program_name = line["label"] or "PROGRAM"

            if line["opcode"] == "END" and line["operand"]:
                if line["operand"] in symtab:
                    end_address = symtab[line["operand"]]

        print()
        print("SIC/XE ASSEMBLER")
        print("================")
        print(f"Start address: {start_address:04X}")
        print(f"Program length: {program_length:04X}")

        print()
        print("SYMTAB")
        print("------")

        for symbol, address in symtab.items():
            print(f"{symbol:<10} {address:04X}")

        print()
        print("LITTAB")
        print("------")

        for literal, address in littab.items():
            print(f"{literal:<15} {address:04X}")

        print()
        print("OBJECT CODE")
        print("-----------")

        base = None
        object_codes = []
        modification_addresses = []

        for line in result["intermediate"]:
            address = line["address"]
            opcode = line["opcode"]
            operand = line["operand"]

            if opcode == "BASE":
                if operand in symtab:
                    base = symtab[operand]
                else:
                    base = int(operand)

                continue

            if opcode == "NOBASE":
                base = None
                continue

            if opcode in {
                "START", "END", "LTORG",
                "RESB", "RESW"
            }:
                continue

            object_code = generate_object_code(
                opcode,
                operand,
                address,
                symtab,
                base,
                littab
            )

            if object_code:
                print(
                    f"{address:04X}  "
                    f"{opcode:<8} "
                    f"{operand:<15} "
                    f"{object_code}"
                )

                object_codes.append((address, object_code))

                if opcode.startswith("+"):
                    target = operand.split(",")[0].lstrip("#@")

                    if target in symtab:
                        modification_addresses.append(address + 1)

        header = make_header(
            program_name,
            start_address,
            program_length
        )

        text_records = make_text_records(object_codes)

        modification_records = make_modification_records(
            modification_addresses
        )

        end_record = make_end(end_address)

        object_program = [
            header,
            *text_records,
            *modification_records,
            end_record
        ]

        print()
        print("OBJECT PROGRAM")
        print("--------------")

        for record in object_program:
            print(record)

        object_filename = os.path.splitext(filename)[0] + ".obj"

        with open(object_filename, "w") as file:
            file.write("\n".join(object_program) + "\n")

        print()
        print(f"Object file created: {object_filename}")

    except FileNotFoundError:
        print(f"File not found: {filename}")

    except (ValueError, IndexError) as error:
        print(f"Assembler error: {error}")


if __name__ == "__main__":
    main()
