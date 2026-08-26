#define START_BYTE 0xAA

uint32_t frames_seen = 0;
uint32_t frames_valid = 0;
uint8_t last_seq = 0xFF;

enum ParseState {
  WAIT_START,
  READ_LEN,
  READ_BODY
};

ParseState state = WAIT_START;

uint8_t length = 0;
uint8_t index = 0;
uint8_t buffer[32];   // enough for now
uint8_t checksum = 0;

void resetParser() {
  state = WAIT_START;
  index = 0;
  checksum = 0;
}

void handleFrame(uint8_t *buf, uint8_t len) {
    if (len < 2) return;  // need TYPE + SEQ
    uint8_t type = buf[0];
    uint8_t seq  = buf[1];
    uint8_t *payload = buf + 2;
    uint8_t payload_len = len - 2;

    // replay protection
    if (seq == last_seq) return;
    last_seq = seq;

    switch(type) {
        case 0x01: { // PING
            uint8_t resp[5] = {START_BYTE, 3, 0x02, seq, 3 ^ 0x02 ^ seq};
            Serial.write(resp, 5);
            break;
        }
        case 0x03: digitalWrite(LED_BUILTIN, HIGH); break;
        case 0x04: digitalWrite(LED_BUILTIN, LOW); break;
        case 0x10: { // STATS
            uint8_t resp[13];
            resp[0] = START_BYTE;
            resp[1] = 10;  // TYPE + SEQ + 8 payload + checksum
            resp[2] = 0x10;
            resp[3] = seq;
            resp[4] = (frames_seen >> 24) & 0xFF;
            resp[5] = (frames_seen >> 16) & 0xFF;
            resp[6] = (frames_seen >> 8) & 0xFF;
            resp[7] = frames_seen & 0xFF;
            resp[8] = (frames_valid >> 24) & 0xFF;
            resp[9] = (frames_valid >> 16) & 0xFF;
            resp[10] = (frames_valid >> 8) & 0xFF;
            resp[11] = frames_valid & 0xFF;
            uint8_t cs = 0;
            for (int i = 1; i <= 11; i++) cs ^= resp[i];
            resp[12] = cs;
            Serial.write(resp, 13);
            break;
        }
    }
}

void setup() {
    Serial.begin(115200);
    pinMode(LED_BUILTIN, OUTPUT);
    resetParser();
}

void loop() {
    while (Serial.available()) {
        uint8_t byteIn = Serial.read();

        switch(state) {
            case WAIT_START:
                if (byteIn == START_BYTE) {
                    resetParser();
                    state = READ_LEN;
                }
                break;

            case READ_LEN:
                length = byteIn;
                if (length > sizeof(buffer)) { resetParser(); }
                else { checksum = length; index = 0; state = READ_BODY; }
                break;

            case READ_BODY:
                buffer[index++] = byteIn;
                checksum ^= byteIn;
                if (index == length) {
                    frames_seen++;
                    if (checksum == 0) {
                        frames_valid++;
                        handleFrame(buffer, length-1); // exclude checksum
                    }
                    resetParser();
                }
                break;
        }
    }
}