#!/usr/bin/env python3
"""Offline consistency check for the AI Agents Skills framework.

Usage:  python AI/scripts/validate_framework.py [--root <folder containing AI/>]

Checks (exit code 1 if any ERROR):
  - opencode.jsonc parses; every agent's {file:...} prompt exists
  - free-tier models are never used on subagent / "all" agents
  - models are in AI/scripts/models.txt (error for subagents, warning for primaries)
  - agent files <-> config entries <-> command `agent:` targets all match
  - frontmatter `mode` matches config mode
  - standards registry (AI/standards/README.md) <-> standards folders <-> gates.md rows
  - every `AI/...` file path mentioned in prompts/commands exists
  - no stale paths (Docs/sdlc/) or v2 agent names (@planner, @gatekeeper, ...)
  - JSON templates are valid JSON
Pure standard library; makes no network calls.
"""
import argparse, json, re, sys
from pathlib import Path

FREE_TIER = {"big-pickle", "beam-free"}          # extend as you discover more
STALE_NAMES = ["@planner", "@requirements", "@designer", "@developer", "@tester",
               "@maintainer", "@gatekeeper", "@orchestrator", "@doc-agent", "@learn "]
errors, warnings = [], []
def err(m): errors.append(m)
def warn(m): warnings.append(m)

def strip_jsonc(text):
    out, i, n, in_str, esc = [], 0, len(text), False, False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if esc: esc = False
            elif c == "\\": esc = True
            elif c == '"': in_str = False
            i += 1; continue
        if c == '"': in_str = True; out.append(c); i += 1; continue
        if c == "/" and i + 1 < n and text[i+1] == "/":
            while i < n and text[i] != "\n": i += 1
            continue
        if c == "/" and i + 1 < n and text[i+1] == "*":
            i = text.index("*/", i + 2) + 2; continue
        out.append(c); i += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))

def frontmatter(path):
    t = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---", t, re.S)
    fm = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1); fm[k.strip()] = v.strip()
    return fm

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=None)
    root = Path(ap.parse_args().root or Path(__file__).resolve().parents[2])
    AI = root / "AI"
    if not AI.is_dir(): print(f"No AI/ folder under {root}"); return 2

    # ---- config ---------------------------------------------------------
    cfg_path = AI / "adapters/opencode/opencode.jsonc"
    try: cfg = json.loads(strip_jsonc(cfg_path.read_text(encoding="utf-8")))
    except Exception as e: err(f"{cfg_path}: cannot parse ({e})"); cfg = {"agent": {}}
    agents = cfg.get("agent", {})
    models_file = AI / "scripts/models.txt"
    known = {l.strip() for l in models_file.read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.startswith("#")} if models_file.exists() else set()
    builtin = {"plan", "build"}

    for name, a in agents.items():
        mode, model = a.get("mode"), a.get("model", cfg.get("model", ""))
        bare = model.split("/", 1)[-1]
        if name not in builtin:
            m = re.match(r"\{file:(.+)\}", a.get("prompt", ""))
            if not m: err(f"agent '{name}': missing {{file:...}} prompt")
            else:
                p = (root / m.group(1)).resolve()
                if not p.exists(): err(f"agent '{name}': prompt file not found: {m.group(1)}")
                else:
                    fm_mode = frontmatter(p).get("mode")
                    if fm_mode and mode and fm_mode != mode and mode != "all":
                        warn(f"agent '{name}': config mode '{mode}' != frontmatter mode '{fm_mode}'")
                    if mode == "all" and fm_mode and fm_mode != "all":
                        warn(f"agent '{name}': config mode 'all' but {p.name} frontmatter says '{fm_mode}'")
        callable_as_sub = mode in ("subagent", "all")
        free = bare in FREE_TIER or bare.endswith("-free")
        if callable_as_sub and free:
            err(f"agent '{name}' (mode {mode}) uses free-tier model '{model}' — free-tier models cannot run as subagents")
        if known and bare not in known:
            (err if callable_as_sub else warn)(f"agent '{name}': model '{model}' not in AI/scripts/models.txt (verify with curl https://opencode.ai/zen/v1/models)")

    # ---- agent files <-> config <-> commands ---------------------------
    agent_files = {p.stem: p for p in (AI / "agent").rglob("*.md")}
    for stem in agent_files:
        if stem not in agents: err(f"agent file '{stem}.md' has no entry in opencode.jsonc")
    for name in agents:
        if name not in builtin and name not in agent_files: err(f"config agent '{name}' has no agent file")
    for cmd in (AI / "command").glob("*.md"):
        tgt = frontmatter(cmd).get("agent")
        if tgt and tgt not in agents: err(f"command {cmd.name}: agent '{tgt}' not in config")

    # ---- standards registry --------------------------------------------
    std = AI / "standards"
    reg_file = std / "README.md"
    registry = {}
    if reg_file.exists():
        for line in reg_file.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\|\s*`([a-z0-9-]+)`\s*\|\s*([^|]+)\|\s*([^|]*)\|\s*([^|]+)\|", line)
            if m and "Stack id" not in line:
                registry[m.group(1)] = (m.group(3).strip(), [f.strip() for f in m.group(4).split(",")])
    else: err("AI/standards/README.md (registry) missing")
    folders = {d.name for d in std.iterdir() if d.is_dir()} - {"universal"}
    for sid in registry:
        if sid not in folders: err(f"registry stack '{sid}' has no folder AI/standards/{sid}/")
    for f in folders:
        if f not in registry: err(f"standards folder '{f}' is not in the registry (AI/standards/README.md)")
    for sid, (req, files) in registry.items():
        for f in files:
            if not (std / sid / f"{f}.md").exists(): err(f"stack '{sid}': missing file {sid}/{f}.md")
        for r in re.findall(r"`([a-z0-9-]+)`", req):
            if r not in registry: err(f"stack '{sid}' requires unknown stack '{r}'")
    for f in ["project-structure", "code-style", "testing", "git", "api-design", "gates"]:
        if not (std / "universal" / f"{f}.md").exists(): err(f"universal/{f}.md missing")
    gates = (std / "universal/gates.md").read_text(encoding="utf-8") if (std / "universal/gates.md").exists() else ""
    base = {s for s in registry if s not in ("django", "fastapi")}
    for sid in base:
        if f"`{sid}`" not in gates: err(f"universal/gates.md has no row for stack '{sid}'")

    # ---- references, stale names ---------------------------------------
    scan = [p for p in AI.rglob("*") if p.is_file() and p.suffix in (".md", ".jsonc", ".yaml", ".txt")] + \
           [p for p in root.glob("*.md")]
    for p in scan:
        text = p.read_text(encoding="utf-8", errors="ignore")
        rel = p.relative_to(root)
        if "docs/" in str(rel).lower() and rel.parts[0] == "docs": continue      # articles: not checked
        if p.name != "CHANGELOG.md" and re.search(r"Docs/sdlc/", text): err(f"{rel}: stale path 'Docs/sdlc/' (use Docs/ai-sdlc/)")
        if p.name != "CHANGELOG.md":
            for s in STALE_NAMES:
                if s in text: err(f"{rel}: stale v2 agent name '{s.strip()}'")
        if p.parts[-2:-1] == ("scripts",) or p.name == "CHANGELOG.md": continue
        for ref in re.findall(r"`?(AI/[A-Za-z0-9_./-]+\.(?:jsonc|json|md|txt|py))`?", text):
            if not (root / ref).exists() and "<" not in ref and "*" not in ref:
                err(f"{rel}: references missing file {ref}")

    # ---- JSON templates --------------------------------------------------
    for p in (AI / "templates").rglob("*.json"):
        try: json.loads(p.read_text(encoding="utf-8"))
        except Exception as e: err(f"{p.relative_to(root)}: invalid JSON ({e})")

    # ---- Claude Code adapter ------------------------------------------------
    mj = AI / "adapters/claude/models.json"
    ALLOWED = {"opus", "sonnet", "haiku", "fable", "inherit"}
    try:
        cm = {k: v for k, v in json.loads(mj.read_text(encoding="utf-8")).items() if not k.startswith("_")}
        stage_agents = {p.stem for p in (AI / "agent/ai-sdlc").glob("*.md")} | {"technical-writer", "researcher"}
        for a in sorted(stage_agents - set(cm)): err(f"claude/models.json: no model for agent '{a}'")
        for a in sorted(set(cm) - stage_agents): err(f"claude/models.json: unknown agent '{a}'")
        for a, v in cm.items():
            if v not in ALLOWED: err(f"claude/models.json: '{a}' has invalid model '{v}' (allowed: {sorted(ALLOWED)})")
        if cm.get("auditor") and cm.get("auditor") == cm.get("solution-architect"):
            warn("claude/models.json: auditor and solution-architect use the same model (review is weaker when a model checks itself)")
    except Exception as e:
        err(f"claude/models.json: cannot read ({e})")
    try:
        import tempfile, importlib.util
        spec = importlib.util.spec_from_file_location("install_claude", AI / "scripts/install_claude.py")
        ic = importlib.util.module_from_spec(spec); spec.loader.exec_module(ic)
        with tempfile.TemporaryDirectory() as tmp:
            n, c = ic.build(Path(tmp) / "agents", Path(tmp) / "commands", "AI")
            if n != 9: err(f"install_claude: expected 9 agents, generated {n}")
            if c != len(list((AI / "command").glob("*.md"))): err("install_claude: command count mismatch")
            for f in (Path(tmp) / "agents").glob("*.md"):
                fm = frontmatter(f)
                if not all(k in fm for k in ("name", "description", "tools", "model")): err(f"generated agent {f.name}: incomplete frontmatter")
    except SystemExit as e: err(f"install_claude: {e}")
    except Exception as e: err(f"install_claude failed: {e}")

    # ---- idea drift wiring ---------------------------------------------------
    for f, needle in (("agent/coordinator.md", "idea.analyzed.md"), ("agent/ai-sdlc/solution-architect.md", "Updating after an idea change"),
                      ("templates/state-schema.md", "idea.analyzed.md"), ("agent/coordinator.md", "DIAGRAMS-AFFECTED"), ("agent/ai-sdlc/architecture-designer.md", "Updating existing diagrams"), ("command/status.md", "idea.analyzed.md"),
                      ("agent/coordinator.md", "no standards exist"), ("command/start.md", "/add-stack"), ("command/add-stack.md", "Never invent"), ("templates/stack-submission-template.md", "Gate commands")):
        try:
            if needle.lower() not in (AI / f).read_text(encoding="utf-8").lower(): err(f"AI/{f} no longer mentions '{needle}' (idea-change flow)")
        except OSError: err(f"AI/{f} missing")

    # ---- dashboard ---------------------------------------------------------
    dash = AI / "dashboard"
    for f in ("server.py", "index.html"):
        if not (dash / f).exists(): err(f"dashboard/{f} missing")
    if (dash / "server.py").exists():
        try:
            import importlib.util
            spec = importlib.util.spec_from_file_location("dash_server", dash / "server.py")
            mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
            mod.PROJECT = dash / "sample"
            d = mod.project_data("demo-calculator")
            if any(not s["ok"] for s in d["stacks"]["used"]) or not d["stacks"]["available"]: err("dashboard: stacks check failed on the sample (registry parse or standards missing)")
            if not d["next"].get("title"): err("dashboard: next-step missing")
            if not d["idea"]["has_baseline"] or d["idea"]["drift"]: err("dashboard sample: idea.analyzed.md missing or differs from idea.md")
            if not d["requirements"] or not d["todo"]["tasks"] or not d["tests"] or d["errors"]:
                err(f"dashboard: sample project did not parse (reqs={len(d['requirements'])}, tasks={len(d['todo']['tasks'])}, errors={d['errors']})")
        except Exception as e:
            err(f"dashboard/server.py failed to load or parse the sample project: {e}")

    for w in warnings: print("WARNING:", w)
    for e in errors: print("ERROR:  ", e)
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main())
