"""Generate a synthetic bank-statement PDF to test the agent."""
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

PATH = "/tmp/sample_statement.pdf"

rows = [
    ("01/04/2026", "UPI/SWIGGY BANGALORE",              "450.00"),
    ("02/04/2026", "UPI/ZOMATO ORDER",                  "820.50"),
    ("03/04/2026", "UBER TRIP BLR",                    "320.00"),
    ("04/04/2026", "AMAZON RETAIL INDIA",              "1299.00"),
    ("05/04/2026", "NETFLIX SUBSCRIPTION",              "649.00"),
    ("06/04/2026", "BIGBASKET GROCERY",                "2150.75"),
    ("07/04/2026", "IRCTC TRAIN BOOKING",              "1840.00"),
    ("08/04/2026", "AIRTEL BILL PAY",                   "599.00"),
    ("09/04/2026", "FLIPKART PURCHASE",                "3499.00"),
    ("10/04/2026", "APOLLO PHARMACY",                   "412.30"),
    ("11/04/2026", "OLA CAB",                           "187.00"),
    ("12/04/2026", "STARBUCKS CAFE",                    "380.00"),
    ("13/04/2026", "HPCL PETROL",                      "2200.00"),
    ("14/04/2026", "SPOTIFY PREMIUM",                   "119.00"),
    ("15/04/2026", "MYNTRA ORDER",                     "1850.00"),
    ("16/04/2026", "ZEPTO GROCERY",                     "640.25"),
    ("17/04/2026", "BOOKMYSHOW PVR",                    "520.00"),
    ("18/04/2026", "ATM CASH WDL",                     "5000.00"),
    ("19/04/2026", "EMI LOAN HDFC",                    "8500.00"),
    ("20/04/2026", "RENT NOBROKER",                   "25000.00"),
]

c = canvas.Canvas(PATH, pagesize=A4)
c.setFont("Courier", 10)
y = 800
c.drawString(50, y, "SAMPLE BANK STATEMENT - APRIL 2026")
y -= 20
c.drawString(50, y, "Date        Description                       Amount")
y -= 15
for d, desc, amt in rows:
    c.drawString(50, y, f"{d}  {desc:<34}  {amt:>10}")
    y -= 14
c.save()
print(f"Wrote {PATH}")
