"""GenRank.com API v2 읽기. 키는 환경변수 GENRANK_API_KEY 또는 ~/.config/genrank/key 에서만 읽는다."""
import hashlib, json, os, time, urllib.error, urllib.request
BASE = "https://www.genrank.com/api/v2"
RAW = os.environ.get("GENRANK_RAW") or os.path.join(os.path.dirname(__file__), "..", "data", "raw")
_last = [0.0]

def key():
    k = os.environ.get("GENRANK_API_KEY")
    if not k:
        with open(os.path.expanduser("~/.config/genrank/key")) as f:
            k = f.read()
    return k.strip()

def cached(path):
    return os.path.exists(os.path.join(RAW, hashlib.sha1(path.encode()).hexdigest()[:16] + ".json"))

def get(path, fresh=False, wait=True):
    """받은 응답은 data/raw 에 두고 다시 쓴다. 1분 30건 한도에 맞춰 2.2초씩 쉰다."""
    os.makedirs(RAW, exist_ok=True)
    fn = os.path.join(RAW, hashlib.sha1(path.encode()).hexdigest()[:16] + ".json")
    if not fresh and os.path.exists(fn):
        with open(fn) as f:
            return json.load(f)["body"]
    for attempt in range(4):
        time.sleep(max(0, 2.2 - (time.time() - _last[0])))
        _last[0] = time.time()
        try:
            req = urllib.request.Request(BASE + path, headers={"Authorization": "Bearer " + key(), "User-Agent": "contest-entry/1.0"})
            with urllib.request.urlopen(req, timeout=40) as r:
                body = json.load(r)
            with open(fn, "w") as f:
                json.dump({"path": path, "body": body}, f, ensure_ascii=False)
            return body
        except urllib.error.HTTPError as e:
            if wait and e.code in (429, 503) and attempt < 3:
                time.sleep(int(e.headers.get("Retry-After") or 20))
                continue
            raise
