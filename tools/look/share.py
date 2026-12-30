"""The list for the upload of share pictures: repository, file and SHA-256, one row per project.
GitHub takes this picture on the settings page of a repository only, so a person or a browser works through the list."""

import hashlib
import http.client
import io
import os
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from eras import LookError

FILE = "github-social"
LIST = "share.md"
HEAD = ("Repository", "File", "SHA-256")
FORM = "PROJECT=SHA256:PATH"
# Mean difference on 64 by 32 greyscale pixels (0 to 255) against the SnatchArr crane:
# saved again as PNG 0.00, JPEG at quality 80 0.08, at quality 1 7.08, cut to four colours 12.57
# by Pillow's default method; other methods can go past the limit;
# the nearest picture of another project 23.60, the nearest plain grey 49.17.
SAME_PICTURE = 15
MODES = ("1", "L", "LA", "P", "RGB", "RGBA")  # 8 bits a channel at most: Pillow clips deeper ones to white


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


def requests(names):
    """one entry per project, with the hash and path if supplied"""
    result = {}
    for arg in names:
        name, given, value = arg.partition("=")
        digest, _, file = value.partition(":")
        if not name or (given and (not re.fullmatch("[0-9a-f]{64}", digest) or not file)):
            raise LookError(f"use {FORM} with 64 lower-case hex digits")
        if given:
            file = os.path.abspath(file)  # the built rows start at the folder of the list, this one does not
        if "|" in file or (given and file.splitlines() != [file]):
            raise LookError(f"use {FORM} without a vertical bar or line break in the path")
        if name in result:
            raise LookError(f"{name}: a project is named twice")
        result[name] = digest, file
    return result


def check_still(path, picture):
    """one still picture with ordinary colours: the comparison sees the first frame and 8 bits only"""
    if getattr(picture, "n_frames", 1) != 1:
        raise LookError(f"{path}: more than one picture in the file, give a single still one")
    if picture.mode not in MODES:
        raise LookError(f"{path}: colours of the kind {picture.mode}, save it as RGB or greyscale with 8 bits a channel")


def small(data):
    """a greyscale copy small enough to smooth out changes from saving as JPEG"""
    with Image.open(io.BytesIO(data)) as picture:
        return picture.convert("L").resize((64, 32))


def check_replaced(p, supplied, drawn):
    """refuse the old picture even when the file has changed"""
    difference = ImageChops.difference(small(supplied), small(drawn))
    if ImageStat.Stat(difference).mean[0] < SAME_PICTURE:
        raise LookError(f"{p.name}: this is the picture replaced by {p.replaced}")


def row(p, file, data, expected):
    """hash the very bytes the kit checked"""
    digest = hashlib.sha256(data).hexdigest()
    if expected and digest != expected:
        raise LookError(f"{file}: SHA-256 is {digest} instead of {expected}")
    return repository(p), file, digest


def text(rows):
    """the rows as a Markdown table"""
    lines = [HEAD, ("---",) * len(HEAD), *rows]
    return "".join(f"| {' | '.join(line)} |\n" for line in lines)


def write(rows, out):
    """write the list next to the pictures"""
    path = Path(out) / LIST
    try:
        data = text(rows).encode("utf-8")  # before the old list is opened, so a bad path leaves it whole
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    except (OSError, UnicodeError) as exc:
        raise LookError(f"{path}: cannot write the list: {exc}") from exc
    return path


def check(rows, out):
    """the list on disk names every project once and every hash fits its file"""
    path = Path(out) / LIST
    if not path.is_file():
        raise LookError(f"{path}: missing, run the share command first")
    try:
        found = path.read_text("utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise LookError(f"{path}: cannot read the list: {exc}") from exc
    wanted = text(rows).splitlines()
    wrong = [line for line in found if line not in wanted] + [line for line in wanted if line not in found]
    if wrong or len(found) != len(wanted):
        raise LookError(f"{path}: does not fit the pictures: {wrong[:2] or 'a row is there twice'}")
    return len(found) - 2
