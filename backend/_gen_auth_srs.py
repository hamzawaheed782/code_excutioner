# -*- coding: utf-8 -*-
"""Generate the as-built IEEE-style SRS for Code Runner authentication."""

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor, Twips, Cm, Emu
from datetime import date

OUT = r"C:\Users\Shahma\Program\node\code-runner\backend\Code_Runner_Authentication_SRS.docx"

NAVY = RGBColor(0x1F, 0x4E, 0x79)
STEEL = RGBColor(0x2E, 0x75, 0xB6)
BLACK = RGBColor(0x22, 0x22, 0x22)
WHITE = "FFFFFF"
HEADER_FILL = "1F4E79"
ALT_FILL = "F3F6FA"
NOTE_FILL = "FFF8E8"

doc = Document()

# ---------- styles ----------
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(12)
normal.font.color.rgb = BLACK
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
pf = normal.paragraph_format
pf.space_after = Pt(8)
pf.space_before = Pt(0)
pf.line_spacing = 1.15

for style_name, size, before, after, color, bold in [
    ("Heading 1", 16, 16, 8, NAVY, True),
    ("Heading 2", 13, 12, 6, STEEL, True),
    ("Heading 3", 12, 10, 4, NAVY, True),
]:
    st = doc.styles[style_name]
    st.font.name = "Times New Roman"
    st.font.size = Pt(size)
    st.font.bold = bold
    st.font.color.rgb = color
    st.font.italic = False
    st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.paragraph_format.space_before = Pt(before)
    st.paragraph_format.space_after = Pt(after)
    st.paragraph_format.line_spacing = 1.15
    st.paragraph_format.keep_with_next = True

section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.left_margin = Inches(1)
section.right_margin = Inches(1)
section.top_margin = Inches(1)
section.bottom_margin = Inches(0.9)
section.header_distance = Inches(0.4)
section.footer_distance = Inches(0.4)
section.different_first_page_header_footer = True

def _run_font(run, size=12, bold=False, italic=False, color=BLACK, name="Times New Roman"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color

def add_text(text, size=12, bold=False, italic=False, color=BLACK, align="left", space_after=8, space_before=0, center_page=False):
    p = doc.add_paragraph()
    p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER, "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(text)
    _run_font(r, size, bold, italic, color)
    return p

def h1(text):
    return doc.add_heading(text, level=1)

def h2(text):
    return doc.add_heading(text, level=2)

def h3(text):
    return doc.add_heading(text, level=3)

def body(text):
    return add_text(text, align="justify")

def note(text):
    p = add_text(text, size=11, italic=True, align="justify", space_after=10)
    return p

def bullet(text, level=0):
    p = doc.add_paragraph(style="List Bullet")
    p.clear()
    p.paragraph_format.left_indent = Inches(0.35 + 0.25 * level)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.line_spacing = 1.08
    r = p.add_run(text)
    _run_font(r, 12)
    return p

def numbered_item(n, text):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    p.paragraph_format.first_line_indent = Inches(-0.3)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.1
    r = p.add_run(f"{n}. {text}")
    _run_font(r, 12)
    return p

def shade_cell(cell, fill):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)

def set_cell_border(cell):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), "BFCBDC")
        tcBorders.append(el)
    tcPr.append(tcBorders)

def set_cell_text(cell, text, bold=False, color=BLACK, size=10, fill=None, align="left"):
    cell.text = ""
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        p = cell.paragraphs[0] if i == 0 else cell.add_paragraph()
        p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER}[align]
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(line)
        _run_font(r, size, bold, False, color)
    if fill:
        shade_cell(cell, fill)
    set_cell_border(cell)
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for m in ("top", "left", "bottom", "right"):
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), "60")
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tcPr.append(mar)

def prevent_row_split(row):
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)

def mark_header_row(row):
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    trPr.append(tblHeader)

def set_table_widths(table, widths):
    table.autofit = False
    table.allow_autofit = False
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement("w:tblPr")
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    total = sum(widths)
    tblW.set(qn("w:w"), str(int(total * 1440)))
    tblW.set(qn("w:type"), "dxa")
    grid = tbl.find(qn("w:tblGrid"))
    if grid is not None:
        for child in list(grid):
            grid.remove(child)
    else:
        grid = OxmlElement("w:tblGrid")
        tblPr.addnext(grid)
    for w in widths:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(w * 1440)))
        grid.append(gc)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = Inches(widths[idx])
            tc = cell._tc
            tcPr = tc.get_or_add_tcPr()
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is None:
                tcW = OxmlElement("w:tcW")
                tcPr.append(tcW)
            tcW.set(qn("w:w"), str(int(widths[idx] * 1440)))
            tcW.set(qn("w:type"), "dxa")

def add_table(headers, rows, widths, header=True):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for i, h in enumerate(headers):
        set_cell_text(table.rows[0].cells[i], h, bold=True, color=RGBColor(255, 255, 255), size=10, fill=HEADER_FILL, align="left")
    mark_header_row(table.rows[0])
    prevent_row_split(table.rows[0])
    for r_idx, row in enumerate(rows):
        fill = ALT_FILL if r_idx % 2 else "FFFFFF"
        for c_idx, val in enumerate(row):
            set_cell_text(table.rows[r_idx + 1].cells[c_idx], val, size=10, fill=fill)
        prevent_row_split(table.rows[r_idx + 1])
    set_table_widths(table, widths)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return table

def caption(text):
    add_text(text, size=10, italic=True, bold=True, color=NAVY, space_before=8, space_after=4)

def page_break():
    doc.add_page_break()

def add_page_field(paragraph, kind):
    run = paragraph.add_run()
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    run._r.append(fld1)
    run2 = paragraph.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = f" {kind} "
    run2._r.append(instr)
    run3 = paragraph.add_run()
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run3._r.append(fld2)
    for r in (run, run2, run3):
        _run_font(r, 9, color=NAVY)

def setup_header_footer():
    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hp.paragraph_format.space_after = Pt(2)
    r = hp.add_run("Code Runner  ·  Authentication Module SRS")
    _run_font(r, 9, color=NAVY)
    r2 = hp.add_run("\tSRS-CR-AUTH-V1.0")
    _run_font(r2, 9, color=NAVY)
    # tab stop at right margin
    pPr = hp._p.get_or_add_pPr()
    tabs = OxmlElement("w:tabs")
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "right")
    tab.set(qn("w:pos"), "9360")
    tabs.append(tab)
    pPr.append(tabs)
    # bottom border
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "1F4E79")
    pBdr.append(bottom)
    pPr.append(pBdr)

    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pPr = fp._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    top = OxmlElement("w:top")
    top.set(qn("w:val"), "single")
    top.set(qn("w:sz"), "6")
    top.set(qn("w:space"), "1")
    top.set(qn("w:color"), "1F4E79")
    pBdr.append(top)
    pPr.append(pBdr)
    tabs = OxmlElement("w:tabs")
    tab = OxmlElement("w:tab")
    tab.set(qn("w:val"), "right")
    tab.set(qn("w:pos"), "9360")
    tabs.append(tab)
    pPr.append(tabs)
    r = fp.add_run("As-implemented baseline  ·  29 November 2026")
    _run_font(r, 9, color=NAVY)
    r = fp.add_run("\tPage ")
    _run_font(r, 9, color=NAVY)
    add_page_field(fp, "PAGE")
    r = fp.add_run(" of ")
    _run_font(r, 9, color=NAVY)
    add_page_field(fp, "NUMPAGES")

    # empty first page header/footer
    section.first_page_header.paragraphs[0].text = ""
    section.first_page_footer.paragraphs[0].text = ""

def enable_update_fields():
    settings = doc.settings.element
    upd = OxmlElement("w:updateFields")
    upd.set(qn("w:val"), "true")
    settings.append(upd)

def add_toc_field():
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run()
    fld = OxmlElement("w:fldChar")
    fld.set(qn("w:fldCharType"), "begin")
    run._r.append(fld)
    run2 = p.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = r' TOC \o "1-2" \h \z \u '
    run2._r.append(instr)
    run3 = p.add_run()
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "separate")
    run3._r.append(fld2)
    run4 = p.add_run("Update this field in Word if the entries are not listed (References → Update Table, or right-click the field). A fixed contents list follows.")
    _run_font(run4, 11, italic=True, color=STEEL)
    run5 = p.add_run()
    fld3 = OxmlElement("w:fldChar")
    fld3.set(qn("w:fldCharType"), "end")
    run5._r.append(fld3)

# ===================== TITLE =====================
setup_header_footer()
enable_update_fields()

for _ in range(2):
    add_text("", space_after=0)

add_text("SOFTWARE REQUIREMENTS SPECIFICATION", size=22, bold=True, color=NAVY, align="center", space_after=6)
add_text("IEEE-style specification, adapted from the Annex A reference structure", size=11, italic=True, color=STEEL, align="center", space_after=14)
add_text("User Authentication Module", size=18, bold=True, color=NAVY, align="center", space_after=2)
add_text("Login, Signup, Session, and Access Control", size=14, color=STEEL, align="center", space_after=8)
add_text("Code Runner", size=16, bold=True, align="center", space_after=16)

caption("Document control")
add_table(
    ["Item", "Value"],
    [
        ["Document title", "Software Requirements Specification for the Code Runner User Authentication Module"],
        ["Document identifier", "SRS-CR-AUTH-V1.0"],
        ["Version", "1.0"],
        ["Status", "As-implemented baseline (reverse-engineered from source)"],
        ["Date", "29 November 2026"],
        ["Product", "Code Runner — browser application for writing, running, and reviewing code"],
        ["Module", "Local registration, local login, Google sign-in initiation, JWT cookie session, logout, and protection of editor, history, profile, and submission interfaces"],
        ["Prepared from", "Source inspection of the Code Runner frontend and backend. Application code was not changed."],
        ["Structure guide", "SRS_Guide.pdf — Annex A, Software Requirements Specification for an AI-Driven Job Matching Platform (example dated 19 May 2025)"],
        ["Companion analysis", "Authentication_Code_Analysis.md"],
    ],
    [2.1, 4.4],
)

body("This document records what the authentication module does in the source that was inspected. It is a specification of the current software, written so that a developer or tester can check each statement against that software. It is not a tender for features that have not been built. Where the code starts a feature and does not finish it, the unfinished part is stated as a defect or as a limitation.")

page_break()

h1("Revision history")
add_table(
    ["Version", "Date", "Description", "Basis"],
    [["1.0", "29 November 2026", "Initial as-built specification of login, signup, token handling, logout, and protected access.", "Source tree inspected on this date. No runtime test suite for authentication was present."]],
    [1.0, 1.5, 2.8, 1.2],
)

h1("Table of contents")
add_toc_field()
contents = [
    "1. Introduction",
    "1.1 Purpose",
    "1.2 Document conventions",
    "1.3 Intended audience",
    "1.4 Project scope",
    "1.5 References",
    "1.6 Document overview",
    "2. Overall description",
    "2.1 Product perspective",
    "2.2 Product functions",
    "2.3 User classes and characteristics",
    "2.4 Operating environment",
    "2.5 Design and implementation constraints",
    "2.6 User documentation",
    "2.7 Assumptions and dependencies",
    "3. System features and functional requirements",
    "3.1 Local registration",
    "3.2 Local login",
    "3.3 Token and cookie",
    "3.4 Logout",
    "3.5 Current user and profile",
    "3.6 Google sign-in",
    "3.7 Client navigation and route protection",
    "3.8 Protection of submission resources",
    "3.9 Error responses",
    "4. External interface requirements",
    "5. Non-functional requirements",
    "6. Data requirements",
    "7. Use case specifications",
    "8. System behavior",
    "9. Limitations, defects, and future enhancements",
    "10. Traceability",
    "Appendix A. API catalogue",
    "Appendix B. Source index and issues list",
]
for item in contents:
    indent = item.startswith("1.") or item[0].isdigit() and "." in item[:3] and item[1] == "." and not item[2].isdigit() and item[3] == " "
    # simpler: level 2 if the second component is a digit after x.
    is_sub = len(item) > 3 and item[1] == "." and item[2].isdigit()
    add_text(item, size=12 if not is_sub else 11, space_after=2, space_before=1)

page_break()

h1("Glossary")
body("Abbreviations follow the reference SRS convention: a short term is defined once and then used in requirements without restating the definition.")
add_table(
    ["Term", "Definition"],
    [
        ["API", "Application programming interface. In this product, the HTTP JSON interface exposed by the Express application."],
        ["As-built", "A requirement that describes behavior present in the inspected source, including behavior that is defective."],
        ["bcrypt", "Adaptive password hash used here through the bcryptjs library. The hash string contains the salt. Cost factor in this module is 10."],
        ["Cookie", "The HTTP cookie named token that carries the JWT. It is marked HttpOnly, Secure, and SameSite=None."],
        ["CORS", "Cross-Origin Resource Sharing. The API allows credentialed calls only from origins listed in backend/app.js."],
        ["JWT", "JSON Web Token (RFC 7519). Signed by the server and presented back by the browser for protected calls."],
        ["SPA", "Single-page application. The React client built with Vite and React Router."],
        ["Student", "The only user entity. Stored in the MongoDB collection students. There is no separate administrator account type."],
        ["SRS", "Software Requirements Specification."],
        ["Shall", "Mandatory for the as-built baseline. A shall statement is testable against the current module. It does not promise a feature that the source does not implement."],
    ],
    [1.5, 5.0],
)

# ===================== 1 =====================
h1("1. Introduction")

h2("1.1 Purpose")
body("This Software Requirements Specification describes the user authentication module of Code Runner. The module lets a student create an account, sign in with email and password, start a Google sign-in, receive a signed token in a cookie, sign out, and open the editor and submission history only after the client has a restored user. The same token is required by the API before submission and profile operations.")
body("The document is the reference for later design notes, defect fixes, and tests of this module. Stakeholders should be able to tell, from the requirement identifier alone, what the software does, which request is involved, and how failure is reported. The wording follows the reference PDF: numbered sections, a document-control block, glossary, feature-grouped requirements, interface requirements, and quality requirements. Use cases, data requirements, workflows, and an issues list are included because this module needs them and because the assignment requires them. They use the same identifier and table style as the rest of the document.")
body("The specification was written by reading the implementation. It was not copied from a generic login template. Google sign-in is specified because the routes, the Passport strategy, the data fields, and the login-page link exist. Successful completion of Google sign-in is not specified as working behavior, because the callback throws before it sets the cookie.")

h2("1.2 Document conventions")
body("This document uses the following conventions, aligned with section 1.2 of the reference SRS and tightened so that unfinished work cannot be mistaken for a committed feature.")
add_table(
    ["Term", "Meaning in this document"],
    [
        ["shall", "Mandatory as-built behavior. The current module does this. A test can observe it."],
        ["shall not", "Mandatory absence. The current module does not do this, and that absence is part of the contract a tester should expect."],
        ["defect", "The source contains the feature, and the path does not succeed. Defects are specified in section 3.6 and collected in section 9 and Appendix B. They are not rewritten as success requirements."],
        ["not implemented", "Discussed only in section 9. No functional requirement claims that the feature exists."],
        ["Note", "Clarification. A note is not an additional requirement."],
    ],
    [1.6, 4.9],
)
body("Requirement identifiers are unique and stable:")
add_table(
    ["Prefix", "Section", "Meaning"],
    [
        ["FR-AUTH-nnn", "3", "Functional requirement"],
        ["IR-AUTH-nnn", "4", "External interface requirement"],
        ["SR-AUTH-nnn", "5.2", "Security requirement verified in source, or an explicit statement that a control is absent"],
        ["NFR-AUTH-nnn", "5", "Other quality requirement that the source actually supports"],
        ["DR-AUTH-nnn", "6", "Data requirement"],
        ["UC-AUTH-nn", "7", "Use case"],
    ],
    [1.7, 1.2, 3.6],
)
note("Note. The reference document uses the modal verb SHALL in capitals and defers some items with SHOULD and MAY across delivery phases. This module has a single as-built phase. Lower-case shall is used, as required for each functional statement, and it has the same force as the reference SHALL for behavior that is already in the code. SHOULD and MAY are not used to smuggle in password reset, email verification, or similar features.")

h2("1.3 Intended audience")
add_table(
    ["Reader", "Use of this SRS"],
    [
        ["Developers maintaining Code Runner", "See the exact contract of each auth route, the cookie attributes, and the places where the client and server disagree."],
        ["Testers", "Derive cases from the use cases and from the shall statements, including duplicate email, missing fields, a bad token, and the Google callback defect."],
        ["Reviewers and academic assessors", "Check that the specification matches the source and that the structure follows the reference SRS."],
        ["A future implementer of the gaps in section 9", "Treat section 9 as a backlog. Do not treat it as behavior that already ships."],
    ],
    [2.3, 4.2],
)

h2("1.4 Project scope")
body("Code Runner is a web application in which a student writes source code in the browser, runs it through the backend, and reviews earlier submissions. This SRS covers only the authentication module that identifies that student and keeps one student’s submissions apart from another’s.")
h3("1.4.1 In scope")
bullet("Local registration with name, email, and password, including duplicate-email handling and password hashing.")
bullet("Local login with email and password, including the single failure message used for unknown email, missing password hash, and a bad password.")
bullet("Issuance, presentation, and verification of the JWT cookie, and the unused bearer-token branch in the client and in verifyJWT.")
bullet("Logout on the server and on the editor page.")
bullet("Restoration of the signed-in user with GET /api/auth/me.")
bullet("The profile endpoint GET /api/users/profile, including the fact that the current frontend does not call it.")
bullet("Google OAuth routes and the Passport strategy, including the callback defect.")
bullet("Client routes /, /editor, and /history, and the way the landing page switches between the two forms.")
bullet("Server-side protection of submission routes and the student_id ownership filter, to the extent needed to specify authorization.")
bullet("Error JSON produced by the centralized handler for authentication failures.")
bullet("The student document shape that authentication reads and writes.")
h3("1.4.2 Out of scope")
bullet("The code editor, Judge0 execution, submission history presentation, and bulk delete, except where a route requires the token or stores student_id.")
bullet("Visual design of the editor and history workspaces beyond the header controls that show the name and Log out.")
bullet("Provisioning of cloud accounts, DNS, or TLS certificates. The SRS names the origins and the Lambda entry point that the source already contains.")
bullet("Contents of environment files. Variable names are specified. Values are not.")
bullet("Email verification, password recovery, OTP, account lockout, CAPTCHA, and multi-factor authentication. They are out of scope because they are not implemented. Section 9 lists them so they are not forgotten, not so they can be tested as present.")

h2("1.5 References")
numbered_item(1, "IEEE Std 830-1998, IEEE Recommended Practice for Software Requirements Specifications. Used as the industry practice behind the sectioning. The heading outline of this document follows the project reference PDF more closely than a blank 830 template.")
numbered_item(2, "SRS_Guide.pdf, located at C:\\Users\\Shahma\\Downloads\\SRS_Guide.pdf. Title in the file: Software Requirements Specification (SRS), AI-Driven Job Matching Platform for Palestine. PDF metadata title: Annex A Detailed Software Requirements Specification (SRS). Author metadata: KHATIB, Bayan. Document date printed in the guide: 19 May 2025. Version 1.0, status Draft. This file is a structure and wording guide only. None of its job-matching features apply to Code Runner.")
numbered_item(3, "Code Runner source inspected on 29 November 2026. The file index is Appendix B. The narrative evidence file is Authentication_Code_Analysis.md.")
numbered_item(4, "RFC 7519, JSON Web Token (JWT).")
numbered_item(5, "Package manifests: backend/package.json (Express 4, Mongoose 8, jsonwebtoken 9, bcryptjs 3, Passport 0.7, passport-google-oauth20 2, cookie-parser, cors) and frontend/package.json (React 18, React Router DOM 6, Axios, Vite 5).")

h2("1.6 Document overview")
body("Section 2 describes the module in its environment, who uses it, and which external configuration it depends on. Section 3 states functional requirements grouped by feature. Section 4 states user, software, and communication interfaces. Section 5 states quality requirements and separates controls that the source implements from controls it does not. Section 6 defines the student data the module stores. Section 7 specifies use cases. Section 8 walks through the request flows and the error paths. Section 9 lists limits and defects. Section 10 maps use cases to requirements. The appendices catalogue the HTTP interface and the source files.")

# ===================== 2 =====================
h1("2. Overall description")

h2("2.1 Product perspective")
body("The authentication module is not a separate product. It is the gate in front of Code Runner’s editor and history. The React application is the only user interface. The Express application is the only authentication authority. MongoDB is the only user store. Google is an external identity provider that the code attempts to use. There is no separate identity server, no email gateway, and no administrative console.")
body("Two deployment entry points load the same Express application. backend/server.js listens on PORT or 5000 after connecting to MongoDB. backend/lambda.js wraps that application with serverless-http for AWS Lambda and reuses one database connection while the container stays warm. Authentication behavior does not branch between those entry points.")
body("The production browser origin named in the CORS allow-list is https://d1vx8ovdborz0r.cloudfront.net. The local origin is http://localhost:5173, which is the Vite development server default. The API therefore expects a browser on a different origin from itself, which is why the cookie is SameSite=None and why Axios sets withCredentials.")
caption("Table 1. External entities that interact with the authentication module")
add_table(
    ["Entity", "Direction", "What is exchanged"],
    [
        ["Student’s browser", "Both", "HTML forms, navigation among /, /editor, and /history, the token cookie, and JSON."],
        ["Express API", "Both", "Auth, user, and submission resources under /api."],
        ["MongoDB", "Both", "Student documents in students. Submission documents reference the student id."],
        ["Google OAuth", "Both", "Browser redirect for consent. Profile id, display name, and email on the callback. The callback handler does not finish."],
        ["Amazon CloudFront origin", "Inbound to the API", "Listed as an allowed browser origin for credentialed CORS. The distribution itself is not configured in this repository."],
        ["AWS Lambda", "Hosts the API", "lambda.js exports the handler. No auth-specific branch."],
    ],
    [1.8, 1.3, 3.4],
)
note("Note. A context diagram in the reference SRS is a figure. Table 1 is the equivalent inventory for this module. No additional system was inferred from filenames alone.")

h2("2.2 Product functions")
body("The authentication module provides the following functions. Each function is expanded into testable statements in section 3.")
numbered_item(1, "Register a student with name, email, and password. Reject a missing field and an email that is already stored. Store a bcrypt hash. Set the session cookie. Return the new id, name, and email.")
numbered_item(2, "Log a student in with email and password. On success, set the same style of cookie and return id, name, and email. On failure of the credential check, return one message, Invalid credentials.")
numbered_item(3, "Carry identity in a JWT whose payload is id, name, and email, inside an HTTP-only cookie.")
numbered_item(4, "Reject protected API calls that have no token or a token that does not verify.")
numbered_item(5, "Return the current student from GET /api/auth/me, and a smaller profile from GET /api/users/profile.")
numbered_item(6, "Log out by asking the API to clear the cookie and by clearing client state. The editor is the only page that offers the button.")
numbered_item(7, "Start Google OAuth from a link on the login form and from GET /api/auth/google. Account lookup or creation by googleId is implemented in the Passport strategy. Completion of the callback is defective.")
numbered_item(8, "Keep the editor and the history page off-screen until the client holds a user, and keep submission reads and writes bound to req.user.id.")
numbered_item(9, "Switch the landing card between Log in and Create account without changing the URL.")

h2("2.3 User classes and characteristics")
body("The reference SRS separates several human roles. This module has one human class and two non-human actors.")
caption("Table 2. User classes")
add_table(
    ["Class", "Characteristics", "What this module lets them do"],
    [
        ["Student", "Any person who can open the site. No role attribute is stored. Technical skill is not checked. The interface is English only.", "Create one local account, log in, log out, open the editor and history, and run or review only their own submissions."],
        ["Returning browser session", "A browser that still holds a valid token cookie.", "The landing experience is replaced by a redirect to /editor after GET /api/auth/me succeeds. Until that call returns, the login form is visible because the landing page does not read the loading flag."],
        ["Google", "External OAuth provider. Not a human user of the product.", "Asked for profile and email. Not able to finish sign-in while the callback throws."],
        ["Anonymous visitor", "No cookie, or a cookie the server rejects.", "Sees the landing page. Direct visits to /editor or /history return to /. API calls that require a token receive 401."],
    ],
    [1.6, 2.4, 2.5],
)
body("There is no administrator class, no employer class, and no support-desk override. Nothing in the student schema or the JWT payload distinguishes one student from another except by identity. Ownership of submissions is the only authorization rule beyond “this token verifies.”")

h2("2.4 Operating environment")
h3("2.4.1 Technical environment")
bullet("Client: React 18 single-page application, React Router 6, Axios, built with Vite 5. The development server port is not set in vite.config.js, so Vite’s default of 5173 is what the CORS list allows.")
bullet("Server: Node.js with Express 4. The package.json files do not pin a Node engine.")
bullet("Database: MongoDB through Mongoose 8. The collection name is fixed as students.")
bullet("Authentication libraries: bcryptjs for password hashes, jsonwebtoken for the token, Passport with passport-google-oauth20 for Google.")
bullet("Browser UI: HTML forms. Layout switches at 640px and 900px in theme.css. The typeface stack is Inter for body text and Sora for headings, declared in CSS; loading of those font files is not part of the auth logic.")
h3("2.4.2 Hardware environment")
body("The module does not address a particular server size, disk, or device class. Any client that can run a current browser and hold cookies can use the forms. The username in the editor header is hidden at widths of 900px and below; Log out remains. The SRS does not invent a hardware bill of materials. The reference SRS has a hardware subsection, and the honest content for this module is that hardware is out of the application’s control.")
h3("2.4.3 Software interfaces in the environment")
bullet("The API process requires the environment variable names listed in section 2.7. dotenv is loaded from server.js and from lambda.js.")
bullet("CORS credentials are enabled. Allowed methods on the API are GET, POST, PUT, DELETE, and OPTIONS. Allowed request headers include Content-Type, Authorization, and Cookie.")

h2("2.5 Design and implementation constraints")
numbered_item(1, "Identity is a signed JWT. The server does not store sessions. Passport is initialized, and the Google routes pass session: false.")
numbered_item(2, "The token is written only as a cookie on the success paths of register and login. The JSON body does not include it.")
numbered_item(3, "Password verification is bcrypt compare against the stored hash. There is no application-level pepper and no separate salt column.")
numbered_item(4, "The email unique constraint is a Mongoose unique index. The register handler also checks with findOne before insert.")
numbered_item(5, "Protected Express handlers use the verifyJWT wrapper. The client additionally hides /editor and /history. Both layers exist; the client layer is not a substitute for the server layer.")
numbered_item(6, "Secrets are read from the process environment. They are not hard-coded in the handlers that were inspected. This SRS does not repeat their values.")
numbered_item(7, "The Google callback contains the identifier cosole, which is a misspelling of console. That is an implementation constraint on the current success path: the path cannot succeed.")
numbered_item(8, "Client requests are rooted at VITE_API_BASE_URL. Server routers are mounted at /api/auth, /api/users, and /api/submissions. The base URL must therefore include the /api prefix or the client will call the wrong path.")

h2("2.6 User documentation")
body("The repository that was inspected contains no README and no end-user help for login or signup. Field labels are placeholders inside the inputs: Name, Email, and Password. Buttons are labeled Register, Log in, Continue with Google, Need an account? Register, Have an account? Log in, and Log out. Errors are the server message string, or the fallback strings Registration failed and Login failed when the client does not receive a response message. There is no password-rule hint, because the server enforces no password rule.")
body("This absence is recorded so that a reader of the reference SRS, which has a user-documentation subsection, can see that the subsection was considered. No manual is specified as delivered.")

h2("2.7 Assumptions and dependencies")
bullet("MongoDB is reachable with MONGO_URI, and the unique index declared on email is created by Mongoose. The live database was not queried during this inspection.")
bullet("JWT_SECRET is set to a value suitable for HMAC signing. If it is missing, token issuance and verification throw, and the error handler returns HTTP 500.")
bullet("JWT_EXPIRES_IN is the lifetime passed to jwt.sign. The source does not supply a fallback. The cookie max age does not read this variable.")
bullet("Google sign-in depends on GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, and GOOGLE_CALLBACK_URL. CLIENT_URL is the redirect the callback would use if it reached that line.")
bullet("The browser accepts a Secure cookie on the site the student is actually using. On plain HTTP other than origins that the browser treats as trustworthy, the cookie will not be stored, and later calls will be unauthenticated even after a 200 or 201.")
bullet("VITE_API_BASE_URL ends with /api. This was not confirmed by reading the environment file.")
bullet("Clock skew between the machine that signs the JWT and the machine that verifies it stays within the verification library’s default tolerance. No clockSkew option is set.")
bullet("A student who registered with Google has a null password. Local login for that email is rejected as invalid credentials. This is specified behavior, not an extra product feature.")
bullet("No automated test was run to confirm the handlers. If a test later contradicts a shall statement, the source wins and this SRS should be revised.")

# ===================== 3 =====================
h1("3. System features and functional requirements")
body("Requirements in this section use the reference style: one behavior per identifier, grouped by feature, with the source file that carries the behavior. Preconditions are included where a test needs them. Expected HTTP status and message text are included where the source fixes them.")

h2("3.1 Local registration")
body("Registration is the creation of a student with authProvider local. The client collects three fields and posts them as JSON. The server is the authority for duplicates and for hashing. The browser only enforces that the three inputs are non-empty and that the email input is syntactically an email address.")
caption("Table 3. Functional requirements for local registration")
add_table(
    ["ID", "Requirement", "Evidence"],
    [
        ["FR-AUTH-001", "The system shall expose registration as POST /api/auth/register and shall read name, email, and password from the JSON body.", "routes/auth.routes.js; auth.controller.js register"],
        ["FR-AUTH-002", "The system shall reject the request with HTTP 400 and the message “name, email and password are required” when name, email, or password is missing or otherwise falsy, and shall not create a student in that case.", "auth.controller.js"],
        ["FR-AUTH-003", "The system shall look up an existing student by exact email match and, when one exists, shall reject registration with HTTP 409 and the message “Email already registered”.", "auth.controller.js Student.findOne"],
        ["FR-AUTH-004", "The system shall hash the password with bcryptjs at a cost of 10 before writing it, and shall store the hash in the password field. The system shall not store the submitted plaintext.", "SALT_ROUNDS = 10"],
        ["FR-AUTH-005", "The system shall create the student with the submitted name, the submitted email, the password hash, and authProvider set to local.", "Student.create"],
        ["FR-AUTH-006", "When registration succeeds, the system shall respond with HTTP 201 and a JSON body whose success flag is true and whose data object contains id, name, and email. The system shall not include the password or the token in that JSON body.", "res.status(201).json"],
        ["FR-AUTH-007", "When registration succeeds, the system shall set the token cookie described in section 3.3 before sending the 201 response.", "issueTokenCookie"],
        ["FR-AUTH-008", "The registration form shall present name as text, email as an email input, and password as a password input, each marked required, and shall submit those three values and no other credential fields.", "RegisterForm.jsx"],
        ["FR-AUTH-009", "If the registration request fails, the form shall show the response message when one is present, and otherwise the text “Registration failed”. The system shall not clear the fields automatically.", "RegisterForm.jsx"],
        ["FR-AUTH-010", "The system shall not require a second copy of the password, a phone number, a date of birth, or acceptance of terms during registration. Those inputs do not exist on the form or in the handler.", "RegisterForm.jsx; register handler"],
    ],
    [1.25, 3.85, 1.4],
)

h2("3.2 Local login")
body("Login finds one student by email and compares the submitted password with bcrypt. The handler does not first check that email and password were sent. Unknown users, Google-only users, and wrong passwords share one response so the client cannot tell those cases apart from the message text.")
caption("Table 4. Functional requirements for local login")
add_table(
    ["ID", "Requirement", "Evidence"],
    [
        ["FR-AUTH-011", "The system shall expose login as POST /api/auth/login and shall read email and password from the JSON body.", "auth.routes.js; login handler"],
        ["FR-AUTH-012", "The system shall search for a student by exact email match.", "Student.findOne({ email })"],
        ["FR-AUTH-013", "The system shall respond with HTTP 401 and the message “Invalid credentials” when no student is found, when the student record has no password, or when the bcrypt comparison reports that the password does not match. The message shall be the same in all three cases.", "login handler"],
        ["FR-AUTH-014", "When the password matches, the system shall set the token cookie and shall respond with HTTP 200, success true, and data containing id, name, and email, without the password and without the token.", "login handler"],
        ["FR-AUTH-015", "The login form shall collect email and password, both required, and shall show the response message or the fallback “Login failed”.", "LoginForm.jsx"],
        ["FR-AUTH-016", "The system shall not apply a server-side minimum length, character class, or blocklist to the login password. A match against the stored hash is the only success condition.", "login handler"],
        ["FR-AUTH-017", "The system shall treat a student whose password field is null as unable to log in locally, and shall return the same 401 message as for a wrong password. Google-created students are stored with a null password unless a hash is later written, and no handler writes one later.", "Student schema default null; login check !student.password"],
    ],
    [1.25, 3.85, 1.4],
)
note("Note. Because login does not reject a missing password before bcrypt.compare, a request that reaches the handler with a password value bcrypt cannot compare can throw. That exception is not an ApiError. Section 3.9 requires the centralized handler to return HTTP 500 for it. The browser form blocks an empty submit, so this path is an API-level case.")

h2("3.3 Token and cookie")
caption("Table 5. Functional requirements for the token and cookie")
add_table(
    ["ID", "Requirement", "Evidence"],
    [
        ["FR-AUTH-018", "The system shall sign a JWT whose payload contains the student id under the claim id, plus name and email. The system shall sign it with JWT_SECRET and shall pass JWT_EXPIRES_IN as expiresIn. The system shall not put the password, the Google id, or a role into the payload.", "issueTokenCookie"],
        ["FR-AUTH-019", "The system shall send that JWT in a cookie named token with httpOnly true, secure true, sameSite none, and maxAge equal to seven days in milliseconds (7 × 24 × 60 × 60 × 1000). The system shall not set an explicit path or domain.", "res.cookie options"],
        ["FR-AUTH-020", "The system shall verify protected requests by reading req.cookies.token first. When that cookie is absent, the system shall read the Authorization header. When the header begins with “Bearer ”, the system shall take the following segment as the token; otherwise the system shall take the whole header value.", "verifyJWT.js"],
        ["FR-AUTH-021", "When no token is obtained, the system shall respond with HTTP 401 and the message “Not authenticated” and shall not call the protected handler.", "verifyJWT.js"],
        ["FR-AUTH-022", "When jwt.verify fails, including an expired or malformed token or a bad signature, the system shall respond with HTTP 401 and the message “Invalid or expired token”. The system shall not return a distinct message for expiry versus tampering.", "verifyJWT.js catch"],
        ["FR-AUTH-023", "When verification succeeds, the system shall set req.user to the decoded payload and shall continue to the route handler. Handlers that load or filter by the signed-in student shall use req.user.id.", "verifyJWT.js; profile; submissions"],
        ["FR-AUTH-024", "The client shall send cookies on API calls by setting withCredentials to true, and shall set Authorization to Bearer plus the localStorage value token only when that value exists.", "axiosClient.js"],
        ["FR-AUTH-025", "After login or registration, the client shall write localStorage token only when the JSON body contains a token property. The system shall not rely on that property for the session, because the server responses specified in FR-AUTH-006 and FR-AUTH-014 do not include it.", "AuthContext.jsx"],
    ],
    [1.25, 3.85, 1.4],
)
note("Note. The seven-day cookie max age and JWT_EXPIRES_IN are independent. A token can expire while the cookie remains, in which case verifyJWT returns “Invalid or expired token”. A cookie can expire while a token would still verify, in which case the browser stops sending it and the API returns “Not authenticated” unless a bearer token is also presented.")

h2("3.4 Logout")
caption("Table 6. Functional requirements for logout")
add_table(
    ["ID", "Requirement", "Evidence"],
    [
        ["FR-AUTH-026", "The system shall expose logout as POST /api/auth/logout and shall run verifyJWT before clearing the cookie. An unauthenticated or invalid token shall receive the 401 from section 3.3 and shall not be treated as a successful logout by the server.", "auth.routes.js"],
        ["FR-AUTH-027", "When the token is valid, the system shall clear the cookie named token by name only, without restating httpOnly, secure, sameSite, or path, and shall respond with HTTP 200, success true, and data null.", "logout handler"],
        ["FR-AUTH-028", "The editor page shall show a Log out control that calls the client logout function. The history page shall not show a logout control.", "EditorPage.jsx; HistoryPage.jsx"],
        ["FR-AUTH-029", "The client logout function shall call POST /auth/logout, shall ignore a failed response, shall remove localStorage token, and shall set the in-memory user to null. After the user is null, the route guard shall leave /editor and /history.", "AuthContext.jsx; ProtectedRoute"],
    ],
    [1.25, 3.85, 1.4],
)

h2("3.5 Current user and profile")
caption("Table 7. Functional requirements for the current user")
add_table(
    ["ID", "Requirement", "Evidence"],
    [
        ["FR-AUTH-030", "The system shall expose GET /api/auth/me behind verifyJWT. It shall load the student by req.user.id, exclude the password field, and return success true with that document. When no document exists, it shall return HTTP 404 and the message “User not found”.", "me handler"],
        ["FR-AUTH-031", "The system shall expose GET /api/users/profile behind verifyJWT. It shall return name, email, authProvider, and createdAt for req.user.id, or HTTP 404 “User not found” when the student is gone. The inspected frontend source shall not call this endpoint; the editor name comes from the login payload or from /api/auth/me.", "user.controller.js; no caller under frontend/src"],
        ["FR-AUTH-032", "When the application loads, the client shall call GET /auth/me. On success it shall set the current user to the response data object. On failure it shall remove localStorage token and set the user to null. It shall set loading to false after either outcome.", "AuthContext.jsx"],
        ["FR-AUTH-033", "The editor header shall display the current user’s name when the layout shows it. The stylesheet shall hide the element with class header-username at viewport widths of 900 pixels and below.", "EditorPage.jsx; theme.css"],
    ],
    [1.25, 3.85, 1.4],
)

h2("3.6 Google sign-in")
body("Google sign-in is partially implemented. The requirements below are limited to what the source does. They do not require a student to land on the editor signed in with Google, because that outcome is blocked by the defect in FR-AUTH-038.")
caption("Table 8. Functional requirements for Google sign-in")
add_table(
    ["ID", "Requirement", "Evidence"],
    [
        ["FR-AUTH-034", "The login form shall include a link labeled “Continue with Google” whose target is VITE_API_BASE_URL followed by /auth/google. The link shall be a full browser navigation, not a background request.", "LoginForm.jsx; auth.api.js"],
        ["FR-AUTH-035", "GET /api/auth/google shall start Passport’s Google strategy with the scopes profile and email and with session set to false.", "auth.routes.js"],
        ["FR-AUTH-036", "The Google strategy shall configure clientID, clientSecret, and callbackURL from GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, and GOOGLE_CALLBACK_URL.", "passport.config.js"],
        ["FR-AUTH-037", "After Google returns a profile, the strategy shall find a student by googleId. When none exists, it shall create a student with name taken from the profile display name, email taken from the first profile email, googleId set to the profile id, and authProvider set to google. The create call shall not set a password, so the schema default null applies.", "passport.config.js"],
        ["FR-AUTH-038", "GET /api/auth/google/callback shall run Passport with session false and failureRedirect set to /login, and shall then invoke the callback controller. That controller, as written, evaluates the identifier cosole before issuing a cookie or redirecting. cosole is not defined, so the callback shall fail with an exception. The exception shall be returned by the centralized error handler as HTTP 500. The cookie assignment and the redirect to CLIENT_URL that appear later in the function shall not run.", "auth.controller.js googleCallback; app.js error middleware"],
    ],
    [1.25, 3.85, 1.4],
)
note("Note. failureRedirect “/login” is a path on the API host. The React application does not define a /login route. A Passport failure therefore does not open the landing page.")

h2("3.7 Client navigation and route protection")
caption("Table 9. Functional requirements for navigation")
add_table(
    ["ID", "Requirement", "Evidence"],
    [
        ["FR-AUTH-039", "The system shall serve the landing experience at the path /. The landing experience shall show the login form when its mode is login, which is the initial mode, and the registration form when its mode is register.", "LandingPage.jsx; App.jsx"],
        ["FR-AUTH-040", "The landing card shall provide one control that switches mode from login to register with the label “Need an account? Register”, and from register to login with the label “Have an account? Log in”. The switch shall not change the browser path.", "LandingPage.jsx"],
        ["FR-AUTH-041", "When the client user value is non-null, the landing page shall redirect to /editor. The landing page shall not read the loading flag, so it shall render the auth card while session restore is still in progress and the user is still null.", "LandingPage.jsx; AuthContext initial state"],
        ["FR-AUTH-042", "The paths /editor and /history shall be protected. While loading is true, the guard shall render no page content. When loading is false and the user is null, the guard shall redirect to /. When the user is non-null, the guard shall render the page.", "App.jsx ProtectedRoute"],
        ["FR-AUTH-043", "The system shall not provide client routes named /login or /register. Authentication UI shall remain on /.", "App.jsx route table"],
    ],
    [1.25, 3.85, 1.4],
)

h2("3.8 Protection of submission resources")
body("Authorization beyond authentication is ownership. These requirements exist so that “access to protected resources” is specified against the real routes, not against a fictional role matrix. They do not specify code execution.")
caption("Table 10. Functional requirements for protected submission access")
add_table(
    ["ID", "Requirement", "Evidence"],
    [
        ["FR-AUTH-044", "The system shall apply verifyJWT to every route on the submissions router, including POST /api/submissions/run, GET /api/submissions, GET /api/submissions/:id, and DELETE /api/submissions.", "submission.routes.js router.use"],
        ["FR-AUTH-045", "When a submission is created, the system shall set student_id from req.user.id and shall not accept a client-supplied student id as the owner.", "submission.controller.js run"],
        ["FR-AUTH-046", "The system shall list, fetch, and delete submissions only where student_id equals req.user.id. A fetch for an id that is missing or owned by another student shall return HTTP 404 and the message “Submission not found”. A bulk delete shall delete only the intersection of the supplied ids and the caller’s submissions.", "list, getOne, deleteMany"],
    ],
    [1.25, 3.85, 1.4],
)

h2("3.9 Error responses")
caption("Table 11. Functional requirements for error handling")
add_table(
    ["ID", "Requirement", "Evidence"],
    [
        ["FR-AUTH-047", "The system shall return authentication and authorization errors as JSON with success set to false and message set to the error text. For an ApiError, the HTTP status shall be the status stored on that error. The statuses used by this module shall be 400, 401, 404, 409, and, for non-ApiError exceptions, 500.", "app.js error middleware; ApiError.js"],
        ["FR-AUTH-048", "The system shall map an exception that is not an ApiError to HTTP 500. When the exception has a message, that message shall be returned; otherwise the message shall be “Internal server error”. This includes a MongoDB duplicate-key error if two registrations pass the findOne check together, a bcrypt exception, a missing JWT_SECRET during sign or verify, and the Google callback ReferenceError.", "app.js"],
        ["FR-AUTH-049", "The system shall not attach a stack trace field to the JSON error body. The handler sends status, success, and message only.", "app.js"],
        ["FR-AUTH-050", "The system shall allow credentialed cross-origin calls only from http://localhost:5173 and https://d1vx8ovdborz0r.cloudfront.net, and from requests that have no Origin header. For any other browser origin, the CORS middleware shall fail the request. The system shall allow the methods GET, POST, PUT, DELETE, and OPTIONS, and the headers Content-Type, Authorization, and Cookie.", "app.js ALLOWED_ORIGINS"],
    ],
    [1.25, 3.85, 1.4],
)
note("Note. A duplicate email that is caught by findOne is HTTP 409 (FR-AUTH-003). A duplicate email that is caught only by the database unique index is HTTP 500 (FR-AUTH-048). Both outcomes are as-built. They are not the same requirement.")

# ===================== 4 =====================
h1("4. External interface requirements")
body("Interface requirements use the reference split: user interface, hardware, software, and communications. Hardware is included so the outline stays aligned with the guide, and it states the limited dependency this module actually has.")

h2("4.1 User interfaces")
body("The authentication user interface is the landing card plus the editor header control. There is no separate login page, no modal, and no multi-step wizard.")
caption("Table 12. User interface requirements")
add_table(
    ["ID", "Requirement"],
    [
        ["IR-AUTH-001", "The landing view shall place a product title “code-runner” and a short description beside the auth card on wide layouts, and shall stack the title above the card when the viewport is 640 pixels wide or narrower. From 641 to 900 pixels the auth column shall be 320 pixels wide. Above that, the auth column shall be 380 pixels wide with a left border."],
        ["IR-AUTH-002", "The registration card shall show the heading “Create account”, three inputs with placeholders Name, Email, and Password, and a primary button labeled Register."],
        ["IR-AUTH-003", "The login card shall show the heading “Log in”, email and password inputs, a primary button labeled Log in, and a secondary link labeled Continue with Google."],
        ["IR-AUTH-004", "The system shall show a field error from the browser when a required input is empty or when the email input fails the browser email check, and shall show a server error in the card in the error color defined by the stylesheet."],
        ["IR-AUTH-005", "The system shall not show a password-strength meter, a show-password toggle, a remember-me checkbox, a forgot-password link, or a CAPTCHA widget. Those controls are not in the components."],
        ["IR-AUTH-006", "After a student is signed in, the editor header shall show the product name, the student name when the viewport is wider than 900 pixels, a History link, and Log out. The history header shall link back to the editor and shall not repeat Log out."],
        ["IR-AUTH-007", "While a protected route is resolving the session, the system shall render an empty view rather than the landing card or a progress message. The landing route itself remains visible during that wait, as specified in FR-AUTH-041."],
        ["IR-AUTH-008", "Authentication text in the interface shall be English. The module shall not provide an Arabic locale or a language switch. This differs from the multilingual user-interface requirement in the reference SRS because this product does not implement one."],
    ],
    [1.3, 5.2],
)
note("Note. The reference SRS requires WCAG 2.1 conformance for its platform. This module uses native inputs and buttons, which are keyboard-operable, and it does not document a contrast audit, skip link, or screen-reader test. No accessibility conformance level is claimed.")

h2("4.2 Hardware interfaces")
caption("Table 13. Hardware interface requirements")
add_table(
    ["ID", "Requirement"],
    [
        ["IR-AUTH-009", "The authentication module shall not require a dedicated authentication device, smart card, or biometric sensor. Sign-in shall be possible from a desktop or laptop browser and from a narrow viewport that stacks the landing layout."],
        ["IR-AUTH-010", "The module shall not embed a hardware security module or a local TPM call. Signing uses the JWT library and the process environment."],
    ],
    [1.3, 5.2],
)

h2("4.3 Software interfaces")
caption("Table 14. Software interface requirements")
add_table(
    ["ID", "Requirement"],
    [
        ["IR-AUTH-011", "The client shall call the API with Axios using the base URL in VITE_API_BASE_URL. Auth paths on that client shall be /auth/register, /auth/login, /auth/logout, /auth/me, and /auth/google."],
        ["IR-AUTH-012", "The server shall mount those operations at /api/auth, the profile at /api/users/profile, and submissions at /api/submissions. JSON request bodies shall be parsed by the Express JSON middleware."],
        ["IR-AUTH-013", "The module shall persist students through the Mongoose model Student on the connection opened with MONGO_URI."],
        ["IR-AUTH-014", "The Google interface shall be Passport’s OAuth 2.0 Google strategy. The module shall not implement a second social provider. No Facebook, GitHub, or Apple strategy is registered."],
        ["IR-AUTH-015", "The module shall not call an SMTP, SMS, or push gateway. No interface of that kind is coded."],
        ["IR-AUTH-016", "Submission ownership shall use the ObjectId in the JWT id claim as student_id on the Submission model. That is the software boundary between authentication and the code-runner feature."],
    ],
    [1.3, 5.2],
)

h2("4.4 Communications interfaces")
caption("Table 15. Communication interface requirements")
add_table(
    ["ID", "Requirement"],
    [
        ["IR-AUTH-017", "The client and the API shall exchange authentication data as JSON over HTTP. Field names on the wire for registration shall be name, email, and password. Field names for login shall be email and password."],
        ["IR-AUTH-018", "The session credential shall travel in the Set-Cookie response header and the Cookie request header, except for the optional Authorization bearer path in FR-AUTH-020 and FR-AUTH-024."],
        ["IR-AUTH-019", "The cookie shall be marked Secure, so the browser is required to send it only on a connection the browser treats as secure. The Node application shall not terminate TLS itself; neither server.js nor lambda.js creates an HTTPS server."],
        ["IR-AUTH-020", "Cross-origin browser calls shall be preceded by the CORS policy in FR-AUTH-050, including an OPTIONS response installed for every route before other middleware."],
        ["IR-AUTH-021", "The module shall not use WebSockets, SOAP, or XML for authentication. The reference SRS lists those as general communication options; this module does not implement them."],
        ["IR-AUTH-022", "Google sign-in shall leave the SPA by browser navigation to the API Google route, and Google shall redirect the browser to the configured callback URL. The API shall not complete a redirect back to CLIENT_URL while FR-AUTH-038 holds."],
    ],
    [1.3, 5.2],
)

# ===================== 5 =====================
h1("5. Non-functional requirements")
body("The reference SRS states numeric targets for response time, concurrency, and availability. Those numbers are not configured, measured, or commented in the Code Runner authentication code. Copying them would invent a service level. This section therefore specifies quality attributes that the source actually establishes, and it uses shall not where a control from the reference list was checked and found absent. Absent controls are repeated in section 9 so a reader looking only at the backlog still sees them.")

h2("5.1 Performance, capacity, and scalability")
caption("Table 16. Performance characteristics that are actually visible in the design")
add_table(
    ["ID", "Requirement"],
    [
        ["NFR-AUTH-001", "A local registration shall perform one email lookup, one bcrypt hash at cost 10, one insert, and one JWT signature. The handler shall not page, batch, or call an external mailbox."],
        ["NFR-AUTH-002", "A local login shall perform one email lookup and, when a hash is present, one bcrypt comparison, then one JWT signature on success. The handler shall not update a last-login field, because no such field exists."],
        ["NFR-AUTH-003", "Token verification shall be a CPU verification of the JWT plus, only on /me and profile, one lookup by id. Submission authorization shall add the id to the query rather than loading the student again."],
        ["NFR-AUTH-004", "The system shall not declare a maximum concurrent-user count, a registration-per-day quota, or a response-time budget. No such constant exists in the authentication source, and this specification shall not assign one."],
        ["NFR-AUTH-005", "The Lambda entry point shall reuse an existing mongoose connection while the execution environment stays warm. That reuse is a hosting characteristic of lambda.js, not a measured throughput claim."],
    ],
    [1.35, 5.15],
)

h2("5.2 Security requirements")
body("Security statements are split into controls the code implements and controls the code does not implement. Both are requirements on the baseline: a tester should observe the first set, and should not expect the second set to be present.")
h3("5.2.1 Controls present in the implementation")
caption("Table 17. Security requirements implemented in source")
add_table(
    ["ID", "Requirement"],
    [
        ["SR-AUTH-001", "The system shall store local passwords only as bcrypt hashes at cost 10, and shall compare logins with bcrypt.compare."],
        ["SR-AUTH-002", "The system shall mark the session cookie HttpOnly so that page scripts cannot read document.cookie for that name."],
        ["SR-AUTH-003", "The system shall mark the session cookie Secure and SameSite=None so that a cross-site CloudFront origin can send it on credentialed requests."],
        ["SR-AUTH-004", "The system shall verify the JWT signature and expiry on every protected route before using the id claim."],
        ["SR-AUTH-005", "The system shall omit the password from the registration response, the login response, the /me query (select -password), and the profile field list."],
        ["SR-AUTH-006", "The system shall scope submission reads and deletes by the authenticated id so that knowing another submission id is not sufficient to read or delete it through these routes."],
        ["SR-AUTH-007", "The system shall take signing and Google client secrets from the environment, and the inspected handlers shall not embed those secret values."],
        ["SR-AUTH-008", "The system shall restrict browser origins that may make credentialed calls to the two origins named in FR-AUTH-050."],
        ["SR-AUTH-009", "The login failure message shall not state whether the email exists. The three failures in FR-AUTH-013 share one message."],
    ],
    [1.35, 5.15],
)
h3("5.2.2 Controls that are not implemented")
caption("Table 18. Security requirements stating the absence of a control")
add_table(
    ["ID", "Requirement"],
    [
        ["SR-AUTH-010", "The system shall not enforce a password length or complexity rule, and shall not expire passwords."],
        ["SR-AUTH-011", "The system shall not lock an account after repeated failures, and shall not insert a delay that depends on the failure count. No counter is stored."],
        ["SR-AUTH-012", "The system shall not require a second factor."],
        ["SR-AUTH-013", "The system shall not keep an authentication audit log. Failed and successful logins are not written to a collection."],
        ["SR-AUTH-014", "The system shall not implement role-based access control. The token and the student document carry no role."],
        ["SR-AUTH-015", "The system shall not revoke a JWT on logout other than by clearing the cookie. A copy of the token remains valid until it expires."],
        ["SR-AUTH-016", "The system shall not send a CSRF token. State-changing routes accept a valid cookie without a second secret. Combined with SameSite=None, a cross-site browser request can present the cookie."],
        ["SR-AUTH-017", "The system shall not pin the JWT algorithm in the sign or verify calls. The calls pass a string secret and no algorithms allow-list."],
        ["SR-AUTH-018", "The system shall not encrypt the student document at the application layer. Protection of the database at rest is outside this module. Password hashing is the only field-level transform."],
        ["SR-AUTH-019", "The system shall not verify email ownership before the account becomes usable. A 201 response means the account can be used immediately."],
    ],
    [1.35, 5.15],
)

h2("5.3 Reliability and availability")
caption("Table 19. Reliability requirements")
add_table(
    ["ID", "Requirement"],
    [
        ["NFR-AUTH-006", "The system shall funnel authentication failures through one error middleware so that clients always receive the JSON shape in FR-AUTH-047 when the exception reaches that middleware."],
        ["NFR-AUTH-007", "The system shall wrap authentication controllers in asyncHandler so that a rejected promise reaches that middleware instead of leaving the request hanging."],
        ["NFR-AUTH-008", "If the database connection fails at process start in server.js, the process shall log the failure and exit. The module does not serve authentication without a connection opened at startup. The Lambda handler awaits the connection before handling the event."],
        ["NFR-AUTH-009", "The system shall not define a recovery-time objective, a recovery-point objective, a backup schedule, or a second availability zone. Those topics appear in the reference SRS and are not specified for this module."],
        ["NFR-AUTH-010", "The client shall still clear local user state when the logout request fails, so a network error during logout does not leave the editor on screen. The cookie may still be present; section 9 records that limitation."],
    ],
    [1.4, 5.1],
)

h2("5.4 Usability")
caption("Table 20. Usability requirements")
add_table(
    ["ID", "Requirement"],
    [
        ["NFR-AUTH-011", "The system shall keep registration and login on one screen and shall switch them with a single control, without a wizard."],
        ["NFR-AUTH-012", "The system shall use the HTML required attribute and email input type so that an empty submit is stopped in the browser before the request is sent."],
        ["NFR-AUTH-013", "The system shall show the server’s message text when the API rejects a submit, so that “Email already registered” and “Invalid credentials” are visible without reading the console."],
        ["NFR-AUTH-014", "The system shall not disable the submit button while the request is in flight, and shall not show a registration or login progress label. A double click can therefore send two requests. The second registration for the same email follows FR-AUTH-003 or FR-AUTH-048."],
        ["NFR-AUTH-015", "The system shall operate the auth layout at the breakpoints in IR-AUTH-001. Usability of the editor username follows FR-AUTH-033."],
    ],
    [1.4, 5.1],
)

h2("5.5 Maintainability, portability, and compatibility")
caption("Table 21. Maintainability and compatibility requirements")
add_table(
    ["ID", "Requirement"],
    [
        ["NFR-AUTH-016", "Authentication HTTP errors shall be raised as ApiError values carrying a status code, so a new auth failure can use the same middleware."],
        ["NFR-AUTH-017", "Route modules shall stay separate from controllers: auth.routes.js declares paths, auth.controller.js implements them, verifyJWT.js implements the gate."],
        ["NFR-AUTH-018", "The client shall keep HTTP calls in auth.api.js and session state in AuthContext, and the forms shall call the context rather than Axios directly."],
        ["NFR-AUTH-019", "The same Express application shall serve authentication under the local server and under the Lambda handler. Behavior shall not fork between those hosts inside the auth controllers."],
        ["NFR-AUTH-020", "The module shall depend on the library majors declared in the two package.json files named in the references. It shall not require a commercial authentication service."],
        ["NFR-AUTH-021", "The forms shall use standard HTML controls so they remain usable without the code editor’s Monaco bundle."],
    ],
    [1.4, 5.1],
)

h2("5.6 Data integrity")
caption("Table 22. Data-integrity requirements")
add_table(
    ["ID", "Requirement"],
    [
        ["NFR-AUTH-022", "The system shall declare email required and unique, name required, and authProvider required with the only allowed values local and google."],
        ["NFR-AUTH-023", "The system shall keep createdAt and updatedAt on the student document through Mongoose timestamps."],
        ["NFR-AUTH-024", "The system shall not trim or case-fold email or name before storage or lookup. Two emails that differ only by case or by surrounding spaces shall be treated as different values by both findOne and the unique index."],
        ["NFR-AUTH-025", "The system shall not declare googleId unique. Integrity of Google identities is the application lookup in the strategy, not a database constraint."],
        ["NFR-AUTH-026", "A submission row shall reference the student with student_id. Deleting a student is not implemented, so the module shall not cascade a user deletion, because no delete-user operation exists."],
    ],
    [1.4, 5.1],
)

# ===================== 6 =====================
h1("6. Data requirements")
body("The authentication module owns the Student entity. Submissions are owned by the code-execution feature and are included here only for the foreign key that authorization uses.")

h2("6.1 Entity: Student")
caption("Table 23. Student field dictionary")
add_table(
    ["Field", "Type", "Constraint", "Set by"],
    [
        ["_id", "ObjectId", "Primary key, assigned by MongoDB", "Database"],
        ["name", "String", "Required. No minimum or maximum length in the schema. Stored as submitted.", "Register body, or Google displayName"],
        ["email", "String", "Required. Unique. Not normalized. Used as the local login key.", "Register body, or the first Google profile email"],
        ["password", "String", "Optional, default null. When present for a local account, it is a bcrypt hash, not plaintext.", "Register handler. Not set by the Google strategy."],
        ["googleId", "String", "Optional, default null. Not unique in the schema.", "Google profile id"],
        ["authProvider", "String", "Required. Enumeration: local or google.", "Register sets local. Google strategy sets google."],
        ["createdAt", "Date", "Set when the document is created.", "Mongoose timestamps"],
        ["updatedAt", "Date", "Set when the document is created and when it is later saved.", "Mongoose timestamps"],
    ],
    [1.3, 1.1, 2.5, 1.6],
)
body("The physical collection name is students. The model name is Student.")

h2("6.2 Relationship")
caption("Table 24. Relationship used by authorization")
add_table(
    ["From", "To", "Cardinality", "Rule"],
    [
        ["Student._id", "Submission.student_id", "One student to many submissions", "Required ObjectId reference. Indexed. List, get, and delete add this field to the filter from the JWT id claim. The auth module does not create submissions."],
    ],
    [1.4, 1.8, 1.5, 1.8],
)

h2("6.3 Data requirements")
caption("Table 25. Data requirements")
add_table(
    ["ID", "Requirement"],
    [
        ["DR-AUTH-001", "The system shall persist each student as one document in the students collection with the fields and constraints in Table 23."],
        ["DR-AUTH-002", "The system shall store the local password only in password and only after the transform in FR-AUTH-004."],
        ["DR-AUTH-003", "The system shall identify the signed-in student in APIs by the id claim, which shall be the string form of Student._id."],
        ["DR-AUTH-004", "The registration and login data objects shall name that identifier id. The /me document shall keep Mongoose’s _id name. Clients that need the id must accept both shapes. The editor shall depend only on name, which both shapes include."],
        ["DR-AUTH-005", "GET /api/auth/me shall be able to return googleId, authProvider, createdAt, and updatedAt because those fields are not excluded. GET /api/users/profile shall select name, email, authProvider, and createdAt, and Mongoose shall still include _id unless a query excludes it. The profile query does not exclude _id."],
        ["DR-AUTH-006", "The system shall not store a verification flag, a failed-attempt count, a lockout timestamp, a password-reset token, a refresh token, or a role."],
        ["DR-AUTH-007", "The JWT shall be a derived credential, not a database column. Losing the cookie shall not delete the student."],
    ],
    [1.35, 5.15],
)

h2("6.4 Representative records")
body("The following shapes illustrate the contract. They are not copies of live data.")
body("Local student after registration, as stored: name and email as submitted, password set to a bcrypt string, googleId null, authProvider local, plus _id and timestamps.")
body("Google student as the strategy inserts it: name from the profile, email from the first email, password null, googleId set, authProvider google.")
body("Registration response data: { id, name, email }.")
body("Login response data: { id, name, email }.")
body("Error body: { success: false, message } with no data object.")

# ===================== 7 =====================
h1("7. Use case specifications")
body("Each use case is written so that its main, alternate, and exception flows are realizable on the current module. Actors are the student, the SPA, the API, and Google where Google is actually called.")

def use_case(rows):
    caption(rows[0][1] if False else "")
    add_table(["Field", "Specification"], rows, [1.55, 4.95])

h2("7.1 UC-AUTH-01 Register a local account")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-01"],
        ["Name", "Register a local account"],
        ["Primary actor", "Student"],
        ["Supporting actors", "SPA, API, MongoDB"],
        ["Preconditions", "The student is on /. Mode is register, or the student switches to it. The email is not already stored. The API and database are reachable. JWT_SECRET is set."],
        ["Trigger", "The student activates Register."],
        ["Main success scenario", "1. The student enters name, email, and password.\n2. The browser accepts the required fields and the email shape.\n3. The SPA posts JSON to /api/auth/register with credentials included.\n4. The API checks that all three values are truthy.\n5. The API finds no student with that email.\n6. The API hashes the password at cost 10 and inserts a student with authProvider local.\n7. The API sets the token cookie and returns 201 with id, name, and email.\n8. The SPA sets the user from data. It does not store a bearer token, because none was returned.\n9. The landing page redirects to /editor."],
        ["Alternate flows", "A1. Mode was login. The student chooses “Need an account? Register” and then continues at step 1. The path stays /."],
        ["Exception flows", "E1. A required field is empty: the browser blocks the post.\nE2. A value is falsy at the API: 400 and the required-fields message. The form shows it.\nE3. The email exists: 409 “Email already registered”. The form shows it. No second document is created by this check.\nE4. The unique index rejects a race: 500 with the database error message. The form shows that message."],
        ["Postconditions", "A student document exists. The password column is a hash. The browser holds the cookie if it accepted the Secure cookie. The editor is shown. The password is not in the JSON the SPA stored as user."],
        ["Requirements", "FR-AUTH-001 through FR-AUTH-010, FR-AUTH-018, FR-AUTH-019, FR-AUTH-039, FR-AUTH-040, FR-AUTH-047, NFR-AUTH-022, NFR-AUTH-024"],
    ],
    [1.55, 4.95],
)

h2("7.2 UC-AUTH-02 Register with an email that already exists")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-02"],
        ["Name", "Reject a duplicate email"],
        ["Primary actor", "Student"],
        ["Preconditions", "A student document already has the submitted email, compared exactly, including case."],
        ["Trigger", "The student submits the registration form with that email."],
        ["Main success scenario", "1. The SPA posts the three fields.\n2. findOne returns the existing student.\n3. The API responds 409 with message “Email already registered”.\n4. The form displays that message.\n5. The user in memory stays null. No cookie is set by this request."],
        ["Alternate flows", "A1. The existing account was created by the Google strategy and has the same email string. The local register still receives 409. The existing Google document is unchanged.\nA2. The emails differ only by case. findOne does not treat them as the same address. The request continues as UC-AUTH-01 and a second document can be created."],
        ["Exception flows", "E1. findOne returns nothing and the unique index still rejects the insert. The student sees a 500 message rather than the 409 text."],
        ["Postconditions", "The original student document is unchanged when the 409 path runs."],
        ["Requirements", "FR-AUTH-003, FR-AUTH-009, FR-AUTH-048, NFR-AUTH-024"],
    ],
    [1.55, 4.95],
)

h2("7.3 UC-AUTH-03 Submit incomplete registration data")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-03"],
        ["Name", "Reject incomplete registration"],
        ["Primary actor", "Student, or an API client"],
        ["Preconditions", "None for an API client. For the form, the student is on the registration card."],
        ["Trigger", "A submit with a missing field, or a direct POST that omits one."],
        ["Main success scenario", "1. The form blocks an empty required field and does not call the API.\n2. If a client bypasses the form and omits name, email, or password, or sends an empty string, the API returns 400 and “name, email and password are required”.\n3. No student is created."],
        ["Alternate flows", "A1. The email input is not a valid email type. The browser blocks the form. The API itself does not re-check email format when the field is non-empty."],
        ["Exception flows", "E1. name is only spaces. Spaces are truthy, so the API accepts them and stores them. This is not a 400."],
        ["Postconditions", "No new document when the 400 path or the browser block runs."],
        ["Requirements", "FR-AUTH-002, FR-AUTH-008, IR-AUTH-004, NFR-AUTH-012"],
    ],
    [1.55, 4.95],
)

h2("7.4 UC-AUTH-04 Log in with email and password")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-04"],
        ["Name", "Log in locally"],
        ["Primary actor", "Student"],
        ["Preconditions", "A local student exists for the exact email, with a bcrypt hash in password. The student is on the login card. JWT_SECRET is set."],
        ["Trigger", "The student activates Log in."],
        ["Main success scenario", "1. The student enters the email and password used at registration.\n2. The SPA posts them to /api/auth/login.\n3. The API finds the student and bcrypt.compare succeeds.\n4. The API sets the token cookie and returns 200 with id, name, and email.\n5. The SPA sets the user and redirects to /editor.\n6. The header shows the name when the viewport is wider than 900 pixels."],
        ["Alternate flows", "A1. The student opened the site with a cookie already valid. This use case is then replaced by UC-AUTH-08 after a possible flash of the login card."],
        ["Exception flows", "E1. Covered by UC-AUTH-05.\nE2. The browser refuses the Secure cookie. The JSON still says success, but the next protected call has no credential and returns 401. The SPA may still show the editor until a reload, because the user state was set from the JSON body."],
        ["Postconditions", "On the success path where the cookie is stored, later credentialed calls authenticate without a bearer token."],
        ["Requirements", "FR-AUTH-011, FR-AUTH-012, FR-AUTH-014, FR-AUTH-015, FR-AUTH-018, FR-AUTH-019, FR-AUTH-024, FR-AUTH-025, FR-AUTH-041"],
    ],
    [1.55, 4.95],
)

h2("7.5 UC-AUTH-05 Reject incorrect login credentials")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-05"],
        ["Name", "Reject a bad login"],
        ["Primary actor", "Student"],
        ["Preconditions", "The login endpoint is reachable."],
        ["Trigger", "The student submits email and password that do not authenticate."],
        ["Main success scenario", "1. The API looks up the email.\n2. The lookup misses, or the password field is empty, or bcrypt.compare returns false.\n3. The API responds 401 with “Invalid credentials”.\n4. The form shows that text. The user stays null. No cookie is set."],
        ["Alternate flows", "A1. The email belongs to a Google student with a null password. The result is the same 401. The form does not explain that the account uses Google.\nA2. The password matches a different account. The result is still 401 for this email."],
        ["Exception flows", "E1. The password value cannot be compared by bcrypt and the library throws. The API responds 500. The form shows the exception message or “Login failed”."],
        ["Postconditions", "No session cookie is issued on the 401 path. The student document is not modified. There is no failure counter to update."],
        ["Requirements", "FR-AUTH-013, FR-AUTH-015, FR-AUTH-016, FR-AUTH-017, FR-AUTH-047, SR-AUTH-009, SR-AUTH-011"],
    ],
    [1.55, 4.95],
)

h2("7.6 UC-AUTH-06 Log out")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-06"],
        ["Name", "Log out"],
        ["Primary actor", "Student"],
        ["Preconditions", "The student is on /editor with a user object in memory. A valid token is required for the API call to succeed."],
        ["Trigger", "The student activates Log out."],
        ["Main success scenario", "1. The SPA posts /api/auth/logout with credentials.\n2. verifyJWT accepts the cookie.\n3. The API clears the cookie named token and returns 200 with data null.\n4. The SPA removes localStorage token and sets user to null.\n5. The route guard redirects to /.\n6. The login card is shown."],
        ["Alternate flows", "A1. The student is on /history. No logout control is rendered. The student returns to the editor and then uses Log out.\nA2. The POST fails or returns 401. The catch block ignores the error. Steps 4 and 5 still run, so the UI returns to /. A cookie that the browser did not drop can restore the session on the next full load through UC-AUTH-08."],
        ["Exception flows", "E1. The token is already expired. The API returns 401 “Invalid or expired token” and does not execute clearCookie. The client still clears memory."],
        ["Postconditions", "The in-memory user is null. The JWT string, if it was copied outside the cookie, still verifies until exp. The student document remains."],
        ["Requirements", "FR-AUTH-026, FR-AUTH-027, FR-AUTH-028, FR-AUTH-029, SR-AUTH-015, NFR-AUTH-010"],
    ],
    [1.55, 4.95],
)

h2("7.7 UC-AUTH-07 Open a protected page or API while signed in")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-07"],
        ["Name", "Use a protected resource while authenticated"],
        ["Primary actor", "Student"],
        ["Preconditions", "verifyJWT can accept the cookie or bearer token. The student id still exists when the handler loads a profile."],
        ["Trigger", "The student opens /editor or /history, or the SPA calls a submission or profile API."],
        ["Main success scenario", "1. The route guard sees a non-null user and renders the page.\n2. A submission request includes the cookie.\n3. verifyJWT sets req.user.\n4. The submission query includes student_id equal to req.user.id.\n5. The API returns only that student’s data."],
        ["Alternate flows", "A1. The student requests GET /api/users/profile with a valid token. The API returns the selected fields. The current SPA never starts this alternate flow."],
        ["Exception flows", "E1. The token’s id no longer has a student. /me and profile return 404 “User not found”. Submission create would still attempt to store that id; the auth module does not re-check that the student row exists on submission routes."],
        ["Postconditions", "No change to the student document on a read."],
        ["Requirements", "FR-AUTH-023, FR-AUTH-030, FR-AUTH-031, FR-AUTH-042, FR-AUTH-044, FR-AUTH-045, FR-AUTH-046"],
    ],
    [1.55, 4.95],
)

h2("7.8 UC-AUTH-08 Restore a session, or open a protected page without one")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-08"],
        ["Name", "Restore the session or refuse an anonymous protected page"],
        ["Primary actor", "Student’s browser"],
        ["Preconditions", "The SPA has just loaded. loading is true and user is null until GET /auth/me settles."],
        ["Trigger", "Document load, or a navigation to /editor or /history."],
        ["Main success scenario", "1. The SPA calls GET /api/auth/me with credentials.\n2. The cookie verifies and the student exists.\n3. The user becomes the returned document.\n4. If the browser is on /, it redirects to /editor.\n5. If the browser is on /editor or /history, the guard renders the page after loading becomes false."],
        ["Alternate flows", "A1. During step 1, / still renders the login card (FR-AUTH-041). /editor and /history render nothing until loading is false.\nA2. There is no cookie. /me returns 401 “Not authenticated”. The client clears localStorage token, leaves user null, and shows the landing card. A direct open of /editor or /history redirects to /."],
        ["Exception flows", "E1. The cookie is present but jwt.verify fails. /me returns 401 “Invalid or expired token”. The client takes the same failure path as A2."],
        ["Postconditions", "Success: user is the /me payload, which uses _id rather than id. Failure: user is null and the protected pages are not shown."],
        ["Requirements", "FR-AUTH-021, FR-AUTH-022, FR-AUTH-030, FR-AUTH-032, FR-AUTH-041, FR-AUTH-042"],
    ],
    [1.55, 4.95],
)

h2("7.9 UC-AUTH-09 Call a protected API with a missing, invalid, or expired token")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-09"],
        ["Name", "Reject an unauthenticated API call"],
        ["Primary actor", "API client (the SPA or another HTTP client)"],
        ["Preconditions", "The target route uses verifyJWT."],
        ["Trigger", "A request to logout, /me, profile, or any submissions route."],
        ["Main success scenario", "1. The request has neither a token cookie nor an Authorization value that yields a token.\n2. The API responds 401 with “Not authenticated”.\n3. The route body does not run."],
        ["Alternate flows", "A1. A token is present but the signature, expiry, or shape fails verification. The response is 401 “Invalid or expired token”.\nA2. Both a cookie and a bearer token are present. The cookie is verified and the bearer token is ignored.\nA3. Only a bearer token is present, including one placed manually in localStorage. verifyJWT accepts it when the cookie is absent."],
        ["Exception flows", "E1. JWT_SECRET is missing. Verification throws before the 401 mapping, and the client receives 500."],
        ["Postconditions", "No student data is returned on the 401 paths. No submission is created."],
        ["Requirements", "FR-AUTH-020, FR-AUTH-021, FR-AUTH-022, FR-AUTH-026, FR-AUTH-044, FR-AUTH-047"],
    ],
    [1.55, 4.95],
)

h2("7.10 UC-AUTH-10 Start Google sign-in")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-10"],
        ["Name", "Start Google sign-in"],
        ["Primary actor", "Student"],
        ["Supporting actors", "SPA, API, Google, Passport"],
        ["Preconditions", "The student is on the login card. Google client environment variables are set. The Google callback URL configured at Google matches GOOGLE_CALLBACK_URL."],
        ["Trigger", "The student activates Continue with Google."],
        ["Main success scenario", "There is no success scenario that ends with a Code Runner session. The implemented prefix is:\n1. The browser navigates to the API /api/auth/google path (when the base URL includes /api).\n2. Passport redirects the student to Google with profile and email scopes.\n3. After consent, Google calls the API callback.\n4. Passport loads or creates the student by googleId.\n5. The callback controller throws ReferenceError on cosole.\n6. The API responds 500. The token cookie is not set. The browser is not redirected to CLIENT_URL."],
        ["Alternate flows", "A1. Passport fails before the controller. The browser is redirected to /login on the API host, which is not a React route.\nA2. A local student already uses that email and no document has this googleId. The strategy tries to insert a second document and the unique email index rejects it. Passport receives the error. The student is not given a local session linked to Google."],
        ["Exception flows", "E1. profile.emails is missing. Reading the first email throws, and the strategy passes that error to Passport.\nE2. Google environment variables are empty. The strategy cannot complete the provider handshake."],
        ["Postconditions", "On the known defect path, the student has no Code Runner cookie from this attempt. A newly inserted Google student from step 4 may already have been saved before the controller throws, because the strategy creates the document before the controller runs. That partial write is not rolled back by the controller, since the controller never reaches a compensating action."],
        ["Requirements", "FR-AUTH-034 through FR-AUTH-038, FR-AUTH-048, DR-AUTH-006"],
    ],
    [1.55, 4.95],
)

h2("7.11 UC-AUTH-11 Move between login and signup")
add_table(
    ["Field", "Specification"],
    [
        ["Use case ID", "UC-AUTH-11"],
        ["Name", "Switch between login and signup"],
        ["Primary actor", "Student"],
        ["Preconditions", "The student is on / and the in-memory user is null."],
        ["Trigger", "The student activates the toggle under the card."],
        ["Main success scenario", "1. The initial mode is login.\n2. The student activates “Need an account? Register”.\n3. The registration form replaces the login form on the same route.\n4. The student activates “Have an account? Log in”.\n5. The login form returns."],
        ["Alternate flows", "A1. The user becomes non-null. The landing page redirects to /editor and the toggle is no longer shown."],
        ["Exception flows", "None. The toggle only changes component state."],
        ["Postconditions", "The path is still /. Form state is local to the form that is mounted; switching unmounts the other form."],
        ["Requirements", "FR-AUTH-039, FR-AUTH-040, FR-AUTH-043, NFR-AUTH-011"],
    ],
    [1.55, 4.95],
)

# ===================== 8 =====================
h1("8. System behavior")
body("This section restates the requirements as end-to-end behavior so a reader can follow one request without jumping across tables. It does not add rules that section 3 does not already constrain.")

h2("8.1 Signup workflow")
numbered_item(1, "The student opens /. AuthProvider starts GET /api/auth/me. Until it finishes, user is null, so the landing card renders. If the cookie later proves valid, the card is replaced by a redirect. For a new student the call ends in 401 and the card stays.")
numbered_item(2, "The student switches to registration if needed (UC-AUTH-11).")
numbered_item(3, "The browser checks required fields and email type.")
numbered_item(4, "POST /api/auth/register carries { name, email, password }.")
numbered_item(5, "Falsy fields stop at 400. An exact email match stops at 409. Otherwise the password is hashed and the student is inserted with authProvider local.")
numbered_item(6, "issueTokenCookie signs { id, name, email } and sets the cookie. The body returns 201 and { success: true, data: { id, name, email } }.")
numbered_item(7, "AuthContext stores data as user and does not write localStorage, because token is undefined on that object.")
numbered_item(8, "LandingPage navigates to /editor. Later API calls send the cookie because withCredentials is true.")

h2("8.2 Login workflow")
numbered_item(1, "The student submits email and password from the login card.")
numbered_item(2, "POST /api/auth/login looks up the email.")
numbered_item(3, "If the student is missing, the hash is missing, or the comparison fails, the response is 401 Invalid credentials and the card shows it.")
numbered_item(4, "If the comparison succeeds, the same cookie helper runs and the body is 200 with id, name, and email.")
numbered_item(5, "The SPA sets user and the landing redirect sends the student to /editor.")
numbered_item(6, "A Google-only student cannot complete step 4. The null password short-circuits to step 3.")

h2("8.3 Authentication and authorization workflow")
numbered_item(1, "On each protected request the browser attaches the cookie. If a localStorage token exists, Axios also sets Authorization. Current register and login responses do not create that localStorage entry.")
numbered_item(2, "verifyJWT prefers the cookie. It verifies the signature and the expiry against JWT_SECRET.")
numbered_item(3, "Failure yields 401 Not authenticated or 401 Invalid or expired token.")
numbered_item(4, "Success copies the payload to req.user. Profile and /me load the student by req.user.id. Submission commands filter by that id.")
numbered_item(5, "The SPA gate is separate. It trusts the user object from login or from /me. It does not decode the JWT. Hiding a route in the SPA does not protect the API.")
numbered_item(6, "Logout posts to the API first, then drops memory. The server clear is name-only. The client redirect does not wait to confirm that the browser discarded the cookie.")

h2("8.4 Google workflow")
numbered_item(1, "Continue with Google navigates to the Google auth URL under the API base.")
numbered_item(2, "Passport redirects to Google and, on return, runs the strategy.")
numbered_item(3, "The strategy reuses a student with the same googleId or inserts one, without a password.")
numbered_item(4, "The controller throws on the undefined identifier cosole. The student receives HTTP 500. Lines that would set the cookie and redirect to CLIENT_URL do not execute.")
numbered_item(5, "A Passport failure redirects to /login on the API, not to the React landing route.")

h2("8.5 Exception and error handling")
caption("Table 26. Observable error catalog")
add_table(
    ["Condition", "HTTP", "Message", "Client display"],
    [
        ["Register missing name, email, or password", "400", "name, email and password are required", "Registration card"],
        ["Register email already stored", "409", "Email already registered", "Registration card"],
        ["Login lookup miss, null hash, or bad password", "401", "Invalid credentials", "Login card"],
        ["Protected route without a token", "401", "Not authenticated", "Session restore clears user; other calls surface the message only where the page reads it"],
        ["Token fails verification", "401", "Invalid or expired token", "Same as a failed session restore when the call is /me"],
        ["Student id in a valid token has no document", "404", "User not found", "Not specially handled in the forms"],
        ["Another student’s submission id, or an unknown id", "404", "Submission not found", "History or editor error text where that page catches it"],
        ["Duplicate key, bcrypt throw, missing secret, Google ReferenceError", "500", "Exception message, or Internal server error", "Form fallback path shows response message when present"],
        ["Browser origin not on the allow-list", "CORS failure", "CORS: origin … not allowed", "Browser blocks the call; the form may show the fallback string"],
    ],
    [2.2, 0.7, 2.0, 1.6],
)
body("The forms do not branch on status codes. They display message when Axios provides response.data.message. A network failure with no response uses “Registration failed” or “Login failed”. Logout swallows both.")

# ===================== 9 =====================
h1("9. Limitations, defects, and future enhancements")
body("Items in this section are not functions of the current module. They are recorded so the as-built requirements stay accurate and so later work has a single backlog. Nothing here is a shall requirement of version 1.0 of the software.")

h2("9.1 Defects in the current source")
numbered_item(1, "Google callback. googleCallback calls cosole.log. That throws ReferenceError. Cookie issuance and the redirect to CLIENT_URL are unreachable. Passport may already have inserted a Google student. See UC-AUTH-10 and FR-AUTH-038.")
numbered_item(2, "Google failure redirect. failureRedirect is /login. The SPA has no such route, and the path is on the API host.")
numbered_item(3, "Logout cookie options. clearCookie is called with the name only. If the browser keeps the SameSite=None Secure cookie, the UI still returns to the landing page, and a reload can restore the session through /me.")
numbered_item(4, "Landing loading state. The login card appears before session restore finishes, including for a student who is already signed in.")
numbered_item(5, "Identifier shape. Register and login return id. /me returns _id plus fields the login payload does not have. Any future screen that assumes one shape will break on the other.")
numbered_item(6, "Bearer token dead end. The client stores res.token, and the server does not send token. The branch is live code with no producer.")
numbered_item(7, "Duplicate-email race. The friendly 409 is only the findOne path. The index violation is a 500, and the message can echo the email.")
numbered_item(8, "Login input checking. Missing password is not turned into a 400. It can become a 500 from bcrypt.")
numbered_item(9, "Cookie lifetime and token lifetime are configured separately, so they can disagree.")
numbered_item(10, "Google identities are not unique at the database, and an email collision with a local account is not linked. It fails the insert.")

h2("9.2 Behavior that was checked and is absent")
bullet("Email verification and any block on login until verification.")
bullet("Password reset, change password, and OTP.")
bullet("Password length, complexity, confirmation, and expiry.")
bullet("Account lockout, rate limiting, and CAPTCHA.")
bullet("Multi-factor authentication.")
bullet("Refresh tokens and a server-side denylist.")
bullet("Roles and an administrator account.")
bullet("CSRF defense beyond the cookie flags. The flags chosen (SameSite=None) do not provide that defense.")
bullet("Authentication audit logging.")
bullet("A profile page, even though GET /api/users/profile exists.")
bullet("A logout button on the history page.")
bullet("Internationalization of the auth screens.")
bullet("A published numeric target for latency, concurrency, uptime, backup, or recovery.")
bullet("End-user documentation in the repository.")

h2("9.3 Future enhancements")
body("If a later version adds any item from section 9.2, that version needs its own requirement identifiers. Suggested direction, without making it part of this baseline:")
bullet("Fix the Google callback identifier, align failureRedirect with the SPA origin, and define what happens when the Google email is already a local account, before calling Google sign-in supported.")
bullet("Clear the cookie with the same secure, SameSite, and path attributes used when it was set, and navigate only after that response.")
bullet("Give login the same presence check registration already has, and map duplicate-key errors to 409.")
bullet("Normalize email consistently on write and on lookup, and decide whether existing mixed-case rows must be migrated.")
bullet("Hold the landing card until loading is false so a restored session does not flash the login form.")
bullet("Add password reset and verification only as new use cases, with new data fields. They should not be edited into FR-AUTH-001 as if they already existed.")
bullet("If the cookie remains SameSite=None, add a CSRF token on state-changing routes.")
bullet("Pin JWT algorithms on verify, and set the cookie max age from the same lifetime as the token.")

# ===================== 10 =====================
h1("10. Traceability")
body("The matrix ties each use case to the functional requirements that define its observable result. Interface and quality identifiers are cited inside the use cases where they change the outcome.")
caption("Table 27. Use case to functional requirement traceability")
add_table(
    ["Use case", "Functional requirements"],
    [
        ["UC-AUTH-01 Register", "FR-AUTH-001, 002, 004, 005, 006, 007, 008, 009, 010, 018, 019, 039, 040"],
        ["UC-AUTH-02 Duplicate email", "FR-AUTH-003, 009, 048"],
        ["UC-AUTH-03 Incomplete registration", "FR-AUTH-002, 008"],
        ["UC-AUTH-04 Login", "FR-AUTH-011, 012, 014, 015, 018, 019, 024, 025, 041"],
        ["UC-AUTH-05 Bad login", "FR-AUTH-013, 015, 016, 017, 047"],
        ["UC-AUTH-06 Logout", "FR-AUTH-026, 027, 028, 029"],
        ["UC-AUTH-07 Protected use", "FR-AUTH-023, 030, 031, 042, 044, 045, 046"],
        ["UC-AUTH-08 Session restore and anonymous page", "FR-AUTH-021, 022, 030, 032, 041, 042"],
        ["UC-AUTH-09 Bad or missing token", "FR-AUTH-020, 021, 022, 026, 044, 047"],
        ["UC-AUTH-10 Google", "FR-AUTH-034, 035, 036, 037, 038, 048"],
        ["UC-AUTH-11 Toggle forms", "FR-AUTH-039, 040, 043"],
    ],
    [2.4, 4.1],
)
body("Coverage check for the functional set: FR-AUTH-001 through FR-AUTH-050 each appear in section 3, and each use case above cites the requirements that govern it. FR-AUTH-033 (header name and responsive hide), FR-AUTH-043 (no /login route), FR-AUTH-049 (no stack in the body), and FR-AUTH-050 (CORS) are interface-facing and are also constrained by section 4 and section 8. No identifier in this document is reused.")

# ===================== Appendix A =====================
h1("Appendix A. API catalogue")
body("Paths below are the Express mounts. The SPA prefixes only /auth/... onto VITE_API_BASE_URL, so that base URL has to end in /api.")
caption("Table 28. Authentication-related HTTP interface")
add_table(
    ["Method and path", "Body", "Success", "Failure"],
    [
        ["POST /api/auth/register", "name, email, password", "201 { success, data: { id, name, email } } and Set-Cookie token", "400 required fields; 409 duplicate; 500 on unexpected errors"],
        ["POST /api/auth/login", "email, password", "200 { success, data: { id, name, email } } and Set-Cookie token", "401 Invalid credentials; 500 if compare throws"],
        ["POST /api/auth/logout", "none; cookie required", "200 { success, data: null }", "401 from verifyJWT"],
        ["GET /api/auth/me", "cookie or bearer", "200 { success, data: student without password }", "401; 404 User not found"],
        ["GET /api/auth/google", "none", "Redirect to Google", "Provider configuration errors"],
        ["GET /api/auth/google/callback", "Google redirect", "Not achieved. Intended lines set the cookie and redirect to CLIENT_URL.", "500 from cosole; Passport failures redirect to /login"],
        ["GET /api/users/profile", "cookie or bearer", "200 { success, data: name, email, authProvider, createdAt, _id }", "401; 404"],
        ["POST /api/submissions/run", "code, language, stdin; cookie or bearer", "201 submission including student_id from the token", "401; 400 if code or language is missing"],
        ["GET /api/submissions", "cookie or bearer", "200 list for that student", "401"],
        ["GET /api/submissions/:id", "cookie or bearer", "200 that student’s submission", "401; 404"],
        ["DELETE /api/submissions", "{ ids: [] }; cookie or bearer", "200 deletedCount for that student’s ids", "401; 400 if ids is not a non-empty array"],
    ],
    [1.9, 1.45, 1.7, 1.45],
)
body("Cookie attributes on issue: name token; HttpOnly; Secure; SameSite=None; Max-Age 604800 seconds; path default /. JWT claims: id, name, email. Signing secret and expiresIn come from the environment.")

# ===================== Appendix B =====================
h1("Appendix B. Source index and issues list")
h2("B.1 Source index")
body("Behavior was taken from these files. Build output under frontend/dist was ignored. Environment files were not opened.")
add_table(
    ["Path", "Role in this module"],
    [
        ["frontend/src/pages/LandingPage.jsx", "Auth card, mode toggle, redirect when user is set"],
        ["frontend/src/components/auth/LoginForm.jsx", "Login fields and Google link"],
        ["frontend/src/components/auth/RegisterForm.jsx", "Registration fields"],
        ["frontend/src/context/AuthContext.jsx", "User state, restore, login, register, logout"],
        ["frontend/src/api/auth.api.js", "Auth HTTP paths and Google URL"],
        ["frontend/src/api/axiosClient.js", "Credentials and optional bearer header"],
        ["frontend/src/App.jsx", "Routes and ProtectedRoute"],
        ["frontend/src/pages/EditorPage.jsx", "Name and Log out"],
        ["frontend/src/pages/HistoryPage.jsx", "Protected page without logout"],
        ["frontend/src/styles/theme.css", "Landing breakpoints and header username"],
        ["frontend/src/main.jsx", "Strict Mode root"],
        ["backend/app.js", "CORS, parsers, mounts, error JSON"],
        ["backend/routes/auth.routes.js", "Auth routes"],
        ["backend/controllers/auth.controller.js", "Register, login, logout, cookie, Google callback, me"],
        ["backend/middleware/auth/verifyJWT.js", "Token gate"],
        ["backend/middleware/auth/passport.config.js", "Google strategy"],
        ["backend/routes/user.routes.js", "Profile route"],
        ["backend/controllers/user.controller.js", "Profile query"],
        ["backend/routes/submission.routes.js", "Router-level gate"],
        ["backend/controllers/submission.controller.js", "Ownership filter"],
        ["backend/db/models/Student.model.js", "Student schema"],
        ["backend/db/models/Submission.model.js", "student_id reference"],
        ["backend/utils/ApiError.js", "Status-bearing error"],
        ["backend/utils/asyncHandler.js", "Promise forwarding"],
        ["backend/server.js", "Process entry"],
        ["backend/lambda.js", "Lambda entry"],
        ["backend/db/connect.js", "Mongo connection"],
    ],
    [3.3, 3.2],
)

h2("B.2 Issues list")
body("The reference SRS closes with an issues list. The open issues for this module are the defects in section 9.1 plus the following inspection limits.")
add_table(
    ["ID", "Issue", "Effect on the requirements"],
    [
        ["ISS-01", "Google callback throws before the cookie and redirect.", "UC-AUTH-10 has no successful end state. Do not test Google as a working login."],
        ["ISS-02", "Environment values were not read.", "Lifetimes, Google URLs, and the exact API base are dependencies, not measured facts."],
        ["ISS-03", "No authentication test suite was executed.", "Requirements are source-derived. A later test failure should correct this SRS."],
        ["ISS-04", "clearCookie option mismatch is browser-dependent.", "UC-AUTH-06 postcondition for the cookie is weaker than the postcondition for memory."],
        ["ISS-05", "Secure cookies on http://localhost depend on the browser.", "Local login can return 200 and still fail to keep a session."],
        ["ISS-06", "React Strict Mode can invoke the restore effect twice in development.", "Two /me calls in development are not a second product feature."],
    ],
    [0.8, 2.8, 2.9],
)

add_text("— End of Software Requirements Specification —", size=11, italic=True, color=NAVY, align="center", space_before=12)

# core properties
doc.core_properties.title = "Software Requirements Specification — Code Runner Authentication Module"
doc.core_properties.subject = "SRS-CR-AUTH-V1.0 as-implemented baseline"
doc.core_properties.category = "Software Requirements Specification"
doc.core_properties.keywords = "SRS, authentication, Code Runner, IEEE"
doc.core_properties.comments = "Reverse-engineered from source on 29 November 2026. Structure adapted from the Annex A reference SRS."

doc.save(OUT)
print("saved", OUT)
