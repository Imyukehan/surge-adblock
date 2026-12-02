from collections import defaultdict
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CLI = Path(shutil.which("surge-cli") or "/Applications/Surge.app/Contents/Applications/surge-cli")
UNSAFE_CONTENT = ("AdblockScripts/", "/Users/", "biliintl", "qidian.com", "ca-p12", "password=")


def parse_module(path):
    metadata = {}
    sections = defaultdict(list)
    section = None
    for line in path.read_text().splitlines():
        assert not any(fragment in line for fragment in UNSAFE_CONTENT), path
        if line.startswith("#!") and section is None:
            key, value = line[2:].split("=", 1)
            metadata[key] = value
        elif line.startswith("["):
            section = line
        elif line and not line.startswith("#"):
            sections[section].append(line)
    assert "name" in metadata and metadata["category"] == "去广告", path
    return metadata, sections


def inspect_scripts_and_rewrites(sections):
    scripts = {}
    for line in sections.get("[Script]", []):
        name = line.split("=", 1)[0].strip()
        assert name not in scripts, name
        re.compile(re.search(r"pattern=([^,]+)", line)[1])
        url = re.search(r"script-path=([^,\s]+)", line)[1]
        assert url.startswith("https://"), url
        scripts[name] = url

    for line in sections.get("[Map Local]", []):
        re.compile(line.split(" data-")[0])
    for line in sections.get("[URL Rewrite]", []):
        assert line.endswith(" _ reject"), line
        re.compile(line.split()[0])
    for line in sections.get("[Body Rewrite]", []):
        re.compile(line.split()[1])
    return scripts


def merge_sections(modules):
    merged = defaultdict(list)
    hosts = []
    for metadata, sections in modules:
        arguments = dict(
            item.split(":", 1)
            for item in metadata.get("arguments", "").split(",")
            if item
        )
        for section, lines in sections.items():
            for line in lines:
                line = re.sub(r"\{\{\{([^{}]+)\}\}\}", lambda match: arguments[match[1]], line)
                if section == "[MITM]" and line.startswith("hostname = %"):
                    operation, values = line.removeprefix("hostname = ").split(" ", 1)
                    if operation == "%INSERT%":
                        hosts[:0] = values.split(", ")
                    else:
                        assert operation == "%APPEND%", line
                        hosts.extend(values.split(", "))
                else:
                    merged[section].append(line)
    if hosts:
        merged["[MITM]"].append("hostname = " + ", ".join(dict.fromkeys(hosts)))
    return merged


def check_with_surge(modules, label):
    if not CLI.is_file():
        return
    sections = merge_sections(modules)
    sections["[Rule]"].append("FINAL,DIRECT")
    with tempfile.NamedTemporaryFile(prefix="surge-adblock-", suffix=".conf", mode="w") as profile:
        for section, lines in sections.items():
            profile.write("\n".join([section, *lines, ""]) + "\n")
        profile.flush()
        result = subprocess.run([CLI, "--check", profile.name], text=True, capture_output=True)
        assert result.returncode == 0, f"{label}: {result.stdout}\n{result.stderr}"


manifest = json.loads((ROOT / "sources.json").read_text())
legacy = parse_module(ROOT / "Domestic-Adblock.sgmodule")
assert legacy[0]["name"] == "国内常用网站与 App 去广告"
legacy_scripts = inspect_scripts_and_rewrites(legacy[1])
assert set(legacy_scripts.values()) == {source["url"] for source in manifest["scripts"]}
check_with_surge([legacy], "legacy")

collection = {}
seen_names = set()
all_scripts = {}
for path in sorted((ROOT / "modules").glob("*.sgmodule")):
    module = parse_module(path)
    name = module[0]["name"]
    assert name not in seen_names, name
    seen_names.add(name)
    scripts = inspect_scripts_and_rewrites(module[1])
    assert not (all_scripts.keys() & scripts.keys()), path
    all_scripts.update(scripts)
    check_with_surge([module], path.name)
    collection[path.stem] = module

assert set(all_scripts.values()) == {source["url"] for source in manifest["collection"]["scripts"]}
general_rules = collection["General"][1]["[Rule]"]
bypass, *blocking = general_rules
assert bypass.startswith("AND,((PROCESS-NAME,vphone-vm),")
assert bypass.endswith(",DIRECT #!MACOS-ONLY")
rule_sets = manifest["collection"]["rule_sets"]
assert [line.split(",")[1] for line in blocking] == rule_sets
assert all(f"(RULE-SET,{url})" in bypass for url in rule_sets)
assert all(line.endswith(",update-interval=86400") for line in blocking)
assert set(collection["General"][1]) == {"[Rule]"}
assert collection["Maipo-Compatibility"][0]["system"] == "mac"

check_with_surge(collection.values(), "all collection modules")
print(f"OK: legacy + {len(collection)} modules, {len(all_scripts)} script entries, {len(set(all_scripts.values()))} upstream scripts")
