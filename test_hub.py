"""Plain-assert self-check: python test_hub.py"""
import urllib.error
import json
import os
import tempfile
from pathlib import Path

from werkzeug.exceptions import HTTPException

os.environ["STUDYHUB_HOME"] = tempfile.mkdtemp()  # never touch your real files
import server  # noqa: E402

(server.ROOT / "md2pdf.py").write_text("x")  # any file inside a semester folder


def rejected(p):
    try:
        server.safe_path(p)
    except HTTPException as e:
        return e.code == 403
    return False


# path escapes
for bad in ["..", "hub/../x", "hub/", "../Windows/win.ini", "Control (CS102)/../../x", "C:/Windows/win.ini",
            r"C:\Windows\win.ini", "/etc/passwd", r"\\server\share\x", "", None, r"a/..\..\b"]:
    assert rejected(bad), f"should reject {bad!r}"
assert server.safe_path("md2pdf.py") == server.ROOT / "md2pdf.py"
_bank = server.PRACTICE / "CS102.json"
assert server.rel_of(_bank) == "hub/data/practice/CS102.json" and server.safe_path(server.rel_of(_bank)) == _bank.resolve()
assert server.rel_of(server.ROOT / "a/b.pdf") == "a/b.pdf"
c = server.app.test_client()
assert c.get("/f/..%2Fx").status_code in (403, 404)
assert c.get("/f/C:/Windows/win.ini").status_code == 403
assert c.get("/f/md2pdf.py").status_code == 200
assert c.post("/api/open", json={"path": "../x"}).status_code == 403

# a fresh copy starts empty
assert c.get("/api/plan").get_json()["tasks"] == [] and c.get("/api/courses").get_json() == []

# progress round-trip (on a temp file, never the real one)
real = server.PROGRESS
server.PROGRESS = Path(tempfile.mkdtemp()) / "progress.json"
try:
    st = {"ticks": {"2026-11-30-M": True}, "notes": {"2026-11-30-M": "did Q3"}, "edits": {"x": "y"},
          "custom": [{"id": "c1", "course": "CS102", "text": "redo HW8"}]}
    assert c.post("/state", json=st).get_json()["ok"]
    got = c.get("/api/state").get_json()
    assert all(got[k] == v for k, v in st.items()) and got["attempts"] == []
    c.post("/state", json={"ticks": {}})
    got = c.get("/api/state").get_json()
    assert got["ticks"] == {} and got["notes"] == st["notes"]
finally:
    server.PROGRESS = real

# saving while other requests read the same file (Windows refuses the swap for an instant): nothing lost, nothing raised
import threading
_f, _stop, _bad = Path(tempfile.mkdtemp()) / "busy.json", threading.Event(), []


def _read():
    while not _stop.is_set():
        try:
            server.load_json(_f, None)
        except OSError as e:
            _bad.append(e)


server.save_json(_f, {"n": 0, "pad": "x" * 50000})
_readers = [threading.Thread(target=_read) for _ in range(4)]
[t.start() for t in _readers]
try:
    for _n in range(1, 151):
        server.save_json(_f, {"n": _n, "pad": "x" * 50000})
finally:
    _stop.set()
    [t.join() for t in _readers]
assert server.load_json(_f, {})["n"] == 150 and not _bad, _bad[:1]

# ink/notes round-trip (temp dir) + path guard
real = server.ANNOT
server.ANNOT = Path(tempfile.mkdtemp())
try:
    ink = {"3": [{"t": "pen", "c": "#e03131", "w": 2.5, "p": [[1, 2], [3, 4]]}, {"t": "note", "x": 5, "y": 6, "text": "why?"}]}
    assert c.post("/api/annot", json={"path": "md2pdf.py", "pages": ink}).get_json() == {"ok": True, "rev": 1}
    assert c.get("/api/annot?path=md2pdf.py").get_json() == {"rev": 1, "pages": ink}
    assert c.get("/api/annot?path=md2pdf.py&rev=1").get_json() == {"rev": 1}  # unchanged poll
    assert c.post("/api/annot", json={"path": "md2pdf.py", "pages": {}}).get_json()["rev"] == 2
    assert c.get("/api/annot?path=other.py").get_json() == {"rev": 0, "pages": {}}
    assert c.post("/api/annot", json={"path": "../x", "pages": {}}).status_code == 403
    assert c.post("/api/annot", json={"path": "md2pdf.py", "pages": []}).status_code == 400
finally:
    server.ANNOT = real

# practice bank format
assert server.validate_practice({"course": "X", "sets": [{"id": "s", "title": "t", "questions": [{"id": "q"}]}]})
mcq = {"id": "m", "text": "t", "model_answer": "a", "marks": 1, "choices": ["x", "y"], "answer": 1}
assert not server.validate_practice({"course": "X", "sets": [{"id": "s", "title": "t", "questions": [mcq]}]})
assert server.validate_practice({"course": "X", "sets": [{"id": "s", "title": "t", "questions": [{**mcq, "answer": 2}]}]})

# helpers
assert server.first_json('blah {"score": 3, "max": 4} trailing {x') == {"score": 3, "max": 4}
names = sorted(["Lecture-10 X.pptx", "Lecture-2 Y.pptx", "HW-3.pdf", "HW2.pdf"], key=server.nat_key)
assert names == ["HW2.pdf", "HW-3.pdf", "Lecture-2 Y.pptx", "Lecture-10 X.pptx"], names

# lecture-note links: only real files and pages; "On laptop" validates and opens a window only when needed
assert server.clean_refs([{"path": "md2pdf.py", "page": 2, "why": "x"}, {"path": "../x", "page": 1},
                          {"path": "md2pdf.py", "page": 0}, {"path": "nope.pdf", "page": 1}, "junk"]) == \
    [{"path": "md2pdf.py", "page": 2, "why": "x"}]
ans, refs = server.split_notes("Use the rule.\n[[note: md2pdf.py | 2 | the rule]]\n[[note: ../x | 1 | bad]]\n[[note:md2pdf.py|3]]")
assert ans == "Use the rule." and refs == [{"path": "md2pdf.py", "page": 2, "why": "the rule"},
                                         {"path": "md2pdf.py", "page": 3, "why": ""}], (ans, refs)
assert server.split_notes("no tags") == ("no tags", [])
opened, real_wb = [], server.webbrowser.open
server.webbrowser.open = opened.append
try:
    assert c.post("/api/remote", json={"path": "../x", "page": 1}).status_code == 403
    assert c.post("/api/remote", json={"path": "md2pdf.py", "page": 0}).status_code == 400
    server.REMOTE_SEEN[0] = 0
    assert c.post("/api/remote", json={"path": "md2pdf.py", "page": 2}).get_json() == {"shown": "new window"}
    assert opened[-1].endswith("/?open=md2pdf.py&page=2"), opened
    assert c.get("/api/remote?visible=1").get_json()["page"] == 2  # laptop hub in front now
    assert c.post("/api/remote", json={"path": "md2pdf.py", "page": 3}).get_json() == {"shown": "hub"} and len(opened) == 1
finally:
    server.webbrowser.open = real_wb
# iPad gate: remote only with --lan, from Tailscale, with the key (then a cookie)
real_key, real_lan = server.KEY_FILE, server.LAN
server.KEY_FILE = Path(tempfile.mkdtemp()) / "k.txt"
try:
    ts, home = {"REMOTE_ADDR": "100.101.1.2"}, {"REMOTE_ADDR": "192.168.1.5"}
    server.LAN = False
    assert c.get("/api/courses", environ_base=ts).status_code == 403
    server.LAN = True
    k = server.lan_key()
    r = server.app.test_client()
    assert r.get("/api/courses", environ_base=ts).status_code == 403
    assert r.get("/api/courses?key=wrong", environ_base=ts).status_code == 403
    assert r.get(f"/api/courses?key={k}", environ_base=home).status_code == 403
    assert r.get(f"/?key={k}", environ_base=ts).status_code == 200
    assert r.get("/api/courses", environ_base=ts).status_code == 200  # cookie remembered
    assert r.get("/api/remote", environ_base=ts).status_code == 403  # only the laptop's own page follows "On laptop"
    assert c.get("/api/courses").status_code == 200  # this PC: always
finally:
    server.KEY_FILE, server.LAN = real_key, real_lan

# semesters: a second one lives beside ROOT under "@SEM..", first one keeps its plain paths (ink keys!)
import copy, hashlib, zipfile
md = server.ANNOT / (hashlib.sha1(b"md2pdf.py").hexdigest()[:16] + ".json")
assert server.annot_file("md2pdf.py") == md
keep, real = copy.deepcopy(server.SEMS), (server.SEMS_FILE, server.ROOT, server.BACKUPS)
tmp = Path(tempfile.mkdtemp()).resolve()
server.SEMS_FILE, server.ROOT, server.BACKUPS = tmp / "semesters.json", tmp / "SEM1", tmp / "bk"
try:
    post = lambda u, **b: c.post(u, json=b).status_code
    for bad in ["", "Windows", "../SEMX", "SEM/3", "SEM1"]:
        assert post("/api/semester", id=bad, name="x") == 400, bad
    assert post("/api/semester", id="SEM9T", name="Test") == 200 and post("/api/semester", id="SEM9T") == 400
    assert c.get("/api/semesters").get_json()["current"] == "SEM9T"
    assert post("/api/course", semester="SEM9T", code="CS101", name="one") == 200
    assert post("/api/course", semester="SEM1", code="CS101", name="dup") == 400  # codes unique across semesters
    assert post("/api/course", semester="SEM9T", code="../x", name="n") == post("/api/course", semester="NO", code="CS999", name="n") == 400
    assert post("/api/course", semester="SEM9T", code="cs 999", name="Test: a/b") == 200
    f = tmp / "SEM9T" / "Test a b (CS999)" / "lectures" / "Lecture 1.md"
    f.write_text("hi", encoding="utf-8")
    rel = "@SEM9T/Test a b (CS999)/lectures/Lecture 1.md"
    assert server.safe_path(rel) == f and server.rel_of(f) == rel and c.get("/f/" + rel).data == b"hi"
    assert [e["path"] for e in server.scan("CS999")] == [rel]
    assert str(f) in server.course_files("CS999")[0]  # Claude gets the real location
    for bad in ["@SEM9T", "@SEM9T/", "@NOPE/x", "@SEM9T/../x", "@SEM9T/C:/x", "@SEM9T//etc", "@/x"]:
        assert rejected(bad), bad
    new = next(x for x in c.get("/api/courses").get_json() if x["code"] == "CS999")
    assert new["sem"] == "SEM9T" and new["exam"] is None and new["folder"] == "@SEM9T/Test a b (CS999)"
    assert post("/api/semester/current", id="SEM1") == 200 and post("/api/semester/current", id="zz") == 400
    server.load_semesters()  # survives a restart
    assert "CS999" in server.FOLDER
    server.BACKUPS.mkdir()
    for i in range(1, 21):
        (server.BACKUPS / f"data-2020-01-{i:02}.zip").touch()
    (server.BACKUPS / "before-study-hub.zip").touch()
    assert "semesters.json" in zipfile.ZipFile(server.daily_backup()).namelist()
    assert len(list(server.BACKUPS.glob("data-*.zip"))) == 14 and (server.BACKUPS / "before-study-hub.zip").exists()
finally:
    server.SEMS_FILE, server.ROOT, server.BACKUPS = real
    server.use_semesters(keep)

# Canvas token: checked before saving, PC only, never sent back (fakes only: the real saved token is not touched)
real = server.saved_token, server.store_token, server.canvas_whoami
box = {"tok": None}
server.saved_token, server.store_token = lambda: box["tok"], lambda v: box.update(tok=v)
server.canvas_whoami = lambda v, url=None: ("Test Student", None) if v.startswith("good") else (None, "Canvas refused this token.")
try:
    send = lambda v, **kw: c.post("/api/canvas/token", json={"token": v, "url": "canvas.school.edu/x"}, **kw)
    assert c.get("/api/canvas/status").get_json()["has_token"] is False
    assert c.get("/api/canvas/courses").status_code == 503  # says how to connect instead of crashing
    good = "good~" + "a" * 60
    for u, want in {"canvas.school.edu": "https://canvas.school.edu", "https://A.instructure.com/courses/1": "https://a.instructure.com",
                    "http://x.edu": None, "x": None, "a.edu@evil.com": None, "": None, None: None}.items():
        assert server.clean_url(u) == want, u
    assert c.post("/api/canvas/token", json={"token": good}).status_code == 400 and box["tok"] is None  # needs the address
    for bad in ["", None, 5, "short", "has space " + "a" * 30, "a" * 30 + "\r\nX: y", "a" * 300]:
        assert send(bad).status_code == 400, bad
    r = send(f"  {good}\n")
    assert server.canvas_url() == "https://canvas.school.edu"
    assert r.status_code == 200 and box["tok"] == good and good not in r.text
    assert send("wrong" + "a" * 60).status_code == 400 and box["tok"] == good  # a refused token never replaces a working one
    r = c.get("/api/canvas/status")
    assert r.get_json()["connected"] and good not in r.text
    assert send(good, headers={"Host": "evil.example"}).status_code == 403
    assert c.post("/api/canvas/token", data='{"token":"x"}', content_type="text/plain").status_code == 415  # other sites' forms
    server.LAN, was = True, server.LAN
    try:
        assert c.post(f"/api/canvas/token?key={server.lan_key()}", json={"token": good, "url": "canvas.school.edu"}, environ_base={"REMOTE_ADDR": "100.101.1.2"}).status_code == 403
    finally:
        server.LAN = was
finally:
    server.saved_token, server.store_token, server.canvas_whoami = real

# ---- Canvas inbox, uploads, notes, plans: all in a temp semester with a fake Canvas and a fake Claude ----
import io, time as T
from types import SimpleNamespace
import pymupdf

assert [server.lec_no(n) for n in ["Lecture-5 Root Locus.pptx", "Lecrture-11 X.pptx", "note10-graph.pptx", "3-Three.pdf", "Lec 7_1.pdf",
        "CS3320 Lecture 12 - in class.pptx", "CS3123 Lecture Notes L1-L4.pdf", "Final review.pptx"]] == [5, 11, 10, 3, 7, 12, None, None]
names = ("SEMS_FILE ROOT DATA SEEN_FILE AGENDA_FILE INBOX INBOX_FILE ANNOT TMP PROGRESS CONV canvas_api run_claude PDF_JOBS").split()
real, keep = {n: getattr(server, n) for n in names}, copy.deepcopy(server.SEMS)
tmp = Path(tempfile.mkdtemp()).resolve(); root = tmp / "SEM1"; root.mkdir()
for n in ("DATA", "ANNOT", "TMP", "CONV"):
    setattr(server, n, root / n); getattr(server, n).mkdir()
server.ROOT, server.SEMS_FILE, server.PROGRESS = root, root / "sem.json", root / "progress.json"
server.SEEN_FILE, server.AGENDA_FILE = root / "seen.json", root / "agenda.json"
server.INBOX, server.INBOX_FILE = root / "inbox", root / "inbox.json"
server.PDF_JOBS = SimpleNamespace(put=lambda x: None)


def wait(r):
    j = r.get_json(); assert "job" in j, j
    for _ in range(1500):
        s = c.get("/api/job/" + j["job"]).get_json()
        if s["status"] != "running":
            return s
        T.sleep(.02)
    raise AssertionError("job never finished")


try:
    assert c.post("/api/semester", json={"id": "SEM9T"}).status_code == 200
    assert c.post("/api/course", json={"semester": "SEM9T", "code": "CS999", "name": "Test", "canvas_id": 7}).status_code == 200
    home = server.course_dir("CS999"); lect = home / "lectures"

    # Canvas: only what you don't have, never overwrites, links stay on the server
    server.canvas_api = lambda: None
    assert c.get("/api/canvas/new").get_json()["connected"] is False and c.get("/api/agenda").get_json()["error"]
    cf = lambda i, name, body, day: {"id": i, "display_name": name, "size": len(body), "modified_at": f"2020-01-{day:02}T00:00:00Z", "url": f"u:{body}"}
    cloud = [cf(1, "Lecture 1.pdf", "first", 1), cf(2, "HW-1.pdf", "newer!", 1), cf(3, "../../evil.pdf", "evil", 1), cf(4, "page.html", "<script>", 1),
             cf(5, "Renamed.pdf", "samesize9", 1), cf(6, "Lecture 2.pdf", "second one", 5)]
    server.canvas_api = lambda: SimpleNamespace(files=lambda cid: list(cloud), _open=lambda u: io.BytesIO(u[2:].encode()))
    (lect / "Mine.pdf").write_bytes(b"samesize9")
    (lect / "Lecture 2.pdf").write_bytes(b"old"); os.utime(lect / "Lecture 2.pdf", (1e9, 1e9))
    got = c.get("/api/canvas/new").get_json()
    assert "u:" not in json.dumps(got) and {f["id"] for f in got["files"]} == {"1", "2", "3", "6"}, got
    by = {f["id"]: f for f in got["files"]}
    assert by["1"]["place"] == "lectures" and by["2"]["place"] == "assignments" and by["6"]["update"] and not by["1"]["update"]
    assert c.post("/api/canvas/download", json={"files": [{"id": 1, "place": "../x"}]}).status_code == 400
    assert c.post("/api/canvas/download", json={"files": [{"id": 99, "place": "lectures"}]}).status_code == 400
    done = wait(c.post("/api/canvas/download", json={"files": [{"id": i, "place": "lectures"} for i in (1, 3, 6)]}))
    assert len(done["files"]) == 3 and not done["failed"], done
    assert (lect / "Lecture 2.pdf").read_bytes() == b"old" and (lect / "Lecture 2 (updated 2020-01-05).pdf").read_bytes() == b"second one"
    assert (lect / ".. .. evil.pdf").exists() or any("evil" in f.name for f in lect.iterdir())
    assert not list(tmp.glob("**/*.part")) and all(f.is_relative_to(home) for f in tmp.rglob("*evil*"))
    assert c.post("/api/canvas/hide", json={"ids": ["2"]}).status_code == 200
    assert c.get("/api/canvas/new?refresh=1").get_json()["files"] == []
    cloud[1]["modified_at"] = "2020-02-01T00:00:00Z"  # changed after hiding: shown again
    assert [f["id"] for f in c.get("/api/canvas/new?refresh=1").get_json()["files"]] == ["2"]

    # an expired token is named as such, not blamed on the courses; a course that is only hidden is
    def refuse(*a):
        raise urllib.error.HTTPError("u", 401, "no", {}, None)
    who, api_ok = server.canvas_whoami, server.canvas_api
    server.canvas_api = lambda: SimpleNamespace(files=refuse, planner=refuse, get=refuse, courses=refuse)
    server.canvas_whoami = lambda t: (None, "Canvas refused this token.")
    r = c.get("/api/canvas/new?refresh=1").get_json()
    assert r["connected"] is False and "refused" in r["why"] and not r["errors"]
    assert "refused" in c.get("/api/agenda?refresh=1").get_json()["error"]
    server.canvas_whoami = lambda t: ("Test Student", None)
    assert "CS999" in c.get("/api/canvas/new?refresh=1").get_json()["errors"]
    server.canvas_whoami, server.canvas_api = who, api_ok

    # uploads: sorted by (fake) Claude, whose answer is only trusted inside known courses and folders
    def up(*names, answer):
        server.run_claude = answer
        r = c.post("/api/upload", data={"files": [(io.BytesIO(b"x" + n.encode()), n) for n in names]})
        for _ in range(1500):
            box = c.get("/api/inbox").get_json()
            if not any(x["status"] == "sorting" for x in box):
                return r, {x["name"]: x for x in box}
            T.sleep(.02)
        raise AssertionError("never sorted")

    def says(**kw):
        def f(prompt, **_):
            ids = re.findall(r"FILE id=(\w+)", prompt)
            return {"result": json.dumps({"files": [{"id": i, "course": "CS999", "folder": "notes", "name": "Lecture 5 - Heap", "sure": True, **kw} for i in ids]})}
        return f
    import re
    r, box = up("a.md", "b.html", "run.exe", answer=says())
    assert r.get_json()["added"] == 1 and r.get_json()["refused"] == ["b.html", "run.exe"]
    a = box["a.md"]; assert a["status"] == "filed" and a["path"] == "@SEM9T/Test (CS999)/notes/Lecture 5 - Heap.md", a
    _, box = up("c.md", answer=says()); assert box["c.md"]["path"].endswith("Lecture 5 - Heap (2).md")  # name clash
    for name, ans in [("d.md", says(course="CS000")), ("e.md", says(folder="../../x")), ("f.md", says(sure=False)), ("g.md", lambda *a, **k: 1 / 0)]:
        _, box = up(name, answer=ans)
        assert box[name]["status"] == "unsure" and box[name]["path"].startswith("inbox/"), (name, box[name])
    assert box["f.md"]["course"] == "CS999" and box["d.md"]["course"] is None
    _, box = up("../../../h.md", answer=says(name="..\\..\\con")); assert "/notes/" in box["h.md"]["path"], box["h.md"]
    assert c.post("/api/annot", json={"path": a["path"], "pages": {"1": [{"t": "note", "text": "hi"}]}}).status_code == 200
    back = c.post("/api/inbox/undo", json={"id": a["id"]}).get_json(); assert back["path"].endswith("inbox/a.md")
    assert c.get("/api/annot", query_string={"path": back["path"]}).get_json()["pages"]["1"][0]["text"] == "hi"  # ink moves with the file
    assert c.post("/api/inbox/move", json={"id": a["id"], "course": "CS999", "place": "nope"}).status_code == 400
    assert c.post("/api/inbox/move", json={"id": a["id"], "course": "CS999", "place": "tutorials", "name": "Week 5"}).get_json()["path"].endswith("tutorials/Week 5.md")

    # notebooks grow at the end only; other PDFs are left alone
    nb = c.post("/api/notebook", json={"course": "CS999", "name": "My: book", "paper": "grid"}).get_json()["path"]
    with pymupdf.open(server.safe_path(nb)) as d:
        assert len(d) == 10
    assert c.post("/api/notebook/add", json={"path": nb}).get_json()["pages"] == 15
    pymupdf_doc = pymupdf.open(); pymupdf_doc.new_page(width=1000, height=500); pymupdf_doc.new_page().set_rotation(90); pymupdf_doc.save(lect / "Lecture 7 - Bode.pdf"); pymupdf_doc.close()
    src = server.rel_of(lect / "Lecture 7 - Bode.pdf")
    assert c.post("/api/notebook/add", json={"path": src}).status_code == 400
    assert c.get("/api/thumb", query_string={"path": src, "page": 9}).mimetype == "image/png"

    # tutor chats: saved per course, continued, and carried on from the saved text when Claude has dropped its session
    seen = []
    def tutor(p, session=None, timeout=0):
        seen.append((p, session))
        if session == "gone":
            raise RuntimeError("No conversation found with session ID: gone")
        return {"result": f"Answer {len(seen)}", "session_id": "gone" if len(seen) == 2 else f"s{len(seen)}"}
    server.run_claude = tutor
    say = lambda q, **k: c.post("/api/ask", json={"course": "CS999", "question": q, "where": "Lecture 7, page 1", **k})
    one = say("What is gain margin?").get_json()["chat"]
    assert say("And phase margin?", chat=one).get_json()["chat"] == one and seen[-1][1] == "s1"
    assert say("Which matters more?", chat=one).status_code == 200  # session gone: asked again with the saved text
    assert seen[-1][1] is None and "What is gain margin?" in seen[-1][0] and "Answer 2" in seen[-1][0]
    two = say("New topic").get_json()["chat"]; gen = c.post("/api/ask", json={"question": "Hi"}).get_json()["chat"]
    assert [x["id"] for x in c.get("/api/chats?course=CS999").get_json()] == [two, one] and gen.startswith("GENERAL-")
    assert [x["id"] for x in c.get("/api/chats?course=").get_json()] == [gen]
    d = c.get("/api/chats/" + one).get_json(); assert d["title"] == "What is gain margin?" and [t["a"] for t in d["log"]] == ["Answer 1", "Answer 2", "Answer 4"]
    assert c.get("/api/chats/..%5Csemesters").status_code == 404 and say("x", chat="../x").status_code == 404
    assert c.post(f"/api/chats/{two}/delete", json={}).status_code == 200 and c.get("/api/chats/" + two).status_code == 404

    # typed notes: a stale save is refused, nothing is lost
    n0 = c.get("/api/note", query_string={"path": src}).get_json(); assert n0["text"] == "" and n0["note"].endswith("notes/Lecture 7 - Bode.md")
    r1 = c.post("/api/note", json={"path": src, "text": "gain margin café", "rev": n0["rev"]}).get_json()
    clash = c.post("/api/note", json={"path": src, "text": "other device", "rev": n0["rev"]})
    assert clash.status_code == 409 and clash.get_json()["text"] == "gain margin café"
    assert c.post("/api/note", json={"path": src, "text": "v2 gain margin", "rev": r1["rev"]}).status_code == 200
    assert c.get("/api/search?q=margin+gain").get_json()[0]["path"] == n0["note"] and c.get("/api/search?q=zz").get_json() == []

    # tidy: ink really lands on the page picture; originals untouched
    assert c.post("/api/tidy", json={"path": nb}).status_code == 400  # nothing written there
    c.post("/api/annot", json={"path": src, "pages": {"1": [{"t": "pen", "c": "#ff0000", "w": 20, "p": [[100, 100], [900, 100]]}], "2": [{"t": "note", "text": "ask prof"}]}})
    (n, png), = server.ink_pages(src)[0]
    assert n == 1 and pymupdf.Pixmap(str(png)).pixel(600, 120)[:3] == (255, 0, 0)
    # download: the file as it is, or a PDF copy with ink and sticky notes; find: places as fractions of the page
    r = c.get("/api/download", query_string={"path": src}); assert "attachment" in r.headers["Content-Disposition"] and r.data == server.safe_path(src).read_bytes()
    r = c.get("/api/download", query_string={"path": src, "ink": 1})
    with pymupdf.open(stream=r.data, filetype="pdf") as d:
        assert d[0].get_pixmap().pixel(500, 100)[:3] == (255, 0, 0) and [x.info["content"] for x in d[1].annots()] == ["ask prof"]
    assert b"/Annots" not in server.safe_path(src).read_bytes()  # the original stays clean
    assert c.get("/api/download?path=../x").status_code == 403 and c.get("/api/find?q=a&path=../x").status_code == 403
    with pymupdf.open() as d:
        d.new_page(width=600, height=800).insert_text((100, 200), "Gain margin"); d.new_page(width=600, height=800).insert_text((60, 400), "the gain  margin"); d[1].set_rotation(90)
        d.save(lect / "Lecture 8 - Find.pdf")
    look = lambda q, p="Lecture 8 - Find.pdf": c.get("/api/find", query_string={"q": q, "path": server.rel_of(lect / p)}).get_json()
    f = look("GAIN margin"); assert [x[0] for x in f["hits"]] == [1, 2] and abs(f["hits"][0][1] - 1 / 6) < .01 and all(0 <= v <= 1 for x in f["hits"] for v in x[1:]), f
    assert look("zebra") == {"hits": [], "more": False, "text": True} and look("a", "Lecture 7 - Bode.pdf")["text"] is False
    seen = []
    server.run_claude = lambda p, **k: seen.append(p) or {"result": "Sure!\n```markdown\n# Bode\ntext\n```"}
    before = server.safe_path(n0["note"]).read_bytes()
    out = wait(c.post("/api/tidy", json={"path": src}))
    assert server.safe_path(out["path"]).read_text(encoding="utf-8") == "# Bode\ntext\n" and "ask prof" in seen[0] and "v2 gain" in seen[0]
    assert server.safe_path(n0["note"]).read_bytes() == before

    # summaries: offers the existing one first, places slide pictures
    server.run_claude = lambda p, **k: {"result": "# Bode\n![plot](page:1) ![no](page:99)"}
    one = wait(c.post("/api/summarise", json={"path": src}))["path"]
    text = server.safe_path(one).read_text(encoding="utf-8"); assert "images/Lecture_7_Bode_p1.png" in text and "99" not in text
    assert (home / "summary/images/Lecture_7_Bode_p1.png").exists()
    assert c.post("/api/summarise", json={"path": src}).get_json() == {"exists": one}
    assert wait(c.post("/api/summarise", json={"path": src, "again": True}))["path"].endswith("(2).md")

    # plans: only free slots; ticked and edited blocks survive a new plan
    day = server.datetime.now(server.LOCAL).date(); d1 = (day + server.timedelta(days=1)).isoformat()
    blk = lambda **k: {"date": d1, "slot": "M", "course": "CS999", "text": "Read", "links": [src, "../x"], **k}
    server.run_claude = lambda p, **k: {"result": json.dumps({"tasks": [blk(), blk(slot="E"), blk(course="CS1"), blk(date="2001-01-01")]})}
    assert c.post("/api/plan/make", json={"free": [{"date": "x"}]}).status_code == 400
    ts = wait(c.post("/api/plan/make", json={"free": [{"date": d1, "slot": "M"}]}))["tasks"]
    assert len(ts) == 2 and ts[0]["links"] == [src] and ts[1]["course"] is None
    assert c.get("/api/plan").get_json()["tasks"] == []  # preview only
    assert c.post("/api/plan/accept", json={"tasks": ts}).status_code == 200
    ids = [t["id"] for t in c.get("/api/plan").get_json()["tasks"]]; assert len(set(ids)) == 2
    c.post("/state", json={"ticks": {ids[0]: True}})
    c.post("/api/plan/accept", json={"tasks": [blk(text="New")]})
    now = c.get("/api/plan").get_json()["tasks"]; assert ids[0] in [t["id"] for t in now] and ids[1] not in [t["id"] for t in now] and len(now) == 2
finally:
    for n, v in real.items():
        setattr(server, n, v)
    server.use_semesters(keep)

print("test_hub: all checks passed")
