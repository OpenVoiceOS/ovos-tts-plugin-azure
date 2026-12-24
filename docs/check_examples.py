#!/usr/bin/env python3
"""Compare the tables and examples of the pages with the source files.

Reads the sources as text and as an AST. It does not import the package.
NOT_RUN: the Python example of the README needs an Azure key and a network.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = (ROOT / "ovos_tts_plugin_azure" / "__init__.py").read_text()
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
PAGES = {p: (ROOT / p).read_text() for p in
         ("README.md", "docs/voices.md", "docs/azure-requests.md")}
errors = []
count = 0


def same(what, page_value, source_value):
    global count
    count += 1
    if page_value != source_value:
        errors.append(f"{what}: page {page_value!r}, source {source_value!r}")


def table(page, header):
    """Rows of the table whose first header cell is `header`."""
    lines = iter(PAGES[page].splitlines())
    for line in lines:
        if line.startswith(f"| {header} |"):
            next(lines)
            rows = []
            for row in lines:
                if not row.startswith("|"):
                    break
                rows.append([c.strip() for c in row.strip("|").split("|")])
            return rows
    errors.append(f"{page}: no table '{header}'")
    return []


def blocks(page, language):
    return re.findall(rf"^```{language}\n(.*?)^```", PAGES[page], re.S | re.M)


def text_of(node):
    """A string constant or concatenation, with `self.region` as <region>."""
    if isinstance(node, ast.BinOp):
        return text_of(node.left) + text_of(node.right)
    if isinstance(node, ast.Constant):
        return node.value
    return "<region>" if getattr(node, "attr", "") == "region" else "<?>"


tree = ast.parse(SOURCE)
plugin = next(n for n in tree.body
              if isinstance(n, ast.ClassDef) and n.name == "AzureTTSPlugin")
methods = {n.name: n for n in plugin.body if isinstance(n, ast.FunctionDef)}

keys, urls, headers, langs = {}, {}, {}, []
audio_ext = output_format = minutes = None
for node in ast.walk(plugin):
    if isinstance(node, ast.Call):
        func = ast.unparse(node.func)
        if func == "self.config.get":
            default = node.args[1].value if len(node.args) > 1 else None
            keys[node.args[0].value] = default
        if func == "timedelta":
            minutes = node.keywords[0].value.value
        for kw in node.keywords:
            if kw.arg == "audio_ext":
                audio_ext = kw.value.value
        if func.endswith(".set") and node.args[0].value.endswith("}lang"):
            langs.append(node.args[1].value)
for name in ("renew_token", "get_tts"):
    for node in ast.walk(methods[name]):
        if isinstance(node, ast.Assign):
            target = ast.unparse(node.targets[0])
            if target == "constructed_url":
                urls[name] = text_of(node.value)
            if target == "headers":
                headers[name] = [k.value for k in node.value.keys]
                for k, v in zip(node.value.keys, node.value.values):
                    if k.value == "X-Microsoft-OutputFormat":
                        output_format = v.value

# README: install line, dependency bound, config block, key table, example
entry_point = list(PROJECT["entry-points"]["opm.tts"])[0]
package = PROJECT["name"].replace("_", "-")
same("install line", blocks("README.md", "bash")[0].split()[-1], package)
bound = next(d for d in PROJECT["dependencies"] if d.startswith("ovos-plugin-manager"))
same("dependency bound", f"`{bound}`" in PAGES["README.md"], True)

config = json.loads(blocks("README.md", "json")[0])["tts"]
same("tts.module", config["module"], entry_point)
same("config block keys unknown to the source", set(config[entry_point]) - set(keys), set())
same("config block region", config[entry_point]["region"], keys["region"])

rows = {r[0].strip("`"): r[1].strip("`") for r in table("README.md", "Key")}
same("key table", rows, {k: "none" if v is None else v for k, v in keys.items()})

example = ast.parse(blocks("README.md", "python")[0])
for node in ast.walk(example):
    if isinstance(node, ast.ImportFrom):
        same("example import", (node.module, [a.name for a in node.names]),
             ("ovos_tts_plugin_azure", [plugin.name]))
    if isinstance(node, ast.Call):
        called = ast.unparse(node.func)
        same("example call unknown to the source",
             None if called in (plugin.name, "tts.get_tts") else called, None)
        if called == "tts.get_tts":
            same("get_tts arguments", len(node.args), len(methods["get_tts"].args.args) - 1)
    if isinstance(node, ast.Dict):
        same("example keys unknown to the source",
             {k.value for k in node.keys} - set(keys), set())
        passed = {k.value: v.value for k, v in zip(node.keys, node.values)}
        same("example region", passed.get("region", keys["region"]), keys["region"])

# voices page
values = {r[0]: r[1].strip("`") for r in table("docs/voices.md", "Value")}
same("audio format", values.get("Audio format that the plugin requests from Azure"), output_format)
same("file type", values.get("File type"), audio_ext)
same("speak xml:lang", values.get("`xml:lang` of the `speak` element"), langs[0])
same("voice xml:lang", values.get("`xml:lang` of the `voice` element"), langs[1])
same("default voice", f"`{keys['voice']}`" in PAGES["docs/voices.md"], True)

# requests page
requests = {r[0]: (r[1].strip("`"), re.findall(r"`([^`]+)`", r[2]))
            for r in table("docs/azure-requests.md", "Request")}
same("token request", requests.get("Access token"), (urls["renew_token"], headers["renew_token"]))
same("speech request", requests.get("Speech"), (urls["get_tts"], headers["get_tts"]))
same("token lifetime",
     set(re.findall(r"(\d+) minutes", PAGES["docs/azure-requests.md"])), {str(minutes)})
same("error log line",
     all(s in SOURCE and s.strip() in PAGES["docs/azure-requests.md"]
         for s in ("Status code: ", " Error. Reason: ")), True)

print(f"compared {count} facts: config keys {sorted(keys)}, urls {len(urls)}, "
      f"format {output_format}, token {minutes} min")
for error in errors:
    print("DIFF", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
