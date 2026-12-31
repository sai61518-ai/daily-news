"""Check news.json before it is saved. Run: python3 check.py"""
import datetime, json, sys
errors = []
try:
    d = json.load(open("news.json", encoding="utf-8"))
except Exception as e:
    sys.exit(f"news.json cannot be read: {e}")
today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=8)).date().isoformat()
if d.get("version") != 1: errors.append("version must be 1")
if d.get("date") != today: errors.append(f"date must be {today} (Taiwan)")
if not str(d.get("updated", "")).startswith(today) or not str(d.get("updated", "")).endswith("+08:00"):
    errors.append("updated must be today's Taiwan time ending in +08:00")
items = [i for s in d.get("sections", []) for i in s.get("items", [])]
TOPICS = ["世界", "台灣", "經濟", "科技", "健康", "寵物", "旅遊", "遊戲", "電影", "運動", "輕鬆一下"]
if not 5 <= len(items) <= 32: errors.append(f"{len(items)} items; expected 5 to 32")
if d.get("topics") != TOPICS: errors.append(f"topics must be {TOPICS}")
titles = [s.get("title") for s in d.get("sections", [])]
if titles != [t for t in TOPICS if t in titles]: errors.append("section titles must come from topics, in that order, each once")
for s in d.get("sections", []):
    if not s.get("title") or not s.get("items"): errors.append("a section has no title or no items")
seen = set()
for i in items:
    t = i.get("title", "?")
    if t in seen: errors.append(f"duplicate title: {t}")
    seen.add(t)
    for k in ("tag", "title", "text"):
        if not isinstance(i.get(k), str) or not i[k].strip(): errors.append(f"{t}: missing {k}")
    if len(i.get("text", "")) > 220: errors.append(f"{t}: text over 220 characters")
    if any("<" in str(i.get(k, "")) for k in ("tag", "title", "text", "note")): errors.append(f"{t}: contains HTML")
    if not i.get("sources"): errors.append(f"{t}: no source")
    for s in i.get("sources", []):
        if not s.get("name") or not str(s.get("url", "")).startswith("https://"): errors.append(f"{t}: bad source")
print("\n".join(errors) or f"OK: {len(items)} items")
sys.exit(bool(errors))
