#!/usr/bin/env python3
"""Check the portable team profile. Never execute skill code or evaluation prompts."""
import json
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
errors = []
data = {}


def error(message):
    errors.append(message)


def load(label):
    try:
        value = json.loads((root / label).read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            raise ValueError("expected a JSON object")
        return value
    except (OSError, ValueError) as exc:
        error(f"{label}: {exc}")
        return {}


for label in ("plugin.json", "package.json", ".claude-plugin/plugin.json",
              ".codex-plugin/plugin.json", ".claude-plugin/marketplace.json",
              ".agents/plugins/marketplace.json", "install/claude-marketplace.json"):
    data[label] = load(label)


def required_string(obj, key, label):
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        error(f"{label}: {key} must be a non-empty string")
        return None
    return value


def plugin_entry(label):
    entries = data[label].get("plugins")
    if not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict):
        error(f"{label}: expected exactly one plugin entry")
        return {}
    return entries[0]


manifests = ("plugin.json", "package.json", ".claude-plugin/plugin.json", ".codex-plugin/plugin.json")
catalogues = (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json", "install/claude-marketplace.json")
names = {required_string(data[label], "name", label) for label in manifests}
entries = {label: plugin_entry(label) for label in catalogues}
names.update(required_string(entry, "name", label) for label, entry in entries.items())
names.discard(None)
catalogue_names = {required_string(data[label], "name", label) for label in catalogues}
catalogue_names.discard(None)
if len(catalogue_names) != 1:
    error(f"marketplace names differ: {sorted(catalogue_names)}")
for label in (".claude-plugin/marketplace.json", "install/claude-marketplace.json"):
    owner = data[label].get("owner")
    if not isinstance(owner, dict):
        error(f"{label}: owner must be an object")
    else:
        required_string(owner, "name", f"{label}: owner")
if len(names) != 1:
    error(f"plugin names differ: {sorted(names)}")
versions = {required_string(data[label], "version", label) for label in ("plugin.json", "package.json", ".codex-plugin/plugin.json")}
versions.discard(None)
if len(versions) != 1:
    error(f"versions differ: {sorted(versions)}")
if not isinstance(data["package.json"].get("omp"), dict):
    error("package.json: omp must be an object")

for label, obj in ((".claude-plugin/plugin.json", data[".claude-plugin/plugin.json"]),
                   (".claude-plugin/marketplace.json", entries[".claude-plugin/marketplace.json"]),
                   ("install/claude-marketplace.json", entries["install/claude-marketplace.json"])):
    if "version" in obj:
        error(f"{label}: remove version so Claude tracks commits")
if entries[".claude-plugin/marketplace.json"].get("source") != "./":
    error(".claude-plugin/marketplace.json: source must be ./")
if entries[".agents/plugins/marketplace.json"].get("source") != {"source": "local", "path": "./"}:
    error(".agents/plugins/marketplace.json: source must point to the local plugin root")
if entries["install/claude-marketplace.json"].get("source") != {
    "source": "archive", "url": "https://github.com/go-silex/unkillable-skills/archive/refs/heads/main.zip"
}:
    error("install/claude-marketplace.json: source must be the archive of main")
if data[".codex-plugin/plugin.json"].get("skills") != "./skills/":
    error(".codex-plugin/plugin.json: skills must point to ./skills/")
extensions = data["plugin.json"].get("extensions", {})
openai = extensions.get("com.openai", {}) if isinstance(extensions, dict) else {}
onboarding = openai.get("onboardingSkill") if isinstance(openai, dict) else None
if onboarding != "./skills/brain-check/SKILL.md" or not (root / "skills/brain-check/SKILL.md").is_file():
    error("plugin.json: onboardingSkill must point to the existing brain-check skill")


def scalar(value, label):
    value = value.strip()
    if not value:
        return ""
    if value.startswith('"'):
        try:
            parsed = json.loads(value)
            if not isinstance(parsed, str):
                raise ValueError("not a string")
            return parsed
        except ValueError:
            error(f"{label}: invalid quoted scalar")
            return ""
    if value.startswith("'"):
        if not re.fullmatch(r"'(?:[^']|'')*'", value):
            error(f"{label}: invalid quoted scalar")
            return ""
        return value[1:-1].replace("''", "'")
    if (value in ("null", "Null", "NULL", "~", "true", "false", "True", "False")
            or value[0] in "[{|>&*!%@`'\"" or re.search(r":(?:\s|$)|\s#", value)):
        error(f"{label}: quote this YAML string")
        return ""
    return value


def check_cases(directory):
    label = f"{directory.name}/evals/cases.json"
    cases = load(directory / "evals/cases.json")
    if set(cases) != {"trigger", "exclude", "variation", "stop"}:
        error(f"{label}: expected trigger, exclude, variation and stop")
        return
    prompts = set()
    for kind, case in cases.items():
        where = f"{label}: {kind}"
        if not isinstance(case, dict) or set(case) - {"prompt", "expect", "setup"}:
            error(f"{where}: expected a prompt, an expectation and optional setup")
            continue
        prompt = required_string(case, "prompt", where)
        required_string(case, "expect", where)
        if "setup" in case:
            required_string(case, "setup", where)
        if prompt:
            if prompt.strip() in prompts:
                error(f"{where}: duplicate prompt")
            prompts.add(prompt.strip())


skills_dir = root / "skills"
skills = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.is_dir() else []
if not skills:
    error("skills: no skill directories found")
skill_names = {d.name for d in skills}
references = []
total_chars = 0
for directory in skills:
    label = directory.name
    if (directory / "agents/openai.yaml").exists():
        error(f"{label}: keep agents/openai.yaml in a dedicated Codex export, not the shared plugin")
    try:
        text = (directory / "SKILL.md").read_text(encoding="utf-8")
    except OSError as exc:
        error(f"{label}: SKILL.md unreadable: {exc}")
        continue
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    if not match:
        error(f"{label}: no frontmatter")
        continue
    fields = {}
    for line in match.group(1).splitlines():
        field = re.fullmatch(r"([\w-]+):(?:[ \t]*(.*))?", line)
        if not field:
            error(f"{label}: frontmatter fields must be one-line scalars")
            continue
        key, value = field.groups()
        if key in fields:
            error(f"{label}: duplicate {key}")
        if key not in ("name", "description"):
            error(f"{label}: non-portable frontmatter field {key}")
        fields[key] = scalar(value or "", f"{label}: {key}")
    if fields.get("name") != label:
        error(f"{label}: name {fields.get('name')!r} != folder")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", label) or len(label) > 64:
        error(f"{label}: name must be kebab-case, <= 64 chars")
    desc = fields.get("description", "")
    if not desc.strip() or "\n" in desc or "\r" in desc:
        error(f"{label}: description must be a non-empty single line")
    total_chars += len(desc)
    if len(desc) > 250:
        error(f"{label}: description exceeds the team limit of 250 characters")
    body = text[match.end():].splitlines()
    needs = [line for line in body if re.match(r"^\*\*(?:Prérequis :|Needs:)\*\*[ \t]+\S", line)]
    if len(needs) != 1:
        error(f"{label}: declare prerequisites on one **Needs:** or **Prérequis :** line")
    if not any(line.strip() and not line.startswith("#") and line not in needs for line in body):
        error(f"{label}: missing instructions")
    check_cases(directory)
    if "—" in text:
        error(f"{label}: em dash found")
    references.extend((label, ref) for ref in re.findall(r"`([a-z][a-z0-9-]*)` skill\b", text))
for label, ref in references:
    if ref not in skill_names:
        error(f"{label}: referenced skill {ref!r} is missing")

if errors:
    print("FAIL")
    for message in errors:
        print(" -", message)
    sys.exit(1)
print(f"OK: plugin '{next(iter(names))}' v{next(iter(versions))}, {len(skills)} skills, {total_chars} description characters")
print(f"{4 * len(skills)} evaluation cases defined, not run. Replay the cases in each skill's evals/cases.json on the target host.")
