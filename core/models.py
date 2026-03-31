from django.db import models
from django.contrib.auth.models import User


class BusinessProfile(models.Model):
    user           = models.OneToOneField(User, on_delete=models.CASCADE)
    name           = models.CharField(max_length=200)
    gstin          = models.CharField(max_length=15, blank=True)
    pan            = models.CharField(max_length=10, blank=True)
    fssai          = models.CharField(
                         max_length=14, blank=True,
                         verbose_name="FSSAI License No."
                     )
    address        = models.TextField()
    city           = models.CharField(max_length=100)
    state          = models.CharField(max_length=100)
    pincode        = models.CharField(max_length=6)
    phone          = models.CharField(max_length=15)
    phone2 = models.CharField(max_length=15, blank=True, verbose_name='Phone 2')

    email          = models.EmailField(blank=True)
    logo           = models.ImageField(
                         upload_to='logos/', blank=True, null=True
                     )
    bank_name      = models.CharField(max_length=100, blank=True)
    account_number = models.CharField(max_length=20, blank=True)
    ifsc           = models.CharField(max_length=11, blank=True)
    upi_numbers    = models.CharField(
                         max_length=200, blank=True,
                         help_text="e.g. 9876543210@paytm, 9876543210@ybl"
                     )
    created_at     = models.DateTimeField(auto_now_add=True)
    updated_at     = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Business Profile"


class Category(models.Model):
    name        = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at  = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']


class Product(models.Model):
    UNIT_CHOICES = [
        ('pcs',     'Pieces'),
        ('kg',      'Kilogram'),
        ('g',       'Gram'),
        ('l',       'Litre'),
        ('ml',      'Millilitre'),
        ('box',     'Box'),
        ('pack',    'Pack'),
        ('dozen',   'Dozen'),
        ('m',       'Metre'),
        ('service', 'Service'),
    ]
    GST_RATES = [
        (5, '5%  — General Store (basic goods)'),
        (12, '12% — General Store (mid-range goods)'),
        (18, '18% — Stationery / General Store'),
        (24, '24% — General Store (special goods)'),
    ]

    business        = models.ForeignKey(
                          'BusinessProfile',
                          on_delete=models.CASCADE,
                          related_name='products'
                      )
    category        = models.ForeignKey(
                          Category,
                          on_delete=models.SET_NULL,
                          null=True, blank=True
                      )
    name            = models.CharField(max_length=200)
    sku             = models.CharField(
                          max_length=50, blank=True,
                          verbose_name='SKU / Item Code'
                      )
    description     = models.TextField(blank=True)
    unit            = models.CharField(
                          max_length=20,
                          choices=UNIT_CHOICES,
                          default='pcs'
                      )
    selling_price   = models.DecimalField(max_digits=12, decimal_places=2)
    cost_price      = models.DecimalField(
                          max_digits=12, decimal_places=2, default=0
                      )
    gst_rate        = models.IntegerField(
                          choices=GST_RATES,
                          default=18,
                          verbose_name='GST Rate (%)',
                          help_text='Change any time — takes effect on next invoice'
                      )
    hsn_code        = models.CharField(max_length=10, blank=True)
    stock_quantity  = models.DecimalField(
                          max_digits=12, decimal_places=2, default=0
                      )
    low_stock_alert = models.DecimalField(
                          max_digits=12, decimal_places=2, default=10
                      )
    is_active       = models.BooleanField(default=True)
    created_at      = models.DateTimeField(auto_now_add=True)
    updated_at      = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.sku})" if self.sku else self.name

    @property
    def profit_margin(self):
        if self.cost_price > 0:
            return round(
                ((self.selling_price - self.cost_price)
                 / self.selling_price) * 100, 2
            )
        return 0

    @property
    def is_low_stock(self):
        return self.stock_quantity <= self.low_stock_alert

    class Meta:
        ordering = ['name']


class Customer(models.Model):
    TYPES = [
        ('retail',    'Retail / Walk-in'),
        ('corporate', 'Corporate / School / Bulk'),
    ]

    business      = models.ForeignKey(
                        BusinessProfile,
                        on_delete=models.CASCADE,
                        related_name='customers'
                    )
    name          = models.CharField(max_length=200)
    customer_type = models.CharField(
                        max_length=20,
                        choices=TYPES,
                        default='retail'
                    )
    phone         = models.CharField(max_length=15, blank=True)
    email         = models.EmailField(blank=True)
    address       = models.TextField(blank=True)
    city          = models.CharField(max_length=100, blank=True)
    state         = models.CharField(max_length=100, blank=True)
    gstin         = models.CharField(max_length=15, blank=True)
    is_active     = models.BooleanField(default=True)
    created_at    = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['name']


class Expense(models.Model):
    CATEGORIES = [
        ('rent',        'Rent'),
        ('utilities',   'Electricity / Internet / Phone'),
        ('salary',      'Staff Salary'),
        ('transport',   'Transport / Delivery'),
        ('purchase',    'Stock Purchase'),
        ('marketing',   'Marketing / Ads'),
        ('maintenance', 'Maintenance'),
        ('tax',         'GST / Tax / Fees'),
        ('other',       'Other'),
    ]

    business   = models.ForeignKey(
                     BusinessProfile,
                     on_delete=models.CASCADE,
                     related_name='expenses'
                 )
    title      = models.CharField(max_length=200)
    category   = models.CharField(max_length=30, choices=CATEGORIES)
    amount     = models.DecimalField(max_digits=12, decimal_places=2)
    date       = models.DateField()
    notes      = models.TextField(blank=True)
    receipt    = models.FileField(
                     upload_to='receipts/', blank=True, null=True
                 )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} — ₹{self.amount} ({self.date})"

    class Meta:
        ordering = ['-date']

 # ------
class CashEntry(models.Model):
    PAYMENT_METHODS = [
        ('cash', 'Cash'),
        ('upi',  'UPI'),
    ]

    business       = models.ForeignKey(
                         BusinessProfile,
                         on_delete=models.CASCADE,
                         related_name='cash_entries'
                     )
    date           = models.DateField()
    description    = models.CharField(max_length=200)
    amount         = models.DecimalField(max_digits=12, decimal_places=2)
    payment_method = models.CharField(
                         max_length=10,
                         choices=PAYMENT_METHODS,
                         default='cash'
                     )
    notes          = models.TextField(blank=True)
    created_at     = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.date} - {self.description} - ₹{self.amount}"

    class Meta:
        ordering = ['-date', '-created_at']
        verbose_name = 'Cash Entry'
        verbose_name_plural = 'Cash Entries'