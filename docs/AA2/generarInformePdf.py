#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera AA2_Pipeline_SistemaRestaurante.pdf a partir de contenido_informe.txt."""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib import colors
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer,
    Table, TableStyle, PageBreak, KeepTogether, Preformatted, HRFlowable
)
from reportlab.pdfgen import canvas as canvas_module
import re

PAGE_W, PAGE_H = A4
MARGEN = 2.54 * cm

CONTENIDO_FILE = "docs/AA2/contenido_informe.txt"
SALIDA_PDF = "AA2_Pipeline_SistemaRestaurante.pdf"

# -----------------------------------------------------------------------------
# Estilos
# -----------------------------------------------------------------------------
ESTILO_TITULO_PORTADA = ParagraphStyle(
    "tituloPortada",
    fontName="Helvetica-Bold",
    fontSize=24,
    leading=30,
    alignment=TA_JUSTIFY,
    spaceAfter=30,
)

ESTILO_SUBTITULO_PORTADA = ParagraphStyle(
    "subtituloPortada",
    fontName="Helvetica",
    fontSize=14,
    leading=20,
    alignment=TA_JUSTIFY,
    spaceAfter=6,
)

ESTILO_SECCION = ParagraphStyle(
    "seccion",
    fontName="Helvetica-Bold",
    fontSize=14,
    leading=18,
    spaceBefore=20,
    spaceAfter=10,
    textColor=colors.HexColor("#1f3a5f"),
)

ESTILO_CUERPO = ParagraphStyle(
    "cuerpo",
    fontName="Helvetica",
    fontSize=11,
    leading=16,
    alignment=TA_JUSTIFY,
    spaceAfter=10,
    firstLineIndent=0.5 * cm,
)

ESTILO_CODIGO = ParagraphStyle(
    "codigo",
    fontName="Courier",
    fontSize=8.5,
    leading=11,
    spaceBefore=6,
    spaceAfter=10,
    backColor=colors.HexColor("#f4f4f4"),
    borderPadding=6,
)

ESTILO_TABLA_CABECERA = ParagraphStyle(
    "tablaCabecera",
    fontName="Helvetica-Bold",
    fontSize=9,
    leading=11,
    textColor=colors.white,
    alignment=TA_JUSTIFY,
)

ESTILO_TABLA_CELDA = ParagraphStyle(
    "tablaCelda",
    fontName="Helvetica",
    fontSize=9,
    leading=11,
    alignment=TA_JUSTIFY,
)

ESTILO_EVIDENCIA = ParagraphStyle(
    "evidencia",
    fontName="Helvetica",
    fontSize=10,
    leading=13,
    alignment=TA_JUSTIFY,
    spaceAfter=6,
)


# -----------------------------------------------------------------------------
# Números de página y pie de página
# -----------------------------------------------------------------------------
class NumerosDePagina(canvas_module.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved = []

    def showPage(self):
        self._saved.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved)
        for estado in self._saved:
            self.__dict__.update(estado)
            self.dibujarPie(total)
            super().showPage()
        super().save()

    def dibujarPie(self, total):
        if self._pageNumber == 1:
            return
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.grey)
        self.drawRightString(
            PAGE_W - MARGEN, 1.2 * cm,
            f"Página {self._pageNumber} de {total}"
        )
        self.drawString(
            MARGEN, 1.2 * cm,
            "AA2 - Pipeline CI/CD simulado - SIGR"
        )


# -----------------------------------------------------------------------------
# Lectura y parseo del contenido
# -----------------------------------------------------------------------------
def leer_contenido():
    with open(CONTENIDO_FILE, "r", encoding="utf-8") as f:
        return f.read()


def parsear_bloques(texto):
    """Convierte el texto en una lista de bloques (seccion, parrafo, codigo, tabla)."""
    bloques = []
    lineas = texto.split("\n")
    seccion_actual = None
    parrafo_actual = []
    codigo_actual = []
    en_codigo = False

    def flush_parrafo():
        nonlocal parrafo_actual
        if parrafo_actual:
            bloques.append(("parrafo", " ".join(parrafo_actual)))
            parrafo_actual = []

    def flush_codigo():
        nonlocal codigo_actual, en_codigo
        if codigo_actual:
            bloques.append(("codigo", "\n".join(codigo_actual)))
            codigo_actual = []
            en_codigo = False

    for linea in lineas:
        if linea.strip() == "```":
            if not en_codigo:
                flush_parrafo()
                en_codigo = True
            else:
                flush_codigo()
            continue
        if en_codigo:
            codigo_actual.append(linea)
            continue

        if not linea.strip():
            flush_parrafo()
            continue

        # Detectar secciones (líneas que empiezan con número y punto)
        if re.match(r"^(INTRODUCCION|DESARROLLO|CONCLUSIONES)", linea.strip(), re.IGNORECASE):
            flush_parrafo()
            seccion_actual = linea.strip()
            bloques.append(("seccion", seccion_actual))
            continue

        # Subsecciones con todo en mayúsculas al inicio de línea
        if re.match(r"^[A-ZÁÉÍÓÚÑ ]{5,}$", linea.strip()) and len(linea.strip()) > 5:
            flush_parrafo()
            sub = linea.strip()
            bloques.append(("subseccion", sub))
            continue

        parrafo_actual.append(linea.strip())

    flush_parrafo()
    flush_codigo()
    return bloques


# -----------------------------------------------------------------------------
# Construcción del documento
# -----------------------------------------------------------------------------
def construir_documento(bloques):
    doc = BaseDocTemplate(
        SALIDA_PDF,
        pagesize=A4,
        leftMargin=MARGEN,
        rightMargin=MARGEN,
        topMargin=MARGEN,
        bottomMargin=MARGEN,
        title="AA2 - Pipeline CI/CD simulado - SIGR",
        author="Proyecto Integrador ABP",
    )

    frame = Frame(
        MARGEN, MARGEN, PAGE_W - 2 * MARGEN, PAGE_H - 2 * MARGEN, id="principal"
    )
    doc.addPageTemplates([PageTemplate(id="pagina", frames=[frame])])

    flujo = []

    # ---------- PORTADA ----------
    flujo.append(Spacer(1, 4 * cm))
    flujo.append(Paragraph("AA2 - ABP: Proyecto Integrador", ESTILO_TITULO_PORTADA))
    flujo.append(Paragraph("Construcción de un Pipeline para un Proyecto de Software", ESTILO_SUBTITULO_PORTADA))
    flujo.append(Spacer(1, 1.5 * cm))
    flujo.append(Paragraph("Sistema de Gestión de Pedidos y Reservas - Punto y Sazón (SIGR)", ESTILO_SUBTITULO_PORTADA))
    flujo.append(Spacer(1, 3 * cm))
    flujo.append(Paragraph("Informe del pipeline de integración y entrega continua simulado", ESTILO_SUBTITULO_PORTADA))
    flujo.append(Paragraph("Entregable: AA2_Pipeline_SistemaRestaurante.pdf", ESTILO_SUBTITULO_PORTADA))
    flujo.append(PageBreak())

    # ---------- CUERPO ----------
    for tipo, texto in bloques:
        if tipo == "seccion":
            flujo.append(Paragraph(texto, ESTILO_SECCION))
            flujo.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#1f3a5f"), spaceAfter=8))
        elif tipo == "subseccion":
            estilo_sub = ParagraphStyle(
                "sub",
                parent=ESTILO_SECCION,
                fontSize=12,
                spaceBefore=12,
                spaceAfter=6,
                textColor=colors.HexColor("#2c5282"),
            )
            flujo.append(Paragraph(texto, estilo_sub))
        elif tipo == "parrafo":
            flujo.append(Paragraph(texto, ESTILO_CUERPO))
        elif tipo == "codigo":
            flujo.append(Preformatted(texto, ESTILO_CODIGO))

    doc.build(flujo, canvasmaker=NumerosDePagina)


# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    texto = leer_contenido()
    bloques = parsear_bloques(texto)
    construir_documento(bloques)
    print(f"PDF generado: {SALIDA_PDF}")
