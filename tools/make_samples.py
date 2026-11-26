"""Writes the sample corpus in samples/: one fictional company, four file formats.
The company is invented, so the model cannot answer from what it learned in training."""
from pathlib import Path

from docx import Document
from fpdf import FPDF

OUT = Path(__file__).resolve().parent.parent / "samples"

HANDBOOK = [  # PDF, one section per page
    ("1. Working hours", """Halcyon Robotics has a standard working week of 40 hours, Monday to Friday. Core hours, when every employee must be available, are 11:00 to 16:00 India Standard Time. Outside core hours, employees choose their own start and end times. Employees in the Pune assembly plant work fixed shifts: the morning shift runs from 06:00 to 14:00 and the evening shift from 14:00 to 22:00.

Overtime is paid only when a manager approves it in the HR portal before the work is done. Approved overtime is paid at 1.5 times the normal hourly rate on weekdays and 2 times the normal hourly rate on Sundays and public holidays."""),
    ("2. Leave", """Full-time employees receive 24 days of paid annual leave per calendar year. Up to 8 unused days can be carried forward into the next year; any remaining unused days are lost on 31 March. Employees also receive 12 days of paid sick leave per year. Sick leave of more than 3 consecutive days requires a medical certificate.

Parental leave is 26 weeks for the primary caregiver and 4 weeks for the secondary caregiver, both fully paid. Bereavement leave is 5 paid days. Leave requests must be submitted in the HR portal at least 10 working days in advance, except for sick and bereavement leave."""),
    ("3. Remote work", """Employees outside the Pune plant may work remotely for up to 3 days per week. Every employee must be in the office on Tuesdays and Thursdays, which are the company's collaboration days. Employees who want to work fully remotely for more than 2 consecutive weeks need written approval from their department head.

Halcyon pays a home-office allowance of Rs. 15,000 once, in the first year of employment, for a desk, chair or monitor. The company also reimburses internet costs of up to Rs. 1,000 per month for employees who work remotely at least one day a week."""),
    ("4. Expenses and travel", """Business expenses are claimed in the Expensify app within 30 days of the expense. Claims older than 30 days are not reimbursed. Every claim above Rs. 500 needs a photo of the receipt. Reimbursements are paid with the next monthly salary.

Domestic flights must be booked in economy class through the company travel desk. The daily meal allowance during business travel is Rs. 2,500 in metro cities and Rs. 1,800 elsewhere. Hotel bookings are capped at Rs. 7,000 per night. International travel needs approval from a vice president at least 3 weeks before departure."""),
    ("5. Probation and notice", """New employees serve a probation period of 6 months. During probation, either side can end employment with 15 days of notice. After probation, the notice period is 60 days for all employees, and 90 days for employees at the level of director or above.

Performance reviews take place twice a year, in April and October. Salary increases decided in the April review take effect from 1 July."""),
]

SPEC_INTRO = """The Halcyon R2 is an autonomous mobile robot that moves shelves and totes inside warehouses. It navigates with a 360-degree lidar and two depth cameras and does not need magnetic tape or floor markers. This document gives the technical specification of the R2 with firmware 3.3."""

SPEC_TABLE = [
    ("Rated payload", "45 kg"), ("Maximum payload (towing mode)", "120 kg"),
    ("Top speed", "1.8 m/s"), ("Speed near people", "0.6 m/s"),
    ("Battery", "48 V lithium iron phosphate, 1.2 kWh"), ("Runtime per charge", "6.5 hours at rated payload"),
    ("Charging time, 10% to 90%", "90 minutes on the D2 dock"), ("Lidar range", "25 m"),
    ("Weight without payload", "68 kg"), ("Dimensions", "740 x 520 x 310 mm"),
    ("Ingress protection", "IP54"), ("Operating temperature", "0 to 45 degrees C"),
]

SPEC_SECTIONS = [
    ("Safety", """The R2 slows to 0.6 m/s whenever its cameras detect a person within 2 metres, and it stops completely if a person is within 0.5 metres. Two red emergency stop buttons are mounted on the front and rear corners. After an emergency stop, an operator must release the button and confirm on the tablet before the robot moves again. The R2 is certified to ISO 3691-4 for driverless industrial trucks."""),
    ("Charging", """The R2 returns to a D2 docking station on its own when its battery falls to 20%. One D2 dock can serve up to 6 robots in rotation. Opportunity charging is supported: the robot can charge for a few minutes between tasks without harming battery life. The battery is rated for 3,000 full charge cycles before it falls below 80% of its original capacity."""),
    ("Fleet software", """Robots are managed from Halcyon Fleet Manager, which runs on a local server inside the warehouse. One Fleet Manager server supports up to 150 robots. Robots connect to it over Wi-Fi 6 on the 5 GHz band, and Fleet Manager exposes a REST API that warehouse management systems use to send transport orders."""),
    ("Warranty and service", """The R2 comes with a 24-month warranty covering parts and labour. Batteries are covered for 36 months. Preventive maintenance is required every 2,000 operating hours and takes about 45 minutes per robot. Service requests are opened at support.halcyon-robotics.example or by phone, and the guaranteed response time is 4 business hours."""),
]

FAQ = """# IT and Security FAQ

## How long must my password be?
Passwords for company accounts must be at least 14 characters long. Passwords do not expire on a schedule; you must change a password only if you think it has been exposed. Never reuse a company password on any other website.

## Is multi-factor authentication required?
Yes. Multi-factor authentication (MFA) is required for email, the HR portal, GitHub and the VPN. Use the Okta Verify app on your phone. SMS codes are not allowed as a second factor, because SIM-swap attacks can intercept them.

## When do I need the VPN?
Connect to the GlobalProtect VPN before you open any internal system from outside the office, including Fleet Manager test servers and the HR portal. The VPN is not needed for email, Slack or Google Drive, which are protected by MFA instead.

## What do I do if my laptop is lost or stolen?
Report it to the IT helpdesk within 4 hours, by calling extension 4357 or emailing helpdesk@halcyon-robotics.example. IT will lock and wipe the laptop remotely. If the theft happened outside the office, also file a police report and upload a copy to the helpdesk ticket within 7 days.

## Can I install my own software?
You can install software from the Self Service catalogue without approval. Anything not in the catalogue needs a ticket to IT, which reviews it within 3 business days. Browser extensions are limited to an approved list of 20 extensions.

## How do I report a phishing email?
Click the "Report Phish" button in Gmail. Do not forward the email to anyone. The security team runs a simulated phishing test every quarter, and employees who click a simulated link must complete a 20-minute training module within one week.

## Where should I store work files?
Store work files only in the company Google Drive or in GitHub repositories under the halcyon-robotics organisation. USB storage drives are blocked on company laptops. Customer data must never be copied to a personal device.
"""

NOTES = """HALCYON R2 FIRMWARE RELEASE NOTES

Firmware 3.3 - released 14 October 2026
- Added opportunity charging: robots can now charge for short periods between tasks.
- Reduced the time to re-plan a path around a blocked aisle from 2.4 seconds to 0.9 seconds.
- Fixed a bug where robots could stop at the wrong dock after a Wi-Fi reconnect.
- Known issue: the speed limit near people is ignored for about 1 second after an emergency stop is released. A fix is planned for 3.3.1. Until then, operators should wait 3 seconds after releasing an emergency stop before confirming on the tablet.

Firmware 3.2 - released 2 July 2026
- Added support for the second depth camera on R2 units built after March 2026.
- Fleet Manager can now pause all robots in one zone with a single command.
- Battery health is now reported to Fleet Manager every 10 minutes instead of every hour.
- Fixed a memory leak that caused the navigation process to restart after about 9 days of uptime.

Firmware 3.1 - released 19 March 2026
- Introduced towing mode, which raises the maximum payload to 120 kg when pulling a cart.
- Improved localisation in long, featureless aisles by using ceiling features from the depth cameras.
- Removed support for the old D1 docking station. Sites still using D1 docks must stay on firmware 3.0 or upgrade to D2 docks.

Upgrade procedure
Firmware is installed from Fleet Manager under Settings > Firmware. Upgrade robots in batches of no more than 10 so that the rest of the fleet keeps working. Each robot takes about 12 minutes to upgrade and must be docked with at least 40% battery during the upgrade. Downgrading to an older firmware version requires a ticket to Halcyon support.
"""


def write_pdf(path):
    pdf = FPDF()
    pdf.set_auto_page_break(True, margin=20)
    for title, body in HANDBOOK:
        pdf.add_page()
        if title.startswith("1."):
            pdf.set_font("Helvetica", "B", 16)
            pdf.cell(0, 10, "Halcyon Robotics Employee Handbook (2026)", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "B", 13)
        pdf.cell(0, 9, title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", size=11)
        pdf.multi_cell(0, 6, body)
    pdf.output(str(path))


def write_docx(path):
    doc = Document()
    doc.add_heading("Halcyon R2 Technical Specification", 0)
    doc.add_paragraph(SPEC_INTRO)
    doc.add_heading("Specifications", 1)
    table = doc.add_table(rows=0, cols=2)
    for name, value in SPEC_TABLE:
        row = table.add_row().cells
        row[0].text, row[1].text = name, value
    for title, body in SPEC_SECTIONS:
        doc.add_heading(title, 1)
        doc.add_paragraph(body)
    doc.save(str(path))


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    write_pdf(OUT / "employee_handbook.pdf")
    write_docx(OUT / "r2_spec.docx")
    (OUT / "it_security_faq.md").write_text(FAQ, encoding="utf-8")
    (OUT / "firmware_release_notes.txt").write_text(NOTES, encoding="utf-8")
    print("wrote", sorted(p.name for p in OUT.iterdir()))
