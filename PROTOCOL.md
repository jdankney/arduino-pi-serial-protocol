Frame format (v1):

[0]  START   = 0xAA
[1]  LEN     = number of bytes from TYPE to CHECKSUM inclusive
[2]  TYPE    = message type
[3]  SEQ     = sequence 0-255
[3..N-2] PAYLOAD (optional)
[N-1] CHECKSUM = XOR of all bytes from LEN through last payload byte

Message types:
0x01 = PING
0x02 = PONG
0x03 = LED_ON
0x04 = LED_OFF
0xFF = ERROR