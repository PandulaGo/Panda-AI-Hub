#!/usr/bin/env python3
"""Install the framework for Claude Code (generates native agents and slash commands).

Two ways to install:

  Global (recommended: one copy, every project shares the same standards)
      python AI/scripts/install_claude.py --global
    -> copies AI/ to ~/.claude/AI/, writes ~/.claude/agents/*.md and ~/.claude/commands/*.md

  Per project (pin a version inside one repo)
      python AI/scripts/install_claude.py --target /path/to/project
    -> writes <project>/.claude/agents, <project>/.claude/commands and <project>/CLAUDE.md.
       The project also needs the AI/ folder (copy, symlink or git submodule).

Agents, tools and commands are GENERATED from the framework's single source files
(AI/agent/**, AI/command/*.md, tools from AI/adapters/opencode/opencode.jsonc, models from
AI/adapters/claude/models.json) — change those and re-run; do not edit the generated files.

The MAIN session plays the coordinator: it must pause for your approval and ask you questions, which
subagents cannot do (AskUserQuestion is not available to them). /start, /status, /change and /dashboard
tell it to read AI/agent/coordinator.md and call the stage agents with the Agent tool.
"""
import argparse, json, re, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_framework import strip_jsonc, frontmatter

ALLOWED_MODELS = {"opus", "sonnet", "haiku", "fable", "inherit"}
ROOT = Path(__file__).resolve().parents[2]
AI = ROOT / "AI"


def body(path):
    t = path.read_text(encoding="utf-8")
    return re.sub(r"\A---\n.*?\n---\n", "", t, count=1, flags=re.S).lstrip("\n")


def load_models():
    m = json.loads((AI / "adapters/claude/models.json").read_text(encoding="utf-8"))
    return {k: v for k, v in m.items() if not k.startswith("_")}


def build(dest_agents: Path, dest_cmds: Path, fw_hint: str):
    cfg = json.loads(strip_jsonc((AI / "adapters/opencode/opencode.jsonc").read_text(encoding="utf-8")))["agent"]
    models = load_models()
    dest_agents.mkdir(parents=True, exist_ok=True); dest_cmds.mkdir(parents=True, exist_ok=True)
    sources = sorted((AI / "agent/ai-sdlc").glob("*.md")) + [AI / "agent/technical-writer.md", AI / "agent/researcher.md"]
    for p in sources:
        name = p.stem
        tools = (cfg.get(name) or {}).get("tools", {})
        allowed = ["Read", "Grep", "Glob"]
        if tools.get("write", True): allowed.append("Write")
        if tools.get("edit", True): allowed.append("Edit")
        if tools.get("bash", True) or name == "technical-writer": allowed.append("Bash")
        if tools.get("webfetch"): allowed += ["WebFetch", "WebSearch"]
        model = models.get(name, "inherit")
        if model not in ALLOWED_MODELS: raise SystemExit(f"models.json: '{name}' has invalid model '{model}'")
        desc = frontmatter(p).get("description", name).replace('"', "'")
        out = f'---\nname: {name}\ndescription: "{desc}"\ntools: {", ".join(allowed)}\nmodel: {model}\n---\n\n{body(p)}'
        (dest_agents / f"{name}.md").write_text(out, encoding="utf-8")

    acting = {"coordinator": "AI/agent/coordinator.md", "technical-writer": "AI/agent/technical-writer.md",
              "researcher": "AI/agent/researcher.md"}
    for p in sorted((AI / "command").glob("*.md")):
        fm = frontmatter(p); who = fm.get("agent", "coordinator")
        if who == "coordinator":
            prefix = ("You are acting as the **coordinator** in this main session (only the main session can pause for your approval and ask you questions). "
                      "First read `AI/agent/coordinator.md` (framework root: `./AI/` in the project, otherwise `~/.claude/AI/`) and follow it.\n"
                      "- Wherever it says to call `@agent-name`, invoke that subagent with the Agent tool, `subagent_type` = the agent name "
                      "(solution-architect, architecture-designer, auditor, software-engineer, ui-engineer, qa-engineer, release-engineer, technical-writer). "
                      "Put the absolute framework root and the exact standards file paths in the prompt you give it.\n"
                      "- If an agent replies `NEEDS-INPUT: ...`, ask the Tech Lead directly in this chat (use AskUserQuestion when it fits), then re-invoke that agent with the answer.\n"
                      "- Run the automated gates yourself with Bash, using only the commands in `AI/standards/universal/gates.md`.\n\n")
        else:
            prefix = f"You are acting as the {who} in this main session. First read `{acting[who]}` and follow it.\n\n"
        out = f'---\ndescription: "{fm.get("description","")}"\n---\n\n{prefix}{body(p)}'
        (dest_cmds / p.name).write_text(out, encoding="utf-8")
    return len(sources), len(list((AI / "command").glob("*.md")))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--global", dest="glob", action="store_true", help="install for all projects (~/.claude)")
    g.add_argument("--target", help="install into one project folder")
    ap.add_argument("--home", help="override the home folder (testing)")
    a = ap.parse_args()
    if a.glob:
        base = Path(a.home).expanduser() if a.home else Path.home()
        claude = base / ".claude"
        dst_ai = claude / "AI"
        if dst_ai.resolve() != AI.resolve():
            shutil.copytree(AI, dst_ai, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__", ".git"))
        n, c = build(claude / "agents", claude / "commands", "~/.claude/AI")
        print(f"Global install: {n} agents, {c} commands, framework copied to {dst_ai}")
        print("Open any project in Claude Code and run /start --stack <stacks> <idea>")
    else:
        target = Path(a.target).resolve()
        n, c = build(target / ".claude/agents", target / ".claude/commands", "AI")
        dst = target / "CLAUDE.md"
        if not dst.exists(): shutil.copy(AI / "adapters/claude/CLAUDE.md", dst)
        print(f"Project install: {n} agents, {c} commands written to {target}/.claude (needs AI/ in the project)")


if __name__ == "__main__":
    main()
