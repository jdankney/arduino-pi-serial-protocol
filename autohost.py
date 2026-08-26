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
    if len(resp) < 13:  # full frame length
        return None
    if resp[2] != 0x10:
        return None

    # resp layout:
    # 0: START
    # 1: LEN
    # 2: TYPE
    # 3: SEQ
    # 4-7: frames_seen
    # 8-11: frames_valid
    # 12: checksum

    frames_seen = int.from_bytes(resp[4:8], 'big')
    frames_valid = int.from_bytes(resp[8:12], 'big')
    return frames_seen, frames_valid

def read_frame():
    buf = bytearray()
    length = None  # initialize
    while True:
        b = ser.read(1)
        if not b:
            return None  # timeout
        if not buf and b[0] != 0xAA:
            continue  # wait for START
        buf.append(b[0])
        if len(buf) == 2:  # got START + LEN
            length = buf[1]
        if length is not None and len(buf) == 2 + length:  # full frame received
            return bytes(buf)

# Serial 
ser = serial.Serial('/dev/ttyACM0', 115200, timeout=1)
time.sleep(2)

# automate
while True:
    cmd = input("Command (ping/pong/on/off/stats/bad/partial/exit): ")

    if cmd == "ping":
        ser.write(make_frame(0x01))
        print("PING sent")
    elif cmd == "pong":
        ser.write(make_frame(0x02))
        print("PONG sent")
    elif cmd == "on":
        ser.write(make_frame(0x03))
        print("LED ON")
    elif cmd == "off":
        ser.write(make_frame(0x04))
        print("LED OFF")
    elif cmd == "stats":
        ser.reset_input_buffer()
        ser.write(make_frame(0x10))
        time.sleep(0.05)  # 50ms to let Arduino respond
        while True:
            resp = read_frame()
            if not resp:
                print("No response")
                break
            if resp[2] != 0x10:   # skip non-STATS
                continue
            result = parse_stats(resp)
            if result:
                frames_seen, frames_valid = result
                print("STATS raw:", resp.hex())
                print("Seen:", frames_seen)
                print("Valid:", frames_valid)
            break
    elif cmd == "bad":
        bad = bytearray(make_frame(0x03))
        bad[-1] ^= 0xFF
        ser.write(bad)
        print("Bad Frame Sent!")
    elif cmd == "partial":
        partial = make_frame(0x03)
        ser.write(partial[:3])
        print("Partial Frame Sent!")
    elif cmd == "exit":
        break
    else:
        print("Unknown command")

# # Ping
# ping = make_frame(0x01)
# ser.write(ping)
# print("PING sent")

# # Response
# resp = ser.read(64)
# print("Response:", resp.hex())

# # LED On
# ser.write(make_frame(0x03))
# print("LED ON")

# time.sleep(2)

# # LED Off
# ser.write(make_frame(0x04))
# print("LED OFF")

# # Bad checksum
# bad = bytearray(make_frame(0x03))
# bad[-1] ^= 0xFF # flipping the checksum here
# ser.write(bad)
# print("Bad frame sent")

# # Partial frame
# partial = make_frame(0x03)
# ser.write(partial[:3]) # cutting the frame short
# print ("Partial frame sent")

# # Stats
# ser.write(make_frame(0x10))
# resp = ser.read(64)
# print("STATS raw:", resp.hex())

# frames_seen = int.from_bytes(resp[3:7], 'big')
# frames_valid = int.from_bytes(resp[7:11], 'big')
# print("Seen:", frames_seen)
# print("Valid:", frames_valid) 