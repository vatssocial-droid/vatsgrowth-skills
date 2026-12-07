"""Free Google Fonts used by the Vatsgrowth Social Media Design Planning Kit.

Vatsgrowth Skills by Vaibhav Vats - CC BY 4.0

Fonts are downloaded once from the public google/fonts GitHub repo into a local
cache. If the network is blocked, a local fallback font is used and the
script says so, so the user knows the preview is not in the final typeface.

Usage from other scripts:
    from fonts import get_font
    f = get_font("Playfair Display", 96, weight="Bold")
"""
import os
import sys
import urllib.request

RAW = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
CACHE = os.environ.get("VG_FONT_CACHE", os.path.expanduser("~/.cache/vatsgrowth-fonts"))

# name -> (file path in google/fonts/ofl, is_variable, character)
FONTS = {
    # Serif
    "Playfair Display": ("playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf", True, "high-contrast elegant serif"),
    "Playfair Display Italic": ("playfairdisplay/PlayfairDisplay-Italic%5Bwght%5D.ttf", True, "elegant italic"),
    "DM Serif Display": ("dmserifdisplay/DMSerifDisplay-Regular.ttf", False, "warm display serif"),
    "Fraunces": ("fraunces/Fraunces%5BSOFT,WONK,opsz,wght%5D.ttf", True, "soft retro serif"),
    "Cormorant Garamond": ("cormorantgaramond/CormorantGaramond%5Bwght%5D.ttf", True, "refined luxury serif"),
    "Cormorant Garamond Italic": ("cormorantgaramond/CormorantGaramond-Italic%5Bwght%5D.ttf", True, "luxury italic"),
    "Lora": ("lora/Lora%5Bwght%5D.ttf", True, "readable book serif"),
    "Instrument Serif": ("instrumentserif/InstrumentSerif-Regular.ttf", False, "editorial serif"),
    "Instrument Serif Italic": ("instrumentserif/InstrumentSerif-Italic.ttf", False, "editorial italic"),
    # Sans
    "Inter": ("inter/Inter%5Bopsz,wght%5D.ttf", True, "neutral modern sans"),
    "DM Sans": ("dmsans/DMSans%5Bopsz,wght%5D.ttf", True, "soft geometric sans"),
    "Manrope": ("manrope/Manrope%5Bwght%5D.ttf", True, "clean tech sans"),
    "Montserrat": ("montserrat/Montserrat%5Bwght%5D.ttf", True, "geometric sans, wide"),
    "Poppins": ("poppins/Poppins-Regular.ttf", False, "round geometric sans"),
    "Poppins Bold": ("poppins/Poppins-Bold.ttf", False, "round geometric sans, bold"),
    "Poppins ExtraBold": ("poppins/Poppins-ExtraBold.ttf", False, "round geometric sans, heavy"),
    "Nunito": ("nunito/Nunito%5Bwght%5D.ttf", True, "rounded friendly sans"),
    "Rubik": ("rubik/Rubik%5Bwght%5D.ttf", True, "rounded sturdy sans"),
    "Space Grotesk": ("spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf", True, "techy grotesk"),
    "Bricolage Grotesque": ("bricolagegrotesque/BricolageGrotesque%5Bopsz,wdth,wght%5D.ttf", True, "quirky modern grotesk"),
    "Syne": ("syne/Syne%5Bwght%5D.ttf", True, "arty wide display sans"),
    "Unbounded": ("unbounded/Unbounded%5Bwght%5D.ttf", True, "wide bold display"),
    "Fredoka": ("fredoka/Fredoka%5Bwdth,wght%5D.ttf", True, "bubbly rounded display"),
    "Baloo 2": ("baloo2/Baloo2%5Bwght%5D.ttf", True, "chunky playful, Devanagari support"),
    # Condensed / poster
    "Anton": ("anton/Anton-Regular.ttf", False, "tall condensed poster"),
    "Bebas Neue": ("bebasneue/BebasNeue-Regular.ttf", False, "condensed caps"),
    "Oswald": ("oswald/Oswald%5Bwght%5D.ttf", True, "condensed sans"),
    "Archivo Black": ("archivoblack/ArchivoBlack-Regular.ttf", False, "heavy grotesk"),
    # Mono / hand
    "Space Mono": ("spacemono/SpaceMono-Regular.ttf", False, "typewriter mono"),
    "Caveat": ("caveat/Caveat%5Bwght%5D.ttf", True, "handwriting"),
    "Great Vibes": ("greatvibes/GreatVibes-Regular.ttf", False, "formal script"),
    # Hindi / Devanagari
    "Mukta": ("mukta/Mukta-Regular.ttf", False, "Hindi + Latin sans"),
    "Mukta Bold": ("mukta/Mukta-Bold.ttf", False, "Hindi + Latin sans, bold"),
    "Hind Bold": ("hind/Hind-Bold.ttf", False, "Hindi + Latin sans, bold"),
}

FALLBACKS = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]

_warned = set()


def font_path(name):
    """Return a local path for the font, downloading it if needed. None if unavailable."""
    if name not in FONTS:
        raise KeyError(f"Unknown font '{name}'. Choose from: {', '.join(sorted(FONTS))}")
    rel = FONTS[name][0]
    os.makedirs(CACHE, exist_ok=True)
    local = os.path.join(CACHE, rel.replace("/", "__").replace("%5B", "[").replace("%5D", "]"))
    if os.path.exists(local) and os.path.getsize(local) > 1000:
        return local
    try:
        urllib.request.urlretrieve(RAW + rel, local)
        if os.path.getsize(local) > 1000:
            return local
    except Exception:
        pass
    return None


def get_font(name, size, weight=None):
    """PIL ImageFont for a kit font. weight: e.g. 'Bold', 'Black', 'Light' for variable fonts."""
    from PIL import ImageFont
    path = font_path(name)
    if path is None:
        if name not in _warned:
            print(f"[fonts] Could not download '{name}' — using a fallback font for this preview.", file=sys.stderr)
            _warned.add(name)
        for fb in FALLBACKS:
            if os.path.exists(fb):
                return ImageFont.truetype(fb, size)
        return ImageFont.load_default()
    f = ImageFont.truetype(path, size)
    if weight and FONTS[name][1]:
        try:
            f.set_variation_by_name(weight)
        except Exception:
            try:
                names = [n.decode() if isinstance(n, bytes) else n for n in f.get_variation_names()]
                match = [n for n in names if weight.lower() in n.lower()]
                if match:
                    f.set_variation_by_name(match[0])
            except Exception:
                pass
    return f


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--list":
        for k, v in FONTS.items():
            print(f"{k:28s} {v[2]}")
    else:
        ok = [n for n in FONTS if font_path(n)]
        print(f"{len(ok)}/{len(FONTS)} fonts available in {CACHE}")
