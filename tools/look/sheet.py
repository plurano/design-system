"""Contact sheet: the pictures of one project in drawn pages.

Pictures are shown at exact size or divided by a whole number that also divides the pixel side, so that every square
stays one flat colour. The pages are neutral drawings; no product is copied.
"""

from PIL import Image, ImageDraw, ImageFont

from outline import FONTS

W = 1660
LIGHT = {"bg": "#ffffff", "ink": "#1f2328", "soft": "#d8dee4", "line": "#d0d7de", "label": "#57606a", "tab": "#f0f2f5"}
DARK = {"bg": "#0d1117", "ink": "#e6edf3", "soft": "#30363d", "line": "#30363d", "label": "#8b949e", "tab": "#161b22"}


def font(size, bold):
    """bold is the typeface of the names, the other one is Pillow's own"""
    return ImageFont.truetype(FONTS / "NationalPark-Bold.ttf", size) if bold else ImageFont.load_default(size)


def rounded(im, r):
    """the picture with round corners, smoothed at four times the size"""
    m = Image.new("L", (im.width * 4, im.height * 4), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width * 4 - 1, im.height * 4 - 1), r * 4, fill=255)
    im = im.copy()
    im.putalpha(
        Image.composite(im.getchannel("A"), Image.new("L", im.size, 0), m.resize(im.size, Image.Resampling.LANCZOS))
    )
    return im


class Sheet:
    """a page on which the finished pictures are put in place"""

    def __init__(self, folder, h):
        """an empty page of height h for the pictures in folder"""
        self.folder = folder
        self.im = Image.new("RGB", (W, h), "#e9ebee")
        self.d = ImageDraw.Draw(self.im)

    def pic(self, name, div=1):
        """a picture of the kit, div times smaller"""
        with Image.open(self.folder / f"{name}.png") as im:
            im = im.convert("RGBA")
        return im if div == 1 else im.resize((im.width // div, im.height // div), Image.Resampling.BOX)

    def paste(self, im, x, y, r=0):
        """put a picture on the page, with corners of radius r"""
        im = rounded(im, r) if r else im
        self.im.paste(im, (x, y), im)

    def put(self, name, x, y, div=1, r=0):
        """pic and paste in one step"""
        self.paste(self.pic(name, div), x, y, r)

    def box(self, x, y, w, h, fill, r=0, line=None):
        """a filled box, for the parts of a page around the picture"""
        self.d.rounded_rectangle((x, y, x + w - 1, y + h - 1), r, fill=fill, outline=line)

    def text(self, x, y, text, size=15, fill="#1f2328", bold=False):
        """a line of text from its upper left corner"""
        self.d.text((x, y), text, font=font(size, bold), fill=fill)

    def fit(self, text, size, width):
        """the size at which a bold line of text stays inside a width"""
        return min(size, size * width / self.d.textlength(text, font=font(size, True)))

    def label(self, x, y, text, fill="#57606a"):
        """the small grey line that names a place"""
        self.text(x, y, text, 14, fill)

    def lines(self, x, y, widths, fill, gap=20):
        """grey bars that stand for text"""
        for i, w in enumerate(widths):
            self.box(x, y + i * gap, w, 8, fill, 4)


def readme(s, y, p, theme):
    """README page and phone in one theme, with the small signs beside them"""
    c = LIGHT if theme == "light" else DARK
    s.box(0, y, W, 500, c["bg"])
    s.label(40, y + 12, f"README page, 830 px column, {theme}", c["label"])
    s.box(40, y + 40, 910, 440, c["bg"], 8, c["line"])
    s.put("readme", 80, y + 64)
    s.text(80, y + 376, p.says, 16, c["ink"])
    s.lines(80, y + 416, (760, 690, 420), c["soft"])
    s.box(1000, y + 40, 400, 440, c["bg"], 28, c["line"])
    s.label(1000, y + 12, "phone, 360 px", c["label"])
    s.put("readme-phone", 1020, y + 72)
    s.text(1020, y + 236, p.tag, 15, c["ink"])
    s.lines(1020, y + 276, (340, 300, 320, 180), c["soft"])
    x = 1450
    s.label(x, y + 12, "profile picture, tab", c["label"])
    s.put("mark/128-round", x, y + 48)
    s.put("mark/64", x, y + 204)
    s.put("mark/32", x + 88, y + 204)
    s.put("mark/16", x + 88, y + 250)
    s.put(f"mark/64-one-colour-on-{theme}", x, y + 292)
    s.put(f"mark/32-one-colour-on-{theme}", x + 88, y + 308)
    s.box(x - 2, y + 392, 172, 40, c["tab"], 8)
    s.put("mark/16", x + 12, y + 404)
    s.text(x + 38, y + 402, p.name, 14, c["ink"])


def chat(s, y, p):
    """server list, channel column with banner, link card in a talk"""
    s.box(0, y, W, 620, "#1b1d22")
    s.put("mark/64", 20, y + 24)
    s.put("mark/64-round", 20, y + 108)
    s.box(0, y + 36, 6, 40, "#f2f3f5", 3)
    s.box(104, y, 480, 620, "#25272d")
    s.put("discord-banner", 104, y, 2)
    s.text(124, y + 10, p.name, 20, "#0d1b2e", True)
    for i, channel in enumerate(("news", "help", "releases", "ideas", "off topic")):
        at = y + 292 + i * 44
        s.box(116, at, 456, 38, "#383b43" if i == 2 else "#25272d", 6)
        s.text(130, at + 9, f"#  {channel}", 17, "#f2f3f5" if i == 2 else "#9a9fa8")
    x = 624
    s.put("mark/64-round", x, y + 28)
    s.text(x + 84, y + 26, p.name, 18, "#f2f3f5", True)
    s.text(x + 84, y + 54, "A new version is out:", 17, "#dcdee2")
    s.put("mark/32", x + 270, y + 48)
    s.box(x + 84, y + 96, 660, 470, "#2f3239", 8)
    s.box(x + 84, y + 96, 5, 470, p.accent, 2)
    s.text(x + 114, y + 110, p.name, 18, "#7ab8ff", True)
    s.text(x + 114, y + 140, p.says, 15, "#dcdee2")
    s.put("link-preview", x + 114, y + 176, 2, 8)
    s.label(x + 114, y + 518, "link card, 1200 x 630 shown at one half", "#9a9fa8")
    s.label(x + 780, y + 34, "sign, 128 to 32 px", "#9a9fa8")
    s.put("mark/128", x + 780, y + 66)
    s.put("mark/128-round", x + 780, y + 214)
    s.put("mark/64-round", x + 780, y + 362)
    s.put("mark/32-round", x + 860, y + 378)
    s.label(x + 780, y + 444, "emoji", "#9a9fa8")
    s.put("mark/32", x + 780, y + 472)
    s.label(20, y + 592, "Chat server", "#9a9fa8")


def profile(s, y, p):
    """a profile page: cover, and the round picture that covers part of it"""
    s.box(0, y, W, 760, "#ffffff")
    s.label(40, y + 12, "Profile page, cover 1500 x 500, round picture over the cover (its place is an assumption)")
    s.put("cover", 80, y + 44)
    s.d.ellipse((152, y + 386, 424, y + 658), fill="#ffffff")
    s.put("mark/512-round", 160, y + 394, 2)
    s.text(480, y + 566, p.name, 34, "#0f1419", True)
    s.text(480, y + 616, p.tag, 19, "#536471")
    s.lines(480, y + 662, (720, 560), "#e1e6ea", 24)
    s.box(1400, y + 572, 180, 48, "#0f1419", 24)
    s.text(1460, y + 586, "Follow", 18, "#ffffff", True)


def dashes(s, x, y, w, h):
    """a dashed frame around the area every device shows"""
    for i in range(0, w, 16):
        s.d.line([(x + i, y), (min(x + i + 8, x + w), y)], "#0d1b2e", 2)
        s.d.line([(x + i, y + h), (min(x + i + 8, x + w), y + h)], "#0d1b2e", 2)
    for i in range(0, h, 16):
        s.d.line([(x, y + i), (x, min(y + i + 8, y + h))], "#0d1b2e", 2)
        s.d.line([(x + w, y + i), (x + w, min(y + i + 8, y + h))], "#0d1b2e", 2)


def wide(s, y, p):
    """the very wide covers: video channel, company page, community"""
    s.box(0, y, W, 1010, "#f4f5f7")
    s.label(40, y + 12, "Video channel, 2560 x 1440 at one half, middle part; the dashed area is shown on every device")
    s.paste(s.pic("youtube-banner", 2).crop((0, 170, 1280, 560)), 40, y + 40, 12)
    dashes(s, 294, y + 124, 772, 211)
    s.put("mark/128-round", 1356, y + 60)
    s.put("mark/youtube-watermark-150", 1356, y + 220)
    s.label(1356, y + 382, "channel picture, watermark")
    s.label(40, y + 446, "Company page, 1512 x 256")
    s.put("linkedin-cover", 40, y + 472)
    s.box(80, y + 640, 144, 144, "#ffffff", 10)
    s.put("mark/128", 88, y + 648)
    s.text(250, y + 742, p.name, 26, "#1f2328", True)
    s.label(40, y + 806, "Community page, 1080 x 128")
    s.put("reddit-banner", 40, y + 832)
    s.d.ellipse((60, y + 916, 132, y + 988), fill="#ffffff")
    s.put("mark/64-round", 64, y + 920)
    s.text(146, y + 966, p.name, 20, "#1f2328", True)


def posts(s, y, p):
    """posts, story, invite page and site hero"""
    s.box(0, y, W, 1170, "#eceef1")
    s.label(40, y + 12, "Posts 1080 x 1080 and 1080 x 1350 at one half, story 1080 x 1920 at one quarter")
    s.put("post-square", 40, y + 44, 2, 6)
    s.put("post-tall", 620, y + 44, 2, 6)
    s.box(1200, y + 40, 296, 506, "#14161a", 30)
    s.put("story", 1213, y + 53, 4, 18)
    s.label(40, y + 742, "Invite page, 1920 x 1080 at one third; the size of the card is an assumption")
    s.put("discord-invite", 40, y + 770, 3, 8)
    s.box(280, y + 840, 160, 220, "#2f3239", 8)
    s.put("mark/64-round", 328, y + 858)
    size = s.fit(p.name, 18, 144)
    s.d.text((360, y + 944), p.name, font=font(size, True), fill="#f2f3f5", anchor="mm")
    s.box(300, y + 968, 120, 10, "#4a4e57", 5)
    s.box(300, y + 1010, 120, 32, "#5a78d8", 5)
    s.label(740, y + 742, "Site hero, 1440 x 560 at one half")
    s.box(740, y + 770, 720, 360, "#ffffff", 8, "#d0d7de")
    s.put("mark/32", 756, y + 776)
    s.text(798, y + 784, p.name, 16, "#1f2328", True)
    s.lines(1200, y + 788, (240,), "#d8dee4")
    s.put("site-hero", 740, y + 814, 2)
    s.lines(760, y + 1106, (420,), "#d8dee4")


def draw(p, folder):
    """The sheet of project p; folder holds its finished PNG files."""
    s = Sheet(folder, 4580)
    s.box(0, 0, W, 60, "#0d1b2e")
    s.text(40, 18, p.name, 22, "#ffffff", True)
    s.text(300, 22, "whole kit in place", 16, "#b9c8dc")
    readme(s, 60, p, "light")
    readme(s, 560, p, "dark")
    chat(s, 1060, p)
    profile(s, 1680, p)
    wide(s, 2400, p)
    posts(s, 3410, p)
    return s.im
