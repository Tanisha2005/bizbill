#  🧾 BIZBILL: GST BILLING & ANALYTICS SYSTEM
BizBill is a full-stack Django web application that digitizes business billing.
Built to replace manual paper invoices with a GST-compliant billing, inventory, and analytics system, including UPI QR payments.

# LIVE ON - https://bizbill.onrender.com/

#  🌍 PROBLEM
Many small shops still rely on handwritten bills or spreadsheets, leading to:
- Missing GST breakdown and compliance risks
- No inventory tracking or sales visibility
- No structured payment records
- Lack of business analytics
- No digital payment convenience
BizBill solves these gaps with a simple, practical solution.

# ✨ FEATURES
  ## 🧾 Smart GST Billing
      Auto GST calculation (CGST + SGST / IGST)
      Discount-aware tax calculation
      Professional PDF invoices with logo & UPI QR code
      Supports multiple GST slabs
 ## 💳 Payment Tracking
      Partial or full payment support
      Multiple payment modes (Cash, UPI, Card, Bank)
      Invoice status tracking (Draft → Partial → Paid)
 ## 📦 Inventory Management
      Product catalog with SKU & HSN code
      Auto stock updates per sale
      Low stock alerts
      Fast product search
 ## 📊 Analytics Dashboard
      Revenue KPIs (daily, monthly, yearly)
      Sales trends & product insights
      GST summary reports
      Expense tracking
 ## 📄 Professional Invoice Output
      GST breakdown with HSN codes
      Business details & bank info
      UPI QR for instant payment

#    🛠️ TECH STACK
Backend -  Django 4.2 
Database -  PostgreSQL 
Frontend -  Bootstrap 5, Chart.js 
PDF -  ReportLab 
QR Code -  qrcode[pil] 
Deployment -  Render 
Version Control - GitHub

# PROJECT STRUCTURE 

bizbill/
├── core/           # BusinessProfile, Customer, Category, Product, Expense, CashEntry
├── billing/        # Invoice, InvoiceItem, Payment + views + forms + PDF generator
├── analytics/      # Dashboard, Revenue Report, Expense Analytics
├── templates/      # All HTML templates
├── static/         # CSS, JS
├── blessing.png    # Blessing image for PDF
├── logo.png        # Shop logo for PDF
├── Procfile        # Render deployment
├── requirements.txt
└── runtime.txt


#    📊 GST Calculation
Taxable Amount = Subtotal - Discount
CGST = Taxable Amount × GST Rate / 200
SGST = Taxable Amount × GST Rate / 200
IGST = Taxable Amount × GST Rate / 100
Grand Total = Taxable Amount + Tax + Round Off

# 🚀 SETUP
git clone https://github.com/Tanisha2005/bizbill.git
cd bizbill
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

# 🔐 SECURITY HIGHLIGHTS
- Authentication-protected views
- Environment-based secrets
- CSRF protection enabled
- Production-ready configuration

# 📸 Screenshots

### Dashboard
![Dashboard](screenshots/Dashboard.png)

### Invoice Page
![Invoice](screenshots/Invoice_entry.png)

### PDF Bill
![Invoice](screenshots/invoice_pdf.png)


# BY:
##   Tanisha Jain - [@Tanisha2005](https://github.com/Tanisha2005)
