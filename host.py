import serial
import time

START = 0xAA
seq = 0

def make_frame(msg_type, payload=b''):
    global seq
    START = 0xAA
    length = 1 + 1 + len(payload) + 1  # TYPE + SEQ + PAYLOAD + CHECKSUM

    frame = bytearray()
    frame.append(START)
    frame.append(length)
    frame.append(msg_type)
    frame.append(seq)
    frame.extend(payload)

    checksum = 0
    for b in frame[1:]:
        checksum ^= b
    frame.append(checksum)

    seq = (seq + 1) % 256  # increment sequence
    return frame

def parse_stats(resp):
    if len(resp) < 12:
        return None
    frames_seen = int.from_bytes(resp[3:7], 'big')
    frames_valid = int.from_bytes(resp[7:11], 'big')
    return frames_seen, frames_valid

# Serial 
ser = serial.Serial('/dev/ttyACM0', 115200, timeout=1)
time.sleep(2)

# Ping
ping = make_frame(0x01)
ser.write(ping)
print("PING sent")

# Response
resp = ser.read(64)
print("Response:", resp.hex())

# LED On
ser.write(make_frame(0x03))
print("LED ON")

time.sleep(2)

# LED Off
ser.write(make_frame(0x04))
print("LED OFF")

# Bad checksum
bad = bytearray(make_frame(0x03))
bad[-1] ^= 0xFF # flipping the checksum here
ser.write(bad)
print("Bad frame sent")

# Partial frame
partial = make_frame(0x03)
ser.write(partial[:3]) # cutting the frame short
print ("Partial frame sent")

# Stats
ser.write(make_frame(0x10))
resp = ser.read(64)
print("STATS raw:", resp.hex())

frames_seen = int.from_bytes(resp[3:7], 'big')
frames_valid = int.from_bytes(resp[7:11], 'big')
print("Seen:", frames_seen)
print("Valid:", frames_valid)