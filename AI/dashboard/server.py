#!/usr/bin/env python3
"""AI Agents Skills — local project dashboard (no dependencies, standard library only).

Run from your PROJECT root (the folder that contains Docs/ai-sdlc/):

    python <path-to>/AI/dashboard/server.py                # then open the printed URL
    python <path-to>/AI/dashboard/server.py --demo         # try it on a bundled sample project
    python <path-to>/AI/dashboard/server.py --port 9000 --no-open

What it does
  * Reads Docs/ai-sdlc/<slug>/ (state.json, analysis.md, todo.md, dev-notes.md, test-report.md) and shows
    the pipeline, requirements, tasks, tests and diagrams. The page refreshes itself when files change,
    so you can watch the agents work.
  * Lets you edit the to-do list (todo.md): change status/priority/text, add tasks, delete (soft: the
    task keeps its ID and is marked Removed) and restore.
  * Edits idea.md (the Idea tab). Once the analysis exists (idea.analyzed.md snapshot), a saved difference
    files ONE pending change request (source 'dashboard-idea') for the coordinator to defer or inject.
  * Lets you REQUEST a change to requirements. That appends a `pending` change request (CR-n) to
    state.json; the coordinator picks it up at the next pause (defer / inject). Requirements are never
    edited directly, so design, tests and traceability stay consistent.

Safety: binds to 127.0.0.1 only, rejects foreign Host/Origin headers, writes are atomic, todo.md is
backed up to .todo.md.bak / .idea.md.bak before every write, and a write is refused (409) if an agent changed the file
after the page loaded it.
"""
import argparse, difflib, hashlib, json, os, re, shutil, sys, tempfile, threading, webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, unquote

HERE = Path(__file__).resolve().parent
ARTIFACTS = ["idea.md", "analysis.md", "todo.md", "dev-notes.md", "test-report.md", "state.json"]
BASELINE = "idea.analyzed.md"   # snapshot of idea.md that the coordinator took before the analysis was (re)generated
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,80}$")
REQ_RE = re.compile(r"\b(?:NFR|FR)-\d+\b")
STATUS_LABEL = {"todo": "⬜ Not Started", "in_progress": "🔄 In Progress", "done": "✅ Done", "removed": "🗑️ Removed"}
PRIORITY_LABEL = {"high": "🔴 High", "medium": "🟡 Medium", "low": "🟢 Low"}
LOCK = threading.Lock()
PROJECT = Path.cwd()


class ApiError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


# ----------------------------------------------------------------- markdown helpers
def split_row(line):
    s = line.strip()
    if s.startswith("|"): s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"): s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def is_sep(line):
    return bool(re.match(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$", line)) and "-" in line


def parse_tables(lines):
    """Return markdown tables outside code fences: {header, sep_idx, rows:[{idx, cells}]}"""
    tables, i, fence = [], 0, False
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith("```"):
            fence = not fence; i += 1; continue
        if not fence and ln.strip().startswith("|") and i + 1 < len(lines) and is_sep(lines[i + 1]):
            t = {"header": split_row(ln), "sep_idx": i + 1, "rows": []}
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                t["rows"].append({"idx": j, "cells": split_row(lines[j])})
                j += 1
            tables.append(t); i = j; continue
        i += 1
    return tables


def read_text(path):
    return path.read_bytes().decode("utf-8", errors="replace") if path.exists() else None


def newline_of(text):
    return "\r\n" if "\r\n" in text else "\n"


def lines_of(text):
    return text.split(newline_of(text))


def clean_cell(s, maxlen):
    """Single-line text for a table cell (escaping of | happens when the row is written)."""
    return re.sub(r"\s+", " ", str(s or "")).strip()[:maxlen]


def esc(cell):
    return cell.replace("|", "\\|")


def atomic_write(path, text):
    fd, tmp = tempfile.mkstemp(dir=str(path.parent), prefix=".tmp-")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(text.encode("utf-8"))
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


def mtime_str(path):
    return str(path.stat().st_mtime_ns) if path.exists() else None


# ----------------------------------------------------------------- parsers
def parse_analysis(text):
    out = {"name": None, "requirements": [], "stories": [], "open_questions": []}
    if text is None: return out
    lines = lines_of(text)
    m = re.search(r"^#\s*Analysis:\s*(.+)$", text, re.M)
    out["name"] = m.group(1).strip() if m else None
    comp = {}
    for t in parse_tables(lines):
        head = [h.lower() for h in t["header"]]
        if "design component" in (head[0] if head else ""):
            for r in t["rows"]:
                for rid in REQ_RE.findall(" ".join(r["cells"][1:])):
                    comp.setdefault(rid, []).append(r["cells"][0])
            continue
        for r in t["rows"]:
            c = r["cells"]
            m = re.match(r"^[*`~\s]*((?:NFR|FR)-\d+)[*`~\s]*$", c[0]) if c else None
            if not m: continue
            joined = " ".join(c)
            out["requirements"].append({
                "id": m.group(1), "type": "NFR" if m.group(1).startswith("NFR") else "FR",
                "text": c[1] if len(c) > 1 else "", "extra": c[2] if len(c) > 2 else "",
                "extra_label": t["header"][2] if len(t["header"]) > 2 else "",
                "removed": bool(re.search(r"\bremoved\b", joined, re.I)) or c[0].startswith("~~"),
                "components": []})
    for r in out["requirements"]: r["components"] = comp.get(r["id"], [])
    for m in re.finditer(r"\*\*(US-\d+):?\*\*:?\s*(.+)", text):
        out["stories"].append({"id": m.group(1), "text": m.group(2).strip()})
    m = re.search(r"^##\s*Open Questions\s*\n(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if m:
        out["open_questions"] = [re.sub(r"^[-*]\s*", "", l).strip() for l in m.group(1).splitlines()
                                 if re.match(r"^\s*[-*]\s+\S", l) and not re.match(r"^\s*[-*]\s*\[", l)]
    return out


def status_key(raw):
    s = (raw or "").lower()
    if "🗑" in s or "removed" in s: return "removed"
    if "✅" in s or "done" in s or "complete" in s: return "done"
    if "🔄" in s or "progress" in s: return "in_progress"
    return "todo"


def priority_key(raw):
    s = (raw or "").lower()
    if "🔴" in s or "high" in s: return "high"
    if "🟢" in s or "low" in s: return "low"
    return "medium"


def find_todo_table(lines):
    for t in parse_tables(lines):
        head = [h.lower() for h in t["header"]]
        if any(h in ("item", "task", "description") for h in head) and "status" in head:
            cols = {}
            for k, h in enumerate(head):
                if h in ("id", "#"): cols["id"] = k
                elif h.startswith("requirement") or h in ("fr", "req"): cols["req"] = k
                elif h in ("item", "task", "description"): cols["item"] = k
                elif h == "priority": cols["priority"] = k
                elif h == "status": cols["status"] = k
            t["cols"], t["legacy_id"] = cols, head[cols["id"]] == "#" if "id" in cols else False
            return t
    return None


def task_from_row(t, r):
    c, cols = r["cells"] + [""] * len(t["header"]), t["cols"]
    raw_id = c[cols["id"]] if "id" in cols else ""
    tid = ("T-" + raw_id) if t["legacy_id"] and raw_id.isdigit() else raw_id
    st_raw = c[cols["status"]]
    note = re.sub(r"[⬜🔄✅🗑️️]|not started|in progress|done|removed|complete", "", st_raw, flags=re.I).strip()
    return {"id": tid, "requirement": c[cols["req"]] if "req" in cols else "", "item": c[cols["item"]],
            "priority": priority_key(c[cols["priority"]] if "priority" in cols else ""),
            "status": status_key(st_raw), "note": note}


def parse_todo(text):
    if text is None: return {"exists": False, "tasks": []}
    t = find_todo_table(lines_of(text))
    if not t: return {"exists": True, "tasks": [], "warning": "No task table found in todo.md"}
    return {"exists": True, "columns": sorted(t["cols"]),
            "tasks": [task_from_row(t, r) for r in t["rows"] if any(r["cells"])]}


def parse_test_report(text):
    if text is None: return None
    lines = lines_of(text)
    out = {"matrix": [], "bugs": [], "verdict": None, "stats": {}}
    for t in parse_tables(lines):
        for r in t["rows"]:
            c = r["cells"]
            if c and re.match(r"^[*`\s]*(?:NFR|FR)-\d+[*`\s]*$", c[0]):
                st = " ".join(c[1:])
                out["matrix"].append({"req": REQ_RE.search(c[0]).group(0),
                                      "file": c[1] if len(c) > 1 else "",
                                      "status": "pass" if "✅" in st or re.search(r"\bpass", st, re.I)
                                      else "fail" if "❌" in st or re.search(r"\bfail", st, re.I) else "other"})
    m = re.search(r"\*\*(NOT READY|READY)\*\*", text)
    out["verdict"] = m.group(1) if m else None
    for key, pat in (("total", r"Total Tests:\s*(\d+)"), ("passed", r"Passed:\s*(\d+)"),
                     ("failed", r"Failed:\s*(\d+)"), ("skipped", r"Skipped:\s*(\d+)"),
                     ("coverage", r"Coverage:\s*(\d+(?:\.\d+)?)\s*%"), ("threshold", r"Threshold:\s*(\d+)\s*%")):
        m = re.search(pat, text)
        if m: out["stats"][key] = float(m.group(1)) if "." in m.group(1) else int(m.group(1))
    bug = None
    for ln in lines:
        m = re.search(r"\*\*Severity\*\*:?\s*(.+)", ln)
        if m:
            bug = {"severity": m.group(1).strip(" *"), "requirement": "", "description": ""}
            out["bugs"].append(bug); continue
        if bug:
            m = re.search(r"\*\*Requirement\*\*:?\s*(.+)", ln)
            if m: bug["requirement"] = m.group(1).strip(" *")
            m = re.search(r"\*\*Description\*\*:?\s*(.+)", ln)
            if m: bug["description"] = m.group(1).strip()
    return out


def parse_dev_notes(text):
    if text is None: return None
    items = []
    for m in re.finditer(r"^\s*[-*]\s*\[( |x|X)\]\s*((?:NFR|FR)-\d+)?:?\s*(.*)$", text, re.M):
        items.append({"done": m.group(1).lower() == "x", "req": m.group(2) or "", "text": m.group(3).strip()})
    return {"items": items}


# ----------------------------------------------------------------- project data
def docs_dir(slug):
    if not SLUG_RE.match(slug or ""): raise ApiError(400, "Invalid project name")
    d = PROJECT / "Docs" / "ai-sdlc" / slug
    if not d.is_dir(): raise ApiError(404, f"No project '{slug}' under Docs/ai-sdlc/")
    return d


def default_slug():
    """Same rule as /start: git remote origin name, else the folder name; lowercase, hyphens, alphanumerics only."""
    name = None
    try:
        import subprocess
        out = subprocess.run(["git", "remote", "get-url", "origin"], cwd=str(PROJECT), capture_output=True, text=True, timeout=5)
        if out.returncode == 0 and out.stdout.strip():
            name = re.split(r"[/\\:]", out.stdout.strip().rstrip("/"))[-1]
            name = re.sub(r"\.git$", "", name)
    except Exception: pass
    name = name or PROJECT.resolve().name
    slug = re.sub(r"[^a-z0-9-]", "", re.sub(r"[ _]+", "-", name.lower())).strip("-")
    return slug or "project"


def create_project(body):
    """Create Docs/ai-sdlc/<slug>/ with idea.md and state.json so the idea can be written BEFORE running /start.
    /start later fills in the rest of the scaffold and asks for the technologies."""
    slug = default_slug()
    text = body.get("idea")
    if not isinstance(text, str) or len(text.strip()) < 20: raise ApiError(400, "Describe your idea first (at least a sentence or two).")
    if len(text) > 40000: raise ApiError(413, "The idea is too long (limit 40,000 characters)")
    if "\x00" in text: raise ApiError(400, "Invalid characters in text")
    d = PROJECT / "Docs" / "ai-sdlc" / slug
    with LOCK:
        if (d / "state.json").exists() or (d / "idea.md").exists():
            raise ApiError(409, f"Project '{slug}' already exists. Reload the page.")
        d.mkdir(parents=True, exist_ok=True)
        atomic_write(d / "idea.md", text.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n") + "\n")
        state = {"schema_version": 1, "slug": slug, "stacks": [], "stage": "not_started", "status": "in_progress",
                 "coverage_threshold": 80, "history": [], "open_questions": [], "changes": [],
                 "updated_at": datetime.now().astimezone().isoformat(timespec="seconds")}
        atomic_write(d / "state.json", json.dumps(state, indent=2) + "\n")
    return {"slug": slug}


def list_projects():
    base, out = PROJECT / "Docs" / "ai-sdlc", []
    if base.is_dir():
        for d in sorted(base.iterdir()):
            if d.is_dir() and SLUG_RE.match(d.name):
                st = {}
                try: st = json.loads(read_text(d / "state.json") or "{}")
                except ValueError: pass
                out.append({"slug": d.name, "stage": st.get("stage", "unknown"), "status": st.get("status", ""),
                            "updated_at": st.get("updated_at", "")})
    return out


def diagrams():
    d = PROJECT / "Docs" / "diagrams"
    if not d.is_dir(): return []
    return [{"name": p.name, "kind": p.suffix[1:]} for p in sorted(d.iterdir())
            if p.suffix.lower() in (".png", ".svg", ".mmd") and re.match(r"^[\w.-]+$", p.name)]


def version_of(slug):
    d = docs_dir(slug)
    parts = [(n, mtime_str(d / n)) for n in ARTIFACTS + [BASELINE]] + [("std", mtime_str(STD_DIR / "README.md")), ("gates", mtime_str(STD_DIR / "universal" / "gates.md"))] + [(x["name"], mtime_str(PROJECT / "Docs/diagrams" / x["name"])) for x in diagrams()]
    return hashlib.sha1(json.dumps(parts).encode()).hexdigest()[:16]


STD_DIR = HERE.parent / "standards"


def stacks_info(state):
    """Which technologies the project uses and whether each has standards (registry in AI/standards/README.md)."""
    reg, gates = {}, set()
    readme, gt = read_text(STD_DIR / "README.md") or "", read_text(STD_DIR / "universal" / "gates.md") or ""
    for m in re.finditer(r"^\| `([\w-]+)` \| ([^|]+?) \| ([^|]*?) \| ([^|]+?) \|\s*$", readme, re.M):
        reg[m.group(1)] = {"id": m.group(1), "kind": m.group(2).strip(), "requires": m.group(3).strip(), "files": m.group(4).strip()}
    for m in re.finditer(r"^\| `([\w-]+)`", gt, re.M): gates.add(m.group(1))
    gates_text = gt
    used = []
    for sid in (state.get("stacks") or []):
        sid = str(sid)
        folder = STD_DIR / sid
        files = sorted(f.name for f in folder.glob("*.md")) if folder.is_dir() and re.fullmatch(r"[\w-]+", sid) else []
        ok = bool(files)
        in_gates = sid in gates or any(("`" + sid + "`") in l for l in gates_text.splitlines() if l.startswith("|"))
        problem = None if ok else "No standards exist for this technology. Submit them with /add-stack " + sid + "."
        if ok and not in_gates: problem = "Standards exist but no gate commands are registered for it (AI/standards/universal/gates.md)."
        used.append({"id": sid, "kind": reg.get(sid, {}).get("kind", "unknown"), "files": files, "ok": ok and in_gates, "problem": problem})
    avail = [{"id": s, "kind": v["kind"], "files": v["files"]} for s, v in reg.items()]
    return {"used": used, "available": avail}


JOURNEY = [  # (id, title, who, what happens, command)
    ("start", "Create the project", "you", "Write your idea in the dashboard (this page creates the project), or run /start in Claude Code.", None),
    ("idea", "Describe your idea and requirements", "you", "Write what you want in the dashboard (New project box or the Idea tab), or answer the intake questions in Claude Code. No requirement IDs needed.", None),
    ("stacks", "Choose technologies", "you", "Run /start: it reads your idea and asks which backend and frontend technology to use. If one has no standards in the framework, you submit your class and coding standards first (/add-stack).", "/start "),
    ("analysis", "Analysis is written and audited", "agents", "The architect writes requirements, design and diagrams and a task list; the auditor checks them (one automatic retry).", None),
    ("approve1", "You review and approve the analysis", "you", "Read the Requirements, Diagrams and Tasks tabs. Approve, or ask for changes.", "/status advance"),
    ("impl", "Implementation", "agents", "Engineers build the tasks. Automatic checks: lint, typecheck, build.", None),
    ("approve2", "You review and approve the code", "you", "Check progress on the Tasks tab and the code. Approve, or ask for fixes.", "/status advance"),
    ("verify", "Verification", "agents", "QA writes and runs tests. The 80% coverage check must pass.", None),
    ("approve3", "You approve and finish", "you", "Read the Verification tab. After approval the docs are synced and the project is done.", "/status advance"),
]


def journey(state, idea, stacks, has_state):
    stage = state.get("stage", "not_started")
    hist = state.get("history", [])
    passed = lambda s: any(h.get("stage") == s and h.get("result") == "PASS" for h in hist)
    later = lambda *names: stage in names
    done = {
        "start": has_state,
        "stacks": bool(stacks["used"]) and all(s["ok"] for s in stacks["used"]),
        "idea": idea["exists"] and len(idea["text"].strip()) >= 40,
        "analysis": passed("analysis") or later("implementation", "verification", "maintenance", "done"),
        "approve1": later("implementation", "verification", "maintenance", "done"),
        "impl": passed("implementation") or later("verification", "maintenance", "done"),
        "approve2": later("verification", "maintenance", "done"),
        "verify": passed("verification") or later("maintenance", "done"),
        "approve3": later("maintenance", "done"),
    }
    steps, current = [], None
    for i, (sid, title, who, what, cmd) in enumerate(JOURNEY, 1):
        st = "done" if done[sid] else "todo"
        if st == "todo" and current is None:
            current, st = sid, "current"
        steps.append({"n": i, "id": sid, "title": title, "who": who, "what": what, "command": cmd, "state": st})
    return steps


def next_step(state, idea, stacks):
    """One plain-language 'what should I do now' for the Tech Lead."""
    stage, status = state.get("stage", "not_started"), state.get("status", "")
    pend = [c for c in state.get("changes", []) if c.get("decision") == "pending"]
    bad = [s["id"] for s in stacks["used"] if not s["ok"]]
    if bad: return {"level": "bad", "title": "A technology has no standards", "text": "Class and coding standards must come from you before work can start: " + ", ".join(bad) + ".", "command": "/add-stack " + bad[0]}
    if status == "needs_input": return {"level": "warn", "title": "An agent is waiting for your answer", "text": "Answer its question in Claude Code; the pipeline continues after that.", "command": None}
    if status == "blocked": return {"level": "bad", "title": "A gate failed", "text": "In Claude Code, decide: fix it manually, or retry.", "command": "/status"}
    if pend or idea["drift"]: return {"level": "warn", "title": "A change is waiting for your decision", "text": "Requirements changed after the analysis. The coordinator will ask you to defer or inject it.", "command": "/status"}
    if status == "awaiting_review": return {"level": "warn", "title": "Review the " + stage + " stage", "text": "Check the artifacts (Idea, Requirements, Tasks, Diagrams, Verification tabs). When you are happy, approve it.", "command": "/status advance"}
    if stage == "done": return {"level": "ok", "title": "The project is complete", "text": "Use /change for a fix, enhancement or new feature.", "command": "/change "}
    if stage == "not_started": return {"level": "info", "title": "Not started", "text": "Your idea is saved. Run /start in Claude Code: it asks for the backend and frontend technology, then begins the analysis." if idea["exists"] else "Write your idea in the Idea tab, then run /start in Claude Code.", "command": "/start "}
    return {"level": "info", "title": "Agents are working", "text": "Nothing needed from you right now. This page updates live.", "command": None}


def norm_idea(text):
    """Normalize for drift detection: ignore line endings, spacing, blank lines (wording-only reflows still count; the agent judges meaning)."""
    return [" ".join(l.split()) for l in (text or "").splitlines() if l.strip()]


def idea_info(d):
    text = read_text(d / "idea.md")
    base = read_text(d / BASELINE)
    info = {"exists": text is not None, "text": text or "", "mtime_ns": mtime_str(d / "idea.md"),
            "has_baseline": base is not None, "drift": False, "diff": [], "changed_lines": 0}
    if text is not None and base is not None:
        a, b = norm_idea(base), norm_idea(text)
        if a != b:
            info["drift"] = True
            diff = [l for l in difflib.unified_diff(a, b, lineterm="", n=0) if not l.startswith(("---", "+++", "@@"))]
            info["changed_lines"] = len(diff)
            info["diff"] = diff[:200]
    return info


def project_data(slug):
    d = docs_dir(slug)
    errors, state = [], {}
    raw = read_text(d / "state.json")
    if raw is None: errors.append("state.json not found")
    else:
        try: state = json.loads(raw)
        except ValueError as e: errors.append(f"state.json is not valid JSON: {e}")
    analysis = parse_analysis(read_text(d / "analysis.md"))
    todo = parse_todo(read_text(d / "todo.md"))
    tests = parse_test_report(read_text(d / "test-report.md"))
    dev = parse_dev_notes(read_text(d / "dev-notes.md"))
    if todo.get("warning"): errors.append(todo["warning"])

    idea = idea_info(d)
    stacks = stacks_info(state)
    live_tasks = [t for t in todo["tasks"] if t["status"] != "removed"]
    matrix = {m["req"]: m for m in (tests or {}).get("matrix", [])}
    impl = {}
    for it in (dev or {}).get("items", []):
        if it["req"]: impl[it["req"]] = impl.get(it["req"], True) and it["done"]
    gaps = []
    for r in analysis["requirements"]:
        ts = [t for t in live_tasks if r["id"] in REQ_RE.findall(t["requirement"])]
        r["tasks_total"], r["tasks_done"] = len(ts), sum(1 for t in ts if t["status"] == "done")
        r["implemented"] = impl.get(r["id"])
        r["test"] = matrix.get(r["id"], {}).get("status")
        r["test_file"] = matrix.get(r["id"], {}).get("file")
        if r["removed"]: continue
        if not ts: gaps.append({"req": r["id"], "kind": "no-task", "text": f'{r["id"]} has no task'})
        elif r["tasks_done"] == r["tasks_total"] and tests is not None and r["test"] not in ("pass",):
            gaps.append({"req": r["id"], "kind": "untested" if r["test"] is None else "failing",
                         "text": f'{r["id"]} is implemented but ' + ("has no test" if r["test"] is None else "its test is failing")})

    attention = []
    status, stage = state.get("status"), state.get("stage")
    msg = {"awaiting_review": "Gate passed — waiting for your review. Use /status advance when satisfied.",
           "blocked": "A gate failed — it needs your decision (fix manually or retry).",
           "needs_input": "An agent is waiting for your answer."}.get(status)
    if msg: attention.append({"level": "warn" if status != "blocked" else "bad", "text": msg})
    for q in state.get("open_questions", []):
        if not q.get("answer"): attention.append({"level": "warn", "text": f'{q.get("id","Q")}: {q.get("question","")} ({q.get("agent","")})'})
    for c in state.get("changes", []):
        if c.get("decision") == "pending": attention.append({"level": "info", "text": f'{c.get("id","CR")} pending: {c.get("description","")}'})
    if idea["drift"] and not any(c.get("decision") == "pending" and c.get("source") == "dashboard-idea" for c in state.get("changes", [])):
        attention.append({"level": "warn", "text": "idea.md changed since the analysis was written — ask the coordinator to handle it (defer or inject)."})
    for s in stacks["used"]:
        if not s["ok"]: attention.append({"level": "bad", "text": s["id"] + ": " + s["problem"]})
    if state and not stacks["used"] and state.get("stage") not in (None, "not_started"):
        attention.append({"level": "warn", "text": "No technologies are recorded in state.json (stacks)."})
    for g in gaps: attention.append({"level": "info", "text": g["text"]})
    stats = (tests or {}).get("stats", {})
    thr = state.get("coverage_threshold", stats.get("threshold", 80))
    if "coverage" in stats and stats["coverage"] < thr:
        attention.append({"level": "bad", "text": f'Coverage {stats["coverage"]}% is below the {thr}% threshold'})

    files = []
    for n in ARTIFACTS:
        p = d / n
        files.append({"name": n, "exists": p.exists(), "mtime": p.stat().st_mtime if p.exists() else None,
                      "mtime_ns": mtime_str(p)})
    return {"slug": slug, "name": analysis["name"] or slug, "state": state, "errors": errors,
            "idea": idea, "stacks": stacks, "next": next_step(state, idea, stacks), "journey": journey(state, idea, stacks, bool(state)), "requirements": analysis["requirements"], "stories": analysis["stories"],
            "analysis_open_questions": analysis["open_questions"],
            "todo": todo, "todo_mtime": mtime_str(d / "todo.md"), "tests": tests, "dev": dev,
            "gaps": gaps, "attention": attention, "files": files, "diagrams": diagrams(),
            "version": version_of(slug), "now": datetime.now().astimezone().isoformat(timespec="seconds"),
            "coverage_threshold": thr}


# ----------------------------------------------------------------- writes
def edit_task(slug, body):
    path = docs_dir(slug) / "todo.md"
    action = body.get("action")
    if action not in ("update", "add", "delete", "restore"): raise ApiError(400, "Unknown action")
    with LOCK:
        text = read_text(path)
        if text is None: raise ApiError(404, "todo.md does not exist yet (Stage 1 creates it)")
        if body.get("base_mtime") and body["base_mtime"] != mtime_str(path):
            raise ApiError(409, "todo.md was changed by an agent after this page loaded it. Refreshed — please retry.")
        nl, lines = newline_of(text), lines_of(text)
        t = find_todo_table(lines)
        if not t: raise ApiError(422, "No task table found in todo.md")
        cols, ncol = t["cols"], len(t["header"])
        if "id" not in cols: raise ApiError(422, "todo.md has no ID column, so tasks cannot be edited safely")
        fields = body.get("fields") or {}

        def build(vals):
            c = [""] * ncol
            for k, v in vals.items():
                if k in cols: c[cols[k]] = v
            return "| " + " | ".join(esc(x) for x in c) + " |"

        def validated(f):
            out = {}
            if "item" in f:
                item = clean_cell(f["item"], 300)
                if len(item) < 3: raise ApiError(400, "Task text must be at least 3 characters")
                out["item"] = item
            if "priority" in f:
                if f["priority"] not in PRIORITY_LABEL: raise ApiError(400, "Invalid priority")
                out["priority"] = PRIORITY_LABEL[f["priority"]]
            if "status" in f:
                if f["status"] not in STATUS_LABEL: raise ApiError(400, "Invalid status")
                out["status"] = STATUS_LABEL[f["status"]]
            if "requirement" in f:
                req = clean_cell(f["requirement"], 60)
                if req and not re.fullmatch(r"(?:NFR|FR)-\d+(\s*,\s*(?:NFR|FR)-\d+)*", req):
                    raise ApiError(400, "Requirement must look like FR-1 or FR-1, NFR-2")
                out["req"] = req
            return out

        result = {}
        if action == "add":
            v = validated({"priority": "medium", "status": "todo", **fields})
            if "item" not in v: raise ApiError(400, "Task text is required")
            v = {k: x for k, x in v.items() if k in cols}      # ignore fields the table has no column for
            nums = [int(m.group(1)) for r in t["rows"] for m in [re.fullmatch(r"T-(\d+)", task_from_row(t, r)["id"])] if m]
            n = max(nums + [0]) + 1
            v["id"] = str(n) if t["legacy_id"] else f"T-{n}"
            at = t["rows"][-1]["idx"] if t["rows"] else t["sep_idx"]
            lines.insert(at + 1, build(v))
            result = {"id": f"T-{n}"}
        else:
            tid = str(body.get("id", ""))
            row = next((r for r in t["rows"] if task_from_row(t, r)["id"] == tid), None)
            if not row: raise ApiError(404, f"Task {tid} not found (an agent may have renumbered the file)")
            cur = task_from_row(t, row)
            cells = (row["cells"] + [""] * ncol)[:ncol]
            if action == "delete": fields = {"status": "removed"}
            elif action == "restore": fields = {"status": "todo"}
            v = validated(fields)
            changed = False
            for k, val in v.items():
                if k not in cols: raise ApiError(422, f"todo.md has no '{k}' column, so that field cannot be edited")
                if k == "status":
                    if status_key(val) == cur["status"]: continue       # keep an agent's "✅ Done (abc123)" note
                elif k == "priority":
                    if priority_key(val) == cur["priority"]: continue
                elif val == cells[cols[k]]: continue
                cells[cols[k]] = val; changed = True
            if changed:
                lines[row["idx"]] = "| " + " | ".join(esc(c) for c in cells) + " |"
            result = {"id": tid, "changed": changed}
        new_text = nl.join(lines)
        path.with_name(".todo.md.bak").write_bytes(text.encode("utf-8"))
        atomic_write(path, new_text)
        result["mtime"] = mtime_str(path)
        return result


def edit_idea(slug, body):
    """Save idea.md. If the analysis already exists (baseline snapshot present) and the idea now differs from it,
    file/refresh ONE pending change request (source 'dashboard-idea'); if it matches again, withdraw that request."""
    d = docs_dir(slug)
    path = d / "idea.md"
    text = body.get("text")
    if not isinstance(text, str) or not text.strip(): raise ApiError(400, "The idea cannot be empty")
    if len(text) > 40000: raise ApiError(413, "The idea is too long (limit 40,000 characters)")
    if "\x00" in text: raise ApiError(400, "Invalid characters in text")
    with LOCK:
        current = read_text(path)
        if mtime_str(path) != body.get("mtime_ns") and not (current is None and body.get("mtime_ns") in (None, "")):
            raise ApiError(409, "idea.md was changed outside the dashboard. Reload to see the latest version.")
        nl = newline_of(current) if current else "\n"
        out = text.replace("\r\n", "\n").replace("\r", "\n").rstrip("\n") + "\n"
        out = out.replace("\n", nl)
        if current is not None and current != out:
            path.with_name(".idea.md.bak").write_bytes(current.encode("utf-8"))
        if current != out:
            atomic_write(path, out)
        info = idea_info(d)
        cr = None
        sp = d / "state.json"
        raw = read_text(sp)
        if raw is not None and info["has_baseline"]:
            try: state = json.loads(raw)
            except ValueError: state = None
            if state is not None:
                changes = state.setdefault("changes", [])
                now = datetime.now().astimezone().isoformat(timespec="seconds")
                pending = next((c for c in changes if c.get("decision") == "pending" and c.get("source") == "dashboard-idea"), None)
                if info["drift"]:
                    desc = f"idea.md was edited after the analysis ({info['changed_lines']} changed lines). Compare idea.md with idea.analyzed.md and update analysis.md for any requirement that changed."
                    if pending: pending["description"], pending["requested_at"] = desc, now
                    else:
                        n = max([int(m.group(1)) for c in changes for m in [re.match(r"CR-(\d+)$", str(c.get("id", "")))] if m] + [0]) + 1
                        pending = {"id": f"CR-{n}", "description": desc, "kind": "change", "requirement": None,
                                   "decision": "pending", "source": "dashboard-idea", "requested_at": now, "resolved_at": None}
                        changes.append(pending)
                    cr = pending
                elif pending:
                    pending["decision"], pending["resolved_at"] = "rejected", now
                    pending["description"] += " (withdrawn: idea.md matches the analysis again)"
                atomic_write(sp, json.dumps(state, indent=2, ensure_ascii=False) + "\n")
        return {"mtime_ns": mtime_str(path), "drift": info["drift"], "changed_lines": info["changed_lines"], "change": cr}


def edit_change(slug, body):
    path = docs_dir(slug) / "state.json"
    action = body.get("action", "add")
    with LOCK:
        raw = read_text(path)
        if raw is None: raise ApiError(404, "state.json not found — run /start first")
        try: state = json.loads(raw)
        except ValueError: raise ApiError(422, "state.json is not valid JSON; fix it first")
        changes = state.setdefault("changes", [])
        now = datetime.now().astimezone().isoformat(timespec="seconds")
        if action == "add":
            desc = clean_cell(body.get("description"), 500)
            if len(desc) < 5: raise ApiError(400, "Describe the change in at least 5 characters")
            kind = body.get("kind", "change")
            if kind not in ("add", "change", "remove"): raise ApiError(400, "Invalid kind")
            req = clean_cell(body.get("requirement"), 20)
            if req and not re.fullmatch(r"(?:NFR|FR)-\d+", req): raise ApiError(400, "Invalid requirement id")
            n = max([int(m.group(1)) for c in changes for m in [re.match(r"CR-(\d+)$", str(c.get("id", "")))] if m] + [0]) + 1
            entry = {"id": f"CR-{n}", "description": desc, "kind": kind, "requirement": req or None,
                     "decision": "pending", "source": "dashboard", "requested_at": now, "resolved_at": None}
            changes.append(entry)
        elif action == "withdraw":
            entry = next((c for c in changes if c.get("id") == body.get("id")), None)
            if not entry: raise ApiError(404, "Change request not found")
            if entry.get("decision") != "pending" or entry.get("source") != "dashboard":
                raise ApiError(409, "Only pending change requests made from the dashboard can be withdrawn")
            entry["decision"], entry["resolved_at"] = "rejected", now
        else: raise ApiError(400, "Unknown action")
        atomic_write(path, json.dumps(state, indent=2, ensure_ascii=False) + "\n")
        return {"change": entry}


# ----------------------------------------------------------------- http
class Handler(BaseHTTPRequestHandler):
    server_version = "AISDLCDashboard/1"

    def log_message(self, *a): pass

    def _host_ok(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        return host in ("127.0.0.1", "localhost", "::1")

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'")
        self.end_headers()
        self.wfile.write(data)

    def _guard(self):
        if not self._host_ok(): self._send(403, {"error": "Forbidden host"}); return False
        return True

    def do_GET(self):
        if not self._guard(): return
        path = unquote(urlparse(self.path).path)
        try:
            if path in ("/", "/index.html"):
                return self._send(200, (HERE / "index.html").read_bytes(), "text/html; charset=utf-8")
            if path == "/api/journey":
                return self._send(200, {"journey": journey({}, {"exists": False, "text": ""}, {"used": []}, False)})
            if path == "/api/projects":
                return self._send(200, {"projects": list_projects(), "root": str(PROJECT), "default_slug": default_slug()})
            m = re.fullmatch(r"/api/project/([^/]+)", path)
            if m: return self._send(200, project_data(m.group(1)))
            m = re.fullmatch(r"/api/version/([^/]+)", path)
            if m: return self._send(200, {"version": version_of(m.group(1))})
            m = re.fullmatch(r"/api/file/([^/]+)/([^/]+)", path)
            if m:
                if m.group(2) not in ARTIFACTS: raise ApiError(404, "Unknown file")
                text = read_text(docs_dir(m.group(1)) / m.group(2))
                if text is None: raise ApiError(404, "File does not exist yet")
                return self._send(200, {"name": m.group(2), "text": text})
            m = re.fullmatch(r"/diagrams/([\w.-]+)", path)
            if m:
                p = PROJECT / "Docs" / "diagrams" / m.group(1)
                ctype = {".png": "image/png", ".svg": "image/svg+xml", ".mmd": "text/plain; charset=utf-8"}.get(p.suffix.lower())
                if not ctype or not p.is_file(): raise ApiError(404, "Not found")
                return self._send(200, p.read_bytes(), ctype)
            raise ApiError(404, "Not found")
        except ApiError as e:
            self._send(e.code, {"error": e.message})

    def do_POST(self):
        if not self._guard(): return
        origin = self.headers.get("Origin")
        port = self.server.server_address[1]
        if origin and origin not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
            return self._send(403, {"error": "Forbidden origin"})
        if "application/json" not in (self.headers.get("Content-Type") or ""):
            return self._send(415, {"error": "JSON required"})
        try:
            length = int(self.headers.get("Content-Length") or 0)
            if length > 90000: raise ApiError(413, "Request too large")
            body = json.loads(self.rfile.read(length) or b"{}")
            if not isinstance(body, dict): raise ApiError(400, "Bad request")
            path = unquote(urlparse(self.path).path)
            if path == "/api/project": return self._send(200, create_project(body))
            m = re.fullmatch(r"/api/task/([^/]+)", path)
            if m: return self._send(200, edit_task(m.group(1), body))
            m = re.fullmatch(r"/api/idea/([^/]+)", path)
            if m: return self._send(200, edit_idea(m.group(1), body))
            m = re.fullmatch(r"/api/change/([^/]+)", path)
            if m: return self._send(200, edit_change(m.group(1), body))
            raise ApiError(404, "Not found")
        except ApiError as e:
            self._send(e.code, {"error": e.message})
        except ValueError:
            self._send(400, {"error": "Bad JSON"})


def main():
    global PROJECT
    ap = argparse.ArgumentParser(description="AI Agents Skills local dashboard")
    ap.add_argument("--project", default=".", help="project root (folder containing Docs/ai-sdlc/); default: current folder")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true", help="do not open the browser")
    ap.add_argument("--demo", action="store_true", help="use a temporary copy of the bundled sample project")
    a = ap.parse_args()
    if a.demo:
        tmp = Path(tempfile.mkdtemp(prefix="ai-sdlc-demo-"))
        shutil.copytree(HERE / "sample", tmp, dirs_exist_ok=True)
        PROJECT = tmp
    else:
        PROJECT = Path(a.project).resolve()
    srv = None
    for port in range(a.port, a.port + 20):
        try: srv = ThreadingHTTPServer(("127.0.0.1", port), Handler); break
        except OSError: continue
    if not srv: sys.exit(f"No free port in {a.port}-{a.port + 19}")
    url = f"http://127.0.0.1:{srv.server_address[1]}"
    found = list_projects()
    print(f"Dashboard: {url}\nProject root: {PROJECT}" + ("  (demo copy — edits are discarded)" if a.demo else ""))
    if not found: print("No Docs/ai-sdlc/<slug>/ found here yet — run /start first, or start this from your project root.")
    print("Press Ctrl+C to stop.")
    if not a.no_open:
        try: webbrowser.open(url)
        except Exception: pass
    try: srv.serve_forever()
    except KeyboardInterrupt: print("\nStopped.")


if __name__ == "__main__":
    main()
