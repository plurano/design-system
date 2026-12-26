"""The list for the upload of share pictures: repository, file and SHA-256, one row per project.
GitHub takes this picture on the settings page of a repository only, so a person or a browser works through the list."""

import hashlib
import http.client
from pathlib import Path

from eras import LookError

FILE = "github-social"
LIST = "share.md"
HEAD = ("Repository", "File", "SHA-256")


def repository(p):
    """owner/name on GitHub; an organisation uses its .github repository, a project can name another one"""
    if p.repo:
        return p.repo
    if not p.org:
        raise LookError(f"{p.name}: no owner given, set org in its project file")
    return f"{p.org}/{'.github' if p.name == p.org else p.name}"


def answer(repo):
    """the answer of GitHub for a repository page: 200, or 301 for a name that moved; redirects are not followed"""
    link = http.client.HTTPSConnection("github.com", timeout=20)
    try:
        link.request("HEAD", f"/{repo}", headers={"User-Agent": "look-kit"})
        return link.getresponse().status
    finally:
        link.close()


def check_live(repo):
    """a former owner still answers with a redirect; the settings page of the list needs the present one"""
    status = answer(repo)
    if status != 200:
        raise LookError(f"{repo}: GitHub answers {status}, the repository moved or is not public")


def row(p, out):
    """one project with the hash of its picture as it is on disk"""
    file = f"{p.name}/{FILE}.png"
    path = Path(out) / file
    if not path.is_file():
        raise LookError(f"{path}: missing, build {p.name} first")
    return repository(p), file, hashlib.sha256(path.read_bytes()).hexdigest()


def text(rows):
    """the rows as a Markdown table"""
    lines = [HEAD, ("---",) * len(HEAD), *rows]
    return "".join(f"| {' | '.join(line)} |\n" for line in lines)


def write(projects, out):
    """write the list next to the pictures"""
    path = Path(out) / LIST
    path.write_text(text([row(p, out) for p in projects]), "utf-8")
    return path


def check(projects, out):
    """the list on disk names every project once and every hash fits its file"""
    path = Path(out) / LIST
    if not path.is_file():
        raise LookError(f"{path}: missing, run the share command first")
    found = path.read_text("utf-8").splitlines()
    wanted = text([row(p, out) for p in projects]).splitlines()
    wrong = [line for line in found if line not in wanted] + [line for line in wanted if line not in found]
    if wrong or len(found) != len(wanted):
        raise LookError(f"{path}: does not fit the pictures: {wrong[:2] or 'a row is there twice'}")
    return len(found) - 2
