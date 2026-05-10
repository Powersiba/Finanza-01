from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, NextPageTemplate,
    Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from datetime import date

# ── Palette ──────────────────────────────────────────────────────────────────
NAVY      = colors.HexColor('#1B2A4A')
GOLD      = colors.HexColor('#C9A84C')
LIGHT_BG  = colors.HexColor('#F5F7FA')
MID_GREY  = colors.HexColor('#8C8C8C')
RED_SOFT  = colors.HexColor('#C0392B')
GREEN_SOFT= colors.HexColor('#1E7E34')
AMBER     = colors.HexColor('#E67E22')
WHITE     = colors.white
BORDER    = colors.HexColor('#D0D7E3')
BOX_GREEN = colors.HexColor('#E8F0E9')
BOX_RED   = colors.HexColor('#FDECEA')
BOX_BLUE  = colors.HexColor('#E8F3FB')
BOX_AMBER = colors.HexColor('#FEF9E7')

W, H   = A4
MARGIN = 2 * cm
CW     = W - 2 * MARGIN   # usable content width

# ── Stili ────────────────────────────────────────────────────────────────────
def ps(name, **kw):
    base = ParagraphStyle(name, fontName='Helvetica', fontSize=9,
                          leading=13, textColor=colors.HexColor('#2C2C2C'))
    for k, v in kw.items():
        setattr(base, k, v)
    return base

H1   = ps('h1', fontSize=14, textColor=NAVY, fontName='Helvetica-Bold',
           leading=18, spaceBefore=16, spaceAfter=5)
H2   = ps('h2', fontSize=10.5, textColor=NAVY, fontName='Helvetica-Bold',
           leading=14, spaceBefore=10, spaceAfter=3)
H3   = ps('h3', fontSize=9.5, textColor=NAVY, fontName='Helvetica-Bold',
           leading=13, spaceBefore=7, spaceAfter=2)
BODY = ps('body', alignment=TA_JUSTIFY, leading=14)
BOLD = ps('bold', fontName='Helvetica-Bold', textColor=NAVY)
DISC = ps('disc', fontSize=7.5, textColor=MID_GREY,
           leading=11, alignment=TA_JUSTIFY)
CELL = ps('cell')
CELLB= ps('cellb', fontName='Helvetica-Bold')
CELLN= ps('celln', textColor=NAVY, fontName='Helvetica-Bold')
CELLW= ps('cellw', textColor=WHITE, fontName='Helvetica-Bold')

def p(text, style=None):
    return Paragraph(text, style or BODY)

def pb(text):
    return Paragraph(text, BOLD)

def pc(text, bold=False, color=None):
    st = ps('_c', fontName='Helvetica-Bold' if bold else 'Helvetica',
            fontSize=8.5, leading=12,
            textColor=color or colors.HexColor('#2C2C2C'))
    return Paragraph(str(text), st)

# ── Tabella helper ────────────────────────────────────────────────────────────
def tbl(data, widths, extra=None):
    t = Table(data, colWidths=widths, repeatRows=1)
    style = [
        ('BACKGROUND',    (0,0), (-1,0),  NAVY),
        ('TEXTCOLOR',     (0,0), (-1,0),  WHITE),
        ('FONTNAME',      (0,0), (-1,0),  'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('LEADING',       (0,0), (-1,-1), 12),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [WHITE, LIGHT_BG]),
        ('GRID',          (0,0), (-1,-1), 0.35, BORDER),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING',    (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',   (0,0), (-1,-1), 6),
        ('RIGHTPADDING',  (0,0), (-1,-1), 6),
    ]
    if extra:
        style.extend(extra)
    t.setStyle(TableStyle(style))
    return t

def section_rule():
    return HRFlowable(width='100%', thickness=2, color=GOLD, spaceAfter=8)

def sub_rule():
    return HRFlowable(width='100%', thickness=0.5, color=BORDER,
                      spaceBefore=4, spaceAfter=4)

def sp(n=0.3):
    return Spacer(1, n * cm)

# ── Riquadro colorato ─────────────────────────────────────────────────────────
def colored_box(title, body_text, bg):
    inner = Table(
        [[p(f'<b>{title}</b><br/>{body_text}',
            ps('_box', fontSize=8.5, leading=13,
               textColor=NAVY, alignment=TA_JUSTIFY))]],
        colWidths=[CW])
    inner.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,-1), bg),
        ('BOX',           (0,0), (-1,-1), 0.8, GOLD),
        ('TOPPADDING',    (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING',   (0,0), (-1,-1), 10),
        ('RIGHTPADDING',  (0,0), (-1,-1), 10),
    ]))
    return inner

# ── SWOT discorsivo ───────────────────────────────────────────────────────────
def swot_box(s_text, w_text, o_text, t_text):
    cell_style = ps('_swot', fontSize=8.5, leading=13,
                    textColor=NAVY, alignment=TA_JUSTIFY)
    def cell(label, txt, bg):
        return Table([[Paragraph(f'<b>{label}</b><br/>{txt}', cell_style)]],
                     colWidths=[CW/2 - 0.15*cm])

    half = CW / 2 - 0.1*cm
    top = Table(
        [[Paragraph(f'<b>✔ Punti di forza</b><br/>{s_text}', cell_style),
          Paragraph(f'<b>✖ Punti di debolezza</b><br/>{w_text}', cell_style)]],
        colWidths=[half, half])
    bot = Table(
        [[Paragraph(f'<b>◆ Opportunità</b><br/>{o_text}', cell_style),
          Paragraph(f'<b>▲ Rischi</b><br/>{t_text}', cell_style)]],
        colWidths=[half, half])

    def style_tbl(t, bg1, bg2):
        t.setStyle(TableStyle([
            ('BACKGROUND',    (0,0), (0,0), bg1),
            ('BACKGROUND',    (1,0), (1,0), bg2),
            ('BOX',           (0,0), (-1,-1), 1, GOLD),
            ('INNERGRID',     (0,0), (-1,-1), 0.5, BORDER),
            ('TOPPADDING',    (0,0), (-1,-1), 8),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('LEFTPADDING',   (0,0), (-1,-1), 8),
            ('RIGHTPADDING',  (0,0), (-1,-1), 8),
            ('VALIGN',        (0,0), (-1,-1), 'TOP'),
        ]))
        return t

    style_tbl(top, BOX_GREEN, BOX_RED)
    style_tbl(bot, BOX_BLUE,  BOX_AMBER)
    return [top, sp(0.08), bot]

# ── Header / Footer ──────────────────────────────────────────────────────────
def draw_cover(c, doc):
    c.saveState()
    c.setFillColor(NAVY)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.rect(0, H - 14, W, 14, fill=1, stroke=0)
    c.rect(0, 0,      W, 10, fill=1, stroke=0)
    c.setStrokeColor(GOLD); c.setLineWidth(0.8)
    c.line(2*cm, H*0.455, W-2*cm, H*0.455)
    c.line(2*cm, H*0.445, W-2*cm, H*0.445)

    c.setFont('Helvetica', 8)
    c.setFillColor(colors.HexColor('#AAAAAA'))
    c.drawString(MARGIN, H - 10, 'ANALISI INDIPENDENTE — RISERVATO')

    c.setFont('Helvetica-Bold', 26)
    c.setFillColor(WHITE)
    c.drawCentredString(W/2, H*0.60, 'ALTERNATIVE DI GESTIONE')
    c.setFont('Helvetica-Bold', 18)
    c.drawCentredString(W/2, H*0.555, 'PATRIMONIALE IN SVIZZERA')

    c.setFont('Helvetica', 13)
    c.setFillColor(GOLD)
    c.drawCentredString(W/2, H*0.505,
        'Opzioni, IAM ticinesi, SWOT e retrocessioni')

    c.setStrokeColor(GOLD); c.setLineWidth(1)
    c.line(W/2-5*cm, H*0.468, W/2+5*cm, H*0.468)

    c.setFont('Helvetica-Bold', 11)
    c.setFillColor(WHITE)
    c.drawCentredString(W/2, H*0.43,
        'Patrimonio di riferimento:  € 1.074.460')
    c.setFont('Helvetica', 9.5)
    c.setFillColor(colors.HexColor('#CCCCCC'))
    c.drawCentredString(W/2, H*0.398,
        'Cliente: Svizzera, Ticino   |   Lingua: Italiano')

    # due riquadri centrati
    bw, bh, gap = 8*cm, 2.1*cm, 0.6*cm
    bx  = W/2 - (2*bw + gap)/2
    bx2 = bx + bw + gap
    by  = H * 0.30
    for box_x, lbl, val in [
        (bx,  'Data analisi portafoglio', '16 Aprile 2026'),
        (bx2, 'Report prodotto il',       date.today().strftime('%d %B %Y')),
    ]:
        c.setFillColor(colors.HexColor('#243556'))
        c.roundRect(box_x, by, bw, bh, 6, fill=1, stroke=0)
        c.setFont('Helvetica', 8.5); c.setFillColor(GOLD)
        c.drawCentredString(box_x + bw/2, by + bh - 0.65*cm, lbl)
        c.setFont('Helvetica-Bold', 11); c.setFillColor(WHITE)
        c.drawCentredString(box_x + bw/2, by + 0.3*cm, val)

    c.setFont('Helvetica', 7.5)
    c.setFillColor(colors.HexColor('#888888'))
    c.drawCentredString(W/2, 1.5*cm,
        'Documento riservato — Ad uso esclusivo del destinatario')
    c.restoreState()


def draw_page(c, doc):
    if doc.page == 1:
        return
    c.saveState()
    # header
    c.setFillColor(NAVY)
    c.rect(0, H-1.5*cm, W, 1.5*cm, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.rect(0, H-1.52*cm, W, 0.08*cm, fill=1, stroke=0)
    c.setFont('Helvetica-Bold', 8.5); c.setFillColor(WHITE)
    c.drawString(MARGIN, H-1.0*cm, 'ALTERNATIVE DI GESTIONE PATRIMONIALE — SVIZZERA')
    c.setFont('Helvetica', 8)
    c.drawRightString(W-MARGIN, H-1.0*cm, f'Pagina {doc.page}')
    # footer
    c.setFillColor(NAVY)
    c.rect(0, 0, W, 1.2*cm, fill=1, stroke=0)
    c.setFillColor(GOLD)
    c.rect(0, 1.18*cm, W, 0.06*cm, fill=1, stroke=0)
    c.setFont('Helvetica', 7.5)
    c.setFillColor(colors.HexColor('#AAAAAA'))
    c.drawCentredString(W/2, 0.45*cm,
        'Documento riservato — Ad uso esclusivo del destinatario — Maggio 2026')
    c.restoreState()


# ════════════════════════════════════════════════════════════════════════════
def build(path):
    doc = BaseDocTemplate(
        path, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=2.0*cm, bottomMargin=2.0*cm)

    cover_frame   = Frame(0, 0, W, H, leftPadding=0, rightPadding=0,
                          topPadding=0, bottomPadding=0)
    content_frame = Frame(MARGIN, 1.4*cm, CW, H-3.3*cm,
                          leftPadding=0, rightPadding=0,
                          topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id='Cover',   frames=[cover_frame],   onPage=draw_cover),
        PageTemplate(id='Content', frames=[content_frame], onPage=draw_page),
    ])

    S = []   # story
    S.append(NextPageTemplate('Content'))
    S.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════
    # 1. RIEPILOGO DELLA SITUAZIONE
    # ══════════════════════════════════════════════════════════════════════
    S.append(p('1. Perché Valutare un\'Alternativa', H1))
    S.append(section_rule())
    S.append(p(
        'La cliente è insoddisfatta della gestione da diversi anni: il portafoglio non cresce '
        'abbastanza, il gestore è poco responsivo e la struttura delle commissioni non è '
        'trasparente. Il patrimonio attuale di <b>€ 1.074.460</b> è detenuto presso una '
        'piccola banca privata svizzera in regime di gestione discrezionale. '
        'L\'analisi del portafoglio ha evidenziato una forte concentrazione obbligazionaria '
        '(68%), cedole pre-2022 inefficienti, bond a duration eccessiva e circa '
        '<b>€ 95.000 di liquidità improduttiva</b>. '
        'Il desiderio della cliente è mantenere il patrimonio in Svizzera, '
        'con un gestore di lingua italiana.'))
    S.append(sp())

    # panoramica
    ov = tbl([
        [pc('Opzione', True), pc('Costo annuo', True),
         pc('Minimo tipico', True), pc('Controllo cliente', True),
         pc('Adatta a questo caso', True)],
        [pc('Banca privata diversa (discrez.)'), pc('0,8–1,5%'),
         pc('CHF 500k'), pc('Basso'),
         pc('⚠ Stesso modello')],
        [pc('Gestore indip. (IAM) ★', True), pc('0,5–1,0%', True),
         pc('CHF 250k', True), pc('Alto', True),
         pc('✅ Ottima', True)],
        [pc('Mandato advisory'), pc('0,3–0,8%'),
         pc('CHF 500k'), pc('Molto alto'),
         pc('✅ Buona')],
        [pc('Multi-family office'), pc('0,5–1,0%'),
         pc('CHF 2–5M'), pc('Alto'),
         pc('⚠ Soglia alta')],
        [pc('Robo-advisor svizzero'), pc('0,25–0,5%'),
         pc('CHF 0–50k'), pc('Medio'),
         pc('⚠ Troppo impersonale')],
    ], [CW*0.28, CW*0.14, CW*0.15, CW*0.17, CW*0.26])
    S.append(ov)

    # ══════════════════════════════════════════════════════════════════════
    # 2. LE CINQUE OPZIONI CON SWOT DISCORSIVA
    # ══════════════════════════════════════════════════════════════════════
    S.append(p('2. Le Cinque Opzioni — Descrizione e SWOT', H1))
    S.append(section_rule())

    # ── 2.1 Banca privata diversa ─────────────────────────────────────────
    S.append(KeepTogether([
        p('2.1  Banca privata svizzera diversa (mandato discrezionale)', H2),
        sub_rule(),
        p('Si delega la gestione a un istituto privato di maggiore reputazione, '
          'mantenendo lo stesso modello (la banca compra e vende a nome del cliente). '
          'Esempi: <b>Julius Bär, Lombard Odier, Pictet, Vontobel, EFG International, '
          'Mirabaud, Bordier &amp; Cie, Banque Syz</b>. '
          'Il vantaggio principale è il brand riconoscibile e la struttura solida; '
          'lo svantaggio strutturale è che il modello rimane lo stesso: '
          'la banca tende a preferire i propri prodotti o quelli che le garantiscono '
          'retrocessioni, e il conflitto di interessi non scompare con il cambio di logo.'),
        sp(0.3),
    ]))
    S.extend(swot_box(
        'Brand solido e riconoscibile. Struttura regolamentata e stabile. '
        'Servizi accessori completi (conto, credito, successione, fiscalità). '
        'Continuità garantita nel tempo.',
        'Stesso modello della banca attuale: conflitti di interesse strutturali, '
        'retrocessioni su prodotti propri, gestore che può cambiare senza preavviso. '
        'Costi complessivi elevati (1,2–1,8% annuo).',
        'Possibilità di negoziare le commissioni, richiedere un gestore senior '
        'e passare a un mandato advisory. Alcune banche offrono ora politiche '
        'più trasparenti sulle retrocessioni.',
        'Rischio concreto di ripetere l\'esperienza attuale con un gestore diverso '
        'ma lo stesso schema. Soglie minime elevate (Pictet: CHF 1M+).'))
    S.append(sp())

    # ── 2.2 IAM ──────────────────────────────────────────────────────────
    S.append(p('2.2  Gestore Patrimoniale Indipendente (IAM) ★ Opzione consigliata', H2))
    S.append(sub_rule())
    S.append(p(
        'Un IAM è un professionista o boutique <b>separato dalla banca</b>: gestisce il '
        'portafoglio ma i titoli rimangono custoditi presso una banca depositaria scelta '
        'dal cliente (es. Swissquote, Cornèr Banca, Julius Bär). '
        'Dal <b>2023 tutti gli IAM svizzeri devono essere autorizzati FINMA</b> '
        '(Legge sugli istituti finanziari, FinIA) — una garanzia in più rispetto al passato. '
        'Il gestore conosce il cliente di persona, non ha incentivi a vendere prodotti '
        'costosi e il costo totale — fee IAM più fee banca depositaria — è generalmente '
        'inferiore a quello di una banca privata tradizionale.'))
    S.append(sp(0.3))
    S.extend(swot_box(
        'Nessun conflitto di interesse: l\'IAM non percepisce retrocessioni dai prodotti '
        'che acquista per il cliente. Regolamentato FINMA. Servizio altamente personalizzato '
        'con gestore dedicato. Costi totali inferiori (0,5–1,0%). '
        'Il cliente sceglie la banca depositaria, separando custodia e gestione.',
        'Struttura piccola: rischio di continuità se il gestore lascia o va in pensione. '
        'Meno servizi accessori (fiscalità, successione) rispetto a una banca completa. '
        'Nessuna reputazione pubblica verificabile — le recensioni online non esistono '
        'in questo settore.',
        'Il nuovo quadro regolatorio FINMA (2023) ha eliminato gli operatori non autorizzati, '
        'rendendo il mercato più pulito. Trasferimento in natura possibile: i titoli si '
        'spostano senza vendite, evitando tassazione immediata sulle plusvalenze.',
        'Qualità molto variabile tra boutique — la due diligence è essenziale. '
        'Circa l\'8% delle domande FINMA è stato ritirato: non tutti hanno superato '
        'i requisiti. Il caso WIP Finance (Ticino, 2024) ricorda che anche un\'autorizzazione '
        'FINMA non azzera il rischio operativo.'))
    S.append(sp())

    # ── 2.3 Mandato advisory ──────────────────────────────────────────────
    S.append(KeepTogether([
        p('2.3  Mandato Advisory', H2),
        sub_rule(),
        p('Invece di delegare completamente, la cliente <b>approva ogni operazione</b> '
          'proposta dal gestore. Può essere attivato anche presso la banca attuale, '
          'ma funziona meglio abbinato a un IAM fee-only. '
          'Richiede coinvolgimento attivo ma offre il massimo controllo.'),
        sp(0.3),
    ]))
    S.extend(swot_box(
        'Massimo controllo: nessuna operazione avviene senza approvazione. '
        'Costo inferiore al mandato discrezionale. La cliente impara e comprende '
        'il proprio portafoglio nel tempo.',
        'Richiede tempo e coinvolgimento attivo. Rischio di blocco decisionale '
        'nei momenti di mercato rapidi. Alcune banche usano il "mandato advisory" '
        'pur mantenendo le retrocessioni — verificare sempre per iscritto.',
        'Ottima soluzione ibrida: il consulente propone, la cliente decide. '
        'Può essere il primo passo prima di passare a una gestione delegata '
        'con un IAM di fiducia.',
        'Se la cliente non ha familiarità con i mercati può essere fonte di stress. '
        'L\'effetto benefico dipende molto dalla qualità delle proposte del consulente.'))
    S.append(sp())

    # ── 2.4 Multi-family office ───────────────────────────────────────────
    S.append(KeepTogether([
        p('2.4  Multi-Family Office (MFO)', H2),
        sub_rule(),
        p('Un MFO serve più famiglie benestanti con un servizio quasi da family office '
          'privato: gestione, pianificazione successoria, fiscalità, reporting consolidato. '
          'Esempi svizzeri: <b>Stonehage Fleming</b> (Ginevra), <b>Marcuard Family Office</b>, '
          '<b>Abelo</b> (Zurigo). '
          'È la soluzione più completa ma richiede patrimoni tipicamente superiori a CHF 2–5M.'),
        sp(0.3),
    ]))
    S.extend(swot_box(
        'Servizio olistico: patrimonio, successione, fiscalità, immobili, tutto coordinato. '
        'Totale indipendenza dai prodotti — fee-only strutturalmente. '
        'Visione di lungo periodo, spesso multi-generazionale.',
        'Soglia minima tipica: CHF 2–5 milioni — il portafoglio attuale è al limite '
        'inferiore. Costi complessivi più elevati in valore assoluto. '
        'Pochi operatori di qualità in Svizzera italiana.',
        'Se il patrimonio complessivo include immobili o altri asset oltre al '
        'portafoglio finanziario, il MFO diventa la soluzione ideale. '
        'Alcuni MFO accettano clienti da CHF 1M con prospettiva di crescita.',
        'Pochi MFO operano in italiano in Ticino. '
        'Il rischio è pagare per servizi non necessari a questa fase della vita.'))
    S.append(sp())

    # ── 2.5 Robo-advisor ─────────────────────────────────────────────────
    S.append(KeepTogether([
        p('2.5  Robo-Advisor Svizzero', H2),
        sub_rule(),
        p('Piattaforme digitali che gestiscono il portafoglio algoritmicamente su base ETF. '
          'Esempi svizzeri: <b>True Wealth</b> (Zurigo), <b>Selma Finance</b> (Zurigo), '
          '<b>Findependent</b> (Berna). Costi bassissimi ma nessun rapporto personale.'),
        sp(0.3),
    ]))
    S.extend(swot_box(
        'Costi bassissimi (0,25–0,5% totale). Portafogli costruiti su ETF puri, '
        'nessun conflitto di interesse. Trasparenza e reporting digitale eccellenti.',
        'Nessun rapporto personale — non adatto a una cliente che apprezza il contatto '
        'umano. Nessuna gestione di situazioni complesse (plusvalenze latenti, '
        'ottimizzazione fiscale, bond esistenti).',
        'Ottimo per una porzione limitata del portafoglio (€ 50–100k) '
        'come "core ETF a basso costo" da affiancare a un IAM.',
        'In caso di volatilità, nessun consulente umano disponibile. '
        'Non gestisce la complessità del portafoglio attuale.'))
    S.append(sp())

    # ══════════════════════════════════════════════════════════════════════
    # 3. IAM IN CANTON TICINO
    # ══════════════════════════════════════════════════════════════════════
    S.append(PageBreak())
    S.append(p('3. IAM in Canton Ticino — Lingua Italiana', H1))
    S.append(section_rule())
    S.append(p(
        'Il Ticino ospita circa il <b>20% di tutti i gestori patrimoniali indipendenti '
        'svizzeri</b>, con una forte concentrazione a Lugano. '
        'Tutti gli operatori citati di seguito sono autorizzati FINMA (verifica pubblica '
        'disponibile su finma.ch) e operano in lingua italiana. '
        '<b>Nota importante:</b> le recensioni pubbliche online non esistono in questo '
        'settore — la clientela è discreta per natura e il settore vive di referenze '
        'private. L\'assenza di recensioni non è un segnale negativo ma la norma.'))
    S.append(sp(0.3))

    iam_rows = [
        [pc('Società', True), pc('Fondata', True), pc('Note principali', True),
         pc('Punto di attenzione', True)],
        [pc('Finpromotion SA', True),
         pc('1972'),
         pc('La più longeva delle IAM ticinesi. Team di ~20 professionisti. '
            'Pubblica lettere mensili di analisi (trasparenza comunicativa). '
            'Una delle più grandi IAM indipendenti svizzere.'),
         pc('Verificare struttura commissioni e politica retrocessioni.')],
        [pc('Extrafid SA', True),
         pc('1990'),
         pc('Oltre 30 anni di storia. Membro ASG dal 1991. '
            'Approccio dichiarato: dinamico, flessibile e personalizzato '
            'in base al profilo di rischio del cliente.'),
         pc('Struttura piccola: verificare la continuità del team.')],
        [pc('FF Marcuard SA', True),
         pc('2010'),
         pc('Fondata da Fiorello L. Fiore (30+ anni in private banking). '
            'Dichiara esplicitamente di non percepire retrocessioni — '
            'fee-only documentato nella sezione regolamentare del sito.'),
         pc('Boutique di piccole dimensioni. Verificare il team di supporto.')],
        [pc('Swan Asset Management (SWAN AM)', True),
         pc('2008'),
         pc('Autorizzata FINMA art. 24 FinIA. Specializzata in mercati '
            'del credito globale con approccio a bassa volatilità. '
            'Sede a Lugano Paradiso.'),
         pc('Specializzazione nel credito: meno indicata per obiettivi '
            'di crescita azionaria.')],
        [pc('SWM SwissWealth Management SA', True),
         pc('1990'),
         pc('Parte del Managing Growth Group. Autorizzazione CISA come '
            'Fund Manager. Offre gestione + fiduciaria + fiscalità + trust: '
            'uno dei servizi più completi tra le IAM ticinesi.'),
         pc('Struttura più complessa: verificare che il servizio '
            'sia proporzionato alle esigenze.')],
        [pc('Custodia Wealth Management SA', True),
         pc('N/D'),
         pc('IAM indipendente autorizzata FINMA, supervisionata '
            'dall\'organismo AOOS SA. Meno informazioni pubbliche disponibili.'),
         pc('Approfondire in un colloquio diretto prima di valutare.')],
        [pc('DOLFID — Family Office', True),
         pc('N/D'),
         pc('Si posiziona come family office indipendente FINMA. '
            'Approccio olistico al patrimonio familiare, inclusa '
            'pianificazione successoria.'),
         pc('Verificare soglia minima e se il servizio è adatto '
            'a patrimoni da € 1M.')],
        [pc('Gruppo Cofis', True),
         pc('N/D'),
         pc('Gruppo multidisciplinare: contabilità, fiscalità, immobiliare '
            'e gestione patrimoniale. Non è una pura IAM ma offre un '
            'interlocutore unico per tutte le esigenze patrimoniali.'),
         pc('La gestione patrimoniale non è il core: verificare '
            'le competenze specifiche di investimento.')],
    ]
    S.append(tbl(iam_rows,
        [CW*0.22, CW*0.09, CW*0.43, CW*0.26]))
    S.append(sp(0.4))

    # warning box
    S.append(KeepTogether([
        colored_box('⛔  Caso da conoscere: WIP Finance (Ticino, 2024)',
            'Nel 2024 FINMA ha bloccato fondi presso WIP Finance, una società ticinese '
            'trasformata in gestore patrimoniale nel 2023 dopo l\'entrata in vigore del '
            'nuovo regime FinIA. Il caso riguarda 100.000 CHF inviati in modo sospetto. '
            'Non è tra gli IAM consigliati sopra, ma è un promemoria che anche '
            'un\'autorizzazione FINMA non azzera il rischio operativo. '
            'La due diligence rimane essenziale.',
            colors.HexColor('#FEF0EE')),
        sp(0.4),
    ]))

    # ── Come fare due diligence ───────────────────────────────────────────
    S.append(KeepTogether([
        p('Come fare due diligence senza recensioni online', H2),
        sub_rule(),
        p('Poiché le recensioni pubbliche non esistono, questi sono i cinque '
          'controlli pratici da fare prima di scegliere un IAM:'),
        sp(0.2),
    ]))
    dd = tbl([
        [pc('Check', True), pc('Come farlo', True)],
        [pc('Verifica FINMA'),
         pc('Cerca il nome nel registro pubblico su finma.ch → "Istituti autorizzati"')],
        [pc('Politica retrocessioni'),
         pc('Chiedere per iscritto: "Percepite retrocessioni dai prodotti che '
            'acquistate per me?" — deve essere documentato nel contratto')],
        [pc('Track record verificabile'),
         pc('Richiedere un report di performance degli ultimi 3–5 anni '
            'su un portafoglio benchmark analogo al proprio')],
        [pc('Struttura del team'),
         pc('Chi gestisce il conto? Chi lo sostituisce in caso di assenza? '
            'Quanti professionisti lavorano sulla clientela?')],
        [pc('Referenze dirette'),
         pc('Chiedere 2–3 nominativi di clienti esistenti disponibili '
            'a una telefonata informale (con consenso)')],
    ], [CW*0.25, CW*0.75])
    S.append(dd)

    # ══════════════════════════════════════════════════════════════════════
    # 4. RETROCESSIONI
    # ══════════════════════════════════════════════════════════════════════
    S.append(PageBreak())
    S.append(p('4. Cosa Sono le Retrocessioni (Kickback)', H1))
    S.append(section_rule())
    S.append(p(
        'Le retrocessioni sono uno dei meccanismi meno compresi — e più costosi — '
        'della gestione patrimoniale tradizionale. Capirle è fondamentale per '
        'valutare se il proprio gestore sta davvero lavorando nell\'interesse del cliente.'))
    S.append(sp(0.3))

    S.append(p('Il meccanismo in parole semplici', H2))
    S.append(sub_rule())
    S.append(p(
        'Un gestore patrimoniale può essere remunerato in due modi distinti. '
        'Nel modello <b>trasparente (fee-only)</b>, il cliente paga direttamente '
        'una commissione al gestore — ad esempio lo 0,8% annuo sul patrimonio gestito. '
        'Nel modello <b>con retrocessioni</b>, il gestore acquista per il cliente '
        'un fondo o prodotto finanziario e il produttore di quel fondo '
        'paga una commissione nascosta al gestore per averlo collocato. '
        'Questa commissione si chiama retrocessione — in tedesco <i>Retrozession</i>, '
        'in inglese <i>kickback</i>. Il cliente non la vede nell\'estratto conto perché '
        'viene pagata direttamente dal produttore al gestore, non dal conto del cliente.'))
    S.append(sp(0.3))

    S.append(KeepTogether([
        p('Un esempio concreto', H2),
        sub_rule(),
        colored_box('Scenario reale',
            'La banca propone due fondi obbligazionari con rendimento analogo:\n'
            '• Fondo A: costo totale (TER) 0,30% — nessuna retrocessione al gestore\n'
            '• Fondo B: costo totale (TER) 1,20% — retrocessione dello 0,50% al gestore\n\n'
            'Il gestore senza politica fee-only sceglierà quasi certamente il Fondo B, '
            'che però costa quattro volte di più al cliente. '
            'Il cliente non lo sa e non lo vedrà mai sull\'estratto conto.',
            LIGHT_BG),
        sp(0.3),
    ]))

    S.append(p('Il confronto in numeri', H2))
    S.append(sub_rule())
    ret = tbl([
        [pc('', True), pc('Con retrocessioni', True),
         pc('Fee-only (no retrocessioni)', True)],
        [pc('Come guadagna il gestore'),
         pc('Fee del cliente + commissioni dai produttori'),
         pc('Solo fee diretta del cliente')],
        [pc('Interesse del gestore'),
         pc('Vendere i prodotti più redditizi per lui'),
         pc('Scegliere i prodotti migliori per il cliente')],
        [pc('Trasparenza'),
         pc('Parziale — le retrocessioni restano nascoste'),
         pc('Totale — tutto documentato nel contratto')],
        [pc('Conflitto di interesse'),
         pc('Alto — strutturale nel modello'),
         pc('Nullo')],
        [pc('Costo reale stimato (su € 1.074.000)'),
         pc('~€ 16.000/anno (fee + retrocessioni nascoste)'),
         pc('~€ 8.600/anno (solo fee diretta)')],
    ], [CW*0.28, CW*0.36, CW*0.36],
    [('TEXTCOLOR',(2,5),(2,5), GREEN_SOFT),
     ('FONTNAME', (2,5),(2,5), 'Helvetica-Bold'),
     ('TEXTCOLOR',(1,5),(1,5), RED_SOFT),
     ('FONTNAME', (1,5),(1,5), 'Helvetica-Bold')])
    S.append(ret)
    S.append(sp(0.3))

    S.append(KeepTogether([
        p('L\'impatto nel tempo', H2),
        sub_rule(),
        colored_box('Risparmio cumulato in 10 anni',
            'Su € 1.074.000, il risparmio annuo stimato passando a un IAM fee-only '
            'è di circa € 7.400/anno. Reinvestendo questo risparmio al 4% annuo '
            'per 10 anni, il beneficio complessivo supera € 90.000 — '
            'quasi il 9% del patrimonio attuale, guadagnato senza alcun rischio aggiuntivo.',
            BOX_GREEN),
        sp(0.3),
    ]))

    S.append(p('La normativa svizzera', H2))
    S.append(sub_rule())
    S.append(p(
        'La legge svizzera sui servizi finanziari (LSF, in vigore dal 2020) '
        '<b>non vieta le retrocessioni</b>, ma impone che il gestore le dichiari '
        'al cliente e ottenga il suo consenso scritto per trattenerle. '
        'Nella pratica, molte banche fanno firmare al cliente un modulo generico '
        'di autorizzazione, spesso senza spiegare chiaramente di cosa si tratti. '
        'Un IAM con politica <b>no-retrocessioni certificata</b> rinuncia '
        'esplicitamente a questi pagamenti e lo documenta nel contratto di gestione. '
        'È il segnale più forte di allineamento degli interessi con il cliente.'))
    S.append(sp())

    # ══════════════════════════════════════════════════════════════════════
    # 5. RACCOMANDAZIONE FINALE
    # ══════════════════════════════════════════════════════════════════════
    S.append(p('5. Raccomandazione Finale', H1))
    S.append(section_rule())
    S.append(p(
        'Per questa specifica situazione — patrimonio € 1.074.000, cliente di lingua '
        'italiana, Ticino, insoddisfatta da anni, obiettivo di crescita reale — '
        'la combinazione ideale è un <b>IAM indipendente autorizzato FINMA</b> abbinato '
        'a una <b>banca depositaria separata</b> (es. Cornèr Banca, Swissquote '
        'o un istituto di fiducia). '
        'Il trasferimento in natura dei titoli esistenti evita la tassazione '
        'immediata sulle plusvalenze latenti (circa € 97.000 sui fondi BASE).'))
    S.append(sp(0.3))

    S.append(p('I tre IAM ticinesi da contattare per primi', H2))
    S.append(sub_rule())
    top3 = tbl([
        [pc('IAM', True), pc('Perché contattare per primo', True)],
        [pc('FF Marcuard SA', True),
         pc('Politica no-retrocessioni documentata pubblicamente sul sito. '
            'Fondatore con 30+ anni di esperienza in private banking. '
            'Boutique con forte allineamento agli interessi del cliente.')],
        [pc('Finpromotion SA', True),
         pc('La più longeva (1972) e strutturata delle IAM ticinesi. '
            'Pubblica analisi mensili — segnale di cultura finanziaria solida. '
            'Team di 20 professionisti garantisce continuità.')],
        [pc('SWM SwissWealth Management', True),
         pc('Servizio integrato gestione + fiduciaria + fiscalità. '
            'Utile se si vuole un interlocutore unico per tutte le '
            'questioni patrimoniali, inclusa la pianificazione successoria.')],
    ], [CW*0.28, CW*0.72])
    S.append(top3)
    S.append(sp(0.3))

    S.append(KeepTogether([
        p('Le domande chiave da porre al colloquio esplorativo (gratuito)', H2),
        sub_rule(),
        p('• <b>Come siete remunerati?</b> Percepite retrocessioni o lavorate fee-only?<br/>'
          '• <b>Qual è il vostro benchmark?</b> Con cosa confrontate le vostre performance?<br/>'
          '• <b>Posso vedere un esempio di reporting mensile?</b><br/>'
          '• <b>Chi gestisce il mio conto?</b> Chi mi sostituisce in caso di assenza?<br/>'
          '• <b>Siete iscritti all\'albo FINMA?</b> (verificare su finma.ch)<br/>'
          '• <b>Potete fare il trasferimento in natura</b> senza costringermi a vendere?'),
        sp(0.5),
    ]))

    # ── DISCLAIMER ────────────────────────────────────────────────────────
    S.append(HRFlowable(width='100%', thickness=0.5, color=MID_GREY, spaceAfter=6))
    S.append(p(
        '<b>AVVERTENZA LEGALE</b> — Il presente documento ha carattere puramente '
        'informativo e non costituisce consulenza finanziaria, offerta o sollecitazione '
        'all\'investimento ai sensi della normativa vigente. Le analisi e le '
        'raccomandazioni sono basate su fonti pubbliche disponibili e non tengono conto '
        'dell\'intera situazione patrimoniale, fiscale e personale del destinatario. '
        'Prima di adottare qualsiasi decisione si raccomanda di consultare un consulente '
        'finanziario indipendente e un professionista fiscale abilitato in Svizzera. '
        'I rendimenti passati non sono garanzia di rendimenti futuri.',
        DISC))

    doc.build(S)
    print(f'✓ PDF generato: {path}')


build('/home/user/Finanza-01/alternative_gestione.pdf')
