#!/bin/sh
# re-export the whole pack: bash export.sh   (bundles entry.ts with esbuild, runs it in headless Chrome, writes png/)
cd "$(dirname "$0")"
CS="../../../../cartoon-short"; CH="$CS/node_modules/.remotion/chrome-headless-shell/win64/chrome-headless-shell-win64/chrome-headless-shell.exe"
"$CS/node_modules/.bin/esbuild" entry.ts --bundle --format=iife --outfile=export.js --log-level=warning || exit 1
timeout 300 "$CH" --headless --disable-gpu --allow-file-access-from-files --virtual-time-budget=120000 --dump-dom "file:///$(pwd -W)/export.html" > dom.html 2>/dev/null
python - <<'PY'
import re, json, base64, os, html
s = open("dom.html", encoding="utf-8").read(); m = re.search(r'<pre id="out">(.*?)</pre>', s, re.S)
J = json.loads(html.unescape(m.group(1))); os.makedirs("png", exist_ok=True); bad = []
for k, v in J.items():
    if v.startswith("ERR"): bad.append((k, v[:150])); continue
    open(f"png/{k}.png", "wb").write(base64.b64decode(v.split(",", 1)[1]))
print(len(J), "textures; errors:", bad)
PY
rm -f dom.html
