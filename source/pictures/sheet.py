"""A CV page as a sheet of paper lying at an angle. It is turned and shaded here once, at twice its size: a browser that turns
a picture itself leaves steps along the edges. The pictures have a margin of a tenth of the sheet's width for the shadow,
which `.lying` in home.css takes back."""
from PIL import Image, ImageChops, ImageDraw, ImageFilter
INK = (10, 64, 59)

def sheet(page, width, angle, rim=.0012, up=2):
    """`page`, `width` pixels wide with its margin, turned clockwise by `angle` degrees, on a transparent ground with its shadow.
    `rim` is the width of the thin shadow all around: wider for a sheet that is shown small."""
    w = round(width * up / 1.3); h = round(page.height * w / page.width); m = round(w * .2)
    # Light from the top left: the paper loses a little of it towards the bottom right.
    shade = Image.linear_gradient("L").rotate(35, Image.BICUBIC).crop((48, 48, 208, 208)).resize((w, h), Image.BICUBIC).point(lambda v: 255 - round(v * .032))
    face = ImageChops.multiply(page.resize((w, h), Image.LANCZOS), Image.merge("RGB", (shade, shade.point(lambda v: min(255, v + 1)), shade)))
    ground = Image.new("RGBA", (w + 2 * m, h + 2 * m), (255, 255, 255, 0)); ground.paste(face, (m, m))
    turned = ground.rotate(-angle, Image.BICUBIC, expand=True)
    def shadow(shape, blur, dx, dy, strength):
        a = Image.new("L", ground.size, 0); ImageDraw.Draw(a).polygon([(m + x * w, m + y * h) for x, y in shape], fill=255)
        a = ImageChops.offset(a.rotate(-angle, Image.BICUBIC, expand=True), round(dx * w), round(dy * w)).filter(ImageFilter.GaussianBlur(blur * w))
        return Image.merge("RGBA", (*[Image.new("L", turned.size, c) for c in INK], a.point(lambda v: round(v * strength))))
    flat = [(0, 0), (1, 0), (1, 1), (0, 1)]
    # The bottom corners lift a little, so the wide shadow is thinner in the middle of that edge.
    lifted = [(.03, .05), (.97, .05), (1, .5), (1.01, 1), (.75, .985), (.5, .975), (.25, .985), (-.005, 1), (0, .5)]
    out = Image.new("RGBA", turned.size, (*INK, 0))
    for s in (shadow(lifted, .026, .006, .026, .34), shadow(flat, .0055, .0015, .005, .30), shadow(flat, rim, 0, rim / 2, .4)): out = Image.alpha_composite(out, s)
    out = Image.alpha_composite(out, turned)
    l, t, r, b = turned.getchannel("A").point(lambda v: 255 if v > 127 else 0).getbbox(); k = round((r - l) * .1)
    out = out.crop((l - k, t - k, r + k, b + k))
    return out.resize((width, round(out.height * width / out.width)), Image.LANCZOS)
