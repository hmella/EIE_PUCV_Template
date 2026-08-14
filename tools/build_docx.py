#!/usr/bin/env python3
"""
Generate the .docx counterparts of the LaTeX thesis template.

Three files, one per degree:

    docx/{pregrado,magister,doctorado}.docx

The degree/language rules of pucvthesis.cls are reproduced here:
pregrado is Spanish and covers all five carreras in one file, magister
is Spanish (its bilingual option is a LaTeX-only nicety), doctorado is
English-only and therefore carries the Spanish "Resumen" as well.

The two summary pages are ORDERED BY THE DOCUMENT LANGUAGE: the summary
written in the document's own language comes first and its translation
second -- Resumen then Abstract in pregrado/magister, Abstract then
Resumen in doctorado. That is why front_section() emits str["abstract"]
before str["abstract_other"] and never the other way round; see
`main.tex` and README.md, which state the same rule for the LaTeX side.

This file is the source of truth — the .docx are build artifacts, and
editing one by hand is lost on the next run.

Run from the repository root:   python3 tools/build_docx.py

WHEN THE CLASS CHANGES, CHANGE THIS TOO. Everything below that mirrors
pucvthesis.cls is marked with the class section it comes from, so a
change there can be traced to the line here that has to follow it.
"""

import os
import re
import shutil

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Mm, Pt, RGBColor

#: The repository root, i.e. the directory holding main.tex -- this file
#: lives in tools/ one level below it. Everything the build reads or
#: writes (the crest, docx/, the fonts) is resolved from here, so moving
#: tools/ moves the whole build with it.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = "logos_pucv/Escudo_PUCV-2016__Perfil Redes TW_FB.png"

# --- geometry: section 8 of the .cls ----------------------------------
# left/right, not inner/outer: the class is oneside, so the wider left
# margin is a binding allowance that stays put rather than a margin that
# swaps sides on verso pages.
LEFT_MARGIN, RIGHT_MARGIN = Mm(30), Mm(25)
# The title and approval pages carry their own \newgeometry{margin=1.1in},
# giving a 154.12mm measure that both the logo and the signature rules are
# sized against.
TITLE_MARGIN = Mm(27.94)    # 1.1in
TITLE_WIDTH_MM = 210 - 2 * 27.94                    # 154.12mm
LOGO_W = Mm(0.4 * TITLE_WIDTH_MM)                   # \includegraphics 0.4\textwidth
# The top edge alone is pulled 1.10mm above 1.1in. TeX sets the first
# baseline of a page by \topskip (12pt), which for the \large university
# line leaves its accents 1.67pt ABOVE the margin; Word instead starts the
# line box at the margin. Measured on main.pdf p.1: first glyph top 77.53.
TITLE_TOP = Mm(26.84)
# And the bottom edge is pushed 2.1mm past 1.1in, for the mirror-image
# reason: \vfill puts the date's BASELINE on the last legal line and lets
# its descenders run into the margin, while Word requires the whole line
# box to fit and spills the date onto a page of its own when it does not.
# That overflow is silent -- no warning, the page just ends early.
#
# 24.5mm rather than the 25.8mm the title page alone needs: the approval
# page closes 3.8pt lower than the title page does, and with a two-line
# title its date box ended 1.3pt past the old limit and moved to a page of
# its own. Reducing the bottom margin only makes more room available; it
# does not shift anything, since both dates are placed by fixed gaps from
# above.
TITLE_BOT = Mm(24.50)

# Word has no \vfill, so the gap that pushes the date to the foot of the
# title page is a fixed value -- and it has to differ per degree, because
# each has a different amount above it (pregrado carries five carreras and
# a red note, magister's preamble and degree name each wrap to two lines).
# Tuned so the date lands on the class's own 751.33pt with the shipped
# placeholders. A student who gives the title a second line moves it, which
# is inherent to a static .docx; the docx README says to check it.
#
# MAGISTER WAS OVERFLOWING AT 146.5, and had been for some time: its date
# spilled onto a page of its own, which is why the file measured 17 pages
# instead of 16. Nothing warns about it -- soffice renders the extra page
# without complaint -- so it only ever shows up by checking WHICH page the
# date lands on. Re-measured 2026-08-14: 112 puts it at 751.5pt, level with
# the other two. Its budget is the tightest of the three because both its
# Spanish preamble and its degree name wrap to two lines.
DATE_GAP = {"pregrado": 186.8, "magister": 112.0, "doctorado": 146.5}

# The Spanish postgrado preamble is a deliberate one-liner with no slack:
# the class comment in section 7 records 437.3pt of text in a 436.5pt
# measure, edge to edge, and explicitly rejects breaking it. TeX gets away
# with it by shrinking the interword glue to the limit.
#
# Word has no such glue, and \small (10.95pt) is not representable in
# half-points either, so at 11pt the line runs ~445.3pt and drops its
# final "de" onto a second line -- a break the LaTeX page does not have.
# Tightening the tracking by a tenth of a point over its 91 characters
# takes back ~9.1pt. It is the same compromise TeX makes: tighter spacing,
# unmodified glyphs. Nothing else on the page needs it, so it is applied
# only here.
PREAMBLE_TRACKING = -0.1

# Vertical geometry does NOT map 1:1, and getting this wrong is invisible
# in the source. geometry's includeheadfoot measures `top` to the top of
# the HEADER; Word's top_margin measures to the top of the BODY. They are
# different quantities, so each is derived separately:
#
#   header top = top 0.9in                                    = 64.80pt
#   body top   = 0.9in + headheight 15pt + headsep 0.5cm      = 94.03pt
#   body bottom= 0.9in + footskip 30pt (bk12.clo)             = 94.80pt
#
# Confirmed against main.pdf: the running-header glyphs sit at 68.16pt
# from the sheet edge, inside the 15pt head box that starts at 64.80pt.
TOP_TEXT = Mm(33.17)        # 94.03pt — sheet edge to body text
BOT_TEXT = Mm(33.44)        # 94.80pt — sheet edge to body bottom
# Header and footer need DIFFERENT distances, because Word anchors the
# header by its top and the footer by its bottom, while fancyhdr places
# both against the text block. Both were set to the nominal 64.80pt first
# and then corrected against main.pdf p.22, which puts the header glyphs
# at 68.16pt from the top edge and the footer glyphs at 72.32pt from the
# bottom edge: the header came out 3.33pt high, the footer 9.44pt low.
HDR_DIST = Mm(23.66)        # sheet edge to header  -> glyphs at 68.16pt
FTR_DIST = Mm(19.95)        # sheet edge to footer  -> glyphs at 72.32pt
#         Re-measure both if SZ_SMALL or LEAD_SMALL changes: the anchor is
#         the line box, so a different size moves the glyphs inside it.

# --- typography: sections 9 and 10 of the .cls ------------------------
# The class loads lmodern and nothing else, so there is no serif/sans
# contrast to reproduce: one family everywhere.
#
# "Latin Modern Roman" is the OpenType *typographic* family name. The
# fonts are not part of Office, so they are shipped next to the .docx in
# docx/fonts/ (copied from TeX Live's lmodern package by bundle_fonts()
# below) and the student installs them. Without them Word silently
# substitutes and the page colour changes completely.
FONT = "Latin Modern Roman"
FONT_SRC = "/usr/share/texlive/texmf-dist/fonts/opentype/public/lm"
FONT_FILES = [f"lmroman10-{s}.otf"
              for s in ("regular", "bold", "italic", "bolditalic")]
# Upstream, if TeX Live is not installed on the machine running this.
FONT_URL = "https://www.gust.org.pl/projects/e-foundry/latin-modern"

RULE_PT = 0.4               # \headrulewidth, section 11

# --- approval page vertical rhythm, section 16 -------------------------
# Calibrated the same way as the heading spacing: measure the gap glyph-top
# to glyph-top on main.pdf p.2, subtract what the line boxes already
# contribute, and set the remainder as paragraph space.
#
#   gap (glyph top to glyph top)   LaTeX   line boxes   space set here
#   university -> school            22.19     21.72          0.5
#   school -> city                  19.92     18.00          1.9
#   city -> title                   60.45     19.10         41.4
#   title -> author                 46.26     26.79         19.5
#   author -> preamble              48.44     21.94         26.5
#   preamble -> degree              16.71     16.83          0
#   degree -> "Approved by:"        48.00     16.90         31.1
#   "Approved by:" -> first name    42.28     13.60         28.7
#   name -> affiliation line        13.55     13.60          0
#   affiliation -> role / next line 13.55     13.60          0
#   last line -> next block's name  43.59     13.60         30.0
#   last line -> date               93.51     16.90         (see below)
#
# Every junction sets space on ONE side only. Word adds space_after to
# space_before, while LibreOffice uses the larger of the two, so setting
# both gives a gap that measures correctly here and comes out wider in
# Word. With one side at zero the two agree.
APPR_GAP_SCHOOL = 0.5
APPR_GAP_CITY = 1.9
APPR_GAP_TITLE = 41.4
APPR_GAP_AUTHOR = 19.5
APPR_GAP_PREAMBLE = 26.5
APPROVEDBY_GAP = 31.1       # above the "Aprobada por:" / "Approved by:" line
# The class opens more room above the first block (\vspace{0.5cm} after
# the heading) than it leaves between blocks (\pucv@sigskip, 0.55cm),
# once each one's own line box is subtracted -- so the two differ here.
FIRST_BLOCK_GAP = 28.7      # above the advisor's name
BLOCK_GAP = 30.0            # above every later name
# The LaTeX gap to the date is 93.51pt, but that is \vfill doing its work:
# it is whatever is left over, not a set value. Word has no \vfill, so this
# is tuned to put the date at the foot of page 2 and no further -- measured
# on the converted PDF, not derived. Magister is the binding case (see the
# note on its two-line preamble); lower this first if the page overflows.
APPR_DATE_GAP = 62.0
# No RULE_INDENT any more: it sized the signature rules, and section 16
# has none. Removed rather than left as a dead constant, per the class's
# own convention.

# Body 12pt; headings follow the class's LaTeX size commands at that base.
# The values come from size12.clo and are NOT interchangeable:
#
#   \small = 10.95pt   \large = 14.4pt   \Large = 17.28pt   \LARGE = 20.74pt
#
# \Large and \LARGE differ by 3.5pt and are easy to confuse -- an earlier
# version of this file had \LARGE written down as 17.28pt, which is
# \Large, and shipped chapter titles 3.74pt too small. Corroborated by
# glyph height measured on main.pdf: 18.55pt for \LARGE against 22.26pt
# for \huge gives 18.55/20.74 = 22.26/24.88 = 0.894, the same ratio.
#
# Word stores sizes in HALF-POINTS, so 20.74 and 10.95 are not
# representable; each constant is the nearest legal value.
SZ_BODY, SZ_H1, SZ_H2, SZ_H3 = 12, 20.5, 14.5, 12   # \LARGE \large \normalsize
SZ_SMALL = 11               # \small  = 10.95pt
SZ_TITLE = 17.5             # \Large  = 17.28pt (thesis title, both pages)
SZ_LARGE = 14.5             # \large  = 14.4pt  (university, author)

# Exact leading, not Word's "1.5 lines" rule. setspace's \onehalfspacing
# at 12pt is \setstretch{1.241}, not 1.5, so the rule would be ~3pt per
# line too loose. Measured baseline-to-baseline on main.pdf p.19:
# 193.165 -> 211.092 -> 229.019.
LINE_EXACT = 17.93

# \parindent 1.5em at 12pt = 18pt.
INDENT = Cm(0.635)

# Heading spacing, (before, after) in points.
#
# These are NOT the \titlespacing* values of section 10 copied across, and
# they cannot be: LaTeX's skips are glue between boxes, with the heading's
# own \baselineskip participating, while Word's space_before/space_after
# are added at the paragraph box edges and the glyph then sits at whatever
# offset the exact leading puts it. Transplanting the numbers leaves the
# chapter title 26pt too high and its first paragraph 9pt too low.
#
# So each pair is the \titlespacing value plus a correction measured by
# rendering both PDFs and differencing glyph-top to glyph-top. The targets
# below are from main.pdf p.22, which has no float on it -- p.21 does, and
# its stretched glue reads as 17pt of extra section spacing that is not
# really there.
#
#   distance (glyph top to glyph top)   LaTeX    \titlespacing  ->  here
#   text block top -> chapter            58.09       30    +26.50    56.5
#   chapter -> first body line           41.04       20     -9.21    10.8
#   body -> section                      38.09       16     +3.59    19.6
#   section -> body                      25.64        9     -5.11     3.9
#   body -> subsection                   32.91       13     +1.98    15.0
#   subsection -> body                   21.96        7     -3.06     3.9
#
# Re-measure these if the font size or the leading of a level changes;
# the correction depends on both.
SP_H1 = (56.5, 10.8)
SP_H2 = (19.6, 3.9)
SP_H3 = (15.0, 3.9)
# No subsubsection appears in the sample body, so H4 has no measurement of
# its own; it takes H3's correction, which shares its size and leading.
SP_H4 = (13.0, 2.9)

# Per-heading leading. Word styles inherit from Normal, so without these
# the exact 17.93pt above would apply to a 20.5pt chapter title and cut it
# off: exact line spacing fixes the height instead of setting a minimum.
#
# Each value is the font's own \baselineskip from size12.clo times
# setspace's 1.241. That the \normalsize row lands on 17.99 against the
# 17.93 measured on main.pdf is what confirms the 1.241 factor.
LEAD_H1 = 31.0              # \LARGE      baselineskip 25pt
LEAD_H2 = 22.3              # \large      baselineskip 18pt
LEAD_H3 = 18.0              # \normalsize baselineskip 14.5pt
LEAD_SMALL = 16.9           # \small      baselineskip 13.6pt
# The same \small WITHOUT \onehalfspacing -- the natural baselineskip.
# Used inside an approval-page block, where the class switches to
# \singlespacing (\pucv@blockspacing, §14b) so that name, school and
# university read as one unit instead of three unrelated lines.
LEAD_SMALL_TIGHT = 13.6
LEAD_TITLE = 27.3           # \Large      baselineskip 22pt

#: Leading to use for a run of a given size, same derivation as above.
#: para() consults this so title-page text is never clipped by the exact
#: body leading it would otherwise inherit from Normal.
LEAD = {
    SZ_SMALL: LEAD_SMALL,
    SZ_BODY: LEAD_H3,
    SZ_LARGE: LEAD_H2,
    SZ_TITLE: LEAD_TITLE,
    SZ_H1: LEAD_H1,
}

CARRERAS = [
    "Ingeniería Eléctrica",
    "Ingeniería Electrónica",
    "Ingeniería Civil Eléctrica",
    "Ingeniería Civil Electrónica",
    "Ingeniería Civil en Telecomunicaciones",
]

# --- strings: section 7 of the .cls -----------------------------------
ES = {
    "university": "Pontificia Universidad Católica de Valparaíso",
    "school": "Escuela de Ingeniería Eléctrica",
    "location": "Valparaíso, Chile",
    "preamble_bach": "Memoria para optar al título profesional de la carrera de",
    "preamble_post": ("Tesis presentada en cumplimiento parcial de los "
                      "requisitos para optar al grado académico de"),
    "master": ("Magíster en Ciencias de la Ingeniería con mención en "
               "Ingeniería Eléctrica"),
    "advisor_bach": "Profesor Guía",
    "advisor_post": "Director de Tesis",
    "correferente": "Correferente",
    "committee": "Comisión Evaluadora",
    # Heads the whole approving group on the approval page, advisor
    # included. Feminine: it agrees with "tesis"/"memoria", both of
    # which are feminine, so it is right for all three degrees. §7.
    "approvedby": "Aprobada por",
    "ack": "Agradecimientos",
    "glossary": "Glosario",
    "abstract": "Resumen",            # pucvabstract -- goes FIRST
    "abstract_other": "Abstract",     # pucvabstracten -- goes SECOND
    "toc": "Índice de Contenidos",
    "lof": "Índice de Figuras",
    "lot": "Índice de Tablas",
    "biblio": "Referencias Bibliográficas",
    "chapter": "Capítulo",
    "appendix": "Apéndice",
    "keywords": "Palabras clave",
    "date": "[Mes] de [Año]",
}

EN = {
    "university": "Pontificia Universidad Católica de Valparaíso",
    "school": "School of Electrical Engineering",
    "location": "Valparaíso, Chile",
    "preamble_post": ("Thesis submitted in partial fulfillment of the "
                      "requirements for the degree of"),
    "master": "Master of Science in Electrical Engineering",
    "phd": "Doctor of Philosophy in Electrical Engineering",
    "advisor_post": "Thesis Advisor",
    "correferente": "Co-referee",
    "committee": "Examining Committee",
    "approvedby": "Approved by",
    "ack": "Acknowledgements",
    "glossary": "Glossary",
    "abstract": "Abstract",           # pucvabstract -- goes FIRST
    "abstract_other": "Resumen",      # pucvresumen, always Spanish -- goes SECOND
    "toc": "Contents",
    "lof": "List of Figures",
    "lot": "List of Tables",
    "biblio": "References",
    "chapter": "Chapter",
    "appendix": "Appendix",
    "keywords": "Keywords",
    "date": "[Month] [Year]",
}

# The second summary never translates its own heading, and its body is
# in the other language — mirroring pucvabstracten / pucvresumen, which
# wrap their contents in babel's otherlanguage.
OTHER_LANG = {"es": "en", "en": "es"}

#: Word language tags. es-CL because the thesis is Chilean and Word ships
#: separate Spanish variants; the hyphenation patterns are the ones babel
#: would use for spanish.
LANG_CODE = {"es": "es-CL", "en": "en-US"}

#: Shown as the document title in Word's properties.
DOC_TITLE = {
    "pregrado": "Plantilla de memoria de pregrado - PUCV EIE",
    "magister": "Plantilla de tesis de magister - PUCV EIE",
    "doctorado": "Thesis template, PhD - PUCV School of Electrical Engineering",
}

GLOSSARY = [
    ("ANPC", "Active Neutral-Point-Clamped"),
    ("CHB", "Cascaded H-Bridge"),
    ("FCS", "Finite Control Set"),
    ("MPC", "Model Predictive Control"),
    ("NPC", "Neutral-Point-Clamped"),
    ("PWM", "Pulse Width Modulation"),
    ("THD", "Total Harmonic Distortion"),
    ("VSI", "Voltage Source Inverter"),
]

BODY_ES = [
    ("Introducción", [
        ("Motivación", 2),
        ("Objetivos", 2),
        ("Objetivo General", 3),
        ("Objetivos Específicos", 3),
        ("Organización del Documento", 2),
    ]),
    ("Marco Teórico", [
        ("Convertidores de Potencia Multinivel", 2),
        ("Control Predictivo de Modelo", 2),
        ("Modelo en Espacio de Estados", 3),
        ("Formulación del Problema de Optimización", 3),
        ("Estado del Arte", 2),
    ]),
    ("Conclusiones", [
        ("Conclusiones Principales", 2),
        ("Trabajo Futuro", 2),
    ]),
]

BODY_EN = [
    ("Introduction", [
        ("Motivation", 2),
        ("Objectives", 2),
        ("General Objective", 3),
        ("Specific Objectives", 3),
        ("Document Structure", 2),
    ]),
    ("Theoretical Background", [
        ("Multilevel Power Converters", 2),
        ("Model Predictive Control", 2),
        ("State-Space Model", 3),
        ("Optimization Problem Formulation", 3),
        ("State of the Art", 2),
    ]),
    ("Conclusions", [
        ("Main Conclusions", 2),
        ("Future Work", 2),
    ]),
]

# The LaTeX template ships two sample appendices; mirror them.
APPENDIX_ES = [
    ("Parámetros del Prototipo Experimental",
     ["Etapa de Potencia", "Parámetros del Controlador"]),
    ("Deducción del Modelo en Espacio de Estados",
     ["Modelo en Tiempo Continuo", "Discretización"]),
]
APPENDIX_EN = [
    ("Experimental Prototype Parameters",
     ["Power Stage", "Controller Parameters"]),
    ("State-Space Model Derivation",
     ["Continuous-Time Model", "Discretisation"]),
]

FILLER = {
    "es": ("Reemplace este párrafo por su propio texto. El estilo «Normal» ya "
           "aplica el interlineado de 1,5 líneas, la justificación y la "
           "sangría de primera línea que usa la plantilla LaTeX equivalente."),
    "en": ("Replace this paragraph with your own text. The «Normal» style "
           "already carries the 1.5 line spacing, justification and first-line "
           "indent used by the equivalent LaTeX template."),
}


# ---------------------------------------------------------------------
# low-level OOXML helpers (python-docx has no API for these)
# ---------------------------------------------------------------------
def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), str(v))
    return e


#: CT_Settings is a SEQUENCE, so its children have a fixed order. Word
#: validates it and refuses a file that gets it wrong; LibreOffice does
#: not care, which is exactly how an out-of-order settings.xml survives
#: every check made on this machine and then fails on the one machine
#: that matters. Only the stretch we touch is listed -- enough to place
#: our elements correctly among the ones python-docx's template ships.
_SETTINGS_ORDER = (
    "writeProtection", "view", "zoom", "removePersonalInformation",
    "removeDateAndTime", "doNotDisplayPageBoundaries",
    "displayBackgroundShape", "printPostScriptOverText",
    "printFractionalCharacterWidth", "printFormsData", "embedTrueTypeFonts",
    "embedSystemFonts", "saveSubsetFonts", "saveFormsData",
    "mirrorMargins", "alignBordersAndEdges", "bordersDoNotSurroundHeader",
    "bordersDoNotSurroundFooter", "gutterAtTop", "hideSpellingErrors",
    "hideGrammaticalErrors", "activeWritingStyle", "proofState",
    "formsDesign", "attachedTemplate", "linkStyles", "stylePaneFormatFilter",
    "stylePaneSortMethod", "documentType", "mailMerge", "revisionView",
    "trackChanges", "doNotTrackMoves", "doNotTrackFormatting",
    "documentProtection", "autoFormatOverride", "styleLockTheme",
    "styleLockQFSet", "defaultTabStop", "autoHyphenation",
    "consecutiveHyphenLimit", "hyphenationZone", "doNotHyphenateCaps",
    "showEnvelope", "summaryLength", "clickAndTypeStyle",
    "defaultTableStyle", "evenAndOddHeaders", "bookFoldRevPrinting",
    "bookFoldPrinting", "bookFoldPrintingSheets",
    "drawingGridHorizontalSpacing", "drawingGridVerticalSpacing",
    "displayHorizontalDrawingGridEvery", "displayVerticalDrawingGridEvery",
    "doNotUseMarginsForDrawingGridOrigin", "drawingGridHorizontalOrigin",
    "drawingGridVerticalOrigin", "doNotShadeFormData",
    "noPunctuationKerning", "characterSpacingControl", "printTwoOnOne",
    "strictFirstAndLastChars", "noLineBreaksAfter", "noLineBreaksBefore",
    "savePreviewPicture", "doNotValidateAgainstSchema", "saveInvalidXml",
    "ignoreMixedContent", "alwaysShowPlaceholderText",
    "doNotDemarcateInvalidXml", "saveXmlDataOnly", "useXSLTWhenSaving",
    "saveThroughXslt", "showXMLTags", "alwaysMergeEmptyNamespace",
    "updateFields", "hdrShapeDefaults", "footnotePr", "endnotePr", "compat",
    "docVars", "rsids", "mathPr", "attachedSchema", "themeFontLang",
    "clrSchemeMapping", "doNotIncludeSubdocsInStats",
    "doNotAutoCompressPictures", "forceUpgrade", "captions",
    "readModeInkLockDown", "smartTagType", "schemaLibrary",
    "shapeDefaults", "doNotEmbedSmartTags", "decimalSymbol", "listSeparator",
)
_SETTINGS_INDEX = {name: i for i, name in enumerate(_SETTINGS_ORDER)}


def set_setting(settings, name, **attrs):
    """Put one settings.xml element at its schema-mandated position."""
    existing = settings.find(qn(f"w:{name}"))
    if existing is not None:
        settings.remove(existing)
    el = _el(f"w:{name}", **attrs)
    rank = _SETTINGS_INDEX.get(name, len(_SETTINGS_ORDER))
    for child in settings:
        tag = child.tag.split("}", 1)[-1]
        if _SETTINGS_INDEX.get(tag, len(_SETTINGS_ORDER)) > rank:
            child.addprevious(el)
            return el
    settings.append(el)
    return el


def configure_settings(doc):
    """Document-wide switches.

    NO w:mirrorMargins and NO w:evenAndOddHeaders. The class is oneside
    (section 2), so nothing alternates by page parity: the binding
    allowance stays on the left of every page and there is one running
    head, not an odd one and an even one. Both settings used to be here
    and were removed with the twoside layout -- setting either would
    reintroduce a mirroring the LaTeX document no longer has.

    Hyphenation is off by default in Word and on in TeX. Leaving it off
    makes justified Spanish set noticeably looser than the reference, so
    it is turned on here rather than listed as an unavoidable difference.
    """
    set_setting(doc.settings.element, "autoHyphenation", **{"w:val": "true"})


def set_page_numbering(section, fmt=None, start=None):
    sectPr = section._sectPr
    pg = sectPr.find(qn("w:pgNumType"))
    if pg is None:
        pg = _el("w:pgNumType")
        sectPr.append(pg)
    if fmt:
        pg.set(qn("w:fmt"), fmt)
    if start is not None:
        pg.set(qn("w:start"), str(start))


def add_field(paragraph, instr, placeholder="", size=None):
    """Insert a Word field (TOC, PAGE, STYLEREF) that updates on open.

    The size has to be applied HERE. A field's run is a child of
    w:fldSimple, not of w:p, so it never appears in paragraph.runs --
    styling the paragraph's runs afterwards is a silent no-op, which is
    how the running head and the page number spent their life at the body
    size instead of \\small.
    """
    fld = _el("w:fldSimple", **{"w:instr": instr, "w:dirty": "true"})
    run = _el("w:r")
    if size is not None:
        rPr = _el("w:rPr")
        rfonts = _el("w:rFonts")
        pin_font(rfonts, FONT)
        rPr.append(rfonts)
        half = str(int(round(size * 2)))            # Word stores half-points
        rPr.append(_el("w:sz", **{"w:val": half}))
        rPr.append(_el("w:szCs", **{"w:val": half}))
        run.append(rPr)
    t = _el("w:t")
    t.text = placeholder
    run.append(t)
    fld.append(run)
    paragraph._p.append(fld)
    return paragraph


def add_border(paragraph, edge, pt_size, color="000000"):
    """Rule on one edge of a paragraph. edge is "top" or "bottom"."""
    pPr = paragraph._p.get_or_add_pPr()
    bdr = pPr.find(qn("w:pBdr"))
    if bdr is None:
        bdr = _el("w:pBdr")
        pPr.append(bdr)
    bdr.append(_el(f"w:{edge}", **{
        "w:val": "single",
        "w:sz": str(max(2, int(round(pt_size * 8)))),  # eighths of a point
        "w:space": "1",
        "w:color": color,
    }))


def add_bottom_border(paragraph, pt_size, color="000000"):
    add_border(paragraph, "bottom", pt_size, color)


def keep_with_next(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    pPr.append(_el("w:keepNext", **{"w:val": "true"}))


#: Font slots that must all be pinned, or Word substitutes silently for
#: whichever script it decides a character belongs to.
_FONT_SLOTS = ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia")
#: Theme references. python-docx's default template points the Heading
#: styles at the theme's *major* font, and a theme attribute OVERRIDES the
#: explicit one sitting beside it — so setting w:ascii alone leaves headings
#: rendering in Calibri Light (Carlito on Linux) while the body is correct.
#: They have to be deleted, not overwritten.
_FONT_THEMES = ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme")


def pin_font(rfonts, name):
    """Force one family on every slot and drop any theme indirection."""
    for attr in _FONT_THEMES:
        if rfonts.get(qn(attr)) is not None:
            del rfonts.attrib[qn(attr)]
    for attr in _FONT_SLOTS:
        rfonts.set(qn(attr), name)


def set_run_tracking(run, pt):
    """Letter-spacing on one run, in points (negative tightens).

    w:spacing must sit BEFORE w:sz in w:rPr -- the schema fixes the order
    of these children, and appending it at the end is the kind of thing
    Word tolerates and other readers do not.
    """
    rPr = run._element.get_or_add_rPr()
    el = _el("w:spacing", **{"w:val": str(int(round(pt * 20)))})  # twips
    sz = rPr.find(qn("w:sz"))
    if sz is not None:
        sz.addprevious(el)
    else:
        rPr.append(el)


def set_run_font(run, name, size=None, bold=None, italic=None):
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    run.font.name = name
    pin_font(run._element.get_or_add_rPr().get_or_add_rFonts(), name)


# ---------------------------------------------------------------------
# document scaffolding
# ---------------------------------------------------------------------
def configure_section(section, margin=None):
    section.page_width, section.page_height = Mm(210), Mm(297)
    if margin is None:
        section.left_margin, section.right_margin = LEFT_MARGIN, RIGHT_MARGIN
        section.top_margin, section.bottom_margin = TOP_TEXT, BOT_TEXT
        section.header_distance, section.footer_distance = HDR_DIST, FTR_DIST
    else:
        # \newgeometry{margin=1.1in} sets all FOUR sides, not just the
        # horizontal pair, and carries no running head or foot. Applying
        # the body's top margin here instead left the title page's first
        # line 18pt below the class's.
        section.left_margin = section.right_margin = margin
        section.top_margin, section.bottom_margin = TITLE_TOP, TITLE_BOT
        # Strictly inside the margin. The header is empty here, but an
        # empty header sitting AT the margin still occupies a line and
        # pushes the body down by it -- which is what kept the title
        # page's first line 18pt low until this was split out.
        section.header_distance = section.footer_distance = Mm(12.7)


def harden_defaults(doc, lang_code):
    """Make the document's *defaults* safe, not just its named styles.

    Everything below is invisible in LibreOffice and decisive in Word:

    - w:docDefaults still pointed at the theme (w:asciiTheme="minorHAnsi"),
      so any style or run this script does not explicitly pin falls back
      to the theme font -- Calibri/Cambria -- in Word.
    - the theme itself declares Calibri and Cambria; it is the landing
      place for that fallback, so it is repointed at Latin Modern too.
      Belt and braces, deliberately: either fix alone leaves a path back.
    - w:kern is unset, and Word does not kern at all without it while
      LibreOffice kerns by default. Word would therefore set every line
      slightly WIDER than measured here -- enough to re-break the
      title-page preamble that PREAMBLE_TRACKING exists to hold together.
    - w:lang says en-US, which in a Spanish document turns off Spanish
      hyphenation and marks the whole text as misspelt.
    - the default paragraph carries Word's own 10pt-after and 1.15
      spacing; Normal overrides it, but nothing else does.
    """
    dd = doc.styles.element.find(qn("w:docDefaults"))

    rpr = dd.find(qn("w:rPrDefault")).find(qn("w:rPr"))
    for child in list(rpr):
        rpr.remove(child)
    rfonts = _el("w:rFonts")
    pin_font(rfonts, FONT)
    rpr.append(rfonts)                                  # order per CT_RPr
    rpr.append(_el("w:kern", **{"w:val": "2"}))          # kern from 1pt up
    half = str(int(round(SZ_BODY * 2)))
    rpr.append(_el("w:sz", **{"w:val": half}))
    rpr.append(_el("w:szCs", **{"w:val": half}))
    rpr.append(_el("w:lang", **{"w:val": lang_code, "w:eastAsia": lang_code}))

    ppr = dd.find(qn("w:pPrDefault")).find(qn("w:pPr"))
    for child in list(ppr):
        ppr.remove(child)
    ppr.append(_el("w:spacing", **{
        "w:after": "0",
        "w:line": str(int(round(LINE_EXACT * 20))),
        "w:lineRule": "exact",
    }))

    # themeFontLang drives what Word considers the document language for
    # theme-mapped runs; keep it consistent with the run default above.
    set_setting(doc.settings.element, "themeFontLang", **{"w:val": lang_code})

    # The theme is a separate part, and python-docx does not model it.
    for part in doc.part.package.iter_parts():
        if part.partname.endswith("theme1.xml"):
            xml = part.blob.decode("utf-8")
            xml = re.sub(r'(<a:(?:majorFont|minorFont)>\s*<a:latin[^>]*?typeface=")'
                         r'[^"]*(")', rf'\1{FONT}\2', xml)
            part._blob = xml.encode("utf-8")


def set_lang(paragraph, lang_code):
    """Tag one paragraph's runs with a language.

    Mirrors babel's otherlanguage around pucvabstracten / pucvresumen:
    the summary in the other language hyphenates and spell-checks by its
    own rules, not the document's.
    """
    for run in paragraph.runs:
        rpr = run._element.get_or_add_rPr()
        el = _el("w:lang", **{"w:val": lang_code})
        rpr.append(el)          # w:lang sits near the end of CT_RPr


def define_styles(doc):
    """Mirror sections 9 and 10 of the .cls."""
    normal = doc.styles["Normal"]
    normal.font.size = Pt(SZ_BODY)
    pf = normal.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    # Assigning a Length (not a float) writes w:lineRule="exact", which is
    # the point: Word's "1.5 lines" rule is looser than \onehalfspacing.
    pf.line_spacing = Pt(LINE_EXACT)                        # \onehalfspacing
    pf.first_line_indent = INDENT                           # \parindent 1.5em
    pf.space_after = Pt(0)                                  # \parskip 0pt
    pin_font(normal.element.get_or_add_rPr().get_or_add_rFonts(), FONT)

    specs = [
        ("Heading 1", SZ_H1, True,  False, SP_H1, LEAD_H1),
        ("Heading 2", SZ_H2, True,  False, SP_H2, LEAD_H2),
        ("Heading 3", SZ_H3, True,  False, SP_H3, LEAD_H3),
        # \subsubsection is italic, not bold.
        ("Heading 4", SZ_H3, False, True,  SP_H4, LEAD_H3),
    ]
    # Header/Footer carry \small. This has to be set on the STYLE, not on
    # the field's own run: the fields are written with w:dirty="true", so
    # the consumer recalculates them on open and throws away the cached
    # run and any formatting attached to it. What the regenerated result
    # inherits is the paragraph style.
    for name in ("Header", "Footer"):
        s = doc.styles[name]
        s.font.size = Pt(SZ_SMALL)
        s.paragraph_format.line_spacing = Pt(LEAD_SMALL)
        pin_font(s.element.get_or_add_rPr().get_or_add_rFonts(), FONT)

    for name, size, bold, italic, (before, after), lead in specs:
        h = doc.styles[name]
        h.font.size = Pt(size)
        h.font.bold = bold
        h.font.italic = italic
        h.font.color.rgb = RGBColor(0, 0, 0)        # the class uses no colour
        h.paragraph_format.first_line_indent = Cm(0)
        h.paragraph_format.space_before = Pt(before)
        h.paragraph_format.space_after = Pt(after)
        h.paragraph_format.line_spacing = Pt(lead)
        pin_font(h.element.get_or_add_rPr().get_or_add_rFonts(), FONT)


def para(doc, text="", *, style=None, align=None, size=None, bold=False,
         italic=False, indent=None, space_before=None, space_after=None,
         color=None, lead=None, tracking=None):
    p = doc.add_paragraph(style=style)
    if text:
        r = p.add_run(text)
        set_run_font(r, FONT, size=size, bold=bold, italic=italic)
        if tracking:
            set_run_tracking(r, tracking)
        if color:
            r.font.color.rgb = color
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0) if indent is None else indent
    if space_before is not None:
        pf.space_before = Pt(space_before)
    if space_after is not None:
        pf.space_after = Pt(space_after)
    # Normal carries an EXACT leading, and "exact" clips rather than grows.
    # Anything set larger than the body therefore needs its own, or its
    # ascenders and accents are cut off.
    if lead is None and size is not None:
        lead = LEAD.get(size, round(size * 1.5, 1))
    if lead is not None:
        pf.line_spacing = Pt(lead)
    return p


CENTER = WD_ALIGN_PARAGRAPH.CENTER


# ---------------------------------------------------------------------
# page builders
# ---------------------------------------------------------------------
def title_page(doc, cfg):
    """\\maketitlepage — section 15 of the .cls."""
    t, deg = cfg["str"], cfg["degree"]

    # Sizes track the LaTeX size commands of section 15 exactly:
    #   \large university, \normalsize school/location, \Large title,
    #   \large author, \small preamble+degree+supervision, \normalsize date.
    para(doc, t["university"], align=CENTER, size=SZ_LARGE, space_after=2)
    para(doc, t["school"], align=CENTER, size=SZ_BODY, space_after=2)
    para(doc, t["location"], align=CENTER, size=SZ_BODY, space_after=18)

    logo = doc.add_paragraph()
    logo.alignment = CENTER
    logo.paragraph_format.first_line_indent = Cm(0)
    # Single/auto leading, NOT the exact leading inherited from Normal:
    # "exact" is a hard box and clips an inline image to the body line
    # height, which left the crest as a 6mm sliver. Auto grows to the
    # picture instead.
    logo.paragraph_format.line_spacing = 1.0
    logo.add_run().add_picture(os.path.join(ROOT, LOGO), width=LOGO_W)
    logo.paragraph_format.space_after = Pt(14)

    para(doc, cfg["title"], align=CENTER, size=SZ_TITLE, bold=True,
         space_after=18)
    para(doc, cfg["author"], align=CENTER, size=SZ_LARGE, space_after=18)

    para(doc, cfg["preamble"], align=CENTER, size=SZ_SMALL, space_after=4,
         tracking=cfg["preamble_tracking"])

    if deg == "pregrado":
        para(doc, cfg["degree_line"], align=CENTER, size=SZ_SMALL, bold=True,
             space_after=6)
        para(doc, "↑ Conserve solo la carrera que corresponda y borre el resto.",
             align=CENTER, size=9, italic=True,
             color=RGBColor(0x99, 0x00, 0x00), space_after=8)
    else:
        para(doc, cfg["degree_line"], align=CENTER, size=SZ_SMALL, bold=True,
             space_after=16)

    supervision_block(doc, cfg, align=CENTER)

    # Word has no \vfill, so the gap before the date is a fixed value that
    # has to leave the whole stack inside one page. The budget is tightest
    # for magister: the Spanish postgrado preamble and the degree name each
    # wrap to two lines. Measured -- if you grow anything above, re-render
    # and check the date still lands on page 1.
    para(doc, "", space_after=DATE_GAP[deg])
    para(doc, t["date"], align=CENTER, size=SZ_BODY)     # \normalsize


def supervision_block(doc, cfg, align):
    """Advisor + correferente/committee, as on the title page."""
    # The whole block is inside {\small ...} in section 15.
    t = cfg["str"]

    def labelled(label, value):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = Pt(LEAD_SMALL)
        set_run_font(p.add_run(f"{label}: "), FONT, size=SZ_SMALL, bold=True)
        set_run_font(p.add_run(value), FONT, size=SZ_SMALL)
        return p

    # "Name — ABBREV" for everyone on this page, supervisor included:
    # \pucv@nameshort in §14b. The SHORT affiliation is what keeps each
    # entry to one line; the full one belongs to the approval page.
    who = f'{cfg["ph_name"]} — {cfg["ph_short"]}'

    labelled(cfg["advisor_label"], who)

    if cfg["degree"] == "pregrado":
        # Pregrado: profesor guía + correferente, no committee.
        labelled(t["correferente"], who)
    else:
        para(doc, f"{t['committee']}:", align=align, size=SZ_SMALL, bold=True,
             space_before=8, space_after=4)
        for _ in range(3):
            para(doc, cfg["ph_member"], align=align, size=SZ_SMALL,
                 space_after=2)


def approval_page(doc, cfg):
    """
    \\makesignaturepage — section 16 of the .cls. Magister/doctorado only.

    Composed as an echo of the title page: same centred stack, same
    strings, same margins, only the logo dropped. Deliberately NO sheet
    title and NO rule under one — the class removed both — and the
    advisor comes first, through the same block as every examiner.

    NO SIGNATURE RULES either. They went with §16: the signatures are
    collected on a separate institutional form, so a rule per person
    named a ceremony that does not happen on this sheet while costing
    the most vertical space on it. What replaced them is information —
    each person's FULL affiliation on its own lines under the name.

    The one heading here is "Aprobada por:" / "Approved by:", which
    labels the list rather than the sheet, and covers the advisor too.
    """
    t = cfg["str"]

    # page_break_before on the first paragraph, NOT doc.add_page_break():
    # a standalone break lands in its own paragraph and, when the title
    # page already ends flush at the bottom, produces a blank page
    # between the two.
    first = para(doc, t["university"], align=CENTER, size=SZ_LARGE,
                 space_after=APPR_GAP_SCHOOL)
    first.paragraph_format.page_break_before = True

    para(doc, t["school"], align=CENTER, size=SZ_BODY,
         space_after=APPR_GAP_CITY)
    para(doc, t["location"], align=CENTER, size=SZ_BODY,
         space_after=APPR_GAP_TITLE)

    para(doc, cfg["title"], align=CENTER, size=SZ_TITLE, bold=True,
         space_after=APPR_GAP_AUTHOR)
    para(doc, cfg["author"], align=CENTER, size=SZ_LARGE,
         space_after=APPR_GAP_PREAMBLE)
    para(doc, cfg["preamble"], align=CENTER, size=SZ_SMALL, space_after=0,
         tracking=cfg["preamble_tracking"])
    # 0 after: the gap below is carried entirely by the first slot's
    # space_before, so Word and LibreOffice agree on it.
    para(doc, cfg["degree_line"], align=CENTER, size=SZ_SMALL, bold=True,
         space_after=0)

    # Heads the whole approving group, advisor included — it sits above
    # the first block, not between the advisor and the committee. §16.
    para(doc, f'{t["approvedby"]}:', align=CENTER, size=SZ_SMALL,
         bold=True, space_before=APPROVEDBY_GAP, space_after=0)

    # Advisor first, then the committee — identical blocks, which is the
    # point: the supervisor is not a special case. Only its ROLE line
    # differs; committee members carry none, so their tuple ends in None.
    #
    # BLOCK_GAP is the separation between people. It is the knob if this
    # page overflows: four blocks plus the header stack is what has to
    # fit, and Word cannot shrink it the way the class's glue does.
    blocks = [(cfg["ph_name"], cfg["advisor_label"])] + \
             [(cfg["ph_name"], None) for _ in range(3)]
    for i, (name, role) in enumerate(blocks):
        para(doc, name, align=CENTER, size=SZ_SMALL, lead=LEAD_SMALL_TIGHT,
             space_before=FIRST_BLOCK_GAP if i == 0 else BLOCK_GAP,
             space_after=0)
        # The full affiliation, one paragraph per line — the Word form of
        # the \\ a student writes in the third argument. Zero space on
        # both sides so the block reads as one unit; the class gets the
        # same effect with \singlespacing inside \pucv@memberblock.
        for line in cfg["ph_affil"]:
            para(doc, line, align=CENTER, size=SZ_SMALL,
                 lead=LEAD_SMALL_TIGHT, space_before=0, space_after=0)
        # 0 after: the next block's space_before owns that gap.
        if role is not None:
            para(doc, role, align=CENTER, size=SZ_SMALL, italic=True,
                 lead=LEAD_SMALL_TIGHT, space_after=0)

    # Date alone, no "Valparaíso, Chile": the location already appears in
    # this page's own header block. Matches section 16 of the .cls.
    para(doc, t["date"], align=CENTER, size=SZ_SMALL,
         space_before=APPR_DATE_GAP)


def chapter_heading(doc, cfg, title, number=None):
    """Plain "N  Title" inline — section 10 of the .cls, no rule, no colour."""
    label = f"{number}  {title}" if number is not None else title
    h = doc.add_paragraph(label, style="Heading 1")
    h.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return h


def glossary_page(doc, cfg):
    """
    pucvabbreviations — section 17b of the .cls.

    A borderless two-column table is the closest Word equivalent of the
    class's fixed-label list: term column of constant width, definition
    wrapping in its own block. Entries are NOT sorted, exactly as in
    LaTeX — they appear in the order written.
    """
    chapter_break(doc, cfg)
    chapter_heading(doc, cfg, cfg["str"]["glossary"])

    table = doc.add_table(rows=len(GLOSSARY), cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    for row, (term, meaning) in zip(table.rows, GLOSSARY):
        row.cells[0].width = Cm(2.54)       # 6em at 12pt, \pucvabbrevwidth
        row.cells[1].width = Cm(12.4)
        for cell, text, bold in ((row.cells[0], term, True),
                                 (row.cells[1], meaning, False)):
            p = cell.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_after = Pt(4)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            set_run_font(p.add_run(text), FONT, size=12, bold=bold)


def summary_page(doc, cfg, heading, lang):
    """pucvabstract and its counterpart (pucvabstracten / pucvresumen)."""
    chapter_break(doc, cfg)
    chapter_heading(doc, cfg, heading)
    # The body is tagged with ITS OWN language, not the document's, so the
    # other-language summary hyphenates and spell-checks correctly --
    # the Word equivalent of the otherlanguage wrapper in section 17.
    code = LANG_CODE[lang]
    for _ in range(2):
        set_lang(doc.add_paragraph(FILLER[lang]), code)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    kw = ES["keywords"] if lang == "es" else EN["keywords"]
    set_run_font(p.add_run(f"{kw}: "), FONT, size=12, bold=True)
    set_run_font(p.add_run("[palabra 1], [palabra 2], [palabra 3]."
                           if lang == "es"
                           else "[keyword 1], [keyword 2], [keyword 3]."),
                 FONT, size=12)
    set_lang(p, code)


def front_section(doc, cfg):
    """Dedication, acknowledgements, glossary, summaries, TOC and lists.

    Order mirrors main.tex exactly: dedication, acknowledgements,
    glossary, abstract, other-language summary, then the three indices.

    The two summaries are ordered by the DOCUMENT LANGUAGE, not by a
    fixed Resumen/Abstract sequence: t["abstract"] is the one written in
    `lang` and always comes first, t["abstract_other"] is its translation
    and always comes second. So pregrado/magister print Resumen then
    Abstract, and doctorado prints Abstract then Resumen. Swapping these
    two calls is a defect, not a style choice.
    """
    t, lang = cfg["str"], cfg["lang"]

    # The dedication occupies this section's own first page, so it needs no
    # break of its own -- and that first page is the one whose footer was
    # left empty, matching \makededicationpage's \thispagestyle{empty}.
    para(doc, "", space_after=180)
    para(doc, "A mi familia," if lang == "es" else "To my family,",
         align=WD_ALIGN_PARAGRAPH.RIGHT, size=12, italic=True)

    chapter_break(doc, cfg)
    chapter_heading(doc, cfg, t["ack"])
    doc.add_paragraph(FILLER[lang])

    glossary_page(doc, cfg)

    # Document language first, translation second. Do not reorder.
    summary_page(doc, cfg, t["abstract"], lang)
    summary_page(doc, cfg, t["abstract_other"], OTHER_LANG[lang])

    for heading, instr in (
        (t["toc"], r' TOC \o "1-3" \h \z \u '),
        (t["lof"], r' TOC \h \z \c "Figura" ' if lang == "es"
                   else r' TOC \h \z \c "Figure" '),
        (t["lot"], r' TOC \h \z \c "Tabla" ' if lang == "es"
                   else r' TOC \h \z \c "Table" '),
    ):
        chapter_break(doc, cfg)
        chapter_heading(doc, cfg, heading)
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        note = ("[Haga clic derecho aquí y elija «Actualizar campos» para "
                "generar este índice.]" if lang == "es"
                else "[Right-click here and choose “Update field” to build "
                     "this table.]")
        add_field(p, instr, note)


def body_section(doc, cfg):
    lang = cfg["lang"]
    body = BODY_ES if lang == "es" else BODY_EN
    filler = FILLER[lang]

    for i, (chap, subs) in enumerate(body, start=1):
        if i > 1:
            chapter_break(doc, cfg, label=cfg["str"]["chapter"])
        chapter_heading(doc, cfg, chap, number=i)
        doc.add_paragraph(filler)
        sec = subsec = 0
        for name, level in subs:
            if level == 2:
                sec += 1
                subsec = 0
                doc.add_paragraph(f"{i}.{sec}  {name}", style="Heading 2")
            else:
                subsec += 1
                doc.add_paragraph(f"{i}.{sec}.{subsec}  {name}",
                                  style="Heading 3")
            doc.add_paragraph(filler)

    chapter_break(doc, cfg)
    chapter_heading(doc, cfg, cfg["str"]["biblio"])
    for n in (1, 2):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(6)
        p.add_run(f"[{n}]  [Autor], “[Título]”, [Revista], vol. X, "
                  f"no. Y, pp. Z, [año]." if lang == "es"
                  else f"[{n}]  [Author], “[Title],” [Journal], vol. X, "
                       f"no. Y, pp. Z, [year].")

    # --- appendices: \appendix renumbers chapters as letters ----------
    appendices = APPENDIX_ES if lang == "es" else APPENDIX_EN
    for idx, (title, sections) in enumerate(appendices):
        letter = chr(ord("A") + idx)
        chapter_break(doc, cfg, label=cfg["str"]["appendix"])
        chapter_heading(doc, cfg, title, number=letter)
        doc.add_paragraph(filler)
        for j, name in enumerate(sections, start=1):
            doc.add_paragraph(f"{letter}.{j}  {name}", style="Heading 2")
            doc.add_paragraph(filler)


def add_headers(doc, section, cfg, numbering=True, first_page_number=True,
                label=None):
    """Chapter title in the outer header, page number centred in the footer.

    STYLEREF "Heading 1" is the Word equivalent of \\leftmark. Like the
    class's \\@chapapp trick it picks up appendix titles too, since those
    are Heading 1 as well.

    A chapter's OPENING page must not get either. book issues
    \\thispagestyle{plain} there, and section 11 defines plain with
    \\headrulewidth 0pt -- so the page keeps its number but has no running
    head and no rule. Word has no per-page page style; the nearest thing is
    "different first page", which is why every chapter gets a section of
    its own (see chapter_break).

    first_page_number=False additionally drops the number, for the
    dedication page, which is \\thispagestyle{empty} rather than plain.
    """
    section.different_first_page_header_footer = True

    # One running head, aligned right, on every page. The class writes
    # \fancyhead[R] since it went oneside (section 11); there is no even
    # page to give a left-aligned variant to.
    for hdr in (section.header,):
        hdr.is_linked_to_previous = False
        p = hdr.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = Pt(LEAD_SMALL)
        # \chaptermark prefixes \@chapapp, so the running head reads
        # "Capitulo 2  Titulo" and turns into "Apendice A  Titulo" by
        # itself once \appendix has been declared. Word has no equivalent,
        # so the word is a literal run and the caller says which -- which
        # only works because each chapter already owns a section.
        if label:
            set_run_font(p.add_run(f"{label} "), FONT, size=SZ_SMALL)
        add_field(p, r' STYLEREF "Heading 1" \* MERGEFORMAT ', "",
                  size=SZ_SMALL)                   # \small in \fancyhead
        add_bottom_border(p, RULE_PT)

    # The opening page's header: empty, and with NO bottom border. This is
    # the whole point of the per-chapter section.
    fph = section.first_page_header
    fph.is_linked_to_previous = False
    for p in fph.paragraphs:
        for r in list(p.runs):
            r._element.getparent().remove(r._element)

    for ftr in (section.footer,):
        ftr.is_linked_to_previous = False
        p = ftr.paragraphs[0]
        p.alignment = CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = Pt(LEAD_SMALL)
        if numbering:
            add_field(p, " PAGE ", "1", size=SZ_SMALL)   # \small in \fancyfoot

    # plain keeps the page number on the opening page; empty does not.
    fpf = section.first_page_footer
    fpf.is_linked_to_previous = False
    p = fpf.paragraphs[0]
    p.alignment = CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = Pt(LEAD_SMALL)
    if numbering and first_page_number:
        add_field(p, " PAGE ", "1", size=SZ_SMALL)


def clear_headers(section):
    for part in (section.header, section.first_page_header,
                 section.footer, section.first_page_footer):
        part.is_linked_to_previous = False
        for p in part.paragraphs:
            for r in list(p.runs):
                r._element.getparent().remove(r._element)


def continue_page_numbering(section):
    """Let a new section carry on numbering instead of restarting.

    A section added with add_section inherits the previous sectPr wholesale,
    page numbering included -- and the body's carries w:start="1", so every
    chapter would restart the count at 1. The format is kept, only the
    start is dropped.
    """
    pg = section._sectPr.find(qn("w:pgNumType"))
    if pg is not None and pg.get(qn("w:start")) is not None:
        del pg.attrib[qn("w:start")]


def chapter_break(doc, cfg, numbering=True, label=None):
    """Open a chapter on a fresh page, in a section of its own.

    A plain page break cannot work here: the running head belongs to the
    section, so with one section per part the previous chapter's title (and
    its rule) sits above the new chapter's own heading. One section per
    chapter is what lets "different first page" suppress it.
    """
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(section)
    continue_page_numbering(section)
    clear_headers(section)
    add_headers(doc, section, cfg, numbering=numbering, label=label)
    return section


# ---------------------------------------------------------------------
def bundle_fonts():
    """Ship Latin Modern Roman next to the .docx.

    The class typesets in lmodern, which Office does not have, so the
    fonts travel with the templates and the student installs them. They
    are copied from the local TeX Live tree; if that is missing, say so
    and point at upstream rather than silently producing .docx that fall
    back to whatever Word picks.
    """
    dest = os.path.join(ROOT, "docx", "fonts")
    os.makedirs(dest, exist_ok=True)
    missing = []
    for name in FONT_FILES:
        src = os.path.join(FONT_SRC, name)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(dest, name))
        elif not os.path.exists(os.path.join(dest, name)):
            missing.append(name)
    if missing:
        print(f"  ! Latin Modern not found in {FONT_SRC} and not already "
              f"bundled: {', '.join(missing)}")
        print(f"  ! Install TeX Live's lmodern package, or download from "
              f"{FONT_URL}")
        print(f"  ! The .docx will still build but will render in a "
              f"substitute face.")
    return not missing


def build(degree):
    lang = "en" if degree == "doctorado" else "es"
    t = ES if lang == "es" else EN

    if degree == "pregrado":
        degree_line = "  |  ".join(CARRERAS)
        preamble = t["preamble_bach"]
        advisor_label = t["advisor_bach"]
    elif degree == "magister":
        degree_line = t["master"]
        preamble = t["preamble_post"]
        advisor_label = t["advisor_post"]
    else:
        degree_line = t["phd"]
        preamble = t["preamble_post"]
        advisor_label = t["advisor_post"]

    cfg = {
        "degree": degree, "lang": lang, "str": t,
        "degree_line": degree_line,
        "preamble": preamble,
        # Only the Spanish postgrado preamble overruns -- that is magister
        # alone, since pregrado's line is far shorter and doctorado is
        # English. See PREAMBLE_TRACKING.
        "preamble_tracking": (PREAMBLE_TRACKING
                              if lang == "es" and degree != "pregrado"
                              else None),
        "advisor_label": advisor_label,
        "title": "[Título de la Tesis]" if lang == "es" else "[Thesis Title]",
        "author": "[Nombre del Autor]" if lang == "es" else "[Author Name]",
        "ph_name": "[Nombre]" if lang == "es" else "[Name]",
        # The three fields of \\advisor / \\addexaminator, §13-14. The
        # SHORT one goes on the title page (one line per person), the
        # FULL one on the approval page (a block per person). There is
        # no role placeholder any more: the old "[Rol / Filiación]"
        # mixed a standing inside the committee with an institution,
        # and only the advisor carries a role line now.
        "ph_short": "[Sigla]" if lang == "es" else "[Abbrev.]",
        "ph_member": ("[Nombre] — [Sigla]" if lang == "es"
                      else "[Name] — [Abbrev.]"),
        # Two lines, mirroring the \\\\ a student writes in the .cls.
        "ph_affil": (["[Escuela o Departamento]", "[Universidad]"]
                     if lang == "es"
                     else ["[School or Department]", "[University]"]),
    }

    doc = Document()
    configure_settings(doc)
    harden_defaults(doc, LANG_CODE[lang])
    define_styles(doc)

    # --- section 1: title (+ approval) page, own margins, unnumbered --
    s1 = doc.sections[0]
    configure_section(s1, margin=TITLE_MARGIN)
    clear_headers(s1)
    title_page(doc, cfg)
    if degree != "pregrado":
        approval_page(doc, cfg)

    # --- section 2: front matter, roman numerals ----------------------
    # NEW_PAGE, not ODD_PAGE: an odd-page break is Word's \cleardoublepage
    # and inserts a blank to reach the parity. openany (section 2 of the
    # .cls) stopped doing that, and the known duplex defect -- mirrored
    # margins following the printed number past the numbering restart --
    # went with it, since nothing is mirrored any more.
    s2 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(s2)
    clear_headers(s2)
    # This section's first page is the dedication, which the class gives
    # \thispagestyle{empty} -- no head, no rule and no number either.
    add_headers(doc, s2, cfg, first_page_number=False)
    set_page_numbering(s2, fmt="lowerRoman", start=1)
    front_section(doc, cfg)

    # --- section 3: body, arabic numerals -----------------------------
    s3 = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(s3)
    clear_headers(s3)
    # This section holds chapter 1; later chapters open their own.
    add_headers(doc, s3, cfg, label=cfg["str"]["chapter"])
    set_page_numbering(s3, fmt="decimal", start=1)
    body_section(doc, cfg)

    out_dir = os.path.join(ROOT, "docx")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"{degree}.docx")
    # Document properties, which Word shows under File > Information. Left
    # alone they read "python-docx" / "generated by python-docx", which is
    # the library's default and says nothing useful to a student looking at
    # the properties of their own thesis.
    props = doc.core_properties
    props.title = DOC_TITLE[degree]
    props.author = t["school"]
    props.subject = f'{t["university"]} - {t["school"]}'
    props.category = "Plantilla de tesis" if lang == "es" else "Thesis template"
    props.comments = ("Plantilla generada con tools/build_docx.py"
                      if lang == "es" else
                      "Template generated with tools/build_docx.py")

    doc.save(path)
    return path


def copy_readme():
    """Refresh docx/README.md from its master in tools/.

    It used to be a hand-made copy, with the standing instruction to
    update the master and re-copy — which is exactly the kind of step
    that gets skipped. Doing it here means the two cannot drift.

    The copy is README.md, not the LEEME.md it was called until the
    folder was laid out as a repository: GitHub renders a README.md in
    every directory, so the Word instructions show up by themselves on
    the docx/ page. The MASTER keeps its own name, README_docx.md, so it
    cannot be confused with the repository's own README.md.
    """
    src = os.path.join(ROOT, "tools", "README_docx.md")
    dst = os.path.join(ROOT, "docx", "README.md")
    shutil.copy2(src, dst)
    return dst


if __name__ == "__main__":
    ok = bundle_fonts()
    print(f"fonts: {'bundled' if ok else 'INCOMPLETE'} "
          "-> docx/fonts/")
    for degree in ("pregrado", "magister", "doctorado"):
        print("wrote", os.path.relpath(build(degree), ROOT))
    print("wrote", os.path.relpath(copy_readme(), ROOT))
