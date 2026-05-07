from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak, NextPageTemplate, BaseDocTemplate,
    Frame, PageTemplate
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import Flowable
from reportlab.pdfgen import canvas as pdfcanvas
from datetime import date
import io

NAVY       = colors.HexColor('#1B2A4A')
GOLD       = colors.HexColor('#C9A84C')
LIGHT_BG   = colors.HexColor('#F5F7FA')
MID_GREY   = colors.HexColor('#8C8C8C')
RED_SOFT   = colors.HexColor('#C0392B')
GREEN_SOFT = colors.HexColor('#1E7E34')
AMBER      = colors.HexColor('#E67E22')
WHITE      = colors.white
BORDER     = colors.HexColor('#D0D7E3')

W, H = A4
MARGIN = 2 * cm

styles = getSampleStyleSheet()

def s(name, **kw):
    return ParagraphStyle(name, parent=styles['Normal'], **kw)

ST = {
    'h1':        s('h1', fontSize=15, textColor=NAVY, fontName='Helvetica-Bold',
                   leading=20, spaceBefore=18, spaceAfter=6),
    'h2':        s('h2', fontSize=11, textColor=NAVY, fontName='Helvetica-Bold',
                   leading=15, spaceBefore=12, spaceAfter=4),
    'body':      s('body', fontSize=9, textColor=colors.HexColor('#2C2C2C'),
                   leading=14, alignment=TA_JUSTIFY),
    'body_bold': s('bb', fontSize=9, textColor=NAVY, fontName='Helvetica-Bold',
                   leading=14),
    'disclaimer':s('disc', fontSize=7.5, textColor=MID_GREY, leading=11,
                   alignment=TA_JUSTIFY),
}


CELL_STYLE = ParagraphStyle('cell', fontSize=8.5, leading=12,
                            textColor=colors.HexColor('#2C2C2C'),
                            fontName='Helvetica')
CELL_BOLD  = ParagraphStyle('cellb', fontSize=8.5, leading=12,
                            textColor=colors.HexColor('#2C2C2C'),
                            fontName='Helvetica-Bold')

def pc(text, bold=False):
    """Wrap a string in a Paragraph so long cells word-wrap correctly."""
    return Paragraph(str(text), CELL_BOLD if bold else CELL_STYLE)

def make_table(data, col_widths, row_styles=None):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    base = [
        ('FONTNAME',       (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',       (0, 0), (-1, -1),  8.5),
        ('LEADING',        (0, 0), (-1, -1),  12),
        ('BACKGROUND',     (0, 0), (-1, 0),   NAVY),
        ('TEXTCOLOR',      (0, 0), (-1, 0),   WHITE),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1),  [WHITE, LIGHT_BG]),
        ('GRID',           (0, 0), (-1, -1),  0.4, BORDER),
        ('VALIGN',         (0, 0), (-1, -1),  'MIDDLE'),
        ('TOPPADDING',     (0, 0), (-1, -1),  5),
        ('BOTTOMPADDING',  (0, 0), (-1, -1),  5),
        ('LEFTPADDING',    (0, 0), (-1, -1),  7),
        ('RIGHTPADDING',   (0, 0), (-1, -1),  7),
    ]
    if row_styles:
        base.extend(row_styles)
    t.setStyle(TableStyle(base))
    return t


def draw_cover(c, doc):
    c.saveState()
    # sfondo navy
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    # banda gold top
    c.setFillColor(GOLD)
    c.rect(0, H - 14, W, 14, fill=1, stroke=0)
    # banda gold bottom
    c.rect(0, 0, W, 10, fill=1, stroke=0)
    # linee decorative
    c.setStrokeColor(GOLD)
    c.setLineWidth(0.8)
    c.line(2*cm, H * 0.44, W - 2*cm, H * 0.44)
    c.line(2*cm, H * 0.43, W - 2*cm, H * 0.43)

    # logo testuale in alto a sinistra
    c.setFont('Helvetica', 8)
    c.setFillColor(colors.HexColor('#AAAAAA'))
    c.drawString(MARGIN, H - 10, "ANALISI INDIPENDENTE — RISERVATO")

    # titolo principale
    c.setFont('Helvetica-Bold', 30)
    c.setFillColor(WHITE)
    c.drawCentredString(W / 2, H * 0.62, "ANALISI PATRIMONIALE")

    c.setFont('Helvetica', 14)
    c.setFillColor(GOLD)
    c.drawCentredString(W / 2, H * 0.56,
        "Revisione indipendente del portafoglio gestito")

    # separatore
    c.setStrokeColor(GOLD)
    c.setLineWidth(1)
    c.line(W / 2 - 5*cm, H * 0.50, W / 2 + 5*cm, H * 0.50)

    # dati principali
    c.setFont('Helvetica-Bold', 13)
    c.setFillColor(WHITE)
    c.drawCentredString(W / 2, H * 0.455,
        "Patrimonio analizzato:  € 1.074.460")

    c.setFont('Helvetica', 10)
    c.setFillColor(colors.HexColor('#CCCCCC'))
    c.drawCentredString(W / 2, H * 0.415,
        "Posizioni: 23   |   Valuta base: EUR   |   Deposito: Svizzera")

    # riquadro date — due box centrati come coppia
    bw, bh, gap = 8*cm, 2.2*cm, 0.6*cm
    total_w = 2 * bw + gap
    bx  = W / 2 - total_w / 2
    bx2 = bx + bw + gap
    by  = H * 0.30

    for box_x, label, value in [
        (bx,  "Data di riferimento dati", "16 Aprile 2026"),
        (bx2, "Report prodotto il",       date.today().strftime('%d %B %Y')),
    ]:
        c.setFillColor(colors.HexColor('#243556'))
        c.roundRect(box_x, by, bw, bh, 6, fill=1, stroke=0)
        c.setFont('Helvetica', 9)
        c.setFillColor(GOLD)
        c.drawCentredString(box_x + bw / 2, by + bh - 0.7*cm, label)
        c.setFont('Helvetica-Bold', 11)
        c.setFillColor(WHITE)
        c.drawCentredString(box_x + bw / 2, by + 0.35*cm, value)

    # footer
    c.setFont('Helvetica', 7.5)
    c.setFillColor(colors.HexColor('#888888'))
    c.drawCentredString(W / 2, 1.5*cm,
        "Documento riservato — Ad uso esclusivo del destinatario")
    c.restoreState()


def draw_header_footer(c, doc):
    if doc.page == 1:
        return
    c.saveState()
    # header
    c.setFillColor(NAVY)
    c.rect(0, H - 1.5*cm, W, 1.5*cm, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.rect(0, H - 1.52*cm, W, 0.08*cm, fill=1, stroke=0)
    c.setFont('Helvetica-Bold', 9)
    c.setFillColor(WHITE)
    c.drawString(MARGIN, H - 1.0*cm, "ANALISI PATRIMONIALE RISERVATA")
    c.setFont('Helvetica', 8)
    c.drawRightString(W - MARGIN, H - 1.0*cm, f"Pagina {doc.page}")
    # footer
    c.setFillColor(NAVY)
    c.rect(0, 0, W, 1.2*cm, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.rect(0, 1.18*cm, W, 0.06*cm, fill=1, stroke=0)
    c.setFont('Helvetica', 7.5)
    c.setFillColor(colors.HexColor('#AAAAAA'))
    c.drawCentredString(W / 2, 0.45*cm,
        "Documento riservato — Ad uso esclusivo del destinatario — Aprile 2026")
    c.restoreState()


def build_pdf(path):
    doc = BaseDocTemplate(
        path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=2.0*cm, bottomMargin=2.0*cm,
    )

    cover_frame = Frame(0, 0, W, H, leftPadding=0, rightPadding=0,
                        topPadding=0, bottomPadding=0)
    content_frame = Frame(MARGIN, 1.5*cm, W - 2*MARGIN, H - 3.5*cm,
                          leftPadding=0, rightPadding=0,
                          topPadding=0, bottomPadding=0)

    cover_tpl   = PageTemplate(id='Cover',   frames=[cover_frame],
                               onPage=draw_cover)
    content_tpl = PageTemplate(id='Content', frames=[content_frame],
                               onPage=draw_header_footer)
    doc.addPageTemplates([cover_tpl, content_tpl])

    story = []
    story.append(NextPageTemplate('Content'))
    story.append(PageBreak())   # fine copertina → pagina 2

    # ── 1. RIEPILOGO ESECUTIVO ──────────────────────────────────────────────
    story.append(Paragraph("1. Riepilogo Esecutivo", ST['h1']))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=8))
    story.append(Paragraph(
        "Il portafoglio analizzato ammonta a <b>€ 1.074.460</b> ed è attualmente detenuto "
        "presso un istituto privato svizzero in regime di gestione discrezionale. "
        "L'analisi evidenzia una struttura <b>fortemente sbilanciata sul comparto "
        "obbligazionario (67,9%)</b>, con una liquidità improduttiva elevata (8,8%) "
        "e un'esposizione azionaria reale insufficiente (10,4%) rispetto al profilo "
        "e all'orizzonte temporale della cliente.<br/><br/>"
        "Le criticità principali riguardano: (i) presenza di un bond <b>perpetuo scadenza "
        "2099</b> del tutto inappropriato per una cliente di 70 anni; (ii) numerose "
        "obbligazioni con cedole pre-2022 (0,5%–1,875%) oggi inefficienti e strutturalmente "
        "sotto la pari; (iii) duration media del portafoglio obbligazionario stimata a oltre "
        "<b>10 anni</b>, incompatibile con l'età della cliente; (iv) liquidità di "
        "<b>€ 95.000</b> probabilmente non remunerata.",
        ST['body']))
    story.append(Spacer(1, 0.4*cm))

    kpi = Table(
        [['TOTALE PATRIMONIO', 'OBBLIGAZIONARIO', 'AZIONARIO REALE', 'LIQUIDITÀ'],
         ['€ 1.074.460',       '67,9%',           '10,4%',          '€ 95.002']],
        colWidths=[(W - 2*MARGIN) / 4] * 4)
    kpi.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), NAVY),
        ('BACKGROUND',    (0,1), (-1,1), LIGHT_BG),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('TEXTCOLOR',     (0,1), (-1,1), NAVY),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTNAME',      (0,1), (-1,1), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,0), 8),
        ('FONTSIZE',      (0,1), (-1,1), 13),
        ('ALIGN',         (0,0), (-1,-1), 'CENTER'),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING',    (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('BOX',           (0,0), (-1,-1), 1, GOLD),
        ('INNERGRID',     (0,0), (-1,-1), 0.5, BORDER),
    ]))
    story.append(kpi)

    # ── 2. COMPOSIZIONE ────────────────────────────────────────────────────
    story.append(Paragraph("2. Composizione del Portafoglio", ST['h1']))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=8))

    cw = W - 2*MARGIN
    alloc = make_table([
        ['Categoria', 'Valore', '%', 'Note'],
        ['Liquidità',                    '€ 95.002',    '8,8%',  'Probabilmente non remunerata'],
        ['Obbligazioni dirette',         '€ 468.175',  '43,6%', 'Di cui ~€ 204k con problemi strutturali'],
        ['Fondi obbligazionari SICAV',   '€ 261.149',  '24,3%', 'BASE FLEX LOW + BASE BONDS VALUE'],
        ['ETF azionari',                 '€ 89.305',    '8,3%',  'iShares MSCI World + Quality Div'],
        ['Prodotti strutturati',         '€ 69.629',    '6,5%',  'BC Swiss Selection + BDS/UBS 34'],
        ['Azioni dirette',               '€ 22.224',    '2,1%',  'Zurich Insurance + Novartis'],
        ['Metalli / Oro',                '€ 45.742',    '4,3%',  'Presidio anti-inflazione'],
        ['Altri investimenti',           '€ 19.234',    '1,8%',  'BNP Paribas 2027'],
        ['TOTALE',                       '€ 1.074.460','100%',  ''],
    ], [cw*0.30, cw*0.16, cw*0.10, cw*0.44],
    [('FONTNAME',   (0,9), (-1,9), 'Helvetica-Bold'),
     ('BACKGROUND', (0,9), (-1,9), NAVY),
     ('TEXTCOLOR',  (0,9), (-1,9), WHITE)])
    story.append(alloc)
    story.append(Spacer(1, 0.25*cm))
    story.append(Paragraph(
        "⚠  L'esposizione azionaria <i>reale</i> (ETF + azioni dirette) è del solo <b>10,4%</b>. "
        "I prodotti strutturati non sono equiparabili a vero azionario.",
        ST['body_bold']))
    story.append(Paragraph("Confronto allocazione attuale vs. suggerita", ST['h2']))
    conf = make_table([
        ['Categoria', 'Attuale', 'Suggerito (70 anni, medio-basso)', 'Scarto'],
        ['Liquidità',                   '8,8%',  '4–5%',   '−3,8 pp'],
        ['Obbligazioni duration ≤ 7a',  '~20%',  '45–50%', '+25–30 pp ↑'],
        ['Obbligazioni duration > 7a',  '~48%',  '10–15%', '−33–38 pp ↓'],
        ['Azionario reale (ETF/azioni)', '10,4%', '20–25%', '+10–15 pp ↑'],
        ['Strutturati',                 '6,5%',  '0–5%',   '−1,5 pp'],
        ['Oro',                         '4,3%',  '3–5%',   'In linea ✓'],
    ], [cw*0.30, cw*0.12, cw*0.34, cw*0.24],
    [('TEXTCOLOR', (3,2),(3,2), GREEN_SOFT), ('FONTNAME',(3,2),(3,2),'Helvetica-Bold'),
     ('TEXTCOLOR', (3,3),(3,3), RED_SOFT),   ('FONTNAME',(3,3),(3,3),'Helvetica-Bold'),
     ('TEXTCOLOR', (3,4),(3,4), GREEN_SOFT), ('FONTNAME',(3,4),(3,4),'Helvetica-Bold'),
     ('TEXTCOLOR', (3,6),(3,6), GREEN_SOFT), ('FONTNAME',(3,6),(3,6),'Helvetica-Bold')])
    story.append(conf)

    # ── 3. ANALISI POSIZIONI ───────────────────────────────────────────────
    story.append(Paragraph("3. Analisi Dettagliata delle Posizioni", ST['h1']))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=8))

    story.append(Paragraph("3a.  Posizioni Critiche — Intervento Urgente  🔴", ST['h2']))
    crit = make_table([
        ['Strumento',              'Scad.',  'Ced.',   'Prezzo', 'Valore',    'Problema'],
        ['Rabobank Perpetual',     '2099',  '6,50%', '113,44', '€ 56.883', 'Bond perpetuo: capitale mai rimborsato in vita'],
        ['Unione Europea',         '2051',  '0,70%', '47,50',  '€ 19.219', 'Duration 25 anni, cedola irrisoria, −3,24%'],
        ['Germania Bund',          '2038',  '1,00%', '77,98',  '€ 39.452', 'Cedola nulla, 12 anni, sotto la pari'],
        ['BASF',                   '2037',  '1,625%','78,14',  '€ 27.586', 'Corporate lunga duration, sotto la pari'],
        ['Slovacchia',             '2037',  '1,875%','83,05',  '€ 33.298', 'Titolo di Stato, lunga duration'],
        ['RWE AG',                 '2028',  '0,50%', '94,04',  '€ 28.269', 'Cedola peggiore del mercato monetario'],
        ['TOTALE POSIZIONI CRITICHE','',   '',       '',       '€ 204.707','19,0% del portafoglio'],
    ], [cw*0.19, cw*0.08, cw*0.08, cw*0.08, cw*0.13, cw*0.44],
    [('BACKGROUND',(0,7),(-1,7), colors.HexColor('#FEF0EE')),
     ('FONTNAME',  (0,7),(-1,7), 'Helvetica-Bold'),
     ('TEXTCOLOR', (0,7),(-1,7), RED_SOFT),
     ('TEXTCOLOR', (4,1),(4,6),  RED_SOFT),
     ('FONTNAME',  (4,1),(4,7),  'Helvetica-Bold')])
    story.append(crit)
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph("3b.  Posizioni da Monitorare  🟡", ST['h2']))
    mon = make_table([
        ['Strumento',            'Scad.', 'Ced.',   'Perf.',  'Valore',    'Nota'],
        ['Roche CHF 2037',       '2037', '1,00%', '−1,79%', '€ 21.339', 'Lunga duration in CHF, sotto la pari'],
        ['BNP Paribas 2027',     '2027', '—',     '−3,83%', '€ 19.234', 'Tenere a scadenza (ago 2027)'],
        ['BDS/UBS 34 (USD)',     '—',    '—',     '+2,52%', '€ 47.235', 'Rischio cambio USD non hedgiato'],
        ['Francia 2032',         '2032', '2,00%', '−0,96%', '€ 37.289', 'Cedola bassa, accettabile a scadenza'],
        ['Spagna 2032',          '2032', '2,55%', '−1,39%', '€ 39.219', 'Cedola bassa, accettabile a scadenza'],
        ['Liquidità € 95k',      '—',    '~0%',   '—',      '€ 95.002', 'Rendimento nullo — da impiegare subito'],
    ], [cw*0.19, cw*0.08, cw*0.08, cw*0.09, cw*0.13, cw*0.43],
    [('TEXTCOLOR',(3,1),(3,5), AMBER), ('FONTNAME',(3,1),(3,5),'Helvetica-Bold'),
     ('TEXTCOLOR',(4,6),(4,6), RED_SOFT),('FONTNAME',(4,6),(4,6),'Helvetica-Bold')])
    story.append(mon)
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph("3c.  Posizioni che Funzionano Bene  🟢", ST['h2']))
    good = make_table([
        ['Strumento',            'Tipo',          'Perf.',   'Valore',     'Nota'],
        ['BASE BONDS VALUE',     'Fondo obbl.',   '+80,02%', '€ 146.748', 'Plusvalenza latente ~€ 65k — non vendere'],
        ['BASE FLEX LOW RE C',   'Fondo fless.',  '+39,79%', '€ 114.401', 'Plusvalenza latente ~€ 32k — non vendere'],
        ['iShares MSCI World H', 'ETF azionario', '+26,84%', '€ 62.369',  'Ottimo strumento core — da incrementare'],
        ['Fresenius 2032',       'Bond corp.',    '+11,65%', '€ 44.158',  'Cedola 3%, rating BBB, scadenza ragionevole'],
        ['Porsche 2028',         'Bond corp.',    '−1,13%',  '€ 47.203',  'Cedola 4,5%, breve scadenza, solido'],
        ['ADB 2035',             'Sovrannazionale','−1,93%', '€ 39.078',  'Rating AAA, cedola 2,875%'],
        ['BMW 2034',             'Bond corp.',    '−1,81%',  '€ 39.182',  'Rating A, cedola 3,375%'],
        ['Oro',                  'Metallo',       '+4,26%',  '€ 45.742',  'Buona copertura anti-inflazione'],
    ], [cw*0.21, cw*0.17, cw*0.10, cw*0.15, cw*0.37],
    [('TEXTCOLOR',(2,1),(2,3), GREEN_SOFT), ('FONTNAME',(2,1),(2,3),'Helvetica-Bold')])
    story.append(good)

    # ── 4. PROBLEMI STRUTTURALI ────────────────────────────────────────────
    story.append(PageBreak())
    story.append(Paragraph("4. Problemi Strutturali del Portafoglio", ST['h1']))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=8))

    for title, text in [
        ("A) Duration eccessiva per l'età",
         "Molte obbligazioni scadono tra 10 e 25+ anni. Una persona di 70 anni non dovrebbe avere "
         "una duration media superiore a 5–7 anni. La duration media stimata del portafoglio "
         "obbligazionario supera i <b>10 anni</b>, esponendo il capitale a significativo rischio "
         "di tasso d'interesse e rendendo impossibile il recupero a pari entro l'orizzonte di vita."),
        ("B) Cedole pre-2022 sotto il mercato",
         "I bond emessi nell'era dei tassi zero (2013–2022) hanno cedole dello 0,5%–1,875%, oggi "
         "inefficienti rispetto ai tassi correnti (3–4%). Queste posizioni rimarranno "
         "strutturalmente sotto la pari fino a scadenza, con perdite in conto capitale latenti "
         "che non verranno recuperate."),
        ("C) Azionario reale insufficiente",
         "Solo il <b>10,4%</b> del portafoglio è investito in strumenti azionari reali (ETF + azioni "
         "dirette). Con un'inflazione strutturale al 2–3%, un portafoglio così sbilanciato sui bond "
         "rischia di non battere l'inflazione nel tempo, erodendo il potere d'acquisto in modo "
         "silenzioso."),
        ("D) Liquidità improduttiva",
         "€ 95.002 (8,8% del patrimonio) sono probabilmente giacenti su conto corrente a "
         "rendimento nullo o quasi. Ai tassi attuali, impiegare questa somma in un fondo monetario "
         "EUR genererebbe un rendimento aggiuntivo stimato di <b>€ 2.500–3.000 all'anno</b>."),
        ("E) Concentrazione e opacità dei fondi SICAV",
         "BASE BONDS VALUE e BASE FLEX LOW insieme rappresentano <b>€ 261.149 (24,3%)</b> del "
         "portafoglio. Nonostante le ottime performance storiche (+80% e +40%), è necessario "
         "verificare TER, composizione sottostante e commissioni di retrocessione eventualmente "
         "percepite dalla banca depositaria."),
    ]:
        story.append(KeepTogether([
            Paragraph(f"<b>{title}</b>", ST['body_bold']),
            Spacer(1, 3),
            Paragraph(text, ST['body']),
            Spacer(1, 10),
        ]))

    # ── 5. PIANO D'AZIONE ─────────────────────────────────────────────────
    story.append(Paragraph("5. Piano d'Azione Consigliato", ST['h1']))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=8))

    def act_row(pri, azione, importo, reimpiego, pri_color):
        return [
            Paragraph(pri, ParagraphStyle('pri', fontSize=11, leading=14, alignment=TA_CENTER)),
            pc(azione),
            pc(importo),
            pc(reimpiego),
        ]

    act_data = [
        [pc('Pri.', True), pc('Azione', True), pc('Importo', True), pc('Reimpiego consigliato', True)],
        act_row('🔴', 'Vendere Rabobank Perpetual 2099',
                '€ 56.883 (+€ 4.320 gain)', 'Bond IG 3–5 anni, cedola ≥ 3,5%', RED_SOFT),
        act_row('🔴', 'Vendere EU 2051',
                '€ 19.219', 'Fondo monetario EUR o BTP 2028', RED_SOFT),
        act_row('🔴', 'Vendere Germania 2038 + BASF 2037 + Slovacchia 2037',
                '€ 100.336', 'Bond 3–7 anni, cedola > 3%', RED_SOFT),
        act_row('🔴', 'Impiegare liquidità € 95k',
                '€ 95.002', 'Fondo monetario EUR (yield ~3%) o BTP breve', RED_SOFT),
        act_row('🟡', 'Vendere RWE 2028 (cedola 0,5%)',
                '€ 28.269', 'Bond breve a cedola di mercato', AMBER),
        act_row('🟡', 'Aumentare ETF azionario globale',
                'Con ricavati parziali', 'Incrementare iShares MSCI World (IE00B441G979)', AMBER),
        act_row('🟢', 'Non toccare BASE BONDS VALUE e BASE FLEX LOW',
                '€ 261.149', 'Plusvalenze latenti ~€ 97k — evitare tassazione', GREEN_SOFT),
    ]

    act = Table(act_data, colWidths=[cw*0.06, cw*0.36, cw*0.18, cw*0.40])
    act.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, 0),  NAVY),
        ('ROWBACKGROUNDS',(0, 1), (-1, -1), [WHITE, LIGHT_BG]),
        ('GRID',          (0, 0), (-1, -1), 0.4, BORDER),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('ALIGN',         (0, 0), (0, -1),  'CENTER'),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LEFTPADDING',   (0, 0), (-1, -1), 7),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 7),
    ]))
    story.append(act)
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        "<b>Impatto stimato:</b> liberare ~€ 300k da posizioni inefficienti e reimpiegarli "
        "in strumenti con duration appropriata potrebbe portare il rendimento medio del "
        "portafoglio obbligazionario dall'attuale <b>~2,0%</b> a circa <b>3,2–3,8%</b>, "
        "con una riduzione significativa del rischio duration.",
        ST['body']))

    # ── 6. SWOT ────────────────────────────────────────────────────────────
    story.append(PageBreak())
    story.append(Paragraph("6. Analisi SWOT — Cambio di Banca/Gestore", ST['h1']))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=8))

    sw = (W - 2*MARGIN) / 2

    def swot_p(title, items, tc=NAVY):
        txt = f"<b>{title}</b><br/><br/>" + "".join(f"• {i}<br/>" for i in items)
        return Paragraph(txt, ParagraphStyle('sw', fontSize=8.5, leading=13,
                         textColor=tc, fontName='Helvetica'))

    swot = Table([
        [swot_p("STRENGTHS — Punti di forza", [
            "Reset completo della strategia e profilo di rischio",
            "Possibilità di scegliere un gestore senior più allineato",
            "Rinegoziazione trasparente di tutte le commissioni",
            "Portafoglio più semplice e comprensibile",
            "Eliminazione di posizioni opache e strutturati costosi",
         ]),
         swot_p("WEAKNESSES — Punti di debolezza", [
            "Uscita dai fondi SICAV cristallizzerebbe ~€ 97k di plusvalenze tassabili",
            "Rischio di vendere in momenti sfavorevoli posizioni in guadagno",
            "Burocrazia: firme, procure, tempi stimati 2–4 mesi",
            "Perdita della continuità del rapporto bancario",
         ])],
        [swot_p("OPPORTUNITIES — Opportunità", [
            "Mercato competitivo: banche private cercano clienti > CHF 500k",
            "Accesso a prodotti meno costosi (ETF vs SICAV attivi)",
            "Trasferimento in natura: titoli trasferiti senza liquidarli (no tassazione)",
            "Scelta tra gestione advisory e discrezionale",
            "Onboarding assistito spesso incluso per patrimoni rilevanti",
         ]),
         swot_p("THREATS — Rischi", [
            "Rischio di cadere in una gestione analoga con gestore diverso",
            "Pressione commerciale verso nuovi strutturati nella nuova banca",
            "Implicazioni fiscali: consultare fiscalista svizzero prima di agire",
            "Soglie minime elevate di alcune banche private (raro a €1M+)",
         ])],
    ], colWidths=[sw, sw])

    swot.setStyle(TableStyle([
        ('BACKGROUND', (0,0),(0,0), colors.HexColor('#E8F0E9')),
        ('BACKGROUND', (1,0),(1,0), colors.HexColor('#FDECEA')),
        ('BACKGROUND', (0,1),(0,1), colors.HexColor('#E8F3FB')),
        ('BACKGROUND', (1,1),(1,1), colors.HexColor('#FEF9E7')),
        ('BOX',        (0,0),(-1,-1), 1.5, GOLD),
        ('INNERGRID',  (0,0),(-1,-1), 0.5,  BORDER),
        ('VALIGN',     (0,0),(-1,-1), 'TOP'),
        ('TOPPADDING', (0,0),(-1,-1), 12),
        ('BOTTOMPADDING',(0,0),(-1,-1), 12),
        ('LEFTPADDING',(0,0),(-1,-1), 10),
        ('RIGHTPADDING',(0,0),(-1,-1), 10),
    ]))
    story.append(swot)

    # ── 7. RACCOMANDAZIONI ────────────────────────────────────────────────
    story.append(Paragraph("7. Raccomandazioni Generali", ST['h1']))
    story.append(HRFlowable(width="100%", thickness=2, color=GOLD, spaceAfter=8))

    for title, text in [
        ("1. Trasparenza sui costi totali",
         "Richiedere alla banca il TER complessivo del portafoglio e l'estratto di tutte le "
         "commissioni di gestione. Su € 1.074.000, anche solo l'1% annuo equivale a "
         "<b>€ 10.744/anno</b>. La banca è obbligata a comunicarlo."),
        ("2. Aggiornare il profilo di rischio a «medio-basso»",
         "Il profilo «basso» è eccessivamente restrittivo e ha prodotto questo portafoglio "
         "mal strutturato. Con una pensione che copre le spese correnti, il capitale può "
         "tollerare una duration più breve e un'esposizione azionaria maggiore — entrambe "
         "necessarie per battere l'inflazione nel tempo."),
        ("3. Accorciare la duration obbligazionaria — priorità assoluta",
         "Non significa vendere tutto, ma eliminare i bond con cedole irrisorie (0,5%–1,875%) "
         "e scadenze oltre i 10 anni. Questa azione migliorerebbe strutturalmente il portafoglio "
         "riducendo il rischio senza aumentare la volatilità percepita."),
        ("4. Impiegare immediatamente la liquidità",
         "€ 95.000 fermi sul conto rappresentano circa <b>€ 2.500–3.000/anno</b> di mancato "
         "rendimento. Un fondo monetario EUR o BTP 2026–2028 sono una soluzione immediata "
         "e a basso rischio."),
        ("5. Richiedere un referente senior o gestore di backup",
         "La mancata responsività del gestore attuale è inaccettabile per un patrimonio di "
         "questa dimensione. La cliente ha diritto a un interlocutore di maggiore esperienza."),
        ("6. Privilegiare il trasferimento in natura se si cambia banca",
         "Trasferire i titoli senza liquidarli (Depot-Übertragung) evita di cristallizzare "
         "le plusvalenze latenti sui fondi BASE (~€ 97k) e di dover rientrare sul mercato. "
         "La maggior parte delle banche svizzere lo accetta senza costi aggiuntivi."),
        ("7. Semplicità come valore di gestione",
         "23 posizioni sono troppe per una gestione efficace e trasparente. Un portafoglio "
         "ben costruito a questo livello patrimoniale dovrebbe stare su <b>8–12 strumenti</b> "
         "con logica chiara, costi contenuti e monitoraggio semplice."),
    ]:
        story.append(KeepTogether([
            Paragraph(f"<b>{title}</b>", ST['body_bold']),
            Spacer(1, 3),
            Paragraph(text, ST['body']),
            Spacer(1, 9),
        ]))

    # ── DISCLAIMER ─────────────────────────────────────────────────────────
    story.append(Spacer(1, 0.8*cm))
    story.append(HRFlowable(width="100%", thickness=0.5, color=MID_GREY, spaceAfter=6))
    story.append(Paragraph(
        "<b>AVVERTENZA LEGALE</b> — Il presente documento ha carattere puramente informativo "
        "e non costituisce consulenza finanziaria, offerta o sollecitazione all'investimento "
        "ai sensi della normativa vigente. Le analisi e le raccomandazioni sono basate sui "
        "dati forniti alla data di riferimento indicata e non tengono conto dell'intera "
        "situazione patrimoniale, fiscale e personale del destinatario. Prima di adottare "
        "qualsiasi decisione di investimento si raccomanda di consultare un consulente "
        "finanziario indipendente e, per gli aspetti fiscali, un professionista abilitato "
        "in Svizzera. I rendimenti passati non sono garanzia di rendimenti futuri.",
        ST['disclaimer']))

    doc.build(story)
    print(f"✓ PDF generato: {path}")


build_pdf("/home/user/Finanza-01/analisi_patrimoniale.pdf")
