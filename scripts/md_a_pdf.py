"""Convertir markdown a PDF con fpdf2 + markdown.

Renderizador propio basado en html.parser: maneja headings, párrafos con
formato inline (bold/italic/code/links), listas (anidadas), tablas y bloques
de código. Usa DejaVuSans de matplotlib para soporte Unicode completo.

Uso: python scripts/md_a_pdf.py <entrada.md> <salida.pdf>
"""
from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path

import markdown as md_lib
from fpdf import FPDF

# Estilos tipográficos por nivel de heading.
HEADING_SIZES = {1: 20, 2: 16, 3: 13, 4: 12, 5: 11, 6: 10}
HEADING_BOLD = {1: "B", 2: "B", 3: "B", 4: "B", 5: "B", 6: "B"}


def fonts_dejavu() -> dict[str, str]:
    """Locate DejaVuSans (normal, bold, italic, bold-italic, mono)."""
    try:
        import matplotlib
        src = Path(matplotlib.__file__).parent / "mpl-data" / "fonts" / "ttf"
        return {
            "": str(src / "DejaVuSans.ttf"),
            "B": str(src / "DejaVuSans-Bold.ttf"),
            "I": str(src / "DejaVuSans-Oblique.ttf"),
            "BI": str(src / "DejaVuSans-BoldOblique.ttf"),
            "mono": str(src / "DejaVuSansMono.ttf"),
            "monoB": str(src / "DejaVuSansMono-Bold.ttf"),
        }
    except ImportError:
        base = Path("/usr/share/fonts/truetype/dejavu")
        return {
            "": str(base / "DejaVuSans.ttf"),
            "B": str(base / "DejaVuSans-Bold.ttf"),
            "I": str(base / "DejaVuSans-Oblique.ttf"),
            "BI": str(base / "DejaVuSans-BoldOblique.ttf"),
            "mono": str(base / "DejaVuSansMono.ttf"),
            "monoB": str(base / "DejaVuSansMono-Bold.ttf"),
        }


class PDFRenderer(HTMLParser):
    """Renderizar HTML a un objeto FPDF manteniendo formato inline."""

    def __init__(self, pdf: FPDF):
        super().__init__()
        self.pdf = pdf
        self.font_style = ""
        self.font_family = "DejaVu"
        self.font_size = 10
        self.line_h = 6.0
        self.in_pre = False
        self.pre_buffer: list[str] = []
        # Estado de lista
        self.in_li = False
        self.list_depth = 0
        # Estado de tabla
        self.in_table = False
        self.in_tr = False
        self.in_td = False
        self.table_rows: list[list[list[tuple[str, str]]]] = []
        self.current_row: list[list[tuple[str, str]]] = []
        self.current_cell: list[tuple[str, str]] = []
        # Estado de heading
        self.heading_level = 0
        self.heading_buffer: list[str] = []
        self._heading_open = False

    # --- helpers de estilo ---
    def _style_from(self, tag: str) -> str:
        style = self.font_style
        if tag in ("b", "strong"):
            style = (style + "B") if "B" not in style else style
        elif tag in ("i", "em"):
            style = (style + "I") if "I" not in style else style
        return style

    def _write_inline(self, text: str) -> None:
        """Escribir texto inline con wrapping manual, sin saltar línea.

        Usa write() para que el texto fluya en la misma línea; solo salta
        cuando la palabra no cabe en el ancho disponible.
        """
        if self.in_pre or not text:
            if self.in_pre:
                self.pre_buffer.append(text)
            return
        text = text.replace("\n", " ")
        self.pdf.set_font(self.font_family, self.font_style, self.font_size)
        words = text.split(" ")
        for index, word in enumerate(words):
            if word == "":
                continue
            space = " " if index < len(words) - 1 else ""
            width = self.pdf.get_string_width(word + space)
            max_x = self.pdf.w - self.pdf.r_margin
            if self.pdf.get_x() + width > max_x and self.pdf.get_x() > self.pdf.l_margin:
                self.pdf.ln(self.line_h)
            self.pdf.write(self.line_h, word + space)

    # --- manejadores de tags ---
    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._close_block()
            self.heading_level = int(tag[1])
            self.pdf.ln(3)
            self.heading_buffer = []
            self._heading_open = True
            self.font_style = ""
        elif tag in ("b", "strong"):
            self.font_style = self._style_from(tag)
        elif tag in ("i", "em"):
            self.font_style = self._style_from(tag)
        elif tag == "code":
            if not self.in_pre:
                self.font_family = "DejaVuMono"
        elif tag == "pre":
            self._close_block()
            self.in_pre = True
            self.pre_buffer = []
        elif tag == "a":
            pass  # el texto se escribe; omitimos la URL en PDF
        elif tag in ("ul", "ol"):
            self.list_depth += 1
        elif tag == "li":
            if self.in_li:
                self._close_li()
            indent = "    " * (self.list_depth - 1)
            self.pdf.set_font("DejaVu", "", self.font_size)
            self.pdf.write(self.line_h, indent + "• ")
            self.in_li = True
        elif tag == "p":
            self._close_block()
        elif tag == "table":
            self._close_block()
            self.in_table = True
            self.table_rows = []
        elif tag == "tr":
            self.in_tr = True
            self.current_row = []
        elif tag in ("td", "th"):
            self.in_td = True
            self.current_cell = []
        elif tag == "br":
            if not self.in_pre:
                self.pdf.ln(self.line_h)

    def handle_endtag(self, tag: str) -> None:
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._flush_heading()
            self.heading_level = 0
            self._heading_open = False
        elif tag in ("b", "strong"):
            self.font_style = self.font_style.replace("B", "")
        elif tag in ("i", "em"):
            self.font_style = self.font_style.replace("I", "")
        elif tag == "code":
            if not self.in_pre:
                self.font_family = "DejaVu"
        elif tag == "pre":
            self._flush_pre()
            self.in_pre = False
        elif tag in ("ul", "ol"):
            if self.list_depth > 0:
                self.list_depth -= 1
            if self.in_li:
                self._close_li()
        elif tag == "li":
            self._close_li()
        elif tag == "p":
            self.pdf.ln(self.line_h)
        elif tag == "table":
            self._flush_table()
        elif tag == "tr":
            if self.in_td and self.current_cell:
                self.current_row.append(self.current_cell)
            self.in_tr = False
        elif tag in ("td", "th"):
            if self.current_cell:
                self.current_row.append(self.current_cell)
            self.in_td = False

    def handle_data(self, data: str) -> None:
        if self._heading_open:
            self.heading_buffer.append(data)
        elif self.in_pre:
            self.pre_buffer.append(data)
        elif self.in_table and self.in_td:
            self.current_cell.append((data, self.font_style))
        else:
            self._write_inline(data)

    # --- flush de bloques ---
    def _close_block(self) -> None:
        """Saltar una línea al cambiar de bloque (párrafo, heading, lista)."""
        if self.in_li:
            self._close_li()
        if self.pdf.get_y() > 0 and not self.in_table and not self.in_pre:
            # Evitar saltos excesivos cuando no hay contenido escrito.
            pass

    def _flush_heading(self) -> None:
        text = "".join(self.heading_buffer).strip()
        if not text:
            self.pdf.ln(2)
            return
        level = self.heading_level
        size = HEADING_SIZES[level]
        self.pdf.set_font("DejaVu", HEADING_BOLD[level], size)
        self.pdf.multi_cell(0, size * 0.6, text, new_x="LMARGIN", new_y="NEXT")
        self.pdf.ln(1.5)
        self.pdf.set_font("DejaVu", "", 10)

    def _close_li(self) -> None:
        if self.in_li:
            self.pdf.ln(self.line_h * 0.4)
            self.in_li = False

    def _flush_pre(self) -> None:
        text = "".join(self.pre_buffer)
        if not text:
            return
        self.pdf.set_font("DejaVuMono", "", 8.5)
        self.pdf.set_fill_color(245, 245, 245)
        for line in text.split("\n"):
            self.pdf.multi_cell(0, 5, line if line else " ", fill=True,
                                new_x="LMARGIN", new_y="NEXT")
        self.pdf.set_font("DejaVu", "", 10)
        self.pdf.ln(2)

    def _flush_table(self) -> None:
        if not self.table_rows:
            self.in_table = False
            return
        ncols = max(len(row) for row in self.table_rows)
        self.table_rows = [row + [[] for _ in range(ncols - len(row))]
                           for row in self.table_rows]
        page_w = self.pdf.w - self.pdf.l_margin - self.pdf.r_margin
        col_w = page_w / ncols
        for ridx, row in enumerate(self.table_rows):
            is_header = ridx == 0
            self.pdf.set_font("DejaVu", "B" if is_header else "", 8)
            for cell in row:
                text = " ".join(part for part, _ in cell).strip() or "—"
                self.pdf.set_font("DejaVu", "B" if is_header else "", 8)
                self.pdf.cell(col_w, 6, text[:50], border=1,
                              fill=is_header, new_x="RIGHT", new_y="TOP")
            self.pdf.ln(6)
        self.pdf.ln(2)
        self.in_table = False
        self.table_rows = []

    def flush(self) -> None:
        self._close_li()
        self._flush_table()


def render(html: str, pdf: FPDF) -> None:
    """Renderizar HTML en un PDF con el renderizador propio."""
    renderer = PDFRenderer(pdf)
    renderer.feed(html)
    renderer.flush()


def main(src: Path, dst: Path) -> None:
    text = src.read_text(encoding="utf-8")
    html = md_lib.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists"],
        output_format="html5",
    )
    fonts = fonts_dejavu()

    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.set_margins(15, 15, 15)
    pdf.add_font("DejaVu", "", fonts[""], uni=True)
    pdf.add_font("DejaVu", "B", fonts["B"], uni=True)
    pdf.add_font("DejaVu", "I", fonts["I"], uni=True)
    pdf.add_font("DejaVu", "BI", fonts["BI"], uni=True)
    pdf.add_font("DejaVuMono", "", fonts["mono"], uni=True)
    pdf.add_font("DejaVuMono", "B", fonts["monoB"], uni=True)
    pdf.add_font("DejaVuMono", "I", fonts["mono"], uni=True)
    pdf.add_font("DejaVuMono", "BI", fonts["monoB"], uni=True)

    pdf.add_page()
    pdf.set_font("DejaVu", "", 10)
    render(html, pdf)
    dst.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(dst))
    print(f"PDF escrito: {dst} ({dst.stat().st_size} bytes)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Uso: python scripts/md_a_pdf.py <entrada.md> <salida.pdf>")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
