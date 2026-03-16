'''
An Invoice has: header info (number, date, customer) + line items (product × qty × price) + tax
breakdown (CGST+SGST or IGST). The totals are calculated in Python, then stored so PDFs and reports are fast.
'''

# #invoice model
# from django.db import models
# from django.utils import timezone
# from decimal import Decimal
# from core.models import BusinessProfile, Customer, Product
#
# class Invoice(models.Model):
#     STATUS_CHOICES = [
#         ('draft', 'Draft'),
#         ('sent', 'Sent to Customer'),
#         ('paid', 'Paid'),
#         ('partial', 'Partially Paid'),
#         ('overdue', 'Overdue'),
#         ('cancelled', 'Cancelled'),
#     ]
#     SUPPLY_TYPES = [
#         ('intrastate', 'Intrastate — CGST + SGST'),
#         ('interstate', 'Interstate — IGST'),
#     ]
#     business = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name="invoices")
#     customer = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="invoices")
#     supply_type = models.CharField(max_length=15, choices=SUPPLY_TYPES, default="intrastate")
#     invoice_number = models.CharField(max_length=50, unique=True)
#     invoice_date = models.DateField(default=timezone.now)
#     due_date = models.DateField(null=True, blank=True)
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
#
#     #FINANCIAL COLUMNS (calculated and stored)
#     subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=0)
#     discount_percent = models.DecimalField(max_digits=5, decimal_places=2, default=0)
#     discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
#     taxable_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
#     cgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
#     sgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
#     igst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
#     total_tax = models.DecimalField(max_digits=12, decimal_places=2, default=0)
#     round_off = models.DecimalField(max_digits=6, decimal_places=2, default=0)
#     grand_total = models.DecimalField(max_digits=14, decimal_places=2, default=0)
#     amount_paid = models.DecimalField(max_digits=14, decimal_places=2, default=0)
#     amount_due = models.DecimalField(max_digits=14, decimal_places=12, default=4)
#
#     notes = models.TextField(blank = True)
#     terms = models.TextField(blank=True, default="Payment due within 30 days. Thank you for your business!")
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)
#
#     def __str__(self):
#         return f"{self.invoice_number} - {self.customer.name}"
#
#     class Meta:
#         ordering = ["-invoice_date", "-created_at"]
#
#
#
# # The GST calculation method
# # It loops through all line items, applies the discount, then splits the tax correctly based on supply type.
#
# def generate_invoice_number(self):
#     """Auto- generate sequential invoice numbers like INV-2025-001"""
#     year = timezone.now().year
#     last = Invoice.objects.filter(
#         business=self.business,
#         invoice_number__startswith=f"INV-{year}-"
#     ).order_by("-invoice_number").first()
#
#     seq = 1
#     if last:
#         try:
#             seq = int(last.invoice_number.split("-")[-1]) + 1
#         except ValueError:
#             seq = 1
#         return f"INV - {year} - {seq:04d}"     ## 04d = zero-padded 4 digits
#
#     def calculate_totals(self):
#         """Recalculate every financial field from scratch. Call this after adding/editing/removing line items."""
#         items = self.items.all()   # related name from InvoiceItem
#
#         # 1. Sum up all line items
#         subtotal = sum(item.line_total for item in items)
#
#         # 2. Apply invoice-level discount
#         discount_amount = (subtotal * self.discount_percent / 100).quantize(Decimal("0.01"))
#         taxable_amount = subtotal - discount_amount
#
#         # 3. Calculate GST per item (proportional discount applied)
#         cgst = sgst = igst = Decimal("0")
#         for item in items:
#             # Each item's taxable value after proportional discount
#             item_taxable = (
#                     item.line_total * (1 - self.discount_percent / 100)
#             )
#             rate = item.product.gst_rate  # e.g. 18
#
#             if self.supply_type == "intrastate":
#                 # Split equally: 9% CGST + 9% SGST for 18% GST
#                 cgst += (item_taxable * Decimal(rate) / 200).quantize(Decimal("0.01"))
#                 sgst += (item_taxable * Decimal(rate) / 200).quantize(Decimal("0.01"))
#             else:
#                 # Full rate as IGST: 18% IGST
#                 igst += (item_taxable * Decimal(rate) / 100).quantize(Decimal("0.01"))
#         total_tax = cgst + sgst + igst
#
#         # 4. Round off to nearest rupee (standard GST practice)
#         grand_before = taxable_amount + total_tax
#         grand_total = Decimal(round(grand_before))
#         round_off = grand_total - grand_before
#
#         # 5. Save all calculated values
#         self.subtotal = subtotal
#         self.discount_amount = discount_amount
#         self.taxable_amount = taxable_amount
#         self.cgst_amount = cgst
#         self.sgst_amount = sgst
#         self.igst_amount = igst
#         self.total_tax = total_tax
#         self.round_off = round_off
#         self.grand_total = grand_total
#         self.amount_due = grand_total - self.amount_paid
#         self.save()
#
# # InvoiceItem and Payment models
#
# class InvoiceItem(models.Model):
#     """A single line on an invoice."""
#     invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
#     product = models.ForeignKey(Product, on_delete=models.PROTECT)
#     description = models.CharField(max_length=300, blank=True)
#     quantity = models.DecimalField(max_digits=10, decimal_places=2)
#     unit_price = models.DecimalField(max_digits=12, decimal_places=2)
#     line_total = models.DecimalField(max_digits=14, decimal_places=2, default=0)
#
#     def save(self, *args, **kwargs):
#         # Auto-calculate line total before saving
#         self.line_total = self.quantity * self.unit_price
#         super().save(*args, **kwargs)
#
#     def __str__(self):
#         return f"{self.product.name} × {self.quantity}"
#
# class Payments(models.Model):
#     """Records a payment against an invoice."""
#     METHODS = [
#         ('cash', 'Cash'),
#         ('upi', 'UPI (GPay / PhonePe / Paytm)'),
#         ('bank_transfer', 'NEFT / RTGS / Bank Transfer'),
#         ('cheque', 'Cheque'),
#         ('card', 'Debit / Credit Card'),
#     ]
#     invoice = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="payments")
#     amount = models.DecimalField(max_digits=12, decimal_places=2)
#     payment_date = models.DateField(default=timezone.now)
#     method = models.CharField(max_length=20, choices=METHODS, default="cash")
#     reference = models.CharField(max_length=100, blank=True, help_text="UTR / Cheque No. / Transaction ID")
#     notes = models.TextField(blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#
#     def save(self, *args, **kwargs):
#         super().save(*args, **kwargs)
#         # After recording payment, update invoice status automatically
#         inv = self.invoice
#         inv.amount_paid = sum(p.amount for p in inv.payments.all())
#         inv.amount_due = inv.grand_total - inv.amount_paid
#         if inv.amount_due <= 0:
#             inv.status = "paid"
#         elif inv.amount_paid > 0:
#             inv.status = "partial"
#         inv.save()
#
#
#     def __str__(self):
#         return f"Payment ₹{self.amount} for {self.invoice.invoice_number}"


from django.db import models
from django.utils import timezone
from decimal import Decimal
from core.models import BusinessProfile, Customer, Product


class Invoice(models.Model):
    STATUS_CHOICES = [
        ('draft',     'Draft'),
        ('sent',      'Sent to Customer'),
        ('paid',      'Paid'),
        ('partial',   'Partially Paid'),
        ('overdue',   'Overdue'),
        ('cancelled', 'Cancelled'),
    ]
    SUPPLY_TYPES = [
        ('intrastate', 'Intrastate — CGST + SGST'),
        ('interstate', 'Interstate — IGST'),
    ]

    business       = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE, related_name="invoices")
    customer       = models.ForeignKey(Customer, on_delete=models.PROTECT, related_name="invoices")
    supply_type    = models.CharField(max_length=15, choices=SUPPLY_TYPES, default="intrastate")
    invoice_number = models.CharField(max_length=50, unique=True)
    invoice_date   = models.DateField(default=timezone.now)
    due_date       = models.DateField(null=True, blank=True)
    status         = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")

    subtotal         = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    discount_percent = models.DecimalField(max_digits=5,  decimal_places=2, default=0)
    discount_amount  = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    taxable_amount   = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    cgst_amount      = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    sgst_amount      = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    igst_amount      = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_tax        = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    round_off        = models.DecimalField(max_digits=6,  decimal_places=2, default=0)
    grand_total      = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    amount_paid      = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    amount_due       = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    notes      = models.TextField(blank=True)
    terms      = models.TextField(blank=True, default="Payment due within 30 days. Thank you for your business!")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.invoice_number} — {self.customer.name}"

    def generate_invoice_number(self):
        year = timezone.now().year
        last = Invoice.objects.filter(
            business=self.business,
            invoice_number__startswith=f"INV-{year}-"
        ).order_by("-invoice_number").first()

        seq = 1
        if last:
            try:
                seq = int(last.invoice_number.split("-")[-1]) + 1
            except ValueError:
                seq = 1
        return f"INV-{year}-{seq:04d}"

    def calculate_totals(self):
        items = self.items.all()

        subtotal = sum(item.line_total for item in items)

        discount_amount = (
            subtotal * self.discount_percent / 100
        ).quantize(Decimal("0.01"))
        taxable_amount = subtotal - discount_amount

        cgst = sgst = igst = Decimal("0")
        for item in items:
            item_taxable = item.line_total * (1 - self.discount_percent / 100)
            rate = item.product.gst_rate

            if self.supply_type == "intrastate":
                cgst += (item_taxable * Decimal(rate) / 200).quantize(Decimal("0.01"))
                sgst += (item_taxable * Decimal(rate) / 200).quantize(Decimal("0.01"))
            else:
                igst += (item_taxable * Decimal(rate) / 100).quantize(Decimal("0.01"))

        total_tax   = cgst + sgst + igst
        grand_before = taxable_amount + total_tax
        grand_total  = Decimal(round(grand_before))
        round_off    = grand_total - grand_before

        self.subtotal        = subtotal
        self.discount_amount = discount_amount
        self.taxable_amount  = taxable_amount
        self.cgst_amount     = cgst
        self.sgst_amount     = sgst
        self.igst_amount     = igst
        self.total_tax       = total_tax
        self.round_off       = round_off
        self.grand_total     = grand_total
        self.amount_due      = grand_total - self.amount_paid
        self.save()

    class Meta:
        ordering = ["-invoice_date", "-created_at"]


class InvoiceItem(models.Model):
    invoice     = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="items")
    product     = models.ForeignKey(Product, on_delete=models.PROTECT)
    description = models.CharField(max_length=300, blank=True)
    quantity    = models.DecimalField(max_digits=10, decimal_places=2)
    unit_price  = models.DecimalField(max_digits=12, decimal_places=2)
    line_total  = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    def save(self, *args, **kwargs):
        self.line_total = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.product.name} × {self.quantity}"


class Payment(models.Model):
    METHODS = [
        ('cash',          'Cash'),
        ('upi',           'UPI (GPay / PhonePe / Paytm)'),
        ('bank_transfer', 'NEFT / RTGS / Bank Transfer'),
        ('cheque',        'Cheque'),
        ('card',          'Debit / Credit Card'),
    ]
    invoice      = models.ForeignKey(Invoice, on_delete=models.CASCADE, related_name="payments")
    amount       = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateField(default=timezone.now)
    method       = models.CharField(max_length=20, choices=METHODS, default="cash")
    reference    = models.CharField(max_length=100, blank=True)
    notes        = models.TextField(blank=True)
    created_at   = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        inv = self.invoice
        inv.amount_paid = sum(p.amount for p in inv.payments.all())
        inv.amount_due  = inv.grand_total - inv.amount_paid
        if inv.amount_due <= 0:
            inv.status = "paid"
        elif inv.amount_paid > 0:
            inv.status = "partial"
        inv.save()

    def __str__(self):
        return f"Payment ₹{self.amount} for {self.invoice.invoice_number}"







