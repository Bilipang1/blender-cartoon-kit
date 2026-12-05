"""send python to Blender B (port 9877): python b2.py <file.py>   (the file sets `result`)"""
import json, socket, sys
code = open(sys.argv[1], encoding="utf-8").read()
s = socket.create_connection(("localhost", 9877), timeout=600)
s.sendall((json.dumps({"type": "execute", "code": code, "strict_json": False}) + "\0").encode())
buf = bytearray()
while not buf.endswith(b"\0"):
    c = s.recv(65536)
    if not c: break
    buf += c
r = json.loads(buf.rstrip(b"\0").decode())
print(json.dumps(r, indent=1)[:int(sys.argv[2]) if len(sys.argv) > 2 else 20000])
