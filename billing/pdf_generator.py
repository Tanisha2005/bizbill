# # # from io import BytesIO
# # # from reportlab.lib.pagesizes import A4
# # # from reportlab.lib import colors
# # # from reportlab.lib.units import mm
# # # from reportlab.platypus import (
# # #     SimpleDocTemplate, Table, TableStyle,
# # #     Paragraph, Spacer, HRFlowable, Image as RLImage
# # # )
# # # from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# # # from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
# # #
# # #
# # # def generate_invoice_pdf(invoice):
# # #     buffer = BytesIO()
# # #     doc = SimpleDocTemplate(
# # #         buffer,
# # #         pagesize=A4,
# # #         topMargin=15*mm,
# # #         bottomMargin=20*mm,
# # #         leftMargin=15*mm,
# # #         rightMargin=15*mm,
# # #     )
# # #
# # #     styles = getSampleStyleSheet()
# # #     story = []
# # #
# # #     NAVY  = colors.HexColor('#1a237e')
# # #     WHITE = colors.white
# # #     LIGHT = colors.HexColor('#f0f2f8')
# # #     GRAY  = colors.HexColor('#757575')
# # #     RED   = colors.HexColor('#c62828')
# # #
# # #     normal_style = ParagraphStyle(
# # #         'normal_custom',
# # #         fontSize=9,
# # #         fontName='Helvetica',
# # #         spaceAfter=2,
# # #         leading=14
# # #     )
# # #     right_style = ParagraphStyle(
# # #         'right',
# # #         fontSize=9,
# # #         fontName='Helvetica',
# # #         alignment=TA_RIGHT,
# # #         leading=14
# # #     )
# # #
# # #     biz  = invoice.business
# # #     cust = invoice.customer
# # #
# # #     # ── Blessing image at top center ──────────────────────────────
# # #     try:
# # #         blessing_img = RLImage('blessing.png', width=60*mm, height=15*mm)
# # #         blessing_table = Table(
# # #             [['', blessing_img, '']],
# # #             colWidths=[60*mm, 60*mm, 60*mm]
# # #         )
# # #         blessing_table.setStyle(TableStyle([
# # #             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
# # #             ('ALIGN',  (1, 0), (1, 0),  'CENTER'),
# # #         ]))
# # #         story.append(blessing_table)
# # #         story.append(Spacer(1, 2*mm))
# # #     except Exception as e:
# # #         print('Blessing image error:', e)
# # #
# # #     # ── Header: Logo + Business name LEFT, TAX INVOICE RIGHT ──────
# # #     try:
# # #         logo_img = RLImage('logo.png', width=20*mm, height=20*mm)
# # #         biz_name_para = Paragraph(
# # #             f'<font size="16" color="#1a237e"><b>{biz.name}</b></font>',
# # #             normal_style
# # #         )
# # #         logo_cell = Table(
# # #             [[logo_img, biz_name_para]],
# # #             colWidths=[22*mm, 88*mm]
# # #         )
# # #         logo_cell.setStyle(TableStyle([
# # #             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
# # #         ]))
# # #     except Exception as e:
# # #         print('Logo image error:', e)
# # #         logo_cell = Paragraph(
# # #             f'<font size="16" color="#1a237e"><b>{biz.name}</b></font>',
# # #             normal_style
# # #         )
# # #
# # #     header_data = [[
# # #         logo_cell,
# # #         Paragraph(
# # #             '<font size="16" color="#1a237e"><b>TAX INVOICE</b></font>',
# # #             ParagraphStyle(
# # #                 'inv_right',
# # #                 fontSize=16,
# # #                 fontName='Helvetica-Bold',
# # #                 alignment=TA_RIGHT,
# # #             )
# # #         ),
# # #     ]]
# # #     header_table = Table(header_data, colWidths=[110*mm, 70*mm])
# # #     header_table.setStyle(TableStyle([
# # #         ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
# # #     ]))
# # #     story.append(header_table)
# # #     story.append(HRFlowable(
# # #         width='100%', thickness=2, color=NAVY, spaceAfter=4
# # #     ))
# # #
# # #     # ── Business info + Invoice info ──────────────────────────────
# # #     biz_text = (
# # #         f"{biz.address}, {biz.city} - {biz.pincode}<br/>"
# # #         f"<b>GSTIN:</b> {biz.gstin or 'N/A'}<br/>"
# # #         f"<b>Phone:</b> {biz.phone}"
# # #     )
# # #     if biz.email:
# # #         biz_text += f"<br/><b>Email:</b> {biz.email}"
# # #     if biz.fssai:
# # #         biz_text += f"<br/><b>FSSAI:</b> {biz.fssai}"
# # #
# # #     inv_text = (
# # #         f"<b>Invoice No:</b> {invoice.invoice_number}<br/>"
# # #         f"<b>Date:</b> {invoice.invoice_date.strftime('%d %b %Y')}<br/>"
# # #         f"<b>Due Date:</b> "
# # #         f"{invoice.due_date.strftime('%d %b %Y') if invoice.due_date else 'On Receipt'}<br/>"
# # #         f"<b>Status:</b> {invoice.get_status_display()}"
# # #     )
# # #
# # #     info_data = [[
# # #         Paragraph(biz_text, normal_style),
# # #         Paragraph(inv_text, right_style),
# # #     ]]
# # #     info_table = Table(info_data, colWidths=[95*mm, 85*mm])
# # #     info_table.setStyle(TableStyle([
# # #         ('VALIGN', (0, 0), (-1, -1), 'TOP'),
# # #     ]))
# # #     story.append(info_table)
# # #     story.append(Spacer(1, 4*mm))
# # #
# # #     # ── Bill To ───────────────────────────────────────────────────
# # #     bill_text = f"<b>Bill To:</b><br/><b>{cust.name}</b><br/>"
# # #     if cust.address:
# # #         bill_text += f"{cust.address}<br/>"
# # #     if cust.city:
# # #         bill_text += f"{cust.city}<br/>"
# # #     if cust.gstin:
# # #         bill_text += f"<b>GSTIN:</b> {cust.gstin}<br/>"
# # #     if cust.phone:
# # #         bill_text += f"<b>Phone:</b> {cust.phone}"
# # #
# # #     bill_table = Table(
# # #         [[Paragraph(bill_text, normal_style)]],
# # #         colWidths=[180*mm]
# # #     )
# # #     bill_table.setStyle(TableStyle([
# # #         ('BACKGROUND', (0, 0), (-1, -1), LIGHT),
# # #         ('BOX',        (0, 0), (-1, -1), 0.5, NAVY),
# # #         ('PADDING',    (0, 0), (-1, -1), 8),
# # #     ]))
# # #     story.append(bill_table)
# # #     story.append(Spacer(1, 4*mm))
# # #
# # #     # ── Line Items Table ──────────────────────────────────────────
# # #     items_header = [
# # #         '#', 'Item / Description', 'HSN',
# # #         'Qty', 'Unit', 'Rate (Rs.)', 'GST%', 'Amount (Rs.)'
# # #     ]
# # #     items_data = [items_header]
# # #
# # #     for i, item in enumerate(invoice.items.all(), 1):
# # #         items_data.append([
# # #             str(i),
# # #             item.description or item.product.name,
# # #             item.product.hsn_code or '-',
# # #             str(item.quantity),
# # #             item.product.unit,
# # #             f"{item.unit_price:,.2f}",
# # #             f"{item.product.gst_rate}%",
# # #             f"{item.line_total:,.2f}",
# # #         ])
# # #
# # #     col_widths = [8*mm, 52*mm, 15*mm, 15*mm, 13*mm, 25*mm, 15*mm, 27*mm]
# # #     items_table = Table(items_data, colWidths=col_widths, repeatRows=1)
# # #     items_table.setStyle(TableStyle([
# # #         ('BACKGROUND',     (0, 0), (-1, 0),  NAVY),
# # #         ('TEXTCOLOR',      (0, 0), (-1, 0),  WHITE),
# # #         ('FONTNAME',       (0, 0), (-1, 0),  'Helvetica-Bold'),
# # #         ('FONTSIZE',       (0, 0), (-1, 0),  8),
# # #         ('FONTSIZE',       (0, 1), (-1, -1), 8),
# # #         ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT]),
# # #         ('ALIGN',          (3, 0), (-1, -1), 'RIGHT'),
# # #         ('ALIGN',          (0, 0), (0,  -1), 'CENTER'),
# # #         ('GRID',           (0, 0), (-1, -1), 0.3, GRAY),
# # #         ('PADDING',        (0, 0), (-1, -1), 4),
# # #         ('VALIGN',         (0, 0), (-1, -1), 'MIDDLE'),
# # #     ]))
# # #     story.append(items_table)
# # #     story.append(Spacer(1, 4*mm))
# # #
# # #     # ── Totals ────────────────────────────────────────────────────
# # #     def money(val):
# # #         return f"Rs. {val:,.2f}"
# # #
# # #     totals_rows = [['Subtotal', money(invoice.subtotal)]]
# # #
# # #     if invoice.discount_percent > 0:
# # #         totals_rows.append([
# # #             f'Discount ({invoice.discount_percent}%)',
# # #             f'- {money(invoice.discount_amount)}'
# # #         ])
# # #
# # #     totals_rows.append(['Taxable Amount', money(invoice.taxable_amount)])
# # #
# # #     if invoice.supply_type == 'intrastate':
# # #         totals_rows.append(['CGST', money(invoice.cgst_amount)])
# # #         totals_rows.append(['SGST', money(invoice.sgst_amount)])
# # #     else:
# # #         totals_rows.append(['IGST', money(invoice.igst_amount)])
# # #
# # #     if invoice.round_off != 0:
# # #         totals_rows.append(['Round Off', money(invoice.round_off)])
# # #
# # #     grand_row = len(totals_rows)
# # #     totals_rows.append(['GRAND TOTAL', money(invoice.grand_total)])
# # #     totals_rows.append(['Amount Paid', money(invoice.amount_paid)])
# # #     totals_rows.append(['Balance Due', money(invoice.amount_due)])
# # #
# # #     totals_table = Table(totals_rows, colWidths=[65*mm, 45*mm])
# # #     totals_table.setStyle(TableStyle([
# # #         ('ALIGN',      (0, 0), (-1, -1), 'RIGHT'),
# # #         ('FONTSIZE',   (0, 0), (-1, -1), 8),
# # #         ('PADDING',    (0, 0), (-1, -1), 3),
# # #         ('LINEABOVE',  (0, grand_row), (-1, grand_row), 1, NAVY),
# # #         ('FONTNAME',   (0, grand_row), (-1, grand_row), 'Helvetica-Bold'),
# # #         ('FONTSIZE',   (0, grand_row), (-1, grand_row), 10),
# # #         ('BACKGROUND', (0, grand_row), (-1, grand_row), LIGHT),
# # #         ('TEXTCOLOR',  (0, grand_row), (-1, grand_row), NAVY),
# # #         ('TEXTCOLOR',  (0, -1), (-1, -1), RED),
# # #         ('FONTNAME',   (0, -1), (-1, -1), 'Helvetica-Bold'),
# # #     ]))
# # #
# # #     wrapper = Table([['', totals_table]], colWidths=[70*mm, 110*mm])
# # #     story.append(wrapper)
# # #     story.append(Spacer(1, 6*mm))
# # #
# # #     # ── Bank Details + UPI + Signature ───────────────────────────
# # #     bank_text = ''
# # #     if biz.bank_name:
# # #         bank_text = (
# # #             f"<b>Bank Details:</b><br/>"
# # #             f"Bank: {biz.bank_name}<br/>"
# # #             f"A/C No: {biz.account_number}<br/>"
# # #             f"IFSC: {biz.ifsc}"
# # #         )
# # #     if biz.upi_numbers:
# # #         bank_text += (
# # #             f"<br/><br/>"
# # #             f"<b>UPI / Online Payment:</b><br/>"
# # #             f"{biz.upi_numbers}"
# # #         )
# # #
# # #     sign_text = (
# # #         "<br/><br/><br/>"
# # #         "________________________<br/>"
# # #         f"<b>Authorised Signatory</b><br/>"
# # #         f"{biz.name}"
# # #     )
# # #
# # #     footer_data = [[
# # #         Paragraph(bank_text, normal_style),
# # #         Paragraph(sign_text, right_style),
# # #     ]]
# # #     footer_table = Table(footer_data, colWidths=[95*mm, 85*mm])
# # #     footer_table.setStyle(TableStyle([
# # #         ('VALIGN', (0, 0), (-1, -1), 'TOP'),
# # #     ]))
# # #     story.append(footer_table)
# # #     story.append(HRFlowable(
# # #         width='100%', thickness=0.5, color=GRAY, spaceBefore=4
# # #     ))
# # #
# # #     # ── Notes & Terms ─────────────────────────────────────────────
# # #     if invoice.notes:
# # #         story.append(Spacer(1, 2*mm))
# # #         story.append(Paragraph(
# # #             f'<b>Notes:</b> {invoice.notes}', normal_style
# # #         ))
# # #     if invoice.terms:
# # #         story.append(Spacer(1, 2*mm))
# # #         story.append(Paragraph(
# # #             f'<b>Terms & Conditions:</b> {invoice.terms}',
# # #             ParagraphStyle(
# # #                 'terms', fontSize=8,
# # #                 textColor=GRAY, fontName='Helvetica'
# # #             )
# # #         ))
# # #
# # #     # ── Build ─────────────────────────────────────────────────────
# # #     doc.build(story)
# # #     buffer.seek(0)
# # #     return buffer
# #
# #
# # from io import BytesIO
# # from reportlab.lib.pagesizes import A4
# # from reportlab.lib import colors
# # from reportlab.lib.units import mm
# # from reportlab.platypus import (
# #     SimpleDocTemplate, Table, TableStyle,
# #     Paragraph, Spacer, HRFlowable, Image as RLImage
# # )
# # from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# # from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
# # import qrcode
# #
# #
# # def generate_invoice_pdf(invoice):
# #     buffer = BytesIO()
# #     doc = SimpleDocTemplate(
# #         buffer,
# #         pagesize=A4,
# #         topMargin=15*mm,
# #         bottomMargin=20*mm,
# #         leftMargin=15*mm,
# #         rightMargin=15*mm,
# #     )
# #
# #     styles = getSampleStyleSheet()
# #     story = []
# #
# #     NAVY  = colors.HexColor('#1a237e')
# #     WHITE = colors.white
# #     LIGHT = colors.HexColor('#f0f2f8')
# #     GRAY  = colors.HexColor('#757575')
# #     RED   = colors.HexColor('#c62828')
# #
# #     normal_style = ParagraphStyle(
# #         'normal_custom',
# #         fontSize=9,
# #         fontName='Helvetica',
# #         spaceAfter=2,
# #         leading=14
# #     )
# #     right_style = ParagraphStyle(
# #         'right',
# #         fontSize=9,
# #         fontName='Helvetica',
# #         alignment=TA_RIGHT,
# #         leading=14
# #     )
# #
# #     biz  = invoice.business
# #     cust = invoice.customer
# #
# #     # ── Blessing image at top center ──────────────────────────────
# #     try:
# #         blessing_img = RLImage('blessing.png', width=60*mm, height=15*mm)
# #         blessing_table = Table(
# #             [['', blessing_img, '']],
# #             colWidths=[60*mm, 60*mm, 60*mm]
# #         )
# #         blessing_table.setStyle(TableStyle([
# #             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
# #             ('ALIGN',  (1, 0), (1, 0),  'CENTER'),
# #         ]))
# #         story.append(blessing_table)
# #         story.append(Spacer(1, 2*mm))
# #     except Exception as e:
# #         print('Blessing image error:', e)
# #
# #     # ── Header: Logo + Business name LEFT, TAX INVOICE RIGHT ──────
# #     try:
# #         logo_img = RLImage('logo.png', width=20*mm, height=20*mm)
# #         biz_name_para = Paragraph(
# #             f'<font size="16" color="#1a237e"><b>{biz.name}</b></font>',
# #             normal_style
# #         )
# #         logo_cell = Table(
# #             [[logo_img, biz_name_para]],
# #             colWidths=[22*mm, 88*mm]
# #         )
# #         logo_cell.setStyle(TableStyle([
# #             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
# #         ]))
# #     except Exception as e:
# #         print('Logo image error:', e)
# #         logo_cell = Paragraph(
# #             f'<font size="16" color="#1a237e"><b>{biz.name}</b></font>',
# #             normal_style
# #         )
# #
# #     header_data = [[
# #         logo_cell,
# #         Paragraph(
# #             '<font size="16" color="#1a237e"><b>TAX INVOICE</b></font>',
# #             ParagraphStyle(
# #                 'inv_right',
# #                 fontSize=16,
# #                 fontName='Helvetica-Bold',
# #                 alignment=TA_RIGHT,
# #             )
# #         ),
# #     ]]
# #     header_table = Table(header_data, colWidths=[110*mm, 70*mm])
# #     header_table.setStyle(TableStyle([
# #         ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
# #     ]))
# #     story.append(header_table)
# #     story.append(HRFlowable(
# #         width='100%', thickness=2, color=NAVY, spaceAfter=4
# #     ))
# #
# #     # ── Business info + Invoice info ──────────────────────────────
# #     biz_text = (
# #         f"{biz.address}, {biz.city} - {biz.pincode}<br/>"
# #         f"<b>GSTIN:</b> {biz.gstin or 'N/A'}<br/>"
# #         f"<b>Phone:</b> {biz.phone}"
# #     )
# #     if biz.email:
# #         biz_text += f"<br/><b>Email:</b> {biz.email}"
# #     if biz.fssai:
# #         biz_text += f"<br/><b>FSSAI:</b> {biz.fssai}"
# #
# #     inv_text = (
# #         f"<b>Invoice No:</b> {invoice.invoice_number}<br/>"
# #         f"<b>Date:</b> {invoice.invoice_date.strftime('%d %b %Y')}<br/>"
# #         f"<b>Due Date:</b> "
# #         f"{invoice.due_date.strftime('%d %b %Y') if invoice.due_date else 'On Receipt'}<br/>"
# #         f"<b>Status:</b> {invoice.get_status_display()}"
# #     )
# #
# #     info_data = [[
# #         Paragraph(biz_text, normal_style),
# #         Paragraph(inv_text, right_style),
# #     ]]
# #     info_table = Table(info_data, colWidths=[95*mm, 85*mm])
# #     info_table.setStyle(TableStyle([
# #         ('VALIGN', (0, 0), (-1, -1), 'TOP'),
# #     ]))
# #     story.append(info_table)
# #     story.append(Spacer(1, 4*mm))
# #
# #     # ── Bill To ───────────────────────────────────────────────────
# #     bill_text = f"<b>Bill To:</b><br/><b>{cust.name}</b><br/>"
# #     if cust.address:
# #         bill_text += f"{cust.address}<br/>"
# #     if cust.city:
# #         bill_text += f"{cust.city}<br/>"
# #     if cust.gstin:
# #         bill_text += f"<b>GSTIN:</b> {cust.gstin}<br/>"
# #     if cust.phone:
# #         bill_text += f"<b>Phone:</b> {cust.phone}"
# #
# #     bill_table = Table(
# #         [[Paragraph(bill_text, normal_style)]],
# #         colWidths=[180*mm]
# #     )
# #     bill_table.setStyle(TableStyle([
# #         ('BACKGROUND', (0, 0), (-1, -1), LIGHT),
# #         ('BOX',        (0, 0), (-1, -1), 0.5, NAVY),
# #         ('PADDING',    (0, 0), (-1, -1), 8),
# #     ]))
# #     story.append(bill_table)
# #     story.append(Spacer(1, 4*mm))
# #
# #     # ── Line Items Table ──────────────────────────────────────────
# #     items_header = [
# #         '#', 'Item / Description', 'HSN',
# #         'Qty', 'Unit', 'Rate (Rs.)', 'GST%', 'Amount (Rs.)'
# #     ]
# #     items_data = [items_header]
# #
# #     for i, item in enumerate(invoice.items.all(), 1):
# #         items_data.append([
# #             str(i),
# #             item.description or item.product.name,
# #             item.product.hsn_code or '-',
# #             str(item.quantity),
# #             item.product.unit,
# #             f"{item.unit_price:,.2f}",
# #             f"{item.product.gst_rate}%",
# #             f"{item.line_total:,.2f}",
# #         ])
# #
# #     col_widths = [8*mm, 52*mm, 15*mm, 15*mm, 13*mm, 25*mm, 15*mm, 27*mm]
# #     items_table = Table(items_data, colWidths=col_widths, repeatRows=1)
# #     items_table.setStyle(TableStyle([
# #         ('BACKGROUND',     (0, 0), (-1, 0),  NAVY),
# #         ('TEXTCOLOR',      (0, 0), (-1, 0),  WHITE),
# #         ('FONTNAME',       (0, 0), (-1, 0),  'Helvetica-Bold'),
# #         ('FONTSIZE',       (0, 0), (-1, 0),  8),
# #         ('FONTSIZE',       (0, 1), (-1, -1), 8),
# #         ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT]),
# #         ('ALIGN',          (3, 0), (-1, -1), 'RIGHT'),
# #         ('ALIGN',          (0, 0), (0,  -1), 'CENTER'),
# #         ('GRID',           (0, 0), (-1, -1), 0.3, GRAY),
# #         ('PADDING',        (0, 0), (-1, -1), 4),
# #         ('VALIGN',         (0, 0), (-1, -1), 'MIDDLE'),
# #     ]))
# #     story.append(items_table)
# #     story.append(Spacer(1, 4*mm))
# #
# #     # ── Totals ────────────────────────────────────────────────────
# #     def money(val):
# #         return f"Rs. {val:,.2f}"
# #
# #     totals_rows = [['Subtotal', money(invoice.subtotal)]]
# #
# #     if invoice.discount_percent > 0:
# #         totals_rows.append([
# #             f'Discount ({invoice.discount_percent}%)',
# #             f'- {money(invoice.discount_amount)}'
# #         ])
# #
# #     totals_rows.append(['Taxable Amount', money(invoice.taxable_amount)])
# #
# #     if invoice.supply_type == 'intrastate':
# #         totals_rows.append(['CGST', money(invoice.cgst_amount)])
# #         totals_rows.append(['SGST', money(invoice.sgst_amount)])
# #     else:
# #         totals_rows.append(['IGST', money(invoice.igst_amount)])
# #
# #     if invoice.round_off != 0:
# #         totals_rows.append(['Round Off', money(invoice.round_off)])
# #
# #     grand_row = len(totals_rows)
# #     totals_rows.append(['GRAND TOTAL', money(invoice.grand_total)])
# #     totals_rows.append(['Amount Paid', money(invoice.amount_paid)])
# #     totals_rows.append(['Balance Due', money(invoice.amount_due)])
# #
# #     totals_table = Table(totals_rows, colWidths=[65*mm, 45*mm])
# #     totals_table.setStyle(TableStyle([
# #         ('ALIGN',      (0, 0), (-1, -1), 'RIGHT'),
# #         ('FONTSIZE',   (0, 0), (-1, -1), 8),
# #         ('PADDING',    (0, 0), (-1, -1), 3),
# #         ('LINEABOVE',  (0, grand_row), (-1, grand_row), 1, NAVY),
# #         ('FONTNAME',   (0, grand_row), (-1, grand_row), 'Helvetica-Bold'),
# #         ('FONTSIZE',   (0, grand_row), (-1, grand_row), 10),
# #         ('BACKGROUND', (0, grand_row), (-1, grand_row), LIGHT),
# #         ('TEXTCOLOR',  (0, grand_row), (-1, grand_row), NAVY),
# #         ('TEXTCOLOR',  (0, -1), (-1, -1), RED),
# #         ('FONTNAME',   (0, -1), (-1, -1), 'Helvetica-Bold'),
# #     ]))
# #
# #     wrapper = Table([['', totals_table]], colWidths=[70*mm, 110*mm])
# #     story.append(wrapper)
# #     story.append(Spacer(1, 6*mm))
# #
# #     # ── Bank Details + QR Code + Signature ───────────────────────
# #     bank_text = ''
# #     if biz.bank_name:
# #         bank_text = (
# #             f"<b>Bank Details:</b><br/>"
# #             f"Bank: {biz.bank_name}<br/>"
# #             f"A/C No: {biz.account_number}<br/>"
# #             f"IFSC: {biz.ifsc}"
# #         )
# #     if biz.upi_numbers:
# #         bank_text += (
# #             f"<br/><br/>"
# #             f"<b>UPI / Online Payment:</b><br/>"
# #             f"{biz.upi_numbers}"
# #         )
# #
# #     sign_text = (
# #         "<br/><br/><br/>"
# #         "________________________<br/>"
# #         f"<b>Authorised Signatory</b><br/>"
# #         f"{biz.name}"
# #     )
# #
# #     # Generate QR code
# #     qr_image = None
# #     if biz.upi_numbers:
# #         try:
# #             upi_id = biz.upi_numbers.split(',')[0].strip()
# #             amount = str(invoice.amount_due)
# #             upi_url = (
# #                 f"upi://pay?pa={upi_id}"
# #                 f"&pn={biz.name}"
# #                 f"&am={amount}"
# #                 f"&cu=INR"
# #             )
# #             qr = qrcode.make(upi_url)
# #             qr_buffer = BytesIO()
# #             qr.save(qr_buffer, format='PNG')
# #             qr_buffer.seek(0)
# #             qr_image = RLImage(qr_buffer, width=35*mm, height=35*mm)
# #         except Exception as e:
# #             print('QR code error:', e)
# #
# #     if qr_image:
# #         qr_label = Paragraph(
# #             '<b>Scan to Pay</b>',
# #             ParagraphStyle(
# #                 'qr_label',
# #                 fontSize=8,
# #                 alignment=TA_CENTER,
# #                 fontName='Helvetica-Bold'
# #             )
# #         )
# #         qr_cell = Table(
# #             [[qr_image], [qr_label]],
# #             colWidths=[40*mm]
# #         )
# #         qr_cell.setStyle(TableStyle([
# #             ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
# #             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
# #         ]))
# #         footer_data = [[
# #             Paragraph(bank_text, normal_style),
# #             qr_cell,
# #             Paragraph(sign_text, right_style),
# #         ]]
# #         footer_table = Table(
# #             footer_data,
# #             colWidths=[80*mm, 45*mm, 55*mm]
# #         )
# #     else:
# #         footer_data = [[
# #             Paragraph(bank_text, normal_style),
# #             Paragraph(sign_text, right_style),
# #         ]]
# #         footer_table = Table(
# #             footer_data,
# #             colWidths=[95*mm, 85*mm]
# #         )
# #
# #     footer_table.setStyle(TableStyle([
# #         ('VALIGN', (0, 0), (-1, -1), 'TOP'),
# #     ]))
# #     story.append(footer_table)
# #     story.append(HRFlowable(
# #         width='100%', thickness=0.5, color=GRAY, spaceBefore=4
# #     ))
# #
# #     # ── Notes & Terms ─────────────────────────────────────────────
# #     if invoice.notes:
# #         story.append(Spacer(1, 2*mm))
# #         story.append(Paragraph(
# #             f'<b>Notes:</b> {invoice.notes}', normal_style
# #         ))
# #     if invoice.terms:
# #         story.append(Spacer(1, 2*mm))
# #         story.append(Paragraph(
# #             f'<b>Terms & Conditions:</b> {invoice.terms}',
# #             ParagraphStyle(
# #                 'terms', fontSize=8,
# #                 textColor=GRAY, fontName='Helvetica'
# #             )
# #         ))
# #
# #     # ── Build ─────────────────────────────────────────────────────
# #     doc.build(story)
# #     buffer.seek(0)
# #     return buffer
#
#
# from io import BytesIO
# from reportlab.lib.pagesizes import A4
# from reportlab.lib import colors
# from reportlab.lib.units import mm
# from reportlab.platypus import (
#     SimpleDocTemplate, Table, TableStyle,
#     Paragraph, Spacer, HRFlowable, Image as RLImage
# )
# from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
# import qrcode
# from urllib.parse import quote
#
#
# def generate_invoice_pdf(invoice):
#     buffer = BytesIO()
#     doc = SimpleDocTemplate(
#         buffer,
#         pagesize=A4,
#         topMargin=15*mm,
#         bottomMargin=20*mm,
#         leftMargin=15*mm,
#         rightMargin=15*mm,
#     )
#
#     styles = getSampleStyleSheet()
#     story = []
#
#     NAVY  = colors.HexColor('#1a237e')
#     WHITE = colors.white
#     LIGHT = colors.HexColor('#f0f2f8')
#     GRAY  = colors.HexColor('#757575')
#     RED   = colors.HexColor('#c62828')
#
#     normal_style = ParagraphStyle(
#         'normal_custom',
#         fontSize=9,
#         fontName='Helvetica',
#         spaceAfter=2,
#         leading=14
#     )
#     right_style = ParagraphStyle(
#         'right',
#         fontSize=9,
#         fontName='Helvetica',
#         alignment=TA_RIGHT,
#         leading=14
#     )
#
#     biz  = invoice.business
#     cust = invoice.customer
#
#     # ── Blessing image at top center ──────────────────────────────
#     try:
#         blessing_img = RLImage('blessing.png', width=60*mm, height=15*mm)
#         blessing_table = Table(
#             [['', blessing_img, '']],
#             colWidths=[60*mm, 60*mm, 60*mm]
#         )
#         blessing_table.setStyle(TableStyle([
#             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#             ('ALIGN',  (1, 0), (1, 0),  'CENTER'),
#         ]))
#         story.append(blessing_table)
#         story.append(Spacer(1, 2*mm))
#     except Exception as e:
#         print('Blessing image error:', e)
#
#     # ── Header: Logo + Business name LEFT, TAX INVOICE RIGHT ──────
#     try:
#         logo_img = RLImage('logo.png', width=20*mm, height=20*mm)
#         biz_name_para = Paragraph(
#             f'<font size="16" color="#1a237e"><b>{biz.name}</b></font>',
#             normal_style
#         )
#         logo_cell = Table(
#             [[logo_img, biz_name_para]],
#             colWidths=[22*mm, 88*mm]
#         )
#         logo_cell.setStyle(TableStyle([
#             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#         ]))
#     except Exception as e:
#         print('Logo image error:', e)
#         logo_cell = Paragraph(
#             f'<font size="16" color="#1a237e"><b>{biz.name}</b></font>',
#             normal_style
#         )
#
#     header_data = [[
#         logo_cell,
#         Paragraph(
#             '<font size="16" color="#1a237e"><b>TAX INVOICE</b></font>',
#             ParagraphStyle(
#                 'inv_right',
#                 fontSize=16,
#                 fontName='Helvetica-Bold',
#                 alignment=TA_RIGHT,
#             )
#         ),
#     ]]
#     header_table = Table(header_data, colWidths=[110*mm, 70*mm])
#     header_table.setStyle(TableStyle([
#         ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#     ]))
#     story.append(header_table)
#     story.append(HRFlowable(
#         width='100%', thickness=2, color=NAVY, spaceAfter=4
#     ))
#
#     # ── Business info + Invoice info ──────────────────────────────
#     biz_text = (
#         f"{biz.address}, {biz.city} - {biz.pincode}<br/>"
#         f"<b>GSTIN:</b> {biz.gstin or 'N/A'}<br/>"
#         f"<b>Phone:</b> {biz.phone}"
#         + (f" / {biz.phone2}" if biz.phone2 else "")
#     )
#     if biz.email:
#         biz_text += f"<br/><b>Email:</b> {biz.email}"
#     if biz.fssai:
#         biz_text += f"<br/><b>FSSAI:</b> {biz.fssai}"
#     if biz.state:
#         biz_text += f"<br/><b>State Code:</b> {biz.state}"
#
#     inv_text = (
#         f"<b>Invoice No:</b> {invoice.invoice_number}<br/>"
#         f"<b>Date:</b> {invoice.invoice_date.strftime('%d %b %Y')}<br/>"
#         f"<b>Due Date:</b> "
#         f"{invoice.due_date.strftime('%d %b %Y') if invoice.due_date else 'On Receipt'}<br/>"
#         f"<b>Status:</b> {invoice.get_status_display()}"
#     )
#
#     info_data = [[
#         Paragraph(biz_text, normal_style),
#         Paragraph(inv_text, right_style),
#     ]]
#     info_table = Table(info_data, colWidths=[95*mm, 85*mm])
#     info_table.setStyle(TableStyle([
#         ('VALIGN', (0, 0), (-1, -1), 'TOP'),
#     ]))
#     story.append(info_table)
#     story.append(Spacer(1, 4*mm))
#
#     # ── Bill To ───────────────────────────────────────────────────
#     bill_text = f"<b>Bill To:</b><br/><b>{cust.name}</b><br/>"
#     if cust.address:
#         bill_text += f"{cust.address}<br/>"
#     if cust.city:
#         bill_text += f"{cust.city}<br/>"
#     if cust.gstin:
#         bill_text += f"<b>GSTIN:</b> {cust.gstin}<br/>"
#     if cust.phone:
#         bill_text += f"<b>Phone:</b> {cust.phone}"
#
#     bill_table = Table(
#         [[Paragraph(bill_text, normal_style)]],
#         colWidths=[180*mm]
#     )
#     bill_table.setStyle(TableStyle([
#         ('BACKGROUND', (0, 0), (-1, -1), LIGHT),
#         ('BOX',        (0, 0), (-1, -1), 0.5, NAVY),
#         ('PADDING',    (0, 0), (-1, -1), 8),
#     ]))
#     story.append(bill_table)
#     story.append(Spacer(1, 4*mm))
#
#     # ── Line Items Table ──────────────────────────────────────────
#     items_header = [
#         '#', 'Item / Description', 'HSN',
#         'Qty', 'Unit', 'Rate (Rs.)', 'GST%', 'Amount (Rs.)'
#     ]
#     items_data = [items_header]
#
#     for i, item in enumerate(invoice.items.all(), 1):
#         items_data.append([
#             str(i),
#             item.description or item.product.name,
#             item.product.hsn_code or '-',
#             str(item.quantity),
#             item.product.unit,
#             f"{item.unit_price:,.2f}",
#             f"{item.product.gst_rate}%",
#             f"{item.line_total:,.2f}",
#         ])
#
#     col_widths = [8*mm, 52*mm, 15*mm, 15*mm, 13*mm, 25*mm, 15*mm, 27*mm]
#     items_table = Table(items_data, colWidths=col_widths, repeatRows=1)
#     items_table.setStyle(TableStyle([
#         ('BACKGROUND',     (0, 0), (-1, 0),  NAVY),
#         ('TEXTCOLOR',      (0, 0), (-1, 0),  WHITE),
#         ('FONTNAME',       (0, 0), (-1, 0),  'Helvetica-Bold'),
#         ('FONTSIZE',       (0, 0), (-1, 0),  8),
#         ('FONTSIZE',       (0, 1), (-1, -1), 8),
#         ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT]),
#         ('ALIGN',          (3, 0), (-1, -1), 'RIGHT'),
#         ('ALIGN',          (0, 0), (0,  -1), 'CENTER'),
#         ('GRID',           (0, 0), (-1, -1), 0.3, GRAY),
#         ('PADDING',        (0, 0), (-1, -1), 4),
#         ('VALIGN',         (0, 0), (-1, -1), 'MIDDLE'),
#     ]))
#     story.append(items_table)
#     story.append(Spacer(1, 4*mm))
#
#     # ── Totals ────────────────────────────────────────────────────
#     def money(val):
#         return f"Rs. {val:,.2f}"
#
#     totals_rows = [['Subtotal', money(invoice.subtotal)]]
#
#     if invoice.discount_percent > 0:
#         totals_rows.append([
#             f'Discount ({invoice.discount_percent}%)',
#             f'- {money(invoice.discount_amount)}'
#         ])
#
#     totals_rows.append(['Taxable Amount', money(invoice.taxable_amount)])
#
#     if invoice.supply_type == 'intrastate':
#         totals_rows.append(['CGST', money(invoice.cgst_amount)])
#         totals_rows.append(['SGST', money(invoice.sgst_amount)])
#     else:
#         totals_rows.append(['IGST', money(invoice.igst_amount)])
#
#     if invoice.round_off != 0:
#         totals_rows.append(['Round Off', money(invoice.round_off)])
#
#     grand_row = len(totals_rows)
#     totals_rows.append(['GRAND TOTAL', money(invoice.grand_total)])
#     totals_rows.append(['Amount Paid', money(invoice.amount_paid)])
#     totals_rows.append(['Balance Due', money(invoice.amount_due)])
#
#     totals_table = Table(totals_rows, colWidths=[65*mm, 45*mm])
#     totals_table.setStyle(TableStyle([
#         ('ALIGN',      (0, 0), (-1, -1), 'RIGHT'),
#         ('FONTSIZE',   (0, 0), (-1, -1), 8),
#         ('PADDING',    (0, 0), (-1, -1), 3),
#         ('LINEABOVE',  (0, grand_row), (-1, grand_row), 1, NAVY),
#         ('FONTNAME',   (0, grand_row), (-1, grand_row), 'Helvetica-Bold'),
#         ('FONTSIZE',   (0, grand_row), (-1, grand_row), 10),
#         ('BACKGROUND', (0, grand_row), (-1, grand_row), LIGHT),
#         ('TEXTCOLOR',  (0, grand_row), (-1, grand_row), NAVY),
#         ('TEXTCOLOR',  (0, -1), (-1, -1), RED),
#         ('FONTNAME',   (0, -1), (-1, -1), 'Helvetica-Bold'),
#     ]))
#
#     wrapper = Table([['', totals_table]], colWidths=[70*mm, 110*mm])
#     story.append(wrapper)
#     story.append(Spacer(1, 6*mm))
#
#     # ── Bank Details + QR Code + Signature ───────────────────────
#     bank_text = ''
#     if biz.bank_name:
#         bank_text = (
#             f"<b>Bank Details:</b><br/>"
#             f"Bank: {biz.bank_name}<br/>"
#             f"A/C No: {biz.account_number}<br/>"
#             f"IFSC: {biz.ifsc}"
#         )
#     if biz.upi_numbers:
#         bank_text += (
#             f"<br/><br/>"
#             f"<b>UPI / Online Payment:</b><br/>"
#             f"{biz.upi_numbers}"
#         )
#
#     sign_text = (
#         "<br/><br/><br/>"
#         "________________________<br/>"
#         f"<b>Authorised Signatory</b><br/>"
#         f"{biz.name}"
#     )
#
#     # ── Generate QR code ──────────────────────────────────────────
#     qr_image = None
#     if biz.upi_numbers:
#         try:
#             upi_id = biz.upi_numbers.split(',')[0].strip()
#             amount = str(invoice.amount_due)
#             upi_url = (
#                 f"upi://pay?pa={upi_id}"
#                 f"&pn={quote(biz.name)}"
#                 f"&am={amount}"
#                 f"&cu=INR"
#             )
#             qr = qrcode.make(upi_url)
#             qr_buffer = BytesIO()
#             qr.save(qr_buffer, format='PNG')
#             qr_buffer.seek(0)
#             qr_image = RLImage(qr_buffer, width=35*mm, height=35*mm)
#         except Exception as e:
#             print('QR code error:', e)
#
#     if qr_image:
#         qr_label = Paragraph(
#             '<b>Scan to Pay</b>',
#             ParagraphStyle(
#                 'qr_label',
#                 fontSize=8,
#                 alignment=TA_CENTER,
#                 fontName='Helvetica-Bold'
#             )
#         )
#         qr_cell = Table(
#             [[qr_image], [qr_label]],
#             colWidths=[40*mm]
#         )
#         qr_cell.setStyle(TableStyle([
#             ('ALIGN',  (0, 0), (-1, -1), 'CENTER'),
#             ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
#         ]))
#         footer_data = [[
#             Paragraph(bank_text, normal_style),
#             qr_cell,
#             Paragraph(sign_text, right_style),
#         ]]
#         footer_table = Table(
#             footer_data,
#             colWidths=[80*mm, 45*mm, 55*mm]
#         )
#     else:
#         footer_data = [[
#             Paragraph(bank_text, normal_style),
#             Paragraph(sign_text, right_style),
#         ]]
#         footer_table = Table(
#             footer_data,
#             colWidths=[95*mm, 85*mm]
#         )
#
#     footer_table.setStyle(TableStyle([
#         ('VALIGN', (0, 0), (-1, -1), 'TOP'),
#     ]))
#     story.append(footer_table)
#     story.append(HRFlowable(
#         width='100%', thickness=0.5, color=GRAY, spaceBefore=4
#     ))
#
#     # ── Notes & Terms ─────────────────────────────────────────────
#     if invoice.notes:
#         story.append(Spacer(1, 2*mm))
#         story.append(Paragraph(
#             f'<b>Notes:</b> {invoice.notes}', normal_style
#         ))
#     if invoice.terms:
#         story.append(Spacer(1, 2*mm))
#         story.append(Paragraph(
#             f'<b>Terms & Conditions:</b> {invoice.terms}',
#             ParagraphStyle(
#                 'terms', fontSize=8,
#                 textColor=GRAY, fontName='Helvetica'
#             )
#         ))
#
#     # ── Build ─────────────────────────────────────────────────────
#     doc.build(story)
#     buffer.seek(0)
#     return buffer

from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle,
    Paragraph, Spacer, HRFlowable, Image as RLImage
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER, TA_LEFT
import qrcode
from urllib.parse import quote


# ── Amount in words ───────────────────────────────────────────
def amount_in_words(amount):
    ones = [
        '', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven',
        'Eight', 'Nine', 'Ten', 'Eleven', 'Twelve', 'Thirteen',
        'Fourteen', 'Fifteen', 'Sixteen', 'Seventeen', 'Eighteen', 'Nineteen'
    ]
    tens = [
        '', '', 'Twenty', 'Thirty', 'Forty', 'Fifty',
        'Sixty', 'Seventy', 'Eighty', 'Ninety'
    ]

    def words(n):
        if n < 20:
            return ones[n]
        elif n < 100:
            return tens[n // 10] + ((' ' + ones[n % 10]) if n % 10 else '')
        elif n < 1000:
            return ones[n // 100] + ' Hundred' + (
                (' and ' + words(n % 100)) if n % 100 else ''
            )
        elif n < 100000:
            return words(n // 1000) + ' Thousand' + (
                (' ' + words(n % 1000)) if n % 1000 else ''
            )
        elif n < 10000000:
            return words(n // 100000) + ' Lakh' + (
                (' ' + words(n % 100000)) if n % 100000 else ''
            )
        else:
            return words(n // 10000000) + ' Crore' + (
                (' ' + words(n % 10000000)) if n % 10000000 else ''
            )

    try:
        amount = float(amount)
        rupees = int(amount)
        paise  = round((amount - rupees) * 100)

        result = 'Amount: '
        if rupees > 0:
            result += words(rupees) + ' Rupees'
        if paise > 0:
            result += (' and ' if rupees > 0 else '') + words(paise) + ' Paise'
        if rupees == 0 and paise == 0:
            result += 'Zero'
        result += ' Only'
        return result
    except Exception:
        return ''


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

    NAVY  = colors.HexColor('#1a237e')
    WHITE = colors.white
    LIGHT = colors.HexColor('#f0f2f8')
    GRAY  = colors.HexColor('#757575')
    RED   = colors.HexColor('#c62828')

    normal_style = ParagraphStyle(
        'normal_custom',
        fontSize=9,
        fontName='Helvetica',
        spaceAfter=2,
        leading=14
    )
    right_style = ParagraphStyle(
        'right',
        fontSize=9,
        fontName='Helvetica',
        alignment=TA_RIGHT,
        leading=14
    )

    biz  = invoice.business
    cust = invoice.customer

    # ── Blessing image at top center ──────────────────────────────
    try:
        blessing_img = RLImage('blessing.png', width=60*mm, height=15*mm)
        blessing_table = Table(
            [['', blessing_img, '']],
            colWidths=[60*mm, 60*mm, 60*mm]
        )
        blessing_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('ALIGN',  (1, 0), (1, 0),  'CENTER'),
        ]))
        story.append(blessing_table)
        story.append(Spacer(1, 2*mm))
    except Exception as e:
        print('Blessing image error:', e)

    # ── Header: Logo + Business name LEFT, TAX INVOICE RIGHT ──────
    try:
        logo_img = RLImage('logo.png', width=20*mm, height=20*mm)
        biz_name_para = Paragraph(
            f'<font size="16" color="#1a237e"><b>{biz.name}</b></font>',
            normal_style
        )
        logo_cell = Table(
            [[logo_img, biz_name_para]],
            colWidths=[22*mm, 88*mm]
        )
        logo_cell.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
    except Exception as e:
        print('Logo image error:', e)
        logo_cell = Paragraph(
            f'<font size="16" color="#1a237e"><b>{biz.name}</b></font>',
            normal_style
        )

    header_data = [[
        logo_cell,
        Paragraph(
            '<font size="16" color="#1a237e"><b>TAX INVOICE</b></font>',
            ParagraphStyle(
                'inv_right',
                fontSize=16,
                fontName='Helvetica-Bold',
                alignment=TA_RIGHT,
            )
        ),
    ]]
    header_table = Table(header_data, colWidths=[110*mm, 70*mm])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(header_table)
    story.append(HRFlowable(
        width='100%', thickness=2, color=NAVY, spaceAfter=4
    ))

    # ── Business info + Invoice info ──────────────────────────────
    biz_text = (
        f"{biz.address}, {biz.city} - {biz.pincode}<br/>"
        f"<b>GSTIN:</b> {biz.gstin or 'N/A'}<br/>"
        f"<b>Phone:</b> {biz.phone}"
        + (f" / {biz.phone2}" if biz.phone2 else "")
    )
    if biz.email:
        biz_text += f"<br/><b>Email:</b> {biz.email}"
    if biz.fssai:
        biz_text += f"<br/><b>FSSAI:</b> {biz.fssai}"
    if biz.state:
        biz_text += f"<br/><b>State Code:</b> {biz.state}"

    inv_text = (
        f"<b>Invoice No:</b> {invoice.invoice_number}<br/>"
        f"<b>Date:</b> {invoice.invoice_date.strftime('%d %b %Y')}<br/>"
        f"<b>Due Date:</b> "
        f"{invoice.due_date.strftime('%d %b %Y') if invoice.due_date else 'On Receipt'}<br/>"
        f"<b>Status:</b> {invoice.get_status_display()}"
    )

    info_data = [[
        Paragraph(biz_text, normal_style),
        Paragraph(inv_text, right_style),
    ]]
    info_table = Table(info_data, colWidths=[95*mm, 85*mm])
    info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 4*mm))

    # ── Bill To ───────────────────────────────────────────────────
    bill_text = f"<b>Bill To:</b><br/><b>{cust.name}</b><br/>"
    if cust.address:
        bill_text += f"{cust.address}<br/>"
    if cust.city:
        bill_text += f"{cust.city}<br/>"
    if cust.gstin:
        bill_text += f"<b>GSTIN:</b> {cust.gstin}<br/>"
    if cust.phone:
        bill_text += f"<b>Phone:</b> {cust.phone}"

    bill_table = Table(
        [[Paragraph(bill_text, normal_style)]],
        colWidths=[180*mm]
    )
    bill_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), LIGHT),
        ('BOX',        (0, 0), (-1, -1), 0.5, NAVY),
        ('PADDING',    (0, 0), (-1, -1), 8),
    ]))
    story.append(bill_table)
    story.append(Spacer(1, 4*mm))

    # ── Line Items Table ──────────────────────────────────────────
    items_header = [
        '#', 'Item / Description', 'HSN',
        'Qty', 'Unit', 'Rate (Rs.)', 'GST%', 'Amount (Rs.)'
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

    col_widths = [8*mm, 52*mm, 15*mm, 15*mm, 13*mm, 25*mm, 15*mm, 27*mm]
    items_table = Table(items_data, colWidths=col_widths, repeatRows=1)
    items_table.setStyle(TableStyle([
        ('BACKGROUND',     (0, 0), (-1, 0),  NAVY),
        ('TEXTCOLOR',      (0, 0), (-1, 0),  WHITE),
        ('FONTNAME',       (0, 0), (-1, 0),  'Helvetica-Bold'),
        ('FONTSIZE',       (0, 0), (-1, 0),  8),
        ('FONTSIZE',       (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, LIGHT]),
        ('ALIGN',          (3, 0), (-1, -1), 'RIGHT'),
        ('ALIGN',          (0, 0), (0,  -1), 'CENTER'),
        ('GRID',           (0, 0), (-1, -1), 0.3, GRAY),
        ('PADDING',        (0, 0), (-1, -1), 4),
        ('VALIGN',         (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(items_table)
    story.append(Spacer(1, 4*mm))

    # ── Totals ────────────────────────────────────────────────────
    def money(val):
        return f"Rs. {val:,.2f}"

    totals_rows = [['Subtotal', money(invoice.subtotal)]]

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

    grand_row = len(totals_rows)
    totals_rows.append(['GRAND TOTAL', money(invoice.grand_total)])
    totals_rows.append(['Amount Paid', money(invoice.amount_paid)])
    totals_rows.append(['Balance Due', money(invoice.amount_due)])

    totals_table = Table(totals_rows, colWidths=[65*mm, 45*mm])
    totals_table.setStyle(TableStyle([
        ('ALIGN',      (0, 0), (-1, -1), 'RIGHT'),
        ('FONTSIZE',   (0, 0), (-1, -1), 8),
        ('PADDING',    (0, 0), (-1, -1), 3),
        ('LINEABOVE',  (0, grand_row), (-1, grand_row), 1, NAVY),
        ('FONTNAME',   (0, grand_row), (-1, grand_row), 'Helvetica-Bold'),
        ('FONTSIZE',   (0, grand_row), (-1, grand_row), 10),
        ('BACKGROUND', (0, grand_row), (-1, grand_row), LIGHT),
        ('TEXTCOLOR',  (0, grand_row), (-1, grand_row), NAVY),
        ('TEXTCOLOR',  (0, -1), (-1, -1), RED),
        ('FONTNAME',   (0, -1), (-1, -1), 'Helvetica-Bold'),
    ]))

    wrapper = Table([['', totals_table]], colWidths=[70*mm, 110*mm])
    story.append(wrapper)

    # ── Amount in words ───────────────────────────────────────────
    story.append(Spacer(1, 3*mm))
    words_text = amount_in_words(invoice.grand_total)
    story.append(Table(
        [[Paragraph(
            f'<b></b> {words_text}',
            ParagraphStyle(
                'words',
                fontSize=9,
                fontName='Helvetica',
                textColor=NAVY,
            )
        )]],
        colWidths=[180*mm]
    ))
    story.append(Spacer(1, 4*mm))

    # ── Bank Details + QR Code + Signature ───────────────────────
    bank_text = ''
    if biz.bank_name:
        bank_text = (
            f"<b>Bank Details:</b><br/>"
            f"Bank: {biz.bank_name}<br/>"
            f"A/C No: {biz.account_number}<br/>"
            f"IFSC: {biz.ifsc}"
        )
    if biz.upi_numbers:
        bank_text += (
            f"<br/><br/>"
            f"<b>UPI / Online Payment:</b><br/>"
            f"{biz.upi_numbers}"
        )

    sign_text = (
        "<br/><br/><br/>"
        "________________________<br/>"
        f"<b>Authorised Signatory</b><br/>"
        f"{biz.name}"
    )

    # ── Generate QR code ──────────────────────────────────────────
    qr_image = None
    if biz.upi_numbers:
        try:
            upi_id = biz.upi_numbers.split(',')[0].strip()
            amount = str(invoice.amount_due)
            upi_url = (
                f"upi://pay?pa={upi_id}"
                f"&pn={quote(biz.name)}"
                f"&am={amount}"
                f"&cu=INR"
            )
            qr = qrcode.make(upi_url)
            qr_buffer = BytesIO()
            qr.save(qr_buffer, format='PNG')
            qr_buffer.seek(0)
            qr_image = RLImage(qr_buffer, width=35*mm, height=35*mm)
        except Exception as e:
            print('QR code error:', e)

    if qr_image:
        qr_label = Paragraph(
            '<b>Scan to Pay</b>',
            ParagraphStyle(
                'qr_label',
                fontSize=8,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
        )
        qr_cell = Table(
            [[qr_image], [qr_label]],
            colWidths=[40*mm]
        )
        qr_cell.setStyle(TableStyle([
            ('ALIGN',  (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        footer_data = [[
            Paragraph(bank_text, normal_style),
            qr_cell,
            Paragraph(sign_text, right_style),
        ]]
        footer_table = Table(
            footer_data,
            colWidths=[80*mm, 45*mm, 55*mm]
        )
    else:
        footer_data = [[
            Paragraph(bank_text, normal_style),
            Paragraph(sign_text, right_style),
        ]]
        footer_table = Table(
            footer_data,
            colWidths=[95*mm, 85*mm]
        )

    footer_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(footer_table)
    story.append(HRFlowable(
        width='100%', thickness=0.5, color=GRAY, spaceBefore=4
    ))

    # ── Notes & Terms ─────────────────────────────────────────────
    if invoice.notes:
        story.append(Spacer(1, 2*mm))
        story.append(Paragraph(
            f'<b>Notes:</b> {invoice.notes}', normal_style
        ))
    if invoice.terms:
        story.append(Spacer(1, 2*mm))
        story.append(Paragraph(
            f'<b>Terms & Conditions:</b> {invoice.terms}',
            ParagraphStyle(
                'terms', fontSize=8,
                textColor=GRAY, fontName='Helvetica'
            )
        ))

    # ── Build ─────────────────────────────────────────────────────
    doc.build(story)
    buffer.seek(0)
    return buffer