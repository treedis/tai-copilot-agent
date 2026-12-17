"""Fills treedis-action.json and writes mcp-tools.json in the package work folder.

Reads the treedis/cw tool snapshot on stdin. The tool details come from a
private repo, so mcp-tools.json goes into the package only, never into git.
"""
import json
import os
import sys

AUTH_MARK = "${{TREEDIS_AUTH_CONFIG_ID}}"
WRITE_TOOLS = {"api_write"}

# Microsoft documents that function inputs support only a small part of JSON
# Schema. The server still checks the full rules on each call.
KEPT_WORDS = ("type", "description", "enum", "required")


def simple(schema):
    """The schema with only the words that Copilot accepts."""
    if "anyOf" in schema:
        # A fixed word next to a real type (parent_id: "root" or an id): the
        # real type is the one that the model needs.
        options = [o for o in schema["anyOf"] if "const" not in o]
        schema = {**options[0], **{k: v for k, v in schema.items() if k != "anyOf"}}
    result = {word: schema[word] for word in KEPT_WORDS if word in schema}
    if "properties" in schema:
        result["properties"] = {
            name: simple(value) for name, value in schema["properties"].items()
        }
    elif schema.get("type") == "object":
        result["properties"] = {}
    if "items" in schema:
        result["items"] = simple(schema["items"])
    return result


work = sys.argv[1]
plugin_path = os.path.join(work, "treedis-action.json")
with open(plugin_path) as file:
    text = file.read()
if text.count(AUTH_MARK) != 1:
    sys.exit("auth placeholder not found")
plugin = json.loads(text.replace(AUTH_MARK, os.environ["AUTH_ID"]))

snapshot = {tool["name"]: tool for tool in json.load(sys.stdin)}
names = [function["name"] for function in plugin["functions"]]
missing = [name for name in names if name not in snapshot]
if missing:
    sys.exit(f"not in the cw tool snapshot: {', '.join(missing)}")

# The portal refuses a function without a description.
plugin["functions"] = [
    {"name": name, "description": snapshot[name]["description"]} for name in names
]
with open(plugin_path, "w") as file:
    json.dump(plugin, file, ensure_ascii=False, indent=2)

tools = [
    {
        "name": name,
        "description": snapshot[name]["description"],
        "inputSchema": simple(snapshot[name]["inputSchema"]),
        "annotations": {"readOnlyHint": name not in WRITE_TOOLS},
    }
    for name in names
]
with open(os.path.join(work, "mcp-tools.json"), "w") as file:
    json.dump({"tools": tools}, file, ensure_ascii=False)
print(f"{len(tools)} tools pinned")
