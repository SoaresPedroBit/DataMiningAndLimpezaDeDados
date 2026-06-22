"""
PM4 - Conversão do relatório Markdown para .docx.

Lê relatorio/RELATORIO_PM4.md e gera relatorio/RELATORIO_PM4.docx, tratando
títulos, parágrafos com negrito/itálico/código, tabelas, imagens, listas,
citações e regras horizontais. Não depende de pandoc.

Uso:
    python scripts/gerar_docx.py
"""

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

BASE_DIR = Path(__file__).resolve().parents[1]
MD = BASE_DIR / "relatorio" / "RELATORIO_PM4.md"
DOCX = BASE_DIR / "relatorio" / "RELATORIO_PM4.docx"
GRAF_W = 6.0  # largura das imagens em polegadas

VERDE = RGBColor(0x1F, 0x6F, 0x54)

# regex para spans inline: **negrito**, *itálico*, `código`
INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+?`)")
IMG = re.compile(r"!\[(?P<alt>.*?)\]\((?P<src>.*?)\)")
LINK = re.compile(r"\[(?P<txt>.*?)\]\((?P<url>.*?)\)")


def limpar_inline(texto: str) -> str:
    """Remove marcação de link mantendo o texto, para uso simples."""
    return LINK.sub(lambda m: m.group("txt"), texto)


def add_runs(paragraph, texto: str):
    """Adiciona runs com formatação inline (negrito/itálico/código)."""
    texto = limpar_inline(texto)
    for parte in INLINE.split(texto):
        if not parte:
            continue
        if parte.startswith("**") and parte.endswith("**"):
            run = paragraph.add_run(parte[2:-2])
            run.bold = True
        elif parte.startswith("*") and parte.endswith("*"):
            run = paragraph.add_run(parte[1:-1])
            run.italic = True
        elif parte.startswith("`") and parte.endswith("`"):
            run = paragraph.add_run(parte[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        else:
            paragraph.add_run(parte)


def parse_tabela(linhas, doc):
    """Recebe um bloco de linhas markdown de tabela e cria a tabela no doc."""
    linhas = [l for l in linhas if l.strip()]
    # remove linha separadora (|---|---|)
    corpo = [l for l in linhas if not re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", l)]
    celulas = [[c.strip() for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
               for l in corpo]
    n_col = max(len(r) for r in celulas)
    tabela = doc.add_table(rows=0, cols=n_col)
    tabela.style = "Light Grid Accent 1"
    tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, linha in enumerate(celulas):
        cells = tabela.add_row().cells
        for j in range(n_col):
            txt = linha[j] if j < len(linha) else ""
            par = cells[j].paragraphs[0]
            add_runs(par, txt)
            if i == 0:  # cabeçalho em negrito
                for run in par.runs:
                    run.bold = True


def main():
    texto = MD.read_text(encoding="utf-8")
    linhas = texto.splitlines()

    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)

    i = 0
    em_codigo = False
    buffer_codigo = []
    while i < len(linhas):
        linha = linhas[i]

        # blocos de código ```
        if linha.strip().startswith("```"):
            if em_codigo:
                par = doc.add_paragraph()
                run = par.add_run("\n".join(buffer_codigo))
                run.font.name = "Consolas"
                run.font.size = Pt(9.5)
                par.paragraph_format.left_indent = Inches(0.3)
                buffer_codigo = []
                em_codigo = False
            else:
                em_codigo = True
            i += 1
            continue
        if em_codigo:
            buffer_codigo.append(linha)
            i += 1
            continue

        strip = linha.strip()

        # imagem
        m = IMG.search(strip)
        if m:
            src = (BASE_DIR / "relatorio" / m.group("src")).resolve()
            if src.exists():
                doc.add_picture(str(src), width=Inches(GRAF_W))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                if m.group("alt"):
                    cap = doc.add_paragraph()
                    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    r = cap.add_run(m.group("alt"))
                    r.italic = True
                    r.font.size = Pt(9)
                    r.font.color.rgb = RGBColor(0x70, 0x70, 0x70)
            i += 1
            continue

        # regra horizontal
        if strip in ("---", "***", "___"):
            doc.add_paragraph().add_run().add_break()
            i += 1
            continue

        # títulos
        if strip.startswith("#"):
            nivel = len(strip) - len(strip.lstrip("#"))
            conteudo = strip[nivel:].strip()
            h = doc.add_heading(level=min(nivel, 4))
            add_runs(h, conteudo)
            if nivel == 1:
                for run in h.runs:
                    run.font.color.rgb = VERDE
            i += 1
            continue

        # citação
        if strip.startswith(">"):
            par = doc.add_paragraph(style="Intense Quote")
            add_runs(par, strip.lstrip(">").strip())
            i += 1
            continue

        # tabela
        if strip.startswith("|"):
            bloco = []
            while i < len(linhas) and linhas[i].strip().startswith("|"):
                bloco.append(linhas[i])
                i += 1
            parse_tabela(bloco, doc)
            continue

        # listas
        m_ul = re.match(r"^(\s*)[-*]\s+(.*)", linha)
        m_ol = re.match(r"^(\s*)\d+\.\s+(.*)", linha)
        if m_ul:
            par = doc.add_paragraph(style="List Bullet")
            add_runs(par, m_ul.group(2))
            i += 1
            continue
        if m_ol:
            par = doc.add_paragraph(style="List Number")
            add_runs(par, m_ol.group(2))
            i += 1
            continue

        # linha em branco
        if not strip:
            i += 1
            continue

        # parágrafo normal (junta linhas consecutivas)
        bloco = [linha]
        i += 1
        while i < len(linhas) and linhas[i].strip() and not re.match(
            r"^\s*(#|\||>|```|[-*]\s|\d+\.\s|!\[)", linhas[i]
        ) and linhas[i].strip() not in ("---", "***", "___"):
            bloco.append(linhas[i])
            i += 1
        par = doc.add_paragraph()
        add_runs(par, " ".join(l.strip() for l in bloco))

    doc.save(DOCX)
    print(f"Gerado: {DOCX}")


if __name__ == "__main__":
    main()
