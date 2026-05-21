from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.lib.colors import HexColor
from datetime import date

# ── Colori tema ──────────────────────────────────────────────────────────────
DARK_BLUE   = HexColor("#1A2E4A")
MID_BLUE    = HexColor("#2C5F8A")
LIGHT_BLUE  = HexColor("#E8F1F8")
ACCENT_GOLD = HexColor("#C9A84C")
GREY_TEXT   = HexColor("#4A4A4A")
LIGHT_GREY  = HexColor("#F5F5F5")
RED_WARN    = HexColor("#C0392B")
GREEN_OK    = HexColor("#27AE60")
WHITE       = colors.white

W, H = A4

# ── Documento ────────────────────────────────────────────────────────────────
doc = SimpleDocTemplate(
    "/home/user/Finanza-01/confronto_julius_baer_vs_corner_banca.pdf",
    pagesize=A4,
    rightMargin=1.8*cm, leftMargin=1.8*cm,
    topMargin=1.5*cm, bottomMargin=1.5*cm,
    title="Confronto Julius Baer vs Cornèr Banca",
    author="Analisi Finanza",
)

styles = getSampleStyleSheet()

# Stili personalizzati
def S(name, **kw):
    return ParagraphStyle(name, **kw)

sTitle = S("sTitle",
    fontName="Helvetica-Bold", fontSize=26, textColor=WHITE,
    alignment=TA_CENTER, leading=32)

sSubtitle = S("sSubtitle",
    fontName="Helvetica", fontSize=12, textColor=ACCENT_GOLD,
    alignment=TA_CENTER, leading=16)

sDate = S("sDate",
    fontName="Helvetica", fontSize=9, textColor=HexColor("#AAAAAA"),
    alignment=TA_CENTER)

sSectionH = S("sSectionH",
    fontName="Helvetica-Bold", fontSize=13, textColor=DARK_BLUE,
    spaceBefore=14, spaceAfter=4, leading=18)

sBody = S("sBody",
    fontName="Helvetica", fontSize=9.5, textColor=GREY_TEXT,
    leading=15, alignment=TA_JUSTIFY, spaceAfter=4)

sBold = S("sBold",
    fontName="Helvetica-Bold", fontSize=9.5, textColor=DARK_BLUE,
    leading=15, spaceAfter=2)

sSmall = S("sSmall",
    fontName="Helvetica", fontSize=8, textColor=GREY_TEXT, leading=12)

sWarning = S("sWarning",
    fontName="Helvetica-Bold", fontSize=9.5, textColor=RED_WARN,
    leading=14)

sGreen = S("sGreen",
    fontName="Helvetica-Bold", fontSize=9.5, textColor=GREEN_OK,
    leading=14)

sCell = S("sCell",
    fontName="Helvetica", fontSize=8.8, textColor=GREY_TEXT,
    leading=13, alignment=TA_LEFT)

sCellB = S("sCellB",
    fontName="Helvetica-Bold", fontSize=8.8, textColor=DARK_BLUE,
    leading=13, alignment=TA_LEFT)

sCellH = S("sCellH",
    fontName="Helvetica-Bold", fontSize=9, textColor=WHITE,
    leading=13, alignment=TA_CENTER)

sCellC = S("sCellC",
    fontName="Helvetica", fontSize=8.8, textColor=GREY_TEXT,
    leading=13, alignment=TA_CENTER)

# ── Helper ───────────────────────────────────────────────────────────────────
def header_bar(title, subtitle=None):
    """Barra colorata con titolo sezione."""
    data = [[Paragraph(title, sCellH)]]
    t = Table(data, colWidths=[W - 3.6*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), MID_BLUE),
        ("TOPPADDING", (0,0), (-1,-1), 7),
        ("BOTTOMPADDING", (0,0), (-1,-1), 7),
        ("LEFTPADDING", (0,0), (-1,-1), 10),
        ("ROUNDEDCORNERS", [4,4,4,4]),
    ]))
    elems = [t]
    if subtitle:
        elems.append(Paragraph(subtitle, sSmall))
    return elems

def divider(color=MID_BLUE, thickness=0.8):
    return HRFlowable(width="100%", thickness=thickness, color=color,
                      spaceAfter=6, spaceBefore=4)

def table_comparison(rows, col_widths=None):
    """Tabella comparativa a 3 colonne: Aspetto | Julius Baer | Cornèr Banca."""
    if col_widths is None:
        col_widths = [5.8*cm, 7.2*cm, 7.2*cm]

    header = [
        Paragraph("Aspetto", sCellH),
        Paragraph("Julius Baer", sCellH),
        Paragraph("Cornèr Banca", sCellH),
    ]
    data = [header] + rows

    style = TableStyle([
        # Header
        ("BACKGROUND", (0,0), (-1,0), DARK_BLUE),
        ("TOPPADDING", (0,0), (-1,0), 8),
        ("BOTTOMPADDING", (0,0), (-1,0), 8),
        # Righe alternate
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GREY]),
        ("TOPPADDING", (0,1), (-1,-1), 6),
        ("BOTTOMPADDING", (0,1), (-1,-1), 6),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING", (0,0), (-1,-1), 8),
        # Bordi
        ("GRID", (0,0), (-1,-1), 0.4, HexColor("#CCCCCC")),
        ("LINEBELOW", (0,0), (-1,0), 1.2, ACCENT_GOLD),
        # Prima colonna in grassetto
        ("FONTNAME", (0,1), (0,-1), "Helvetica-Bold"),
        ("TEXTCOLOR", (0,1), (0,-1), DARK_BLUE),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ])

    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(style)
    return t

def verdict_box(text, color=DARK_BLUE, bg=LIGHT_BLUE):
    data = [[Paragraph(text, ParagraphStyle("vb", fontName="Helvetica",
                fontSize=9, textColor=color, leading=14))]]
    t = Table(data, colWidths=[W - 3.6*cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), bg),
        ("TOPPADDING", (0,0), (-1,-1), 10),
        ("BOTTOMPADDING", (0,0), (-1,-1), 10),
        ("LEFTPADDING", (0,0), (-1,-1), 14),
        ("RIGHTPADDING", (0,0), (-1,-1), 14),
        ("LINEBEFORE", (0,0), (0,-1), 4, color),
    ]))
    return t

# ── Copertina ────────────────────────────────────────────────────────────────
def cover_page():
    cover_data = [[
        Paragraph("ANALISI COMPARATIVA", sSubtitle),
        Spacer(1, 0.3*cm),
        Paragraph("Julius Baer", sTitle),
        Paragraph("vs", ParagraphStyle("vs",fontName="Helvetica",
            fontSize=18, textColor=ACCENT_GOLD, alignment=TA_CENTER)),
        Paragraph("Cornèr Banca", sTitle),
        Spacer(1, 0.5*cm),
        Paragraph("Banche Depositarie per Gestori Patrimoniali Indipendenti (AIM/EAM)", sSubtitle),
        Spacer(1, 0.4*cm),
        Paragraph(f"Documento preparato il {date.today().strftime('%d %B %Y')} · Uso Strettamente Riservato",
                  sDate),
    ]]
    cover_table = Table(cover_data, colWidths=[W - 3.6*cm])
    cover_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,-1), DARK_BLUE),
        ("TOPPADDING", (0,0), (-1,-1), 30),
        ("BOTTOMPADDING", (0,0), (-1,-1), 30),
        ("LEFTPADDING", (0,0), (-1,-1), 20),
        ("RIGHTPADDING", (0,0), (-1,-1), 20),
        ("ROUNDEDCORNERS", [8,8,8,8]),
    ]))
    return [cover_table]

# ── Elementi del documento ───────────────────────────────────────────────────
elems = []

# Cover
elems += cover_page()
elems.append(Spacer(1, 0.7*cm))

# Disclaimer
elems.append(verdict_box(
    "⚠️  DISCLAIMER: Questo documento ha finalità puramente informativa e non costituisce "
    "consulenza finanziaria, legale o fiscale. I dati riportati sono basati su fonti "
    "pubblicamente disponibili aggiornate a maggio 2026. Si raccomanda di verificare sempre "
    "le informazioni con le rispettive istituzioni prima di prendere decisioni di investimento.",
    color=HexColor("#7D6608"), bg=HexColor("#FEF9E7")
))
elems.append(Spacer(1, 0.5*cm))

# ── 1. Profilo Istituzionale ─────────────────────────────────────────────────
elems += header_bar("1 · PROFILO ISTITUZIONALE")
elems.append(Spacer(1, 0.25*cm))

rows_profilo = [
    [Paragraph("Fondazione", sCellB),
     Paragraph("1890, Zurigo", sCell),
     Paragraph("1952, Lugano", sCell)],
    [Paragraph("Sede principale", sCellB),
     Paragraph("Zurigo (Svizzera)", sCell),
     Paragraph("Lugano, Ticino (Svizzera)", sCell)],
    [Paragraph("Proprietà", sCellB),
     Paragraph("Quotata in borsa\n(SIX Swiss Exchange: BAER)", sCell),
     Paragraph("Privata, indipendente\n(non quotata)", sCell)],
    [Paragraph("Presenza geografica", sCellB),
     Paragraph("~50 sedi in 25+ Paesi\nPresenza globale", sCell),
     Paragraph("Svizzera + sedi selezionate\nFocus su Ticino e CH", sCell)],
    [Paragraph("Focus strategico", sCellB),
     Paragraph("Pure-play wealth management\nper HNWI, family office, EAM", sCell),
     Paragraph("Private banking, finanziamenti,\npayment cards, online trading", sCell)],
    [Paragraph("Dipendenti (approx.)", sCellB),
     Paragraph("~7.000 a livello globale", sCell),
     Paragraph("~500 (media banca svizzera)", sCell)],
]
elems.append(table_comparison(rows_profilo))
elems.append(Spacer(1, 0.5*cm))

# ── 2. Solidità Finanziaria ───────────────────────────────────────────────────
elems += header_bar("2 · SOLIDITÀ FINANZIARIA")
elems.append(Spacer(1, 0.25*cm))

rows_solidita = [
    [Paragraph("AUM (patrimonio gestito)", sCellB),
     Paragraph("CHF 521 miliardi (record 2025)\nInclusi CHF 93 mld in custodia", sCell),
     Paragraph("CHF ~8,5 miliardi\n(totale attivi 2024)", sCell)],
    [Paragraph("Solidità patrimoniale", sCellB),
     Paragraph("Solida, ma sotto pressione\ndopo perdite Signa", sCell),
     Paragraph("⭐ 1ª in Svizzera\n(The Banker TOP 1000, 2025)", sCell)],
    [Paragraph("Tier 1 Capital Ratio", sCellB),
     Paragraph("Adeguato (regolamentare)", sCell),
     Paragraph("Eccellente — tra i più alti CH", sCell)],
    [Paragraph("Quotazione di borsa", sCellB),
     Paragraph("Sì → maggiore volatilità\n(soggetta a mercato)", sCell),
     Paragraph("No → maggiore stabilità\n(non esposta a pressioni borsistiche)", sCell)],
    [Paragraph("Rating reputazionale", sCellB),
     Paragraph("Sotto pressione (2024-2025)\ndopo sanzioni e perdite", sCell),
     Paragraph("Ottimo — nessuno scandalo\nnoto di rilievo", sCell)],
    [Paragraph("Garanzia depositi (CH)", sCellB),
     Paragraph("esisuisse: fino a CHF 100.000", sCell),
     Paragraph("esisuisse: fino a CHF 100.000", sCell)],
]
elems.append(table_comparison(rows_solidita))
elems.append(Spacer(1, 0.5*cm))

# ── 3. Servizi per AIM/EAM ───────────────────────────────────────────────────
elems += header_bar("3 · SERVIZI PER GESTORI PATRIMONIALI INDIPENDENTI (AIM / EAM)")
elems.append(Spacer(1, 0.25*cm))

rows_eam = [
    [Paragraph("Piattaforma EAM dedicata", sCellB),
     Paragraph("Sì — infrastruttura consolidata\na livello globale", sCell),
     Paragraph("Sì — piattaforma CornèrLink\nper intermediari finanziari", sCell)],
    [Paragraph("AMC / Prodotti strutturati", sCellB),
     Paragraph("Ampia offerta tramite\nJulius Baer Derivatives", sCell),
     Paragraph("Offerta presente;\nCredinvest (Lugano) principale\nemittente AMC in Ticino", sCell)],
    [Paragraph("Asset class disponibili", sCellB),
     Paragraph("Azioni, obbligazioni, ETF,\nderivati, FX, crypto, PE", sCell),
     Paragraph("Azioni, obbligazioni, fondi,\nstrutturati, FX", sCell)],
    [Paragraph("Custodia titoli", sCellB),
     Paragraph("Sì — globale, multi-valuta", sCell),
     Paragraph("Sì — svizzera, affidabile", sCell)],
    [Paragraph("Online trading", sCellB),
     Paragraph("Sì (piattaforma proprietaria)", sCell),
     Paragraph("Sì — Cornèrtrader\n(retail + intermediari)", sCell)],
    [Paragraph("Patrimonio minimo (privato)", sCellB),
     Paragraph("CHF 1.000.000", sCell),
     Paragraph("Più flessibile\n(accessibile a patrimoni medi)", sCell)],
    [Paragraph("Accesso a mercati globali", sCellB),
     Paragraph("Eccellente — presenza diretta\nin 25+ Paesi", sCell),
     Paragraph("Buono — tramite corrispondenti\nbancari internazionali", sCell)],
    [Paragraph("Reporting clienti", sCellB),
     Paragraph("Avanzato, multi-lingua", sCell),
     Paragraph("Buono, in italiano/francese/tedesco", sCell)],
]
elems.append(table_comparison(rows_eam))
elems.append(Spacer(1, 0.5*cm))

# ── 4. Costi ────────────────────────────────────────────────────────────────
elems += header_bar("4 · STRUTTURA COSTI (INDICATIVA)")
elems.append(Spacer(1, 0.25*cm))

rows_costi = [
    [Paragraph("Management fee", sCellB),
     Paragraph("0,65% – 1,75% p.a.\n(in base al mandato)", sCell),
     Paragraph("Da verificare con la banca\n(non pubblicamente dichiarate)", sCell)],
    [Paragraph("Custodia titoli", sCellB),
     Paragraph("A tariffa (dipende dal portafoglio)", sCell),
     Paragraph("Competitive per la piazza ticinese", sCell)],
    [Paragraph("Commissioni transazione", sCellB),
     Paragraph("Standard private banking\n(elevate per piccoli portafogli)", sCell),
     Paragraph("Più competitive per\npatrimoni medi", sCell)],
    [Paragraph("Soglia accesso", sCellB),
     Paragraph("CHF 1.000.000 (indicativo)", sCell),
     Paragraph("Più flessibile\n(anche sotto CHF 500K)", sCell)],
    [Paragraph("Costi complessivi", sCellB),
     Paragraph("Più elevati\n(struttura grande e globale)", sCell),
     Paragraph("Potenzialmente più contenuti\n(dimensione media)", sCell)],
]
elems.append(table_comparison(rows_costi))
elems.append(Spacer(1, 0.5*cm))

# ── 5. Rischi e Aspetti Critici ───────────────────────────────────────────────
elems += header_bar("5 · RISCHI E ASPETTI CRITICI")
elems.append(Spacer(1, 0.25*cm))

rows_rischi = [
    [Paragraph("Sanzioni regolamentari", sCellB),
     Paragraph("⚠️ FINMA nov. 2024:\n- CHF 4,3M per violazioni AML\n- CHF 3M profitti illeciti restituiti\n- CHF 1,3M spese procedura", sWarning),
     Paragraph("✓ Nessuna sanzione\nrilevante nota", sGreen)],
    [Paragraph("Scandali recenti", sCellB),
     Paragraph("⚠️ FIFA/PDVSA (corruzione)\n⚠️ Signa (perdite real estate AT)\n⚠️ 400 tagli di personale 2024", sWarning),
     Paragraph("✓ Nessuno scandalo\nnoto di rilievo", sGreen)],
    [Paragraph("Scrutinio FINMA", sCellB),
     Paragraph("⚠️ Elevato — attivamente\nmonitorata dal regolatore", sWarning),
     Paragraph("✓ Standard — normale\nattività di vigilanza", sGreen)],
    [Paragraph("Rischio reputazionale", sCellB),
     Paragraph("⚠️ Elevato nel breve termine\n(2024-2025)", sWarning),
     Paragraph("✓ Basso", sGreen)],
    [Paragraph("Rischio «too big»", sCellB),
     Paragraph("Dimensioni elevate = maggiore\ncomplessità e burocrazia", sCell),
     Paragraph("✓ Dimensioni gestibili =\nrapporto più diretto", sCell)],
    [Paragraph("Esposizione a mercati", sCellB),
     Paragraph("Quotata in borsa → volatilità\ncorso azionario influenza\nla percezione della banca", sCell),
     Paragraph("✓ Non quotata → schermata\nda pressioni di mercato", sCell)],
]
elems.append(table_comparison(rows_rischi))
elems.append(Spacer(1, 0.5*cm))

# ── 6. Schede Sintetiche ──────────────────────────────────────────────────────
elems += header_bar("6 · SCHEDE SINTETICHE")
elems.append(Spacer(1, 0.3*cm))

# Julius Baer
elems.append(Paragraph("Julius Baer", sSectionH))
elems.append(divider(MID_BLUE, 0.5))
jb_punti = [
    ("✅ PRO", [
        "Leader globale nel private banking (AUM CHF 521 mld)",
        "Infrastruttura EAM molto evoluta e diversificata",
        "Presenza in 25+ Paesi — ideale per clientela internazionale",
        "Ampia gamma di prodotti strutturati e derivati",
        "Brand riconosciuto a livello mondiale",
    ]),
    ("⚠️ CONTRO", [
        "Sanzione FINMA nov. 2024 per violazioni antiriciclaggio",
        "Perdite significative su Signa (real estate austriaco, 2023-2024)",
        "Ristrutturazione in corso (400 tagli di personale)",
        "Costi elevati, soglia di accesso CHF 1 milione",
        "Quotata in borsa → pressioni di mercato influenzano le decisioni",
        "Più distante dal territorio ticinese",
    ]),
]
for label, items in jb_punti:
    color = GREEN_OK if "PRO" in label else RED_WARN
    bg = HexColor("#EAFAF1") if "PRO" in label else HexColor("#FDEDEC")
    bullet_text = f"<b>{label}</b><br/>" + "<br/>".join(f"• {i}" for i in items)
    elems.append(verdict_box(bullet_text, color=color, bg=bg))
    elems.append(Spacer(1, 0.2*cm))

elems.append(Spacer(1, 0.3*cm))

# Corner Banca
elems.append(Paragraph("Cornèr Banca", sSectionH))
elems.append(divider(MID_BLUE, 0.5))
cb_punti = [
    ("✅ PRO", [
        "1ª in Svizzera per solidità patrimoniale (The Banker 2025)",
        "Banca privata indipendente — non esposta a pressioni borsistiche",
        "Radicata a Lugano — vicinanza territoriale con l'AIM ticinese",
        "Piattaforma CornèrLink dedicata agli intermediari finanziari",
        "Nessuno scandalo o sanzione rilevante nota",
        "Soglia di accesso più flessibile rispetto ai grandi istituti",
        "Ottima reputazione sul territorio",
    ]),
    ("⚠️ CONTRO", [
        "Dimensioni più contenute rispetto a Julius Baer",
        "Offerta prodotti strutturati meno vasta a livello globale",
        "Presenza internazionale limitata (meno adatta a clientela globale)",
        "Fee e condizioni non pubbliche — necessaria negoziazione diretta",
    ]),
]
for label, items in cb_punti:
    color = GREEN_OK if "PRO" in label else RED_WARN
    bg = HexColor("#EAFAF1") if "PRO" in label else HexColor("#FDEDEC")
    bullet_text = f"<b>{label}</b><br/>" + "<br/>".join(f"• {i}" for i in items)
    elems.append(verdict_box(bullet_text, color=color, bg=bg))
    elems.append(Spacer(1, 0.2*cm))

elems.append(Spacer(1, 0.5*cm))

# ── 7. Raccomandazione Finale ─────────────────────────────────────────────────
elems += header_bar("7 · RACCOMANDAZIONE FINALE")
elems.append(Spacer(1, 0.3*cm))

rec_rows = [
    [Paragraph("Scenario", sCellH), Paragraph("Banca Consigliata", sCellH), Paragraph("Motivazione", sCellH)],
    [Paragraph("Patrimonio < CHF 1 milione", sCellB),
     Paragraph("Cornèr Banca ✅", sGreen),
     Paragraph("Soglia più accessibile, costi contenuti, ottima solidità", sCell)],
    [Paragraph("AIM con base in Ticino", sCellB),
     Paragraph("Cornèr Banca ✅", sGreen),
     Paragraph("Vicinanza territoriale, conoscenza del mercato locale", sCell)],
    [Paragraph("Priorità: solidità e reputazione", sCellB),
     Paragraph("Cornèr Banca ✅", sGreen),
     Paragraph("1ª in CH per solidità, nessuno scandalo recente", sCell)],
    [Paragraph("Clientela internazionale/globale", sCellB),
     Paragraph("Julius Baer ⚡", ParagraphStyle("jbr", fontName="Helvetica-Bold",
         fontSize=8.8, textColor=MID_BLUE, leading=13)),
     Paragraph("Presenza in 25+ Paesi, piattaforma globale", sCell)],
    [Paragraph("Patrimonio > CHF 2 milioni", sCellB),
     Paragraph("Julius Baer ⚡ (con cautela)", ParagraphStyle("jbr2", fontName="Helvetica-Bold",
         fontSize=8.8, textColor=MID_BLUE, leading=13)),
     Paragraph("Infrastruttura più adatta a grandi patrimoni,\nma monitorare evoluzione sanzioni FINMA", sCell)],
    [Paragraph("Massima priorità: sicurezza\ne assenza di rischi reputazionali", sCellB),
     Paragraph("Cornèr Banca ✅", sGreen),
     Paragraph("Storico pulito, indipendente, solida", sCell)],
]
rec_table = Table(rec_rows, colWidths=[5.8*cm, 4.0*cm, 10.4*cm], repeatRows=1)
rec_table.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (-1,0), DARK_BLUE),
    ("ROWBACKGROUNDS", (0,1), (-1,-1), [WHITE, LIGHT_GREY]),
    ("GRID", (0,0), (-1,-1), 0.4, HexColor("#CCCCCC")),
    ("LINEBELOW", (0,0), (-1,0), 1.2, ACCENT_GOLD),
    ("TOPPADDING", (0,0), (-1,-1), 7),
    ("BOTTOMPADDING", (0,0), (-1,-1), 7),
    ("LEFTPADDING", (0,0), (-1,-1), 8),
    ("RIGHTPADDING", (0,0), (-1,-1), 8),
    ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
]))
elems.append(rec_table)
elems.append(Spacer(1, 0.4*cm))

elems.append(verdict_box(
    "<b>Sintesi:</b> Per un investitore italiano o ticinese che si affida a un AIM indipendente con base "
    "a Lugano, <b>Cornèr Banca rappresenta oggi la scelta più equilibrata</b>: primato svizzero per "
    "solidità patrimoniale, assenza di scandali, vicinanza territoriale e piattaforma dedicata agli "
    "intermediari. Julius Baer rimane una scelta valida per patrimoni elevati e clientela "
    "internazionale, ma richiede attenzione all'evoluzione della situazione regolamentare (FINMA 2024).",
    color=DARK_BLUE, bg=LIGHT_BLUE
))

elems.append(Spacer(1, 0.6*cm))

# ── Footer ────────────────────────────────────────────────────────────────────
elems.append(divider(ACCENT_GOLD, 1.0))
elems.append(Paragraph(
    f"Documento generato il {date.today().strftime('%d/%m/%Y')} · Fonti: The Banker TOP 1000 (2025), "
    "FINMA, Julius Baer Annual Report 2025, Wikipedia, Swiss Banking Lawyers, AdvisorOnline · "
    "Solo a scopo informativo — non costituisce consulenza finanziaria.",
    sSmall
))

# ── Build ────────────────────────────────────────────────────────────────────
doc.build(elems)
print("PDF generato con successo.")
