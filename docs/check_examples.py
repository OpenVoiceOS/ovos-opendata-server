"""Compare the tables and commands of the pages with the source files.

Uses the standard library only and reads the source as text or as an AST.
Exits 1 on a difference.
"""
import ast
import re
import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlsplit

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", ROOT / "AGENTS.md", *sorted((ROOT / "docs").glob("*.md"))]
errors = []
compared = []


def text(path):
    return (ROOT / path).read_text(encoding="utf-8")


def tree(path):
    return ast.parse(text(path))


def check(label, documented, source):
    compared.append(label)
    if documented != source:
        errors.append(f"{label}\n  page:   {documented}\n  source: {source}")


def table(path, heading):
    """Rows of the first table under a heading, without the two header lines."""
    section = re.split(rf"^#+ {re.escape(heading)}$", text(path), flags=re.M)[1]
    rows = []
    for line in section.splitlines():
        if line.startswith("|"):
            rows.append([c.strip() for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]])
        elif rows:
            break
    return rows[2:]


def names(cell):
    return re.findall(r"`([^`]+)`", cell)


def routes():
    """{(method, path): function node} for each route decorator."""
    found = {}
    for file in [ROOT / "app/main.py", *sorted((ROOT / "app/routers").glob("*.py"))]:
        for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for dec in node.decorator_list:
                if (isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute)
                        and dec.func.attr in ("get", "post")
                        and getattr(dec.func.value, "id", "") in ("app", "router")):
                    found[(dec.func.attr.upper(), dec.args[0].value)] = node
    return found


def params(node, *kinds):
    """{name: required} for the parameters with a Form, File or Query default."""
    args = node.args.args
    out = {}
    for arg, default in zip(args[len(args) - len(node.args.defaults):], node.args.defaults):
        if isinstance(default, ast.Call) and getattr(default.func, "id", "") in kinds:
            first = default.args[0] if default.args else None
            out[arg.arg] = isinstance(first, ast.Constant) and first.value is Ellipsis
    return out


def class_fields(path, name):
    cls = next(n for n in tree(path).body if isinstance(n, ast.ClassDef) and n.name == name)
    return {s.target.id: s.value for s in cls.body if isinstance(s, ast.AnnAssign)}


def constant(path, name):
    return next(n.value.value for n in tree(path).body
                if isinstance(n, ast.Assign) and n.targets[0].id == name)


ROUTES = routes()

# settings
settings = {k.upper(): "not set" if v.value is None else str(v.value)
            for k, v in class_fields("app/config.py", "Settings").items()}
rows = table("docs/self-hosting.md", "Settings")
check("settings and defaults", {names(r[0])[0]: r[1].strip("`") for r in rows}, settings)

# endpoints
rows = table("docs/api-reference.md", "Endpoints")
check("endpoints", sorted((r[0], names(r[1])[0]) for r in rows), sorted(ROUTES))

# upload fields
for path in ("/intents", "/wake_word", "/stt"):
    rows = table("docs/api-reference.md", f"POST {path}")
    check(f"fields of POST {path}", {names(r[0])[0]: r[1] == "yes" for r in rows},
          params(ROUTES[("POST", path)], "Form", "File"))

# filters
rows = table("docs/api-reference.md", "Filters")
listed = ("/intents", "/wake_words", "/utterances")
check("filtered paths", [names(r[0])[0] for r in rows], [*listed, *(p + "/export" for p in listed)])
for row in rows:
    path = names(row[0])[0]
    source = [p for p in params(ROUTES[("GET", path)], "Query") if p not in ("page", "limit", "format")]
    check(f"filters of {path}", names(row[1]), source)

# limits
list_params = ROUTES[("GET", "/intents")]
defaults = dict(zip([a.arg for a in list_params.args.args], list_params.args.defaults))
limit_default = defaults["limit"].args[0].value
rows = table("docs/api-reference.md", "Limits")
check("limits", [int(r[1]) for r in rows],
      [limit_default, constant("app/routers/query.py", "_MAX_LIMIT"),
       constant("app/routers/export.py", "_EXPORT_ROW_CAP")])

# record and statistics fields
rows = table("docs/api-reference.md", "Record fields")
check("records", {names(r[0])[0]: names(r[1]) for r in rows},
      {n: list(class_fields("app/schemas.py", n))
       for n in ("IntentRecord", "WakeWordRecord", "UtteranceRecord")})
rows = table("docs/api-reference.md", "Stats fields")
check("statistics fields", [names(r[0])[0] for r in rows],
      list(class_fields("app/schemas.py", "DashboardStats")))

# export columns, CSV header and JSON keys
rows = table("docs/datasets.md", "Columns")
documented = {names(r[0])[0]: names(r[1]) for r in rows}
for path in (p + "/export" for p in listed):
    node = ROUTES[("GET", path)]
    header = next([e.value for e in n.args[0].elts] for n in ast.walk(node)
                  if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "writerow"
                  and all(isinstance(e, ast.Constant) for e in n.args[0].elts))
    keys = next([k.value for k in n.keys] for n in ast.walk(node)
                if isinstance(n, ast.Dict) and any(getattr(k, "value", "") == "id" for k in n.keys))
    check(f"CSV columns of {path}", documented.get(path), header)
    check(f"JSON keys of {path}", documented.get(path), keys)

# source layout and test files
for row in table("docs/development.md", "Layout"):
    path = names(row[0])[0]
    check(f"path {path}", True, (ROOT / path).exists())
rows = table("docs/development.md", "Tests")
check("test files", sorted(names(r[0])[0] for r in rows),
      sorted(p.name for p in (ROOT / "test").glob("test_*.py")))

# CI
rows = table("docs/development.md", "CI")
check("workflows", sorted(names(r[0])[0] for r in rows),
      sorted(p.name for p in (ROOT / ".github/workflows").glob("*.yml")))
minimum = re.search(r"min_coverage: (\d+)", text(".github/workflows/coverage.yml")).group(1)
for page in ("docs/development.md", "AGENTS.md"):
    check(f"coverage minimum in {page}", re.findall(r"minimum (?:of )?(\d+) percent", text(page)), [minimum])

# ports and the .env edit
host_port = re.search(r'"(\d+):(\d+)"', text("docker-compose.yml")).group(1)
for page in ("README.md", "docs/getting-started.md"):
    check(f"Compose port in {page}", set(re.findall(r"(?<!@)localhost:(\d+)", text(page))) - {"8000"}, {host_port})
    old = re.search(r"sed -i 's/(.*?)/.*?/' \.env", text(page)).group(1)
    check(f"text that the sed line of {page} replaces", True, old in text(".env.example"))

# curl examples: path, method, upload fields and query parameters
for page in PAGES:
    for block in re.findall(r"^```bash\n(.*?)^```", page.read_text(encoding="utf-8"), re.M | re.S):
        for line in block.replace("\\\n", " ").splitlines():
            url = re.search(r'https?://[^\s"\']+', line)
            if "curl" not in line or not url:
                continue
            parts = urlsplit(url.group(0).replace("${id}", "1"))
            fields = re.findall(r"-F (\w+)=", line)
            method = "POST" if fields else "GET"
            path = re.sub(r"/\d+/", "/{record_id}/", parts.path)
            label = f"{page.name}: {method} {path}"
            node = ROUTES.get((method, path))
            check(label, True, node is not None)
            if node is None:
                continue
            if fields:
                accepted = params(node, "Form", "File")
                check(f"{label} unknown fields", sorted(set(fields) - set(accepted)), [])
                check(f"{label} missing fields", sorted(k for k, req in accepted.items()
                                                        if req and k not in fields), [])
            query = [k for k, _ in parse_qsl(parts.query)]
            check(f"{label} unknown parameters", sorted(set(query) - set(params(node, "Query"))), [])

print(f"compared {len(compared)} items, {len(errors)} differences")
for label in sorted(set(compared)):
    print(f"  {label}")
for error in errors:
    print(f"DIFF {error}")
sys.exit(1 if errors else 0)
