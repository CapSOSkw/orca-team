"""Check the AT-1 guides with Python 3.9+ and the standard library."""
import ast
import json
import re
import shlex
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from unicodedata import category
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
FILES = {"SKILL.md", "roles.json", "dispatch.md", "reply.md", "team.py"}
BUTTON = "[![View Interactive Architecture](./assets/view-architecture.svg)](https://capsoskw.github.io/orca-team/)"
BLOCK = re.compile(r"(?ms)^<!-- AT-FILE ([A-Za-z.]+) -->\r?\n\x60{3}[^\r\n]*\r?\n(.*?)^\x60{3}\r?$")
FENCE = re.compile(r"(?ms)^ {0,3}(\x60{3,}|~{3,})([^\r\n]*)\r?\n(.*?)^ {0,3}\1[ \t]*\r?$")


class HTMLAnchors(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        self.ids.update(value for key, value in attrs if key == "id" and value)


def anchors(path):
    text = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() == ".html":
        parser = HTMLAnchors()
        parser.feed(text)
        parser.close()
        return parser.ids
    prose = FENCE.sub("", text)
    seen = set()
    for heading in re.findall(r"^ {0,3}#{1,6}[ \t]+(.+)$", prose, re.M):
        heading = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading)
        base = "".join(c for c in heading.strip().lower()
                       if c in " -_" or category(c)[0] in "LMN").replace(" ", "-")
        slug, i = base, 0
        while slug in seen:
            i += 1
            slug = f"{base}-{i}"
        seen.add(slug)
    return seen


def read_doc(name):
    path = ROOT / name
    text = path.read_bytes().decode("utf-8-sig")
    prose = FENCE.sub("", text)
    links = re.findall(r'(?:\]\(|^ {0,3}\[[^\]]+\]:\s*|(?:href|src)=["\'])(<[^>]+>|[^\s)"\']+)', prose, re.M)
    for link in links:
        url = urlsplit(link.strip("<>"))
        if url.scheme or url.netloc:
            continue
        target = path.parent / unquote(url.path) if url.path else path
        if not target.is_file():
            raise ValueError(f"{name}: missing link target {link}")
        if url.fragment and unquote(url.fragment) not in anchors(target):
            raise ValueError(f"{name}: missing anchor {link}")
    return text


def extract(text, name):
    blocks = BLOCK.findall(text)
    markers = re.findall(r"(?m)^<!-- AT-FILE\b", text)
    if len(markers) != len(FILES) or len(blocks) != len(FILES) or {k for k, _ in blocks} != FILES:
        raise ValueError(f"{name}: invalid AT-FILE count or names {[k for k, _ in blocks]}")
    return {k: body.encode("utf-8") for k, body in blocks}


def shell_python(block):
    # Only literal shell snippets can be checked without running the guide.
    block = block.replace("\\\n", "")
    while True:
        flag = re.search(r"(?<!\S)['\"]?-c|<<", block)
        if not flag:
            return
        line = block[block.rfind("\n", 0, flag.start()) + 1:flag.start()]
        if line.lstrip().startswith("#"):
            block = block[flag.end():].partition("\n")[2]
            continue
        if not re.search(r"\bpython3\b|\$\{?(?:PYTHON_BIN|cand)\b", line):
            raise ValueError(f"setup/macos.md: unrecognized shell invocation: {line.strip()}")
        tail = block[flag.start():]
        if tail.startswith("<<"):
            match = re.match(r"""<<(-?)[ \t]*(['"]?)(\w+)\2[ \t]*\n(.*?)^\t*\3$""", tail, re.M | re.S)
            if not match:
                raise ValueError("setup/macos.md: unsupported Python heredoc")
            yield re.sub(r"(?m)^\t+", "", match[4]) if match[1] else match[4]
        else:
            match = re.match(r"""-c[ \t]+('([^']*)'|"(?:[^"\\$`]|\\.)*")(?=$|[\s;|&)])""", tail)
            if not match:
                raise ValueError("setup/macos.md: unsupported Python -c invocation")
            yield shlex.split(match[1])[0]
        block = tail[match.end():]


def check_mac(text):
    count = 0
    for fence in FENCE.finditer(BLOCK.sub("", text).replace("\r\n", "\n")):
        lang, body = fence[2].strip().lower(), fence[3]
        if lang in ("zsh", "bash"):
            snippets = shell_python(body)
        elif lang in ("python", "python3"):
            snippets = [body]
        else:
            continue
        for code in snippets:
            count += 1
            ast.parse(code, f"setup/macos.md Python #{count}", feature_version=9)
    return count


def smoke(files):
    with tempfile.TemporaryDirectory(prefix="at1-check-") as tmp:
        team = Path(tmp) / "skills" / "agent-team"
        team.mkdir(parents=True)
        for name, content in files.items():
            (team / name).write_bytes(content)
        run = subprocess.run([sys.executable, "-X", "utf8", "-B", "team.py", "smoke"],
                             cwd=team, capture_output=True, encoding="utf-8", timeout=30)
        try:
            result = json.loads(run.stdout)
        except ValueError:
            result = None
        if run.returncode or not isinstance(result, dict) or result.get("test") != "PASS":
            raise ValueError(f"team.py smoke failed ({run.returncode}): {run.stderr or run.stdout}")
        if (Path(tmp) / "receipts").exists():
            raise ValueError("team.py smoke touched installed receipts")


def main():
    readme = read_doc("README.md")
    if BUTTON not in readme.splitlines()[:5]:
        raise ValueError("README.md: missing top View Interactive Architecture button or incorrect URL")
    windows = read_doc("setup/windows.md")
    mac = read_doc("setup/macos.md")
    files = extract(windows, "setup/windows.md")
    other = extract(mac, "setup/macos.md")
    for name in sorted(FILES):
        if files[name] != other[name]:
            raise ValueError(f"AT-FILE byte mismatch: {name}")
    ast.parse(files["team.py"], "team.py", feature_version=9)
    snippets = check_mac(mac)
    smoke(files)
    print(json.dumps(dict(button="OK", links="OK", identical_files=len(files),
                          mac_python=snippets, smoke="PASS")))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, SyntaxError, subprocess.SubprocessError) as error:
        sys.exit(f"check_guides: {error}")
