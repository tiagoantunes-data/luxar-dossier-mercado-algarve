"""
LUXAR — Dossier de Mercado PDF v1 | Algarve
Gera PDF profissional pronto para portfólio, LinkedIn e GitHub.

Uso:
    python scripts/03_dossier_pdf_algarve.py

Alterações face ao script do Porto (03_dossier_pdf_porto.py):
    - GRAFICOS_DIR: outputs/graficos_porto → outputs/graficos_algarve
    - OUTPUT_PDF: LUXAR_Dossier_Mercado_Algarve_v1.pdf
    - Footer: "Algarve" em vez de "Área Metropolitana do Porto"
    - build_cover(): textos actualizados para Algarve
    - build_intro(): KPIs e descrição com dados reais do Algarve
    - build_section_01(): tabela com 16 municípios (Alcoutim e Monchique sem preço — dado confidencial)
    - build_section_01() a 07(): todos os insights com dados verificados da fonte
    - build_metodologia(): referência à NUTS 150 e aos 16 municípios correctos

Dados de referência (validados 2026-05-31, fonte INE EPH Q4 2025):
    Sub-região 150: 1.658 €/m² (Q1 2019) → 3.295 €/m² (Q4 2025) = +98,7%
    YoY Q4 2025: +15,6% (sub-região 150)
    Spread Q4 2025: Lagos 3.969 € — São Brás de Alportel 2.584 € = 1.385 €/m²
    Transações 2025: 12.245 | Pico anual: 2022 (14.308) | Pico trimestral: Q4 2021 (4.032)
    Alcoutim e Monchique: dado confidencial (NaN) em Q4 2025
    São Brás de Alportel: +89,9% YoY — efeito de amostra (68 transações), necessita confirmação
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# ─── Configuração ─────────────────────────────────────────────────────────────

BASE_DIR = Path(__file__).parent.parent
GRAFICOS_DIR = BASE_DIR / "outputs/graficos_algarve"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

OUTPUT_PDF = OUTPUT_DIR / "LUXAR_Dossier_Mercado_Algarve_v1.pdf"

W, H = A4  # 595 x 842 pt

# ─── Paleta ───────────────────────────────────────────────────────────────────

NAVY    = colors.HexColor("#1A3E5C")
BLUE    = colors.HexColor("#1A4F7A")
GOLD    = colors.HexColor("#C68B3A")
LIGHT   = colors.HexColor("#F7F9FC")
WHITE   = colors.white
GREY    = colors.HexColor("#6B7280")
LGREY   = colors.HexColor("#E5E9EF")
BLACK   = colors.HexColor("#111827")

# ─── Estilos ──────────────────────────────────────────────────────────────────

def build_styles():
    styles = {}
    styles["cover_brand"] = ParagraphStyle(
        "cover_brand", fontName="Helvetica-Bold", fontSize=11,
        textColor=GOLD, alignment=TA_LEFT, spaceAfter=2,
    )
    styles["cover_title"] = ParagraphStyle(
        "cover_title", fontName="Helvetica-Bold", fontSize=28,
        textColor=WHITE, alignment=TA_LEFT, leading=34, spaceAfter=8,
    )
    styles["cover_subtitle"] = ParagraphStyle(
        "cover_subtitle", fontName="Helvetica", fontSize=14,
        textColor=colors.HexColor("#B0C4D8"), alignment=TA_LEFT, spaceAfter=4,
    )
    styles["cover_meta"] = ParagraphStyle(
        "cover_meta", fontName="Helvetica", fontSize=9,
        textColor=colors.HexColor("#8AA5BE"), alignment=TA_LEFT,
    )
    styles["cover_disclaimer"] = ParagraphStyle(
        "cover_disclaimer", fontName="Helvetica", fontSize=7.5,
        textColor=colors.HexColor("#5A7A96"), alignment=TA_LEFT,
    )
    styles["section_label"] = ParagraphStyle(
        "section_label", fontName="Helvetica-Bold", fontSize=7.5,
        textColor=GOLD, alignment=TA_LEFT, spaceBefore=0, spaceAfter=4, leading=10,
    )
    styles["section_title"] = ParagraphStyle(
        "section_title", fontName="Helvetica-Bold", fontSize=17,
        textColor=NAVY, alignment=TA_LEFT, spaceBefore=4, spaceAfter=6, leading=21,
    )
    styles["body"] = ParagraphStyle(
        "body", fontName="Helvetica", fontSize=9.5,
        textColor=BLACK, alignment=TA_LEFT, leading=15, spaceAfter=8,
    )
    styles["body_small"] = ParagraphStyle(
        "body_small", fontName="Helvetica", fontSize=8.5,
        textColor=GREY, alignment=TA_LEFT, leading=13, spaceAfter=6,
    )
    styles["insight_label"] = ParagraphStyle(
        "insight_label", fontName="Helvetica-Bold", fontSize=7,
        textColor=GOLD, alignment=TA_LEFT, spaceAfter=2,
    )
    styles["insight_text"] = ParagraphStyle(
        "insight_text", fontName="Helvetica", fontSize=8.5,
        textColor=NAVY, alignment=TA_LEFT, leading=13,
    )
    styles["footer_text"] = ParagraphStyle(
        "footer_text", fontName="Helvetica", fontSize=7,
        textColor=GREY, alignment=TA_LEFT,
    )
    styles["footer_right"] = ParagraphStyle(
        "footer_right", fontName="Helvetica", fontSize=7,
        textColor=GREY, alignment=TA_RIGHT,
    )
    styles["toc_number"] = ParagraphStyle(
        "toc_number", fontName="Helvetica-Bold", fontSize=9,
        textColor=GOLD, alignment=TA_LEFT,
    )
    styles["toc_title"] = ParagraphStyle(
        "toc_title", fontName="Helvetica", fontSize=9,
        textColor=NAVY, alignment=TA_LEFT,
    )
    styles["stat_value"] = ParagraphStyle(
        "stat_value", fontName="Helvetica-Bold", fontSize=22,
        textColor=NAVY, alignment=TA_CENTER, leading=26,
    )
    styles["stat_label"] = ParagraphStyle(
        "stat_label", fontName="Helvetica", fontSize=7.5,
        textColor=GREY, alignment=TA_CENTER, leading=11,
    )
    styles["stat_delta"] = ParagraphStyle(
        "stat_delta", fontName="Helvetica-Bold", fontSize=9,
        textColor=colors.HexColor("#27AE60"), alignment=TA_CENTER,
    )
    return styles

S = build_styles()

# ─── Page templates ───────────────────────────────────────────────────────────

class LuxarDoc(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        self.page_num = 0

    def handle_pageBegin(self):
        self.page_num += 1
        super().handle_pageBegin()


def cover_background(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, W, H, fill=1, stroke=0)
    canvas.setFillColor(GOLD)
    canvas.rect(0, 0, 5, H, fill=1, stroke=0)
    canvas.setFillColor(colors.HexColor("#163354"))
    canvas.rect(W * 0.55, H * 0.55, W * 0.45, H * 0.45, fill=1, stroke=0)
    canvas.setStrokeColor(GOLD)
    canvas.setLineWidth(0.5)
    canvas.line(40, H * 0.28, W - 40, H * 0.28)
    canvas.restoreState()


def content_background(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, 4, H, fill=1, stroke=0)
    canvas.setFillColor(LIGHT)
    canvas.rect(0, H - 28, W, 28, fill=1, stroke=0)
    canvas.setFont("Helvetica-Bold", 7.5)
    canvas.setFillColor(NAVY)
    canvas.drawString(20, H - 18, "LUXAR")
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(GREY)
    canvas.drawString(56, H - 18, "Inteligência de Mercado Imobiliário")
    canvas.setStrokeColor(LGREY)
    canvas.setLineWidth(0.5)
    canvas.line(0, H - 28, W, H - 28)
    canvas.setFillColor(LIGHT)
    canvas.rect(0, 0, W, 22, fill=1, stroke=0)
    canvas.setStrokeColor(LGREY)
    canvas.line(0, 22, W, 22)
    canvas.setFont("Helvetica", 6.5)
    canvas.setFillColor(GREY)
    canvas.drawString(20, 8, "Dossier de Mercado — Algarve | v1 | Mai 2026")
    canvas.drawRightString(W - 20, 8, f"Página {doc.page}")
    canvas.restoreState()


def build_page_templates(doc):
    cover_frame = Frame(
        40, 60, W - 80, H - 120,
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
        id="cover",
    )
    content_frame = Frame(
        30, 32, W - 50, H - 70,
        leftPadding=0, rightPadding=0, topPadding=8, bottomPadding=0,
        id="content",
    )
    cover_tpl = PageTemplate(id="Cover", frames=[cover_frame], onPage=cover_background)
    content_tpl = PageTemplate(id="Content", frames=[content_frame], onPage=content_background)
    doc.addPageTemplates([cover_tpl, content_tpl])


# ─── Componentes ──────────────────────────────────────────────────────────────

def hrule(width=W - 80, color=LGREY, thickness=0.5):
    data = [[""]]
    t = Table(data, colWidths=[width])
    t.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), thickness, color),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    return t


def insight_box(text: str, width=W - 80):
    inner = Paragraph(text, S["insight_text"])
    label = Paragraph("▲ INSIGHT PRINCIPAL", S["insight_label"])
    data = [[label], [inner]]
    t = Table(data, colWidths=[width - 24])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#FFFBF0")),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (0, 0), 10),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 10),
        ("TOPPADDING", (0, 1), (-1, -1), 4),
        ("LINEBEFORE", (0, 0), (0, -1), 3, GOLD),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#F0E0C0")),
    ]))
    return t


def stat_card(value: str, label: str, delta: str = "", bg=LIGHT):
    content = [
        [Paragraph(value, S["stat_value"])],
        [Paragraph(label, S["stat_label"])],
    ]
    if delta:
        content.append([Paragraph(delta, S["stat_delta"])])
    t = Table(content, colWidths=[120])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("BOX", (0, 0), (-1, -1), 0.5, LGREY),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return t


def kpi_row(cards: list, total_width=W - 80):
    n = len(cards)
    col_w = total_width / n
    data = [cards]
    t = Table(data, colWidths=[col_w] * n)
    t.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def chart_image(filename: str, max_width=W - 80, max_height=None):
    path = GRAFICOS_DIR / filename
    if not path.exists():
        return Paragraph(f"[Gráfico não encontrado: {filename}]", S["body_small"])
    img = Image(str(path))
    iw, ih = img.imageWidth, img.imageHeight
    scale = min(max_width / iw, (max_height or 999) / ih)
    img.drawWidth = iw * scale
    img.drawHeight = ih * scale
    return img


def section_header(number: str, title: str):
    return [
        Paragraph(f"SECÇÃO {number}", S["section_label"]),
        Paragraph(title, S["section_title"]),
        hrule(color=NAVY, thickness=1),
        Spacer(1, 8),
    ]


# ─── Conteúdo ─────────────────────────────────────────────────────────────────

def build_cover():
    story = []
    story.append(Spacer(1, H * 0.08))
    story.append(Paragraph("LUXAR", S["cover_brand"]))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Dossier de Mercado<br/>Imobiliário",
        S["cover_title"],
    ))
    story.append(Paragraph(
        "Algarve — 2019 a 2025",
        S["cover_subtitle"],
    ))
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "Análise trimestral de preços, volume de transações<br/>"
        "e dinâmicas de mercado por município",
        S["cover_meta"],
    ))
    story.append(Spacer(1, H * 0.18))
    story.append(hrule(color=colors.HexColor("#2A5A82"), thickness=0.5))
    story.append(Spacer(1, 12))

    meta_data = [
        ["Versão", "Edição", "Período de dados", "Produzido por"],
        ["v1.0", "Mai 2026", "Q1 2019 — Q4 2025", "LUXAR | luxar.pt"],
    ]
    meta_table = Table(meta_data, colWidths=[80, 80, 140, 130])
    meta_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, 0), 7),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#5A7A96")),
        ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 1), (-1, 1), 8.5),
        ("TEXTCOLOR", (0, 1), (-1, 1), WHITE),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 20))
    story.append(Paragraph(
        "Fonte de dados: INE — Estatísticas de Preços da Habitação ao Nível Local (EPH)  |  "
        "Dados de acesso público. Análise e tratamento LUXAR.",
        S["cover_disclaimer"],
    ))
    return story


def build_intro():
    story = []
    story.append(NextPageTemplate("Content"))
    story.append(PageBreak())
    story += section_header("—", "Índice")

    toc_items = [
        ("01", "Contexto e Território"),
        ("02", "Preços: Evolução da Sub-Região"),
        ("03", "Preços por Município — Série Histórica"),
        ("04", "Ranking de Preços — Q4 2025"),
        ("05", "Volume de Transações"),
        ("06", "Variação Homóloga — Heatmap"),
        ("07", "Distribuição de Preços em 2025"),
        ("08", "Metodologia e Fontes"),
    ]
    for num, title in toc_items:
        row = Table(
            [[Paragraph(num, S["toc_number"]), Paragraph(title, S["toc_title"])]],
            colWidths=[30, W - 120],
        )
        row.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 0),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LINEBELOW", (0, 0), (-1, -1), 0.3, LGREY),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        story.append(row)

    story.append(Spacer(1, 20))
    story.append(hrule(color=LGREY))
    story.append(Spacer(1, 16))

    story.append(Paragraph("SOBRE ESTE DOSSIER", S["section_label"]))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Este relatório analisa a evolução do mercado residencial no Algarve "
        "(NUTS III — código 150) entre o 1.º trimestre de 2019 e o 4.º trimestre de 2025. "
        "Cobre dezasseis municípios: Albufeira, Alcoutim, Aljezur, Castro Marim, Faro, "
        "Lagoa, Lagos, Loulé, Monchique, Olhão, Portimão, São Brás de Alportel, "
        "Silves, Tavira, Vila do Bispo e Vila Real de Santo António.",
        S["body"],
    ))
    story.append(Paragraph(
        "A análise foca-se em três dimensões: evolução de preços medianos por m², "
        "volume de transações e variação homóloga — permitindo contextualizar cada "
        "município no conjunto da região e identificar tendências estruturais. "
        "Alcoutim e Monchique apresentam dado confidencial (não publicado pelo INE) "
        "no preço mediano de Q4 2025.",
        S["body"],
    ))
    story.append(Spacer(1, 10))

    # KPIs com dados reais do Algarve (validados na fonte INE EPH Q4 2025)
    cards = [
        stat_card("16", "Municípios\nanalisados"),
        stat_card("28", "Trimestres\nde dados"),
        stat_card("3.295 €", "Preço mediano/m²\nQ4 2025 (sub-região)", "▲ +15,6% YoY"),
        stat_card("~12.245", "Transações/ano\n(2025)"),
    ]
    story.append(kpi_row(cards))

    return story


def build_section_01():
    """Contexto e território."""
    story = [PageBreak()]
    story += section_header("01", "Contexto e Território")

    story.append(Paragraph(
        "O Algarve (NUTS III — código 150) é a região mais meridional de Portugal "
        "Continental e um dos mercados residenciais mais internacionalizados da Europa. "
        "Reunindo dezasseis municípios, a região combina um forte mercado de turismo "
        "residencial premium — liderado por Lagos, Loulé e Albufeira — com municípios "
        "do interior de menor dimensão e menor liquidez, como Alcoutim e Monchique. "
        "Esta dualidade estrutural torna o Algarve um mercado único no contexto nacional.",
        S["body"],
    ))
    story.append(Paragraph(
        "Em Q4 2025, o preço mediano da sub-região atingiu 3.295 €/m², com Lagos a "
        "liderar com 3.969 €/m² e Loulé em segundo com 3.869 €/m². O spread entre "
        "o município mais caro (Lagos, 3.969 €) e o mais acessível com dados "
        "disponíveis (São Brás de Alportel, 2.584 €) é de 1.385 €/m². "
        "Alcoutim e Monchique não dispõem de dado publicado em Q4 2025 "
        "(marcados como confidenciais pelo INE).",
        S["body"],
    ))

    story.append(Spacer(1, 10))
    story.append(Paragraph("MUNICÍPIOS INCLUÍDOS", S["section_label"]))
    story.append(Spacer(1, 6))

    # Tabela com dados reais Q4 2025 (validados na fonte INE EPH)
    mun_data = [
        ["Município", "Cód. INE", "Preço Med./m² Q4 2025", "Var. YoY"],
        ["Lagos",                       "1500807", "3.969 €", "+11,8%"],
        ["Loulé",                       "1500808", "3.869 €", "+8,4%"],
        ["Albufeira",                   "1500801", "3.452 €", "+14,5%"],
        ["Vila do Bispo",               "1500815", "3.392 €", "+30,9%"],
        ["Lagoa",                       "1500806", "3.375 €", "+19,5%"],
        ["Tavira",                      "1500814", "3.311 €", "+12,1%"],
        ["Aljezur",                     "1500803", "3.234 €", "+3,5%"],
        ["Portimão",                    "1500811", "3.208 €", "+24,1%"],
        ["Vila Real de Santo António",  "1500816", "3.140 €", "+18,7%"],
        ["Faro",                        "1500805", "3.102 €", "+12,8%"],
        ["Castro Marim",                "1500804", "2.964 €", "+26,9%"],
        ["Silves",                      "1500813", "2.809 €", "+10,5%"],
        ["Olhão",                       "1500810", "2.695 €", "+16,4%"],
        ["São Brás de Alportel",        "1500812", "2.584 €", "+89,9% ⚠"],
        ["Alcoutim",                    "1500802", "— (conf.)", "—"],
        ["Monchique",                   "1500809", "— (conf.)", "—"],
    ]
    col_ws = [145, 70, 130, 80]
    t = Table(mun_data, colWidths=col_ws)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("BACKGROUND", (0, 1), (-1, -1), WHITE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]),
        ("TEXTCOLOR", (0, 1), (-1, -1), BLACK),
        ("TEXTCOLOR", (3, 1), (3, -4), colors.HexColor("#27AE60")),
        ("FONTNAME", (3, 1), (3, -4), "Helvetica-Bold"),
        # São Brás de Alportel (linha 14, idx 13) — laranja de alerta
        ("TEXTCOLOR", (3, 14), (3, 14), colors.HexColor("#E67E22")),
        ("FONTNAME", (3, 14), (3, 14), "Helvetica-Bold"),
        # Confidenciais (linhas 15-16)
        ("TEXTCOLOR", (2, 15), (3, 16), GREY),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("BOX", (0, 0), (-1, -1), 0.5, LGREY),
        ("LINEBELOW", (0, 0), (-1, -1), 0.3, LGREY),
    ]))
    story.append(t)
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        "Fonte: INE, EPH Q4 2025. YoY = variação face ao mesmo trimestre do ano anterior. "
        "Alcoutim e Monchique: dado confidencial (não publicado pelo INE). "
        "⚠ São Brás de Alportel: +89,9% YoY — efeito de amostra provável (68 transações em Q4 2025), requer confirmação.",
        S["body_small"],
    ))

    return story


def build_section_02():
    """Evolução preço sub-região."""
    story = [PageBreak()]
    story += section_header("02", "Evolução do Preço Mediano — Sub-Região")

    story.append(Paragraph(
        "O gráfico abaixo apresenta a série trimestral completa do preço mediano de "
        "habitação por m² no Algarve (NUTS III 150), desde Q1 2019 até Q4 2025.",
        S["body"],
    ))
    story.append(Spacer(1, 8))
    story.append(chart_image("01_evolucao_preco_subreigiao.png", max_width=W - 80, max_height=320))
    story.append(Spacer(1, 12))
    # Dados validados: 1.658 → 3.295 = +98,7%; +15,6% YoY em Q4 2025
    story.append(insight_box(
        "O preço mediano do Algarve cresceu de 1.658 €/m² em Q1 2019 para "
        "3.295 €/m² em Q4 2025 — uma valorização de <b>+98,7%</b> em 6 anos e meio. "
        "A trajectória é de subida contínua: nenhum trimestre registou queda de preço, "
        "incluindo o período COVID (Q2 2020, com ligeira moderação de ritmo) e a "
        "subida de taxas de juro (2022–2023). O Algarve termina 2025 com uma "
        "aceleração de +15,6% YoY, acima do ritmo de 2023–2024 (2–8% YoY)."
    ))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "O período 2023–2024 representou um abrandamento de ritmo, não de direcção: "
        "o YoY recuou de 16% para 2–9%, mas os preços continuaram a subir em valor "
        "absoluto. A reaceleração de 2025 — com o Q4 2025 a registar +15,6% YoY "
        "e 3.295 €/m² — confirma a solidez estrutural da procura, suportada "
        "pela forte componente internacional e escassez de oferta.",
        S["body"],
    ))
    return story


def build_section_03():
    """Evolução por município."""
    story = [PageBreak()]
    story += section_header("03", "Preços por Município — Série Histórica")

    story.append(Paragraph(
        "Evolução trimestral do preço mediano por m² para cada município do Algarve "
        "com dados disponíveis, com foco no período 2022–2025. "
        "Alcoutim e Monchique excluídos por ausência de dados de preço.",
        S["body"],
    ))
    story.append(Spacer(1, 8))
    story.append(chart_image("02_evolucao_preco_municipios.png", max_width=W - 80, max_height=330))
    story.append(Spacer(1, 12))
    story.append(insight_box(
        "Lagos e Loulé mantêm posições de topo ao longo de toda a série "
        "(3.969 € e 3.869 €/m² em Q4 2025), reflectindo a preponderância do "
        "mercado de turismo residencial premium e de compradores internacionais. "
        "Albufeira, Vila do Bispo e Lagoa formam um segundo grupo compacto "
        "na faixa dos 3.375–3.452 €/m². "
        "Os municípios do sotavento — Olhão, Castro Marim, São Brás de Alportel — "
        "partem de bases mais baixas mas registam acelerações marcadas em 2024–2025, "
        "sugerindo um processo de convergência crescente com o barlavento."
    ))
    return story


def build_section_04():
    """Ranking Q4 2025."""
    story = [PageBreak()]
    story += section_header("04", "Ranking de Preços — Q4 2025")

    story.append(Paragraph(
        "Comparação do preço mediano por m² entre municípios no último trimestre "
        "disponível (Q4 2025), com indicação da variação face ao mesmo período de 2024. "
        "Alcoutim e Monchique excluídos por dado confidencial.",
        S["body"],
    ))
    story.append(Spacer(1, 8))
    story.append(chart_image("03_ranking_preco_q4_2025.png", max_width=W - 80, max_height=340))
    story.append(Spacer(1, 12))
    # Dados validados na fonte
    story.append(insight_box(
        "Spread de 1.385 €/m² entre Lagos (3.969 €) e São Brás de Alportel (2.584 €). "
        "Todos os 14 municípios com dados registaram variações homólogas positivas em Q4 2025. "
        "Vila do Bispo (+30,9%), Castro Marim (+26,9%) e Portimão (+24,1%) destacam-se "
        "com acelerações mais intensas, partindo de bases mais acessíveis. "
        "Lagos e Loulé — os dois municípios de maior preço — crescem a ritmo mais "
        "moderado (+11,8% e +8,4%), reflectindo mercados maduros de alta liquidez. "
        "São Brás de Alportel (+89,9%) é uma excepção estatística provável — ver nota metodológica."
    ))
    return story


def build_section_05():
    """Volume de transações."""
    story = [PageBreak()]
    story += section_header("05", "Volume de Transações")

    story.append(Paragraph(
        "Evolução trimestral do número de transações de alojamentos familiares "
        "no Algarve, com média móvel de 4 trimestres.",
        S["body"],
    ))
    story.append(Spacer(1, 8))
    story.append(chart_image("04_volume_transacoes_trimestral.png", max_width=W - 80, max_height=300))
    story.append(Spacer(1, 12))
    # Dados validados: pico anual 2022 (14.308), mínimo 2020 (10.835),
    # 2023 (10.985), 2024 (10.908), 2025 (12.245); pico trimestral Q4 2021 (4.032)
    story.append(insight_box(
        "O volume anual de transações atingiu o pico em 2022 (14.308), após a "
        "recuperação pós-pandemia. O COVID reduziu o volume de 2019 (13.562) para "
        "o mínimo de 2020 (10.835). O período 2023–2024 estabilizou em ~10.900 "
        "transações/ano — o menor desde 2020 — sob impacto das subidas de taxas. "
        "Em 2025, o volume recuperou para 12.245, sugerindo normalização, "
        "embora ainda abaixo do pico de 2022. "
        "O pico trimestral foi Q4 2021 com 4.032 transações."
    ))
    return story


def build_section_06():
    """Heatmap YoY."""
    story = [PageBreak()]
    story += section_header("06", "Variação Homóloga — Heatmap")

    story.append(Paragraph(
        "Visualização da variação homóloga do preço mediano/m² para cada município "
        "e trimestre desde 2021. Verde intenso indica forte valorização; "
        "vermelho, desaceleração ou queda. Alcoutim e Monchique excluídos.",
        S["body"],
    ))
    story.append(Spacer(1, 8))
    story.append(chart_image("05_heatmap_yoy_municipios.png", max_width=W - 80, max_height=270))
    story.append(Spacer(1, 12))
    story.append(insight_box(
        "O heatmap revela três fases distintas: (1) forte aceleração em 2021–2022 "
        "(YoY de 10–24%), impulsionada pela procura pós-pandemia e procura internacional; "
        "(2) moderação em 2023–2024, com YoY de 2–12% na maioria dos municípios — "
        "abrandamento de ritmo, não inversão; (3) reaceleração generalizada em 2025, "
        "com Vila do Bispo, Castro Marim e Portimão a registarem YoY acima de 25%. "
        "Loulé e Lagos, os municípios de referência do Algarve, mantêm YoY "
        "mais moderado em 2025 (+8,4% e +11,8%), típico de mercados premium líquidos."
    ))
    return story


def build_section_07():
    """Distribuição 2025."""
    story = [PageBreak()]
    story += section_header("07", "Distribuição de Preços em 2025")

    story.append(Paragraph(
        "Evolução intra-anual do preço mediano por m² durante os quatro trimestres "
        "de 2025, por município. Permite visualizar o ritmo e amplitude de subida "
        "ao longo do ano. Alcoutim e Monchique excluídos.",
        S["body"],
    ))
    story.append(Spacer(1, 8))
    story.append(chart_image("06_distribuicao_precos_2025.png", max_width=W - 80, max_height=340))
    story.append(Spacer(1, 12))
    story.append(insight_box(
        "Em 2025, todos os 14 municípios com dados registaram subidas ao longo do ano. "
        "Lagos e Loulé apresentam a maior amplitude intra-anual em valores absolutos, "
        "mantendo-se estáveis como líderes do mercado algarvio. "
        "O grupo de municípios de preço médio — Portimão, Tavira, Vila Real de Santo "
        "António — regista subidas consistentes ao longo dos quatro trimestres. "
        "Os municípios mais acessíveis — Olhão, Silves, São Brás de Alportel — "
        "apresentam amplitude de variação menor em valor absoluto mas assinalável "
        "em percentagem, confirmando tendência de convergência regional."
    ))
    return story


def build_metodologia():
    """Metodologia e fontes."""
    story = [PageBreak()]
    story += section_header("08", "Metodologia e Fontes")

    story.append(Paragraph("FONTES DE DADOS", S["insight_label"]))
    story.append(Paragraph(
        "INE — Instituto Nacional de Estatística, Estatísticas de Preços da Habitação "
        "ao Nível Local (EPH), publicações trimestrais Q1 a Q4 2025. Dados de acesso "
        "público disponíveis em www.ine.pt.",
        S["body"],
    ))

    story.append(Paragraph("INDICADORES", S["insight_label"]))
    indicadores = [
        ["Indicador", "Definição"],
        ["Preço mediano/m²",
         "Valor mediano das vendas de alojamentos familiares por metro quadrado útil, "
         "em euros. Robusto face a outliers."],
        ["N.º de transações",
         "Número total de escrituras de compra e venda de alojamentos familiares "
         "registadas no trimestre."],
        ["Variação YoY",
         "Taxa de variação homóloga: comparação com o mesmo trimestre do ano anterior."],
        ["Variação QoQ",
         "Taxa de variação face ao trimestre imediatamente anterior."],
    ]
    t = Table(indicadores, colWidths=[130, W - 80 - 140])
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOX", (0, 0), (-1, -1), 0.5, LGREY),
        ("LINEBELOW", (0, 0), (-1, -1), 0.3, LGREY),
    ]))
    story.append(t)
    story.append(Spacer(1, 12))

    story.append(Paragraph("PROCESSAMENTO", S["insight_label"]))
    story.append(Paragraph(
        "Pipeline de dados desenvolvido em Python 3.13 com as bibliotecas pandas, "
        "openpyxl e DuckDB. Dados extraídos das sheets trimestrais dos ficheiros "
        "Excel EPH, transformados para formato long (tidy data) e exportados como "
        "Parquet e CSV. Visualizações geradas com matplotlib. Código open-source "
        "disponível no GitHub.",
        S["body"],
    ))

    story.append(Paragraph("LIMITAÇÕES", S["insight_label"]))
    story.append(Paragraph(
        "• O Algarve possui simultaneamente código NUTS II ('15') e NUTS III ('150') "
        "no dataset INE EPH. Este dossier utiliza o agregado NUTS III '150', "
        "que corresponde à mesma designação e valores — o código '15' foi excluído "
        "para evitar dupla contagem.<br/>"
        "• Dados por tipologia (T0, T1, T2, T3+) não disponíveis a nível de município "
        "nas publicações EPH.<br/>"
        "• Alcoutim e Monchique apresentam dado confidencial (marcado como '//' pelo INE) "
        "no preço mediano de Q4 2025 — incluídos na análise quando dados disponíveis, "
        "excluídos dos gráficos de preço.<br/>"
        "• São Brás de Alportel: variação YoY de +89,9% em Q4 2025, com apenas "
        "68 transações. Muito provavelmente um efeito de amostra "
        "(composição do lote de transações nesse trimestre), não reflectindo uma "
        "valorização estrutural. Requer confirmação em trimestres subsequentes.<br/>"
        "• O preço mediano/m² refere-se a alojamentos familiares no total, sem "
        "distinção entre novos e existentes a nível municipal.<br/>"
        "• O Algarve tem características de mercado muito específicas: forte procura "
        "internacional e turística, sazonalidade nas transações — as médias de "
        "sub-região devem ser interpretadas com este contexto em mente.",
        S["body"],
    ))

    story.append(Spacer(1, 16))
    story.append(hrule(color=LGREY))
    story.append(Spacer(1, 10))

    story.append(Paragraph(
        "Produzido por LUXAR | tiago@luxar.pt | luxar.pt<br/>"
        "Dados: INE, licença de utilização pública. Análise e visualizações: © LUXAR 2026.",
        S["body_small"],
    ))

    return story


# ─── Build ────────────────────────────────────────────────────────────────────

def build_pdf():
    doc = LuxarDoc(
        str(OUTPUT_PDF),
        pagesize=A4,
        leftMargin=0,
        rightMargin=0,
        topMargin=0,
        bottomMargin=0,
    )
    build_page_templates(doc)

    story = []
    story += build_cover()
    story += build_intro()
    story += build_section_01()
    story += build_section_02()
    story += build_section_03()
    story += build_section_04()
    story += build_section_05()
    story += build_section_06()
    story += build_section_07()
    story += build_metodologia()

    doc.build(story)
    print(f"\n✅ PDF gerado: {OUTPUT_PDF}")
    print(f"   Tamanho: {OUTPUT_PDF.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    build_pdf()
