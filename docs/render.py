"""Build the course PDFs offline with Pandoc, Graphviz, ReportLab and PyMuPDF."""

from pathlib import Path
import html, re, subprocess, yaml, fitz

D = Path(__file__).resolve().parent
out = D / "submission"
out.mkdir(exist_ok=True)


def source(f):
    return (D / (f + ".md")).read_text()


def md(t):
    t = re.sub(
        r"\]\((?!https?:)([^)]+)\)",
        lambda m: "](https://github.com/westhappy/CampusCare/blob/feature/responsive-qa/"
        + ("" if m[1].startswith("../") else "docs/")
        + m[1].removeprefix("../")
        + ")",
        t,
    )
    t = re.sub(r"^       (.+)$", r"\n`\1`  ", t, flags=re.M)
    s = subprocess.check_output(
        ["pandoc", "-f", "gfm", "-t", "html5"], input=t, text=True
    )
    return re.sub(r"<td[^>]*>Active</td>", '<td class="scheduled">Active</td>', s)


def graph(name):
    s = subprocess.check_output(["dot", "-Tsvg", str(D / (name + ".dot"))], text=True)
    return '<div class="diagram">' + s[s.index("<svg") :] + "</div>"


def part(s, start, end=None):
    return s[s.index(start) : s.index(end) if end else None]


project = [
    md("# " + s) for s in re.split(r"^# ", source("project-report"), flags=re.M)[1:]
]
db = source("database")
ug = source("user-manual")
ts = source("test-report")
st = source("staging")
sec = source("security-review")
tech = [
    md("""# How a report moves through CampusCare

Vue 3, Vue Router and Pinia run in the browser. Nginx serves the interface and routes requests to Laravel and Socket.IO. The backend uses Sanctum sessions, policies and MySQL transactions. The browser never connects to MySQL or Redis directly.""")
    + graph("architecture")
    + md("""## From a database change to a live update

Laravel saves the issue, history and any inbox notices in MySQL. After commit, the worker takes a queued job and publishes the recipient IDs through Redis to Socket.IO. The relay uses a single-use ticket and joins the authenticated account to its room. Each affected browser fetches the current report through the API, which checks access again. The signal carries no report text or image.

If live delivery fails, the committed repair remains in MySQL. The user can reopen the report to read the saved state. The worker retries failed jobs and the client reconnects with a fresh ticket."""),
    md("""# Data relationships

The diagram covers the twelve core tables. A fork marks the many side of a relationship. The dashed link represents Laravel's polymorphic notification recipient. Settings apply across the system.""")
    + graph("entities")
    + md("""## Why the model separates events from reports

One issue has one current state but can have many history rows, files and comments. Bookmarks connect users and issues without copying either record. The feedback table enforces a unique issue and user pair. The API also checks that the author is the reporter.

A category can be deactivated while older reports retain their original reference. An administrator's soft deletion hides a report while preserving the evidence needed for review."""),
    md("# Keys and record lifecycles\n\n" + db[db.index("| Table") :]),
    md(source("installation")),
    md(st.split("## Release checks")[0]),
    md("# Release and recovery\n\n" + part(st, "## Release checks")),
    md(ug.split("## Administrators")[0]),
    md("# Account administration and support\n\n" + part(ug, "## Administrators")),
    md(
        ts.split("## Regression history")[0]
        + part(ts, "## Manual checks", "## Security and performance")
    ),
    md(
        "# Regression history\n\n"
        + part(ts, "## Regression history", "## Manual checks")
        + part(ts, "## Security and performance", "## Three-role")
    ),
    md(
        "# Live verification\n\n"
        + part(ts, "## Three-role", "## Clean installation")
        + "\n\n"
        + part(sec, "## Changes from review")
    ),
    md(sec.split("## Changes from review")[0]),
    md("# Release verification\n\n" + part(ts, "## Clean installation")),
]
spec = yaml.safe_load((D / "openapi.yaml").read_text())
ops = [
    (
        m.upper(),
        p,
        d.get("summary", d["operationId"]),
        ", ".join(map(str, d["responses"])),
    )
    for p, item in spec["paths"].items()
    for m, d in item.items()
    if m in ["get", "patch", "post", "put", "delete"]
]
assert len(ops) == 37
for i in [0, 19]:
    tech.append(
        md(
            "# API operations "
            + ("1–19" if not i else "20–37")
            + "\n\nAll paths use **/api/v1**. Read the [OpenAPI contract](openapi.yaml) for field rules and full responses. The application obtains the Sanctum CSRF cookie before authenticated writes.\n\n| Method | Path | Purpose | Responses |\n|---|---|---|---|\n"
            + "\n".join("| " + " | ".join(r) + " |" for r in ops[i : i + 19])
        )
    )
schemas = spec["components"]["schemas"]


def fields(v):
    return ", ".join(v.get("properties", {})) or "See the composed schema in OpenAPI."


for num in [0, 11]:
    tech.append(
        md(
            "# "
            + (
                "Request and response fields"
                if not num
                else "Workflow and analytics fields"
            )
            + "\n\n| Schema | Properties |\n|---|---|\n"
            + "\n".join(
                "| " + k + " | " + fields(v) + " |"
                for k, v in list(schemas.items())[num : num + 11]
            )
            + "\n\nThe local read-only reference at **/api-docs/** expands each operation and schema. A file upload uses multipart form data. Clients should request JSON, display validation errors and respect the access restrictions returned by the API."
        )
    )
from lxml import html as hx
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle, Spacer
import io

ink = "#143b3b"
green = "#07675e"


def para(t, size, bold=False, color=ink):
    t = (
        t.replace("→", " to ")
        .replace("　", " ")
        .replace("≤", "up to ")
        .replace("·", " / ")
    )
    t = re.sub("<a href=", '<a color="#066b61" href=', t)
    return Paragraph(
        t,
        ParagraphStyle(
            "body",
            fontName="Helvetica-Bold" if bold else "Helvetica",
            fontSize=size,
            leading=size * 1.34,
            textColor=colors.HexColor(color),
            splitLongWords=1,
        ),
    )


def inner(e):
    return re.sub(
        r"\s+",
        " ",
        html.escape(e.text or "")
        + "".join(hx.tostring(ch, encoding="unicode") for ch in e),
    ).strip()


def blocks(h, z):
    items = []
    for e in hx.fragments_fromstring(h):
        tag = e.tag
        if tag == "h1":
            items.append(para(inner(e), z * 2.13, True))
        elif tag == "h2":
            items += [Spacer(1, 5), para(inner(e), z * 1.24, True, green)]
        elif tag == "table":
            rows = e.xpath(".//tr")
            n = len(rows[0])
            w = {
                2: [0.28, 0.72],
                3: [0.27, 0.47, 0.26],
                4: [0.14, 0.36, 0.32, 0.18],
                5: [0.39, 0.1525, 0.1525, 0.1525, 0.1525],
            }[n]
            if "Remaining action" in e.text_content():
                w = [0.20, 0.5, 0.30]
            matrix = []
            styles = [
                ("BACKGROUND", (0, 0), (-1, 0), ink),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), ["#edf5f3", "#ffffff"]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -1), 0.35, "#c6dad7"),
                ("TOPPADDING", (0, 0), (-1, -1), z * 0.46),
                ("BOTTOMPADDING", (0, 0), (-1, -1), z * 0.46),
            ]
            for i, row in enumerate(rows):
                line = []
                for j, col in enumerate(row):
                    active = col.text_content() == "Active"
                    if active:
                        styles.extend(
                            [
                                ("BACKGROUND", (j, i), (j, i), green),
                                ("BOX", (j, i), (j, i), 1, "#ffffff"),
                            ]
                        )
                    line.append(
                        para(
                            inner(col),
                            z * 0.89,
                            not i or not j,
                            "#ffffff" if not i or active else (green if not j else ink),
                        )
                    )
                matrix.append(line)
            items.append(
                Table(matrix, colWidths=[v * 510 for v in w], style=TableStyle(styles))
            )
        elif tag in ["ul", "ol"]:
            for k, li in enumerate(e):
                items.extend(
                    [
                        para(
                            (
                                "%d.  " % (k + int(e.get("start", "1")))
                                if tag == "ol"
                                else "•  "
                            )
                            + inner(li).replace("<p>", "").replace("</p>", "<br/>"),
                            z,
                        ),
                        Spacer(1, z * 0.54),
                    ]
                )
        elif tag == "div":
            items.append(Spacer(510, 309))
        elif tag == "p" and len(e) and e[0].tag == "code" and not e.text:
            items.append(para(inner(e), z * 0.86, False, green))
        elif tag == "pre":
            items.append(
                para(html.escape(e.text_content()).replace("\n", "<br/>"), z * 0.82)
            )
        else:
            items.append(para(inner(e), z))
        items.append(Spacer(1, z * 0.69))
    return items


def render(kind, body):
    buf = io.BytesIO()
    c = Canvas(buf, pagesize=(600, 825))
    diagrams = []
    for i, h in enumerate(body, 1):
        c.setFillColor(colors.HexColor(green))
        c.rect(0, 818, 600, 7, stroke=0, fill=1)
        c.setFont("Helvetica-Bold", 10)
        c.drawString(45, 780, "C A M P U S C A R E")
        c.drawRightString(555, 780, kind.upper())
        c.setStrokeColor(colors.HexColor("#bdd4d1"))
        c.line(45, 766, 555, 766)
        c.line(45, 51, 555, 51)
        c.setFont("Helvetica", 9)
        c.drawString(45, 33, "DYNAMIC WEB SYSTEM DEVELOPMENT")
        total = len(body) + (4 if kind == "Technical Guide" else 0)
        c.drawRightString(555, 33, "REVIEW DRAFT    /    %02d OF %02d" % (i, total))
        z = 13.5
        while True:
            items = blocks(h, z)
            if sum(k.wrap(510, 680)[1] for k in items) <= 682:
                break
            z -= 0.25
            assert z >= 8.25, (i, z)
        y = 746
        for obj in items:
            y -= obj.wrap(510, 680)[1]
            if isinstance(obj, Spacer) and obj.height == 309:
                diagrams.append((i - 1, 825 - y - 309))
            obj.drawOn(c, 45, y)
        print(kind, i, z, round(y))
        c.showPage()
    c.save()
    doc = fitz.open(stream=buf.getvalue(), filetype="pdf")
    for i, top in diagrams:
        data = subprocess.check_output(
            ["dot", "-Tpdf", str(D / (["architecture", "entities"][i] + ".dot"))]
        )
        diagram = fitz.open(stream=data, filetype="pdf")
        doc[i].show_pdf_page(fitz.Rect(45, top, 555, top + 309), diagram, 0)
    if kind == "Technical Guide":
        # Keep the assessed manual readable even after the CI artifact expires.
        with fitz.open(out / "CampusCare-Illustrated-Guide.pdf") as guide:
            assert len(guide) == 4 and all(page.get_images() for page in guide)
            doc.insert_pdf(guide)
        doc.set_toc(
            [
                [1, "Technical guide", 1],
                [1, "User manual", 7],
                [1, "Test evidence", 9],
                [1, "API reference", 14],
                [1, "Illustrated walkthrough", len(body) + 1],
            ]
        )
    else:
        doc.set_toc([
            [1, hx.fromstring(h).find(".//h1").text_content(), i]
            for i, h in enumerate(body, 1)
        ])
    doc.set_metadata({"title": "CampusCare | " + kind, "author": "CampusCare"})
    doc.save(
        out / ("CampusCare-" + kind.replace(" ", "-") + ".pdf"), garbage=4, deflate=True
    )


render("Project Report", project)
render("Technical Guide", tech)
