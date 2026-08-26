System Layout
    - Arduino Uno = device
    - Raspi = host / gateway
    - USB Serial = only link


[j4mes@archangel arduinopi]$ python3 autohost.py 
Command (ping/pong/on/off/stats/bad/partial/exit): ping
PING sent
Command (ping/pong/on/off/stats/bad/partial/exit): on
LED ON
Command (ping/pong/on/off/stats/bad/partial/exit): off
LED OFF
Command (ping/pong/on/off/stats/bad/partial/exit): stats
STATS raw: aa03020001aa0a1003000000030000000319
Seen: 109066
Valid: 268632064
Command (ping/pong/on/off/stats/bad/partial/exit): 
