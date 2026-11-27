#!/usr/bin/env python3
"""
สร้าง Screen-API-Map_SHRINE_DRAFT.html จากเอกสารต้นทาง

    python3 docs/01-spec/generate-screen-api-map.py        # รันจาก root ของโปรเจกต์

อ่าน  : docs/01-spec/Program-Spec_SHRINE_v1.docx  (หน้าจอ / ปุ่ม / Exit criteria)
        docs/01-spec/API-Spec_SHRINE_v1.xlsx      (ชีต API_List — ชื่อ/method/URL ของ API 61 เส้น)
เขียน : docs/01-spec/Screen-API-Map_SHRINE_DRAFT.html

เอกสารผลลัพธ์เป็น "เอกสารอนุพันธ์" — แก้ที่ต้นทางแล้วรันสคริปต์นี้ใหม่เสมอ ห้ามแก้ HTML ตรง ๆ
ต้องมี: openpyxl (`pip3 install openpyxl`)
"""
import datetime
import html
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[2]
SPEC = ROOT / "docs" / "01-spec"
DOCX = SPEC / "Program-Spec_SHRINE_v1.docx"
XLSX = SPEC / "API-Spec_SHRINE_v1.xlsx"
OUT = SPEC / "Screen-API-Map_SHRINE_DRAFT.html"

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
e = html.escape

KIND = {
    "load": ("โหลดหน้าจอ", "k-load"),
    "field": ("ช่อง / Dropdown", "k-field"),
    "event": ("เหตุการณ์", "k-event"),
    "row": ("ตาราง", "k-row"),
    "button": ("ปุ่ม", "k-btn"),
}
KIND_ORDER = {"load": 0, "field": 1, "event": 2, "row": 3, "button": 4}
SYS_SLUG = {
    "GEN-SHRINEREQ": "req",
    "GEN-CHECK-SHRINE": "chk",
    "GEN-SHRINE-REPORT": "rep",
    "GEN-SHRINE-REWARD": "rwd",
}

API_IN = re.compile(r"Api\s*[:：]\s*([0-9.,\s/]+)")
API_NUM = re.compile(r"\d\.\d{1,2}\.\d{1,2}")
NUMBERED = re.compile(r"^(\d+)\.\s*")


# ---------------------------------------------------------------- อ่าน docx
def cell_text(c):
    return "\n".join("".join(n.text or "" for n in p.iter(W + "t")) for p in c.iter(W + "p")).strip()


def read_screens():
    root = ET.fromstring(zipfile.ZipFile(DOCX).read("word/document.xml"))
    seq = []
    for el in root.find(W + "body"):
        if el.tag == W + "p":
            t = "".join(n.text or "" for n in el.iter(W + "t")).strip()
            if t:
                seq.append(("p", t))
        elif el.tag == W + "tbl":
            seq.append(("tbl", [[cell_text(c) for c in r.findall(W + "tc")] for r in el.findall(W + "tr")]))

    starts = [i for i, (k, v) in enumerate(seq) if k == "tbl" and v and v[0] and v[0][0] == "Use Case ID"]
    screens = []
    for n, s in enumerate(starts):
        end = starts[n + 1] if n + 1 < len(starts) else len(seq)
        info = {r[0]: (r[1] if len(r) > 1 else "") for r in seq[s][1] if r}

        buttons, apis = [], []
        for kind, val in seq[s + 1:end]:
            if kind != "tbl" or not val:
                continue
            head = val[0]
            if head[:2] == ["Button Name", "Desc"]:
                buttons = [(r[0], r[1] if len(r) > 1 else "") for r in val[1:] if r and r[0].strip()]
            elif head[:1] == ["เส้นที่"]:
                # นับเฉพาะเลข API (x.y.z) — แถวอย่าง "@cdtlib/vuetify-scanner" เป็น component ฝั่ง web ไม่ใช่ API ของระบบ
                apis = [r[0].strip() for r in val[1:] if r and API_NUM.fullmatch(r[0].strip())]

        items, cur = [], ""
        for line in info.get("Exit criteria", "").split("\n"):
            line = line.strip()
            if not line:
                continue
            if NUMBERED.match(line):
                if cur:
                    items.append(cur)
                cur = line
            else:
                cur = f"{cur} {line}".strip()
        if cur:
            items.append(cur)

        screens.append({
            "ps": info.get("PS ID", "").strip(),
            "name": info.get("PS Name", "").strip(),
            "module": info.get("Module", "").strip(),
            "system": info.get("ระบบงาน", "").strip(),
            "legacy": info.get("หน้าจอเดิม (MOI3)", "").strip(),
            "buttons": buttons,
            "declared_apis": apis,
            "exit": items,
        })
    return screens


def read_apilist():
    ws = openpyxl.load_workbook(XLSX, read_only=True)["API_List"]
    out = {}
    for r in ws.iter_rows(values_only=True):
        if not r or not isinstance(r[0], str):
            continue
        k = r[0].strip()
        if k.count(".") == 2 and k[0].isdigit():
            out[k] = {"name": (r[1] or "").strip(), "method": (r[2] or "").strip(), "url": (r[3] or "").strip()}
    return out


# ------------------------------------------------------- โยงทริกเกอร์ → API
def btn_label(desc):
    return (desc.split("—")[0] if "—" in desc else desc).strip()


def classify(body, buttons):
    """คืน (kind, label, buttonName|None) — เลือกปุ่มที่ชื่อยาวที่สุดที่ปรากฏในข้อความ"""
    hit = None
    for name, desc in buttons:
        lab = btn_label(desc)
        if lab and lab in body and (hit is None or len(lab) > len(btn_label(hit[1]))):
            hit = (name, desc)
    if hit:
        return "button", btn_label(hit[1]), hit[0]
    if body.startswith("ช่อง"):
        m = re.match(r"^ช่อง\s+([^ไ]*?)(?:\s+(?:ดึง|ให้|แสดง|ผูก|เลือก|กรอง))", body)
        return "field", (m.group(1).strip() if m else body[4:40].strip()), None
    if body.startswith("กดแถว") or body.startswith("กดที่แถว"):
        return "row", "กดแถวในตาราง", None
    if body.startswith("เมื่อ"):
        return "event", body[:34].rstrip() + ("…" if len(body) > 34 else ""), None
    return "load", "เปิดหน้าจอ / อัตโนมัติ", None


def build(screens, apilist):
    for s in screens:
        rows = []
        used = set()
        for it in s["exit"]:
            found = []
            for m in API_IN.finditer(it):
                for a in API_NUM.findall(m.group(1)):
                    if a in apilist and a not in found:
                        found.append(a)
            if not found:
                continue
            body = NUMBERED.sub("", it).strip()
            no = NUMBERED.match(it).group(1) if NUMBERED.match(it) else "0"
            kind, label, bname = classify(body, s["buttons"])
            if bname:
                used.add(bname)
            rows.append({"no": no, "kind": kind, "label": label, "button": bname, "action": body, "apis": found})
        rows.sort(key=lambda r: (KIND_ORDER[r["kind"]], int(r["no"])))
        s["rows"] = rows
        s["buttons_no_api"] = [
            {"name": n, "label": btn_label(d), "action": d.split("—", 1)[1].strip() if "—" in d else ""}
            for n, d in s["buttons"] if n not in used
        ]
        s["apis"] = sorted({a for r in rows for a in r["apis"]}, key=lambda x: [int(i) for i in x.split(".")])
    return screens


# ------------------------------------------------------------------ เขียน HTML
def render(screens, apilist):
    def chip(a):
        info = apilist.get(a, {})
        return (f'<a class="api g{a.split(".")[0]}" href="#api-{a}" '
                f'title="{e(a + " " + info.get("name", ""))}">{a}</a>')

    groups = []
    for s in screens:
        if s["system"] not in [g[0] for g in groups]:
            slug = next((v for k, v in SYS_SLUG.items() if k in s["system"]), f"g{len(groups)}")
            groups.append((s["system"], slug))
    assert sum(1 for s in screens for g in groups if s["system"] == g[0]) == len(screens), "มีหน้าจอที่ไม่ถูกจัดกลุ่ม"

    rev = {}
    for s in screens:
        for r in s["rows"]:
            for a in r["apis"]:
                rev.setdefault(a, []).append((s["ps"], s["name"], r))

    parts = []
    for label, cls in groups:
        group = [s for s in screens if s["system"] == label]
        parts.append(f'<h2 class="grp {cls}" id="sys-{cls}">{e(label)} <span class="cnt">{len(group)} หน้าจอ</span></h2>')
        for s in group:
            trs = []
            for r in s["rows"]:
                kl, kc = KIND[r["kind"]]
                lab = r["label"] if len(r["label"]) <= 34 else r["label"][:34].rstrip() + "…"
                trig = f"<b>{e(lab)}</b>" + (f' <code>{e(r["button"])}</code>' if r["button"] else "")
                trs.append(f'<tr><td class="trig"><span class="kind {kc}">{kl}</span><br>{trig}</td>'
                           f'<td class="act">{e(r["action"])}</td>'
                           f'<td class="apis">{" ".join(chip(a) for a in r["apis"])}</td></tr>')
            noapi = ""
            if s["buttons_no_api"]:
                items = " · ".join(f'<b>{e(b["label"])}</b> <code>{e(b["name"])}</code>'
                                   + (f' — {e(b["action"])}' if b["action"] else "")
                                   for b in s["buttons_no_api"])
                noapi = f'<div class="noapi"><span>ปุ่มที่ไม่เรียก API</span> {items}</div>'
            d, u = set(s["declared_apis"]), set(s["apis"])
            warn = ""
            if d - u:
                warn += ('<div class="warn">ประกาศไว้ในตาราง API แต่ไม่พบการอ้างถึงใน Exit criteria: '
                         + " ".join(chip(a) for a in sorted(d - u)) + "</div>")
            if u - d:
                warn += ('<div class="warn">อ้างถึงใน Exit criteria แต่ไม่ได้ประกาศในตาราง API: '
                         + " ".join(chip(a) for a in sorted(u - d)) + "</div>")
            table = ("<table><thead><tr><th>ทริกเกอร์</th><th>สิ่งที่เกิดขึ้น (จาก Exit criteria)</th><th>API</th>"
                     "</tr></thead><tbody>" + "".join(trs) + "</tbody></table>") if trs else \
                    '<p class="none">หน้าจอนี้ไม่มีการเรียก API</p>'
            search = (s["ps"] + " " + s["name"] + " " + s["module"] + " " + " ".join(s["apis"])).lower()
            parts.append(f'''
<section class="screen {cls}" id="{s['ps']}" data-search="{e(search)}">
  <header>
    <div class="ps">{s['ps']}</div>
    <div class="meta"><h3>{e(s['name'])}</h3>
      <div class="sub"><code>{e(s['module'])}</code> · เดิม: {e(s['legacy']) or '—'}</div></div>
    <div class="tags">{" ".join(chip(a) for a in s['apis']) or '<span class="none">ไม่เรียก API</span>'}</div>
  </header>
  {table}{noapi}{warn}
</section>''')

    revparts = []
    for a in sorted(apilist, key=lambda x: [int(i) for i in x.split(".")]):
        info, uses = apilist[a], rev.get(a, [])
        lis = "".join(f'<li><a href="#{ps}">{ps}</a> <span class="rn">{e(nm)}</span> — '
                      f'<span class="kind {KIND[r["kind"]][1]}">{KIND[r["kind"]][0]}</span> {e(r["label"])}</li>'
                      for ps, nm, r in uses)
        revparts.append(f'''<div class="apirow{'' if uses else ' unused'}" id="api-{a}" data-search="{e((a + ' ' + info['name']).lower())}">
  <div class="ah"><span class="api g{a.split('.')[0]}">{a}</span> <b>{e(info['name'])}</b>
    <code class="mt">{e(info['method'])}</code> <code class="url">{e(info['url'])}</code></div>
  {"<ul>" + lis + "</ul>" if uses else '<p class="none">ยังไม่พบการอ้างถึงใน Exit criteria ของหน้าจอใด — ต้องตรวจกับ SA</p>'}
</div>''')

    issues = []
    for s in screens:
        d, u = set(s["declared_apis"]), set(s["apis"])
        if d - u or u - d:
            issues.append(f'<tr><td><a href="#{s["ps"]}">{s["ps"]}</a></td><td>{e(s["name"])}</td>'
                          f'<td>{" ".join(chip(a) for a in sorted(d - u)) or "—"}</td>'
                          f'<td>{" ".join(chip(a) for a in sorted(u - d)) or "—"}</td></tr>')
    unused = sorted((a for a in apilist if a not in rev), key=lambda x: [int(i) for i in x.split(".")])

    stat_rows = sum(len(s["rows"]) for s in screens)
    stat_btn = sum(len(s["buttons_no_api"]) + len({r["button"] for r in s["rows"] if r["button"]}) for s in screens)
    today = datetime.date.today()
    th_date = f"{today.day} {'มกราคม กุมภาพันธ์ มีนาคม เมษายน พฤษภาคม มิถุนายน กรกฎาคม สิงหาคม กันยายน ตุลาคม พฤศจิกายน ธันวาคม'.split()[today.month - 1]} {today.year + 543}"

    css = CSS  # แยกไว้ด้านล่างเพื่อไม่ให้ปน f-string
    unused_note = (f'<div class="note" style="border-left-color:var(--warn-line)"><b>API ที่ยังโยงไม่ถึงหน้าจอใดเลย '
                   f'({len(unused)} เส้น):</b> ' + " ".join(chip(a) for a in unused)
                   + " — ส่วนใหญ่เป็นเส้นที่ถูกเรียกโดยระบบหรือ middleware ไม่ใช่จากปุ่มบนหน้าจอ ควรระบุให้ชัดในสเปก</div>") if unused else ""

    return f'''<!doctype html>
<html lang="th"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ผังปุ่ม → API · ระบบทะเบียนศาลเจ้า (DRAFT)</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bai+Jamjuree:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>{css}</style></head><body>

<header class="top"><div class="wrap">
  <h1>ผังปุ่ม → API <span class="badge">DRAFT</span></h1>
  <p class="lede">สรุปจาก <b>Program Specification</b> ให้เห็นในตาราง/หน้าเดียวว่า <b>แต่ละปุ่มหรือแต่ละเหตุการณ์บนหน้าจอ เรียก API เส้นไหน</b>
  — ทำขึ้นเพื่อให้ทีม Frontend หยิบไปใช้ได้ทันทีโดยไม่ต้องไล่อ่าน Exit criteria ทีละหน้า
  · ข้อมูลทั้งหมด generate จาก <code>Program-Spec_SHRINE_v1.docx</code> + <code>API-Spec_SHRINE_v1.xlsx</code></p>
  <div class="stats">
    <div class="stat"><b>{len(screens)}</b><span>หน้าจอ (PS-01…PS-42)</span></div>
    <div class="stat"><b>{len(apilist)}</b><span>API ทั้งหมด</span></div>
    <div class="stat"><b>{len(rev)}</b><span>API ที่โยงถึงหน้าจอได้</span></div>
    <div class="stat"><b>{stat_rows}</b><span>จุดเรียก API</span></div>
    <div class="stat"><b>{stat_btn}</b><span>ปุ่มทั้งหมด</span></div>
  </div>
</div></header>

<div class="wrap">
  <div class="toolbar">
    <input id="q" type="search" placeholder="ค้นหา… พิมพ์ชื่อหน้าจอ / PS-19 / 2.2.4 / ชื่อ API แล้วกรองทั้งหน้า">
    <div class="nav"><span id="count" class="count"></span>
      {" ".join(f'<a href="#sys-{c}">{e(l.split("(")[0].strip())}</a>' for l, c in groups)}
      <a href="#index">ดัชนี API → หน้าจอ</a><a href="#issues">จุดที่ต้องตรวจ</a>
    </div>
  </div>

  <div class="note">
    <b>อ่านตารางนี้อย่างไร</b>
    <ul>
      <li>คอลัมน์ <b>ทริกเกอร์</b> บอกว่าอะไรเป็นตัวสั่งให้เรียก API — <span class="kind k-btn">ปุ่ม</span> คือผู้ใช้กดปุ่มนั้น ·
      <span class="kind k-field">ช่อง / Dropdown</span> คือโหลดตัวเลือกหรือ auto-fill ตอนแตะช่องนั้น ·
      <span class="kind k-event">เหตุการณ์</span> เช่น กรอกเลขบัตรครบ 13 หลัก ·
      <span class="kind k-row">ตาราง</span> คือกดแถวในตาราง ·
      <span class="kind k-load">โหลดหน้าจอ</span> คือเรียกอัตโนมัติตอนเปิดหน้า</li>
      <li>คอลัมน์ <b>สิ่งที่เกิดขึ้น</b> คือข้อความ Exit criteria ต้นฉบับ ไม่ได้เรียบเรียงใหม่ เพื่อให้ตรวจย้อนกับเอกสารหลักได้</li>
      <li>แถบเหลืองท้ายหน้าจอ = จุดที่ตาราง “API ที่ใช้งาน” กับ Exit criteria ไม่ตรงกัน ต้องให้ SA ยืนยัน</li>
      <li>เอกสารนี้เป็น <b>Draft</b> และเป็นเอกสาร <b>อนุพันธ์</b> — แหล่งความจริงยังคงเป็น
      <code>Program-Spec_SHRINE_v1.docx</code> และ <code>API-Spec_SHRINE_v1.xlsx</code>
      แก้ที่ต้นทางแล้วรัน <code>python3 docs/01-spec/generate-screen-api-map.py</code> ใหม่</li>
    </ul>
  </div>

{"".join(parts)}

  <h2 class="grp" id="index">ดัชนี API → หน้าจอที่เรียกใช้ <span class="cnt">{len(apilist)} เส้น · โยงถึงหน้าจอได้ {len(rev)} เส้น</span></h2>
{"".join(revparts)}

  <h2 class="grp" id="issues">จุดที่ต้องตรวจกับ SA <span class="cnt">{len(issues)} หน้าจอ</span></h2>
  <div class="note">พบเฉพาะจุดที่ <b>ตาราง “API ที่ใช้งาน” ของหน้าจอ</b> กับ <b>เลข API ที่อ้างใน Exit criteria</b> ไม่ตรงกัน
  — ไม่ใช่ข้อผิดพลาดเสมอไป (บางเส้นถูกเรียกโดยหน้าจอแม่หรือ component กลาง) แต่ควรยืนยันก่อนส่งมอบ</div>
  <table class="issues"><thead><tr><th>หน้าจอ</th><th>ชื่อ</th>
  <th>ประกาศไว้ แต่ไม่พบใน EXIT CRITERIA</th><th>อ้างใน EXIT CRITERIA แต่ไม่ได้ประกาศ</th></tr></thead>
  <tbody>{"".join(issues)}</tbody></table>
  {unused_note}

  <footer>
    Generate จาก <code>docs/01-spec/Program-Spec_SHRINE_v1.docx</code> และ <code>docs/01-spec/API-Spec_SHRINE_v1.xlsx</code>
    ด้วย <code>docs/01-spec/generate-screen-api-map.py</code> · สถานะ <b>DRAFT</b> · {th_date}
    · โครงการพัฒนาระบบทะเบียนศาลเจ้า (MOI4-SHRINE) — สำนักบริหารการทะเบียน กรมการปกครอง
  </footer>
</div>

<script>
const q=document.getElementById("q");
const screens=[...document.querySelectorAll("section.screen")];
const apirows=[...document.querySelectorAll(".apirow")];
const issues=[...document.querySelectorAll("table.issues tbody tr")];
const groups=[...document.querySelectorAll("h2.grp")];
const count=document.getElementById("count");
q.addEventListener("input",()=>{{
  const v=q.value.trim().toLowerCase();
  const test=el=>!v||(el.dataset.search||"").includes(v)||el.textContent.toLowerCase().includes(v);
  let shown=0;
  screens.forEach(s=>{{ const ok=test(s); s.classList.toggle("hide",!ok); if(ok) shown++; }});
  apirows.forEach(a=>a.classList.toggle("hide",!test(a)));
  issues.forEach(t=>t.classList.toggle("hide",!test(t)));
  groups.forEach(g=>{{
    if(g.id==="issues"||g.id==="index") return;
    let n=g.nextElementSibling,found=false;
    while(n&&n.tagName!=="H2"){{ if((n.matches("section.screen")||n.matches(".apirow"))&&!n.classList.contains("hide")) found=true; n=n.nextElementSibling; }}
    g.classList.toggle("hide",!!v&&!found);
  }});
  count.textContent = v ? `พบ ${{shown}} หน้าจอ` : "";
}});
</script>
</body></html>'''


CSS = """
:root{
  --primary:#5E35B1; --primary-soft:#EDE7F6; --ink:#1f1b2e; --muted:#6b6580;
  --bg:#f7f6fb; --card:#ffffff; --line:#e4e0ee; --warn-bg:#FFF8E1; --warn-line:#FFC107;
  --g1:#2196F3; --g2:#5E35B1; --g3:#00897B;
}
@media (prefers-color-scheme:dark){
  :root{--primary:#B39DDB;--primary-soft:#2a2440;--ink:#ece9f5;--muted:#a49dbb;
  --bg:#161320;--card:#1e1a2c;--line:#322c47;--warn-bg:#3a3016;--warn-line:#FFC107;
  --g1:#64B5F6;--g2:#B39DDB;--g3:#4DB6AC;}
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:"Bai Jamjuree",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;
  font-size:15px;line-height:1.65}
code{font-family:"JetBrains Mono",ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.85em}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px 80px}
header.top{background:linear-gradient(135deg,var(--primary),#7E57C2);color:#fff;padding:34px 0 30px;margin-bottom:26px}
header.top .wrap{padding-bottom:0}
h1{margin:0 0 6px;font-size:27px;font-weight:700;letter-spacing:-.01em}
.badge{display:inline-block;background:#FFC107;color:#3d2c00;font-weight:700;font-size:12px;
  padding:3px 10px;border-radius:99px;vertical-align:middle;margin-left:10px;letter-spacing:.04em}
.lede{opacity:.93;max-width:72ch;margin:10px 0 0;font-size:14.5px}
.stats{display:flex;flex-wrap:wrap;gap:10px;margin-top:20px}
.stat{background:rgba(255,255,255,.15);border:1px solid rgba(255,255,255,.25);
  border-radius:10px;padding:9px 15px;min-width:104px}
.stat b{display:block;font-size:21px;line-height:1.2}
.stat span{font-size:12px;opacity:.9}
.toolbar{position:sticky;top:0;z-index:20;background:var(--bg);padding:14px 0 12px;
  border-bottom:1px solid var(--line);margin-bottom:22px}
#q{width:100%;padding:11px 15px;border:1.5px solid var(--line);border-radius:10px;
  background:var(--card);color:var(--ink);font:inherit;font-size:15px}
#q:focus{outline:2px solid var(--primary);outline-offset:1px;border-color:transparent}
.nav{display:flex;flex-wrap:wrap;gap:7px;margin-top:10px}
.nav a{font-size:12.5px;padding:4px 11px;border-radius:99px;border:1px solid var(--line);
  background:var(--card);color:var(--muted);text-decoration:none}
.nav a:hover{border-color:var(--primary);color:var(--primary)}
.count{font-size:12.5px;color:var(--primary);font-weight:600;align-self:center;margin-right:4px}
.count:empty{display:none}
h2.grp{font-size:17px;margin:36px 0 14px;scroll-margin-top:120px;padding-bottom:8px;
  border-bottom:2px solid var(--primary);display:flex;align-items:baseline;gap:10px}
h2.grp .cnt{font-size:12.5px;font-weight:400;color:var(--muted)}
section.screen{background:var(--card);border:1px solid var(--line);border-radius:12px;
  margin-bottom:16px;overflow:hidden;scroll-margin-top:130px}
section.screen>header{display:flex;gap:14px;align-items:flex-start;padding:14px 16px;
  background:var(--primary-soft);border-bottom:1px solid var(--line);flex-wrap:wrap}
.ps{font-weight:700;color:var(--primary);font-size:15px;min-width:52px;padding-top:1px}
.meta{flex:1;min-width:220px}
.meta h3{margin:0;font-size:15.5px;font-weight:600}
.sub{font-size:12.5px;color:var(--muted);margin-top:2px}
.tags{display:flex;flex-wrap:wrap;gap:4px;align-items:flex-start;max-width:360px;justify-content:flex-end}
table{width:100%;border-collapse:collapse}
thead th{text-align:left;font-size:12px;font-weight:600;color:var(--muted);
  padding:9px 16px;border-bottom:1px solid var(--line);text-transform:uppercase;letter-spacing:.03em}
td{padding:11px 16px;border-bottom:1px solid var(--line);vertical-align:top;font-size:14px}
tbody tr:last-child td{border-bottom:none}
td.trig{width:232px} td.apis{width:150px;text-align:right}
td.act{color:var(--muted);font-size:13.5px}
.kind{display:inline-block;font-size:10.5px;font-weight:600;padding:1px 8px;border-radius:99px;
  letter-spacing:.03em;margin-bottom:3px}
.k-btn{background:var(--primary);color:#fff}
.k-field{background:#E1F5FE;color:#01579B} .k-event{background:#FFF3E0;color:#E65100}
.k-load{background:#ECEFF1;color:#37474F} .k-row{background:#E8F5E9;color:#1B5E20}
@media (prefers-color-scheme:dark){
  .k-field{background:#12374a;color:#81D4FA} .k-event{background:#4a3218;color:#FFCC80}
  .k-load{background:#2c3238;color:#B0BEC5} .k-row{background:#1c3a20;color:#A5D6A7}
}
a.api{display:inline-block;font-family:"JetBrains Mono",monospace;font-size:11.5px;font-weight:500;
  padding:2px 7px;border-radius:6px;text-decoration:none;white-space:nowrap;
  background:var(--primary-soft);color:var(--primary);border:1px solid transparent}
a.api:hover{border-color:currentColor}
a.api.g1{color:var(--g1)} a.api.g3{color:var(--g3)}
.noapi{padding:9px 16px;font-size:12.5px;color:var(--muted);background:var(--bg);
  border-top:1px solid var(--line)}
.noapi span{font-weight:600;color:var(--ink);margin-right:6px}
.warn{padding:9px 16px;font-size:12.5px;background:var(--warn-bg);border-top:2px solid var(--warn-line)}
.none{color:var(--muted);font-size:13px;padding:12px 16px;margin:0}
.apirow{background:var(--card);border:1px solid var(--line);border-radius:10px;
  padding:12px 16px;margin-bottom:9px;scroll-margin-top:130px}
.apirow.unused{border-style:dashed}
.ah{display:flex;gap:9px;align-items:baseline;flex-wrap:wrap;margin-bottom:6px}
.ah b{font-size:14.5px;font-weight:600}
code.mt{background:var(--primary-soft);padding:1px 6px;border-radius:5px;font-weight:500}
code.url{color:var(--muted);font-size:11.5px}
.apirow ul{margin:0;padding-left:20px}
.apirow li{font-size:13px;margin:2px 0;color:var(--muted)}
.apirow li a{color:var(--primary);font-weight:600;text-decoration:none}
.rn{color:var(--ink)}
table.issues{background:var(--card);border:1px solid var(--line);border-radius:10px;overflow:hidden}
table.issues th{padding:10px 14px} table.issues td{font-size:13.5px}
table.issues td a{color:var(--primary);font-weight:600;text-decoration:none}
table.issues td a:hover{text-decoration:underline}
.hide{display:none !important}
.note{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--primary);
  border-radius:8px;padding:14px 18px;margin:16px 0;font-size:14px}
.note b{color:var(--primary)}
.note ul{margin:8px 0 0;padding-left:20px} .note li{margin:3px 0}
footer{margin-top:44px;padding-top:18px;border-top:1px solid var(--line);
  font-size:12.5px;color:var(--muted)}
@media(max-width:720px){
  td.trig,td.apis{width:auto} td.apis{text-align:left}
  .tags{max-width:none;justify-content:flex-start}
  section.screen>header{flex-direction:column;gap:8px}
}
"""

if __name__ == "__main__":
    for f in (DOCX, XLSX):
        if not f.exists():
            sys.exit(f"ไม่พบไฟล์ต้นทาง: {f}")
    screens = build(read_screens(), read_apilist())
    OUT.write_text(render(screens, read_apilist()), encoding="utf-8")
    print(f"เขียน {OUT.relative_to(ROOT)} · {len(screens)} หน้าจอ · "
          f"{sum(len(s['rows']) for s in screens)} จุดเรียก API")
