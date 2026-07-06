"""
Bir kaynak dosyadan belirli satır aralığını alıp, syntax-renkli bir
"kod kartı" PNG görseli olarak kaydeder. Ekran görüntüsü almak yerine
kodun kendisinden ürettiği için her zaman net ve doğrudur.

Kullanım:
    python code_to_image.py --file main.go --start 25 --end 34 --out kart.png
    python code_to_image.py --stdin --lang python --title "config.py" --out kart.png < snippet.py
"""
import argparse
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# --- Basit, bağımlılıksız renklendirme (Pygments yok) --------------------

KEYWORDS = {
    "go": r"\b(?:func|package|import|return|if|else|for|range|var|const|type|struct|interface|map|chan|go|defer|switch|case|default|break|continue|nil|true|false|err|error)\b",
    "python": r"\b(?:def|class|return|if|elif|else|for|while|import|from|as|try|except|finally|with|lambda|None|True|False|self|async|await|yield|raise)\b",
    "javascript": r"\b(?:function|const|let|var|return|if|else|for|while|import|from|export|default|class|new|async|await|try|catch|finally|null|undefined|true|false)\b",
    "typescript": r"\b(?:function|const|let|var|return|if|else|for|while|import|from|export|default|class|new|async|await|try|catch|finally|null|undefined|true|false|interface|type)\b",
    "sql": r"\b(?:SELECT|INSERT|UPDATE|DELETE|FROM|WHERE|JOIN|ON|CREATE|TABLE|INDEX|PRIMARY|KEY|REFERENCES|NOT|NULL|DEFAULT|VALUES|INTO|AND|OR|CHECK|UNIQUE)\b",
}

COLORS = {
    "bg": (30, 30, 34),
    "titlebar": (44, 44, 50),
    "text": (222, 222, 222),
    "keyword": (198, 120, 221),
    "string": (152, 195, 121),
    "comment": (110, 118, 129),
    "number": (209, 154, 102),
    "dot_red": (255, 95, 86),
    "dot_yellow": (255, 189, 46),
    "dot_green": (39, 201, 63),
    "lineno": (100, 100, 108),
}

STRING_RE = re.compile(r'(".*?"|\'.*?\'|`[^`]*`)')
COMMENT_RE = {
    "go": re.compile(r"//.*$"),
    "python": re.compile(r"#.*$"),
    "javascript": re.compile(r"//.*$"),
    "typescript": re.compile(r"//.*$"),
    "sql": re.compile(r"--.*$"),
}
NUMBER_RE = re.compile(r"\b\d+\b")


def tokenize_line(line: str, lang: str):
    """Satırı (metin, renk) parçalarına ayırır. Basit ve yeterince doğru."""
    tokens = []
    comment_re = COMMENT_RE.get(lang)
    comment_start = len(line)
    if comment_re:
        m = comment_re.search(line)
        if m:
            comment_start = m.start()

    code_part = line[:comment_start]
    comment_part = line[comment_start:]

    pos = 0
    for m in STRING_RE.finditer(code_part):
        if m.start() > pos:
            tokens.extend(_tokenize_plain(code_part[pos:m.start()], lang))
        tokens.append((m.group(), COLORS["string"]))
        pos = m.end()
    if pos < len(code_part):
        tokens.extend(_tokenize_plain(code_part[pos:], lang))

    if comment_part:
        tokens.append((comment_part, COLORS["comment"]))

    return tokens


def _tokenize_plain(text: str, lang: str):
    tokens = []
    keyword_re = KEYWORDS.get(lang)
    pattern = keyword_re if keyword_re else None
    if not pattern:
        return [(text, COLORS["text"])]

    combined = re.compile(f"({pattern})|({NUMBER_RE.pattern})")
    pos = 0
    for m in combined.finditer(text):
        if m.start() > pos:
            tokens.append((text[pos:m.start()], COLORS["text"]))
        if m.group(1):
            tokens.append((m.group(1), COLORS["keyword"]))
        else:
            tokens.append((m.group(2), COLORS["number"]))
        pos = m.end()
    if pos < len(text):
        tokens.append((text[pos:], COLORS["text"]))
    return tokens


# --- Görsel üretimi --------------------------------------------------------

def find_mono_font(size: int):
    candidates = [
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/cascadiacode.ttf",
        "C:/Windows/Fonts/CascadiaMono.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def render(lines, lang, title, out_path, start_line=1, font_size=18):
    font = find_mono_font(font_size)
    padding = 24
    titlebar_h = 44
    line_h = int(font_size * 1.55)

    lineno_width = font.getlength(str(start_line + len(lines))) + 20
    max_width = max((font.getlength(l) for l in lines), default=400)
    width = int(padding * 2 + lineno_width + max_width) + 20
    height = int(titlebar_h + padding * 2 + line_h * len(lines))

    img = Image.new("RGB", (width, height), COLORS["bg"])
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, width, titlebar_h], fill=COLORS["titlebar"])
    for i, color in enumerate([COLORS["dot_red"], COLORS["dot_yellow"], COLORS["dot_green"]]):
        draw.ellipse([18 + i * 22, titlebar_h // 2 - 6, 30 + i * 22, titlebar_h // 2 + 6], fill=color)
    if title:
        draw.text((100, titlebar_h // 2 - font_size // 2), title, font=font, fill=COLORS["text"])

    y = titlebar_h + padding
    for idx, line in enumerate(lines):
        lineno = str(start_line + idx)
        draw.text((padding, y), lineno.rjust(len(str(start_line + len(lines)))), font=font, fill=COLORS["lineno"])
        x = padding + lineno_width + 16
        for text, color in tokenize_line(line, lang):
            draw.text((x, y), text, font=font, fill=color)
            x += font.getlength(text)
        y += line_h

    img.save(out_path)
    print(f"Kaydedildi: {out_path}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", help="Kaynak dosya yolu")
    ap.add_argument("--start", type=int, help="Başlangıç satırı (1-indeksli)")
    ap.add_argument("--end", type=int, help="Bitiş satırı (dahil)")
    ap.add_argument("--stdin", action="store_true", help="Kodu stdin'den oku")
    ap.add_argument("--lang", default="", help="go, python, javascript, typescript, sql...")
    ap.add_argument("--title", default="", help="Başlık çubuğunda görünecek metin")
    ap.add_argument("--out", required=True, help="Çıktı PNG yolu")
    args = ap.parse_args()

    if args.stdin:
        code = sys.stdin.read().expandtabs(4)
        lines = code.rstrip("\n").split("\n")
        start_line = 1
        title = args.title
    elif args.file:
        path = Path(args.file)
        all_lines = path.read_text(encoding="utf-8").expandtabs(4).split("\n")
        start = args.start or 1
        end = args.end or len(all_lines)
        lines = all_lines[start - 1:end]
        start_line = start
        title = args.title or path.name
        if not args.lang:
            ext_map = {".go": "go", ".py": "python", ".js": "javascript", ".ts": "typescript", ".sql": "sql"}
            args.lang = ext_map.get(path.suffix, "")
    else:
        ap.error("--file ya da --stdin belirtilmeli")
        return

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    render(lines, args.lang, title, args.out, start_line=start_line)


if __name__ == "__main__":
    main()
