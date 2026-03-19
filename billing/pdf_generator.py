from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import ( SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT


def generate_invoice_pdf(invoice):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=15*mm,
        bottomMargin=20*mm,
        leftMargin=15*mm,
        rightMargin=15*mm,
    )

    styles = getSampleStyleSheet()
    story = []

    # ----- Colours ------------------------------------------------
    NAVY  = colors.HexColor('#1a237e')
    WHITE = colors.white
    LIGHT = colors.HexColor('#f0f2f8')
    GRAY  = colors.HexColor('#757575')

    # ---- Custom styles --------------------------------------------
    title_style = ParagraphStyle(
        'title', fontSize=20, textColor=NAVY,
        fontName='Helvetica-Bold', spaceAfter=2
    )
    normal_style = ParagraphStyle(
        'normal_custom', fontSize=9,
        fontName='Helvetica', spaceAfter=2
    )
    right_style = ParagraphStyle(
        'right', fontSize=9,
        fontName='Helvetica',
        alignment=TA_RIGHT
    )
    bold_style = ParagraphStyle(
        'bold', fontSize=9,
        fontName='Helvetica-Bold'
    )

    biz = invoice.business
    cust = invoice.customer

    # ----- Header: Business name + TAX INVOICE -------------------------------
    header_data = [[
        Paragraph(f'<b>{biz.name}</b>', title_style),
        Paragraph('<b>TAX INVOICE</b>', ParagraphStyle(
            'inv_title', fontSize=18, textColor=NAVY,
            fontName='Helvetica-Bold', alignment=TA_RIGHT
        )),
    ]]
    header_table = Table(header_data, colWidths=[95*mm, 85*mm])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(header_table)
    story.append(HRFlowable(
        width='100%', thickness=2, color=NAVY, spaceAfter=4
    ))

    # ----- Business info + Invoice info -----------------------------------------------------------
    biz_text = f"""
        {biz.address}, {biz.city} - {biz.pincode}<br/>
        <b>GSTIN:</b> {biz.gstin or 'N/A'}<br/>
        <b>Phone:</b> {biz.phone}
        {'  <b>Email:</b> ' + biz.email if biz.email else ''}
    """
    inv_text = f"""
        <b>Invoice No:</b> {invoice.invoice_number}<br/>
        <b>Date:</b> {invoice.invoice_date.strftime('%d %b %Y')}<br/>
        <b>Due Date:</b> {invoice.due_date.strftime('%d %b %Y') if invoice.due_date else 'On Receipt'}<br/>
        <b>Status:</b> {invoice.get_status_display()}
    """
    info_data = [[
        Paragraph(biz_text, normal_style),
        Paragraph(inv_text, right_style),
    ]]
    info_table = Table(info_data, colWidths=[95*mm, 85*mm])
    story.append(info_table)
    story.append(Spacer(1, 4*mm))

    # ---- Bill To ---------------------------------------------------
    bill_text = f"""
        <b>Bill To:</b><br/>
        <b>{cust.name}</b><br/>
        {cust.address + '<br/>' if cust.address else ''}
        {cust.city + ' ' if cust.city else ''}
        {'<br/><b>GSTIN:</b> ' + cust.gstin if cust.gstin else ''}
        {'  <b>Phone:</b> ' + cust.phone if cust.phone else ''}
    """
    bill_table = Table(
        [[Paragraph(bill_text, normal_style)]],
        colWidths=[180*mm]
    )
    bill_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), LIGHT),
        ('BOX', (0, 0), (-1, -1), 0.5, NAVY),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(bill_table)
    story.append(Spacer(1, 4*mm))

    # ----- Line Items Table -----------------------------------
    items_header = [
        '#', 'Item / Description', 'HSN',
        'Qty', 'Unit', 'Rate (₹)', 'GST%', 'Amount (₹)'
    ]
    items_data = [items_header]

    for i, item in enumerate(invoice.items.all(), 1):
        items_data.append([
            str(i),
            item.description or item.product.name,
            item.product.hsn_code or '-',
            str(item.quantity),
            item.product.unit,
            f"{item.unit_price:,.2f}",
            f"{item.product.gst_rate}%",
            f"{item.line_total:,.2f}",
        ])

    col_widths = [
        8*mm, 55*mm, 15*mm,
        15*mm, 12*mm, 22*mm, 15*mm, 28*mm
    ]
    items_table = Table(items_data, colWidths=col_widths, repeatRows=1)
    items_table.setStyle(TableStyle([
        # Header row
        ('BACKGROUND',  (0, 0), (-1, 0), NAVY),
        ('TEXTCOLOR',   (0, 0), (-1, 0), WHITE),
        ('FONTNAME',    (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE',    (0, 0), (-1, 0), 8),
        # Data rows
        ('FONTSIZE',    (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT]),
        # Alignment
        ('ALIGN',       (3, 0), (-1, -1), 'RIGHT'),
        ('ALIGN',       (0, 0), (0, -1), 'CENTER'),
        # Grid
        ('GRID',        (0, 0), (-1, -1), 0.3, GRAY),
        ('PADDING',     (0, 0), (-1, -1), 4),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 4*mm))

    # --- Totals --------------------------------
    def money(val):
        return f"Rs. {val:,.2f}"

    totals_rows = [
        ['Subtotal', money(invoice.subtotal)],
    ]
    if invoice.discount_percent > 0:
        totals_rows.append([
            f'Discount ({invoice.discount_percent}%)',
            f'- {money(invoice.discount_amount)}'
        ])
    totals_rows.append(['Taxable Amount', money(invoice.taxable_amount)])

    if invoice.supply_type == 'intrastate':
        totals_rows.append(['CGST', money(invoice.cgst_amount)])
        totals_rows.append(['SGST', money(invoice.sgst_amount)])
    else:
        totals_rows.append(['IGST', money(invoice.igst_amount)])

    if invoice.round_off != 0:
        totals_rows.append(['Round Off', money(invoice.round_off)])

    totals_rows.append(['GRAND TOTAL', money(invoice.grand_total)])
    totals_rows.append(['Amount Paid', money(invoice.amount_paid)])
    totals_rows.append(['Balance Due', money(invoice.amount_due)])

    totals_table = Table(totals_rows, colWidths=[60*mm, 40*mm])
    totals_style = [
        ('ALIGN',    (0, 0), (-1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('PADDING',  (0, 0), (-1, -1), 3),
    ]

    # Grand total row styling
    grand_row = len(totals_rows) - 3
    totals_style += [
        ('LINEABOVE',   (0, grand_row), (-1, grand_row), 1, NAVY),
        ('FONTNAME',    (0, grand_row), (-1, grand_row), 'Helvetica-Bold'),
        ('FONTSIZE',    (0, grand_row), (-1, grand_row), 10),
        ('BACKGROUND',  (0, grand_row), (-1, grand_row), LIGHT),
        ('TEXTCOLOR',   (0, grand_row), (-1, grand_row), NAVY),
        # Balance due in red
        ('TEXTCOLOR',   (0, -1), (-1, -1), colors.red),
        ('FONTNAME',    (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]
    totals_table.setStyle(TableStyle(totals_style))

    # Right-align the totals table
    wrapper = Table(
        [['', totals_table]],
        colWidths=[80*mm, 100*mm]
    )
    story.append(wrapper)
    story.append(Spacer(1, 6*mm))

    # ------ Bank Details + Signature ------------------------
    bank_text = ''
    if biz.bank_name:
        bank_text = (
            f"<b>Bank Details:</b><br/>"
            f"Bank: {biz.bank_name}<br/>"
            f"A/C No: {biz.account_number}<br/>"
            f"IFSC: {biz.ifsc}"
        )

    sign_text = (
        f"<br/><br/><br/>"
        f"________________________<br/>"
        f"<b>Authorised Signatory</b><br/>"
        f"{biz.name}"
    )

    footer_data = [[
        Paragraph(bank_text, normal_style),
        Paragraph(sign_text, right_style),
    ]]
    footer_table = Table(footer_data, colWidths=[95*mm, 85*mm])
    story.append(footer_table)
    story.append(HRFlowable(
        width='100%', thickness=0.5, color=GRAY, spaceBefore=4
    ))

    # -----Notes & Terms ------------------------------
    if invoice.notes:
        story.append(Paragraph(
            f'<b>Notes:</b> {invoice.notes}', normal_style
        ))
    if invoice.terms:
        story.append(Paragraph(
            f'<b>Terms:</b> {invoice.terms}',
            ParagraphStyle('terms', fontSize=8, textColor=GRAY)
        ))

    # -------- Build PDF ------------------------------
    doc.build(story)
    buffer.seek(0)
    return buffer