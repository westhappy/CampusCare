"""Render the landscape PDF companion for the course's 15-minute demonstration."""

from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib import colors
from reportlab.lib.utils import simpleSplit
import fitz, subprocess

root = Path(__file__).resolve().parent
out = root / "submission" / "CampusCare-Presentation.pdf"
canvas = Canvas(str(out), pagesize=(960, 540))
canvas.setTitle("CampusCare | Live repair demonstration")
canvas.setAuthor("CampusCare")
ink = "#113e3a"
teal = "#08695f"
cream = "#f6f5eb"
gold = "#f7ce75"
number = 0


def words(x, y, s, size, weight="Helvetica", color=ink, width=845):
    canvas.setFillColor(colors.HexColor(color))
    canvas.setFont(weight, size)
    for line in simpleSplit(s, weight, size, width):
        assert y <= 514, (s, y)
        canvas.drawString(x, 540 - y, line)
        y += size * 1.2
    return y


def page(title, theme=False):
    global number, fg, accent
    if number:
        canvas.showPage()
    number += 1
    bg, fg, accent = (ink, cream, gold) if theme else (cream, ink, teal)
    canvas.setFillColor(colors.HexColor(bg))
    canvas.rect(0, 0, 960, 540, stroke=0, fill=1)
    words(56, 50, "C A M P U S C A R E", 14, "Helvetica-Bold", accent)
    words(875, 50, "%02d" % number, 14, "Helvetica-Bold", accent)
    if title:
        words(56, 124, title, 40, "Helvetica-Bold", fg)


def row(y, label, body):
    words(56, y, label, 24, "Helvetica-Bold", accent, 234)
    words(310, y, body, 23, "Helvetica", fg, 594)


def source(note):
    words(56, 503, note, 13, "Helvetica", fg)


page("", True)
words(53, 229, "CampusCare", 90, "Helvetica-Bold", cream)
words(58, 307, "How a student can follow a campus repair", 36, "Helvetica", gold)
source("Dynamic Web System Development")
page("A reading light stops working")
row(213, "Student", "Which room should I report, and when can someone fix the light?")
row(320, "Administrator", "Which technician can take this job, and when is it due?")
row(
    429,
    "Technician",
    "When can I enter the room, and how do I tell the student the repair is complete?",
)
page("One report moves through six stages", True)
row(206, "01   Submitted", "The student records the fault and its location.")
row(260, "02   Acknowledged", "The administrator confirms receipt.")
row(314, "03   Assigned", "A technician receives the work order.")
row(368, "04   In progress", "The technician starts the repair.")
row(422, "05   Resolved", "The student can now rate the repair.")
row(476, "06   Closed", "The administrator confirms closure.")
page("Live demonstration")
row(
    213,
    "Student view",
    "Keep the issue open while the administrator assigns the repair. Watch the status change.",
)
row(
    320,
    "Technician view",
    "Post a public message and record a private note. Then mark the repair resolved.",
)
row(
    427,
    "Student view",
    "Check the conversation and submit a rating. Reload once to verify the saved review.",
)
page("How the browser gets updates")
words(
    56,
    200,
    "Laravel saves the change in MySQL before a worker sends an update through Redis.",
    24,
    "Helvetica",
    ink,
    414,
)
words(
    56,
    337,
    "Socket.IO alerts the relevant users. Each browser asks the API for the latest information it can access.",
    24,
    "Helvetica",
    ink,
    414,
)
source("System architecture and data flow")
page("Who can see a repair?", True)
row(
    207,
    "Students",
    "Students see their own reports and public replies. Internal notes stay hidden.",
)
row(
    319,
    "Technicians",
    "A technician can open assigned work orders and share internal notes with administrators.",
)
row(
    431,
    "Administrators",
    "Administrators assign work, manage access and check the history of critical actions.",
)
page("Did the repair meet its deadline?")
words(
    56,
    197,
    "An example with two repairs and a 48-hour service target",
    25,
    "Helvetica",
    teal,
)
words(56, 312, "50%", 82, "Helvetica-Bold", ink)
words(357, 312, "60 hours", 82, "Helvetica-Bold", ink)
words(56, 360, "On-time rate", 23, "Helvetica-Bold", teal)
words(357, 360, "Average repair time", 23, "Helvetica-Bold", teal)
words(
    56, 445, "One repair took 48 hours and met the target. The other took 72 hours.", 22
)
source("Dashboard test data. Each repair keeps the target set at assignment.")
page("What the browser tests confirmed")
row(
    211,
    "3 sessions",
    "The student, administrator and technician followed one report without reloading.",
)
row(
    315,
    "27 combinations",
    "Three pages fit three screen sizes in Chrome, Firefox and Edge.",
)
row(
    419,
    "1 saved rating",
    "The review reached all three views. After a reload, the student could not submit it again.",
)
source("GitHub Actions 51952557916. All browser sessions ran on one test host.")
page("", True)
words(56, 193, "The light works again.", 60, "Helvetica-Bold", cream)
words(
    56,
    269,
    "The student can see who handled the repair, what changed and when the work finished.",
    30,
    "Helvetica",
    cream,
    754,
)
words(56, 445, "Questions?", 37, "Helvetica-Bold", gold)
canvas.save()
doc = fitz.open(out)
arch = fitz.open(
    stream=subprocess.check_output(["dot", "-Tpdf", str(root / "architecture.dot")]),
    filetype="pdf",
)
doc[4].show_pdf_page(fitz.Rect(494, 155, 913, 480), arch, 0)
doc.saveIncr()
