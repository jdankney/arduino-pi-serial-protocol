# arduinopi-serial-protocol

A small, framed wire protocol between an **Arduino Uno R3** and a host machine
(Raspberry Pi / any Linux box) over USB serial. Not "print a string and parse
it", real framing, length fields, checksums, a byte-by-byte parser state
machine, and a Python host to drive and test it.

Full writeup (design, the bugs, what I learned):
**[Rolling My Own Serial Protocol (Arduino <-> Pi)](https://jdankney.dev/projects/arduinopi-usb-protocol/)**

> **Status: v1 baseline.** The working protocol is done: framing, checksum,
> and a set of commands all functional. The *adversarial / security* half
> (replay protection, MACs, fuzzing) is designed but not built yet. See
> [Roadmap](#roadmap).

---

## What this is

A from-scratch exercise in building an actual wire protocol instead of leaning
on a library. The Arduino is the resource-constrained "device," the host is the
"spoiled" side with all the RAM; the same asymmetry every real embedded-to-host
link has. The whole point was to understand *why* protocols look the way they
do by hitting the problems firsthand.

## Frame format (v1)

Every message is a framed packet, not a loose string:

```
[0]    START    = 0xAA
[1]    LEN      = number of bytes from TYPE to CHECKSUM inclusive
[2]    TYPE     = message type (see below)
[...]  PAYLOAD  = optional
[N-1]  CHECKSUM = XOR of all bytes from LEN through the last payload byte
```

### Message types

| Byte  | Type    | Direction   | Meaning                          |
|-------|---------|-------------|----------------------------------|
| 0x01  | PING    | host → dev  | request a PONG                   |
| 0x02  | PONG    | dev → host  | reply to PING                    |
| 0x03  | LED_ON  | host → dev  | turn the built-in LED on         |
| 0x04  | LED_OFF | host → dev  | turn the built-in LED off        |
| 0x10  | STATS   | both        | device reports frames-seen / frames-valid |

## Files

```
sketch_feb20a.ino  # Arduino sketch: parser state machine + command handling
autohost.py        # Python host: builds/sends frames, reads/parses responses
```

## Running it

**Device side (Arduino):**
1. Open `sketch_feb20a.ino` in the Arduino IDE.
2. Flash it to an Arduino Uno R3. Serial runs at **115200 baud**.

**Host side (Python):**
```bash
pip install pyserial
python3 autohost.py
```
Then enter commands at the prompt:
```
Command (ping/pong/on/off/stats/bad/partial/exit):
```

| Command   | Does                                                        |
|-----------|-------------------------------------------------------------|
| `ping`    | sends PING, expects PONG                                     |
| `pong`    | sends a PONG frame                                           |
| `on`/`off`| toggles the Arduino's built-in LED                          |
| `stats`   | asks the device for its frames-seen / frames-valid counters |
| `bad`     | (stub) send a deliberately malformed frame                  |
| `partial` | (stub) send half a frame to test the parser                 |
| `exit`    | quit                                                         |

> You may need to point `autohost.py` at your serial device (e.g.
> `/dev/ttyACM0` or `/dev/ttyUSB0`) — check the port variable near the top.

## What made this non-trivial

Three classic serial bugs, all documented in the writeup:

1. **Partial reads.** `ser.read(n)` returns *up to* n bytes, not exactly n; a
   frame can arrive split across reads. The host accumulates bytes until a full
   `START + LEN + body` is present rather than assuming a whole frame lands at once.
2. **Timing / buffering races.** The host must give the device time to respond
   (`time.sleep`) and flush stale bytes (`ser.reset_input_buffer()`) or it reads
   before the reply arrives.
3. **Defensive parsing > format.** The hard part of a wire protocol isn't the
   frame layout, it's that the transport lies to you (late, split, out-of-order
   bytes), and every layer has to survive that.

## Roadmap

The working protocol is step one. The half I actually find most interesting,
and haven't built yet, is making it adversarial:

- [ ] Wire up the `bad` / `partial` stubs to actually fuzz the device
- [ ] Sequence numbers + replay protection (reject duplicate / out-of-order frames)
- [ ] A crude MAC so the device only accepts frames it can authenticate
- [ ] "Fail closed" behavior + rate limiting under a flood

## License

MIT — do whatever you want with it. (This is original code, not derived from a
GPL project, so unlike my Meshtastic repos it's permissively licensed.)
