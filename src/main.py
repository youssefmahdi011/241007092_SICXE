import sys

from pass1 import pass1
from pass2 import generate_object_code


def main():
    if len(sys.argv) != 2:
        print("Usage: python src/main.py <file.asm>")
        return

    filename = sys.argv[1]

    try:
        with open(filename, "r") as file:
            lines = file.readlines()

        result = pass1(lines)

        print()
        print("SIC/XE ASSEMBLER")
        print("================")
        print(f"Start address: {result['start_address']:04X}")
        print(f"Program length: {result['program_length']:04X}")

        print()
        print("SYMTAB")
        print("------")

        for symbol, address in result["symtab"].items():
            print(f"{symbol:<10} {address:04X}")

        print()
        print("OBJECT CODE")
        print("-----------")

        base = None

        for line in result["intermediate"]:
            address = line["address"]
            opcode = line["opcode"]
            operand = line["operand"]

            if opcode == "BASE":
                if operand in result["symtab"]:
                    base = result["symtab"][operand]
                else:
                    base = int(operand, 16)

                continue

            if opcode == "NOBASE":
                base = None
                continue

            if opcode in {"START", "END", "LTORG", "RESB", "RESW", "BASE", "NOBASE"}:                continue

            object_code = generate_object_code(
                opcode,
                operand,
                address,
                result["symtab"],
                base
            )

            print(f"{address:04X}  {opcode:<8} {operand:<15} {object_code}")

    except FileNotFoundError:
        print(f"File not found: {filename}")

    except ValueError as error:
        print(f"Assembler error: {error}")


if __name__ == "__main__":
    main()