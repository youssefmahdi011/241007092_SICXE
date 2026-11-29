

\# SIC/XE Assembler



\## Project Description

A two-pass SIC/XE assembler implemented using Python.



\## Programming Language

\- Python 3



\## Project Structure

\- `src/`: Contains the assembler source code.

\- `test/`: Contains development tests.

\- `test/actual/`: Contains final assessment assembly programs.

\- `screenshot/`: Contains screenshots of assembler execution.



\## How to Run

Open a terminal in the project folder and run:



```bash

python src/main.py test/actual/Test1.asm

```



Replace `Test1.asm` with the name of another assembly source file.



The assembler generates an `.obj` file in the same folder as the input file.



\## Pass 1

Pass 1 reads the assembly source code and:

\- Assigns addresses using the location counter (LOCCTR).

\- Builds the symbol table (SYMTAB).

\- Builds the literal table (LITTAB).

\- Calculates the program length.

\- Creates intermediate information for Pass 2.



\## Pass 2

Pass 2:

\- Generates object code for instructions and data.

\- Handles different instruction formats.

\- Supports immediate, indirect, simple, and indexed addressing.

\- Uses PC-relative and BASE-relative addressing.

\- Generates the object program records.



\## Object Program Records

\- H: Header record.

\- T: Text record.

\- M: Modification record.

\- E: End record.



\## Tests

Assembly test programs are stored in `test/actual/`.



\## Screenshots

Command-line execution screenshots are stored in `screenshot/`.



