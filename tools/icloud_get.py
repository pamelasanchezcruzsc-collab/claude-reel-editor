#!/usr/bin/env python3
"""Download the photos/videos of an iCloud shared link (share.icloud.com/photos/<id>).
Usage: python3 icloud_get.py <link> <out_dir> [--quality large|medium|small|original]
Videos: large = ~1080p (default, plenty for editing), original = full 4K file (often several GB).
Needs these hosts allowed: share.icloud.com, ckdatabasews.icloud.com, cvws-h2.icloud-content.com."""
import base64, json, os, re, sys, urllib.parse, urllib.request

link, out = sys.argv[1], sys.argv[2]
qual = sys.argv[sys.argv.index("--quality") + 1] if "--quality" in sys.argv else "large"
guid = re.search(r"photos/(?:#)?([A-Za-z0-9_-]+)", link).group(1)
os.makedirs(out, exist_ok=True)
DB = "https://ckdatabasews.icloud.com/database/1/com.apple.photos.cloud/production/"

def post(url, body, tok=None):
    if tok: url += ("&" if "?" in url else "?") + "publicAccessAuthToken=" + urllib.parse.quote(tok)
    h = {"Content-Type": "text/plain"}
    if tok: h["X-CloudKit-AnonymousPublicAccessToken"] = tok
    return json.load(urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode(), h), timeout=120))

res = post(DB + "public/records/resolve", {"shortGUIDs": [{"value": guid}]})["results"][0]
zone, tok = res["zoneID"], res["anonymousPublicAccess"]["token"]
recs = []
body = {"zones": [{"zoneID": zone}]}
while True:
    r = post(DB + "shared/changes/zone", body, tok)["zones"][0]
    recs += r.get("records", [])
    if not r.get("moreComing"): break
    body = {"zones": [{"zoneID": zone, "syncToken": r["syncToken"]}]}

VID = {"large": "resVidLargeRes", "medium": "resVidMedRes", "small": "resVidSmallRes", "original": "resOriginalRes"}
for rec in recs:
    if rec.get("recordType") != "CPLMaster": continue
    f = rec["fields"]
    name = base64.b64decode(f["filenameEnc"]["value"]).decode() if "filenameEnc" in f else rec["recordName"]
    video = "movie" in f.get("itemType", {}).get("value", "") or "movie" in f.get("resOriginalFileType", {}).get("value", "")
    key = VID[qual] if video else "resOriginalRes"
    if key not in f: key = "resOriginalRes"
    a = f[key]["value"]
    stem = os.path.splitext(name)[0]
    ext = ".mov" if video else os.path.splitext(name)[1].lower() or ".jpg"
    dst = os.path.join(out, f"{stem}{'' if key == 'resOriginalRes' else '_' + qual}{ext}")
    print(f"{name}: {key} {a.get('size', 0) / 1e6:.0f} MB -> {dst}", flush=True)
    urllib.request.urlretrieve(a["downloadURL"].replace("${f}", urllib.parse.quote(os.path.basename(dst))), dst)
print("done")
