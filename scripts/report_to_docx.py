"""
staj-defteri skill'inin ürettiği Markdown günlük raporunu, görselleri
gerçekten gömülü hâlde içeren bir .docx dosyasına çevirir.

Bu script, staj-defteri skill'inin SKILL.md'de tanımladığı sabit rapor
şablonunu (başlık, **Proje:**, ## bölümleri, madde işaretleri, ```kod```
blokları, ![]() görselleri, **Görsel N:** başlıkları) baz alır — genel
amaçlı bir Markdown->docx dönüştürücü değildir.

Kullanım:
    python report_to_docx.py --md "staj-defteri/2026-07-01.md" --out "staj-defteri/2026-07-01.docx"
"""
import argparse
import re
from pathlib import Path

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH


def add_code_paragraph(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
    return p


def add_image(doc, image_path, md_path_dir):
    path = (md_path_dir / image_path).resolve()
    if not path.exists():
        doc.add_paragraph(f"[Görsel bulunamadı: {image_path}]")
        return
    doc.add_picture(str(path), width=Inches(5.5))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


def convert(md_path: Path, out_path: Path):
    text = md_path.read_text(encoding="utf-8")
    lines = text.split("\n")
    md_dir = md_path.parent

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    in_code_block = False
    code_buffer = []

    i = 0
    while i < len(lines):
        line = lines[i]

        # Kod bloğu
        if line.strip().startswith("```"):
            if not in_code_block:
                in_code_block = True
                code_buffer = []
            else:
                in_code_block = False
                add_code_paragraph(doc, "\n".join(code_buffer))
            i += 1
            continue
        if in_code_block:
            code_buffer.append(line)
            i += 1
            continue

        stripped = line.strip()

        if stripped.startswith("# "):
            doc.add_heading(stripped[2:].strip(), level=1)
        elif stripped.startswith("## "):
            doc.add_heading(stripped[3:].strip(), level=2)
        elif stripped.startswith("### "):
            doc.add_heading(stripped[4:].strip(), level=3)
        elif stripped.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((.*?)\)", stripped)
            if m:
                add_image(doc, m.group(2), md_dir)
        elif stripped.startswith("- ") or stripped.startswith("* "):
            p = doc.add_paragraph(style="List Bullet")
            add_inline_runs(p, stripped[2:])
        elif stripped.startswith("**") and stripped.endswith("**") and stripped.count("**") == 2:
            p = doc.add_paragraph()
            run = p.add_run(stripped.strip("*"))
            run.bold = True
        elif stripped == "":
            pass
        else:
            p = doc.add_paragraph()
            add_inline_runs(p, stripped)

        i += 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    print(f"Kaydedildi: {out_path}")


BOLD_RE = re.compile(r"\*\*(.+?)\*\*")


def add_inline_runs(paragraph, text):
    """Satır içi **kalın** işaretlerini gerçek kalın metne çevirir."""
    pos = 0
    for m in BOLD_RE.finditer(text):
        if m.start() > pos:
            paragraph.add_run(text[pos:m.start()])
        run = paragraph.add_run(m.group(1))
        run.bold = True
        pos = m.end()
    if pos < len(text):
        paragraph.add_run(text[pos:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", required=True, help="Kaynak .md rapor dosyası")
    ap.add_argument("--out", required=True, help="Çıktı .docx yolu")
    args = ap.parse_args()
    convert(Path(args.md), Path(args.out))


if __name__ == "__main__":
    main()
