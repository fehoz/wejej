"""wejej: attr count.

Reads one Git ref per line as ``refname key=value ...`` and counts and checks
the attributes attached to it. Refs are streamed one line at a time.

>>> check("refs/heads/main sha=abc123 date=2024-01-01")
('ok', '2 attrs')
>>> check("refs/heads/feat/login sha=abc123")
('ok', '1 attr (slash in branch name is part of the name)')
>>> check("refs/remotes/origin/old sha=a1 merged=yes")[0]
'fix'
>>> check("refs/tags/v1 sha=a1")[0]
'warn'
>>> check("refs/heads/x sha=a1 sha=b2")
('warn', 'duplicate attribute: sha')
>>> check("refs/heads/x")
('warn', 'no sha attribute, 0 attrs')
>>> run([])
2
"""
import json
import sys

VERSION = "0.3.6"

DEFAULT_BRANCHES = ("main", "master", "trunk", "develop")


def check(line):
    """Return (status, note) for one ref line."""
    parts = line.split()
    ref, attrs = parts[0], {}
    for p in parts[1:]:
        k, eq, v = p.partition("=")
        if not eq or not k:
            return "warn", "attribute %r is not key=value" % p
        if k in attrs:
            return "warn", "duplicate attribute: " + k
        attrs[k] = v
    n = len(attrs)
    count = "%d attr%s" % (n, "" if n == 1 else "s")
    if "sha" not in attrs:
        return "warn", "no sha attribute, " + count
    if not ref.startswith("refs/"):
        return "warn", "%s does not start with refs/" % ref
    if ref.startswith("refs/remotes/") and attrs.get("merged") == "yes":
        return "fix", "merged branches are not always deleted on the remote: " + ref.split("/", 3)[-1]
    if ref.startswith("refs/tags/") and "tagger" not in attrs:
        return "warn", "lightweight tag: tags can be lightweight or annotated, with different metadata"
    if ref.startswith("refs/heads/") and "/" in ref[len("refs/heads/"):]:
        return "ok", count + " (slash in branch name is part of the name)"
    if "authordate" in attrs and "commitdate" in attrs and attrs["authordate"] != attrs["commitdate"]:
        return "ok", count + " (commit and author dates differ, likely rebased)"
    return "ok", count


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    quiet = stdin = strict = as_json = False
    limit, files, i = None, [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--quiet":
            quiet = True
        elif a == "--strict":
            strict = True
        elif a in ("--stdin", "-"):
            stdin = True
        elif a == "--report":
            if i + 1 < len(argv) and argv[i + 1] == "json":
                as_json = True
                i += 1
        elif a == "--max":
            i += 1
            if i >= len(argv) or not argv[i].isdigit() or int(argv[i]) < 1:
                print("wejej: --max needs a positive integer", file=sys.stderr)
                return 2
            limit = int(argv[i])
        elif a.startswith("--"):
            print("wejej: unknown flag " + a, file=sys.stderr)
            return 2
        else:
            files.append(a)
        i += 1
    if not files and not stdin:
        print("usage: wejej FILE", file=sys.stderr)
        return 2
    try:
        fh = sys.stdin if stdin else open(files[0], encoding="utf-8")
    except OSError:
        print("wejej: cannot read " + files[0], file=sys.stderr)
        return 2
    code, n = 0, 0
    try:
        for line in fh:
            if not line.strip() or line.startswith("#"):
                continue
            n += 1
            if limit and n > limit:
                break
            status, note = check(line)
            if status != "ok":
                code = 1
            if not quiet:
                print(json.dumps({"ref": n, "status": status, "note": note}) if as_json
                      else "wejej: ref %d: %s - %s" % (n, status, note))
            if status != "ok" and strict:
                break
    except UnicodeDecodeError:
        print("wejej: cannot read " + ("stdin" if stdin else files[0]), file=sys.stderr)
        return 2
    finally:
        if fh is not sys.stdin:
            fh.close()
    return code


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
