"""Business Canvas для Verix (англ.) + вопросы бизнес-ментору (рус.).
Запуск: python research/business/build_canvas.py  → файлы в research/business/out/ (папка не в git)."""
from pathlib import Path
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)
INK = RGBColor(0x1B, 0x1A, 0x3A)
ACCENT = RGBColor(0x3B, 0x5B, 0xFD)


def base(doc, size=10.5):
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    st.font.size = Pt(size)
    st.paragraph_format.space_after = Pt(4)
    for s in doc.sections:
        s.left_margin = s.right_margin = Cm(1.8)
        s.top_margin = s.bottom_margin = Cm(1.6)


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def p(doc_or_cell, text="", bold=False, size=None, color=None, italic=False, align=None, after=None):
    # в пустой ячейке таблицы пишем в её первый абзац, без лишней пустой строки
    first = getattr(doc_or_cell, "paragraphs", None)
    if hasattr(doc_or_cell, "vertical_alignment") and first and not first[-1].text and len(first) == 1 and not first[0].runs:
        para = first[0]
    else:
        para = doc_or_cell.add_paragraph()
    # **жирный** внутри текста
    parts = text.split("**")
    for i, part in enumerate(parts):
        if not part:
            continue
        r = para.add_run(part)
        r.bold = bold or i % 2 == 1
        r.italic = italic
        if size: r.font.size = Pt(size)
        if color is not None: r.font.color.rgb = color
    if align: para.alignment = align
    if after is not None: para.paragraph_format.space_after = Pt(after)
    return para


def bullets(doc_or_cell, items, size=None):
    for it in items:
        para = p(doc_or_cell, "• " + it, size=size, after=2)
        para.paragraph_format.left_indent = Cm(0.3)
        para.paragraph_format.first_line_indent = Cm(-0.3)


def h(doc, text, level=1):
    para = p(doc, text, bold=True, size=15 if level == 1 else 12, color=INK if level == 1 else ACCENT, after=4)
    para.paragraph_format.space_before = Pt(10 if level == 1 else 6)
    para.paragraph_format.keep_with_next = True
    return para


def table(doc, header, rows, widths, size=9.5, head_fill="FFD23F"):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, txt in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ""
        p(c, txt, bold=True, size=size, after=0); shade(c, head_fill)
    for row in rows:
        cells = t.add_row().cells
        for i, txt in enumerate(row):
            cells[i].text = ""
            p(cells[i], str(txt), size=size, after=0)
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    for c in t.rows[0].cells:
        c.paragraphs[0].paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ════════════════════════ BUSINESS CANVAS (EN) ════════════════════════
doc = Document(); base(doc)
p(doc, "Verix — Business Canvas", bold=True, size=22, color=INK, after=0)
p(doc, "Digital reputation for school students in IT · verix-khaki.vercel.app · iOS app (in review preparation)", size=10, color=ACCENT, after=2)
p(doc, "Team: Ramina Ibraimova, Rakhat Berdikul (grade 11, Almaty, Kazakhstan)", size=10, after=8)

# ── 1. Problem / solution / value ──
h(doc, "1. Problem, solution and value proposition")
p(doc, "**Problem.** School students in Kazakhstan increasingly build real IT projects, but have no trusted way to prove their skills. "
       "Grades and course certificates do not show whether a student can ship a working product, and selection for internships, grants and "
       "competitions relies on self-descriptions that cannot be checked. Students from smaller cities also struggle to find real opportunities "
       "and a clear learning path.")
p(doc, "**Solution.** Verix is a web and iOS platform where a student links their own public GitHub repository and an AI (SkillProof) scores "
       "the real code: structure, commits, tests and CI — not the student’s description. Verified skills form a reputation score and an honest "
       "ranking; TalentMatch suggests real programs (with official links), EduPath builds a personal roadmap with free courses, and a teacher "
       "dashboard lets a teacher follow a class.")
p(doc, "**Value proposition.**")
bullets(doc, [
    "**Students:** proof of skills that cannot be faked, a portfolio and a path to real opportunities — free, in Kazakh, Russian and English.",
    "**Teachers and schools:** see every student’s verified progress in one place and spend less time checking projects.",
    "**Organizers of programs (hackathons, internships, olympiads):** reach motivated students with verified skills.",
])
p(doc, "**Evidence it works.** In an open experiment on 30 public repositories, the AI complexity score agreed with an objective "
       "git-history index (Spearman ρ = 0.61, p < 0.001) and was stable on re-runs (ICC = 0.85). We found that a confident description "
       "could shift scores and closed it: when code is linked, the description is no longer sent to the model.")

h(doc, "How we integrated feedback", 2)
table(doc, ["Who gave feedback", "What they advised", "What we changed"], [
    ["Our own testing on the live site (team, November 2026)", "Demo data looked fake; a typed command could raise the score; the ranking must show only real people.",
     "Removed all demo data; code-only scoring with prompt-injection protection; server-side ranking only from own repositories."],
    ["Our reliability experiment (30 repositories)", "A confident description shifted AI scores upward.",
     "When code is linked, the description is no longer sent to the model."],
    ["Business professional / entrepreneur", "[to be completed after the mentor interview — see question list]", "[changes we make after the interview]"],
], [4.2, 6.4, 6.4])

# ── 2. Market research ──
h(doc, "2. Market research")
h(doc, "Target market", 2)
table(doc, ["Level", "Size", "How we got it"], [
    ["All school students in Kazakhstan (2025–26)", "> 3.9 million", "Ministry of Education, academic year results"],
    ["General education schools", "8,048", "Bureau of National Statistics (stat.gov.kz)"],
    ["Grade 11 graduates per year (2026)", "> 215,000", "Ministry of Education via Kazinform"],
    ["Students in grades 8–11 (our segment)", "≈ 0.85–0.9 million", "Estimate: 4 grades × ~215–225 thousand students"],
    ["Serviceable market: grades 8–11 interested in IT", "to be measured", "Our survey of grades 8–11 (in progress); we will not assume a share before we have data"],
    ["Year-1 target (pilot)", "10 schools, ≈ 1,000 students", "Our school (RFMSh Almaty branch) + schools of teachers we know + Almaty IT clubs"],
], [6.2, 3.6, 7.2])
p(doc, "**Primary customer (who uses):** a student in grades 8–11 who codes or wants to start. "
       "**Paying customer (who pays):** a school (licence for teachers’ dashboard), a program organizer (promoted listing), "
       "and, optionally, a student or parent (premium).")

h(doc, "Competitors and alternatives", 2)
table(doc, ["Alternative", "What it does well", "Why it is not enough for a school student"], [
    ["LinkedIn", "Professional profile, recruiters", "Self-description only, minimum age 16, mostly adults; no skill verification"],
    ["GitHub profile", "Shows real code", "No understandable score or level; recruiters must read code themselves; no opportunities or roadmap"],
    ["LeetCode / Codeforces", "Objective rating for algorithms", "Measures short puzzles, not building a real project; no portfolio of products"],
    ["Course certificates (Coursera, Stepik)", "Structured learning", "Prove course completion, not the ability to build something on your own"],
    ["School grades and olympiad diplomas", "Trusted by schools", "Do not show practical project skills; few students win olympiads"],
], [4.2, 5.0, 7.8])

h(doc, "Complementary solutions (partners, not rivals)", 2)
bullets(doc, [
    "**Free learning platforms** (CS50, Stepik, Kaggle Learn, MDN) — Verix links to them inside every roadmap task.",
    "**GitHub** — the source of truth for code; Verix adds a score and a path on top of it.",
    "**Program organizers** (science project competitions, hackathons, CTF, Kaggle, Astana Hub programs) — TalentMatch sends them motivated students.",
    "**Schools’ existing tools** (electronic diary, school Telegram channels) — channels to reach students, not things we replace.",
])

h(doc, "Reaching and serving users within existing community systems", 2)
table(doc, ["Community system", "Strategy", "Status"], [
    ["Informatics teachers", "Free teacher dashboard in the pilot: a class code lets a teacher follow students’ verified projects", "Built and live"],
    ["School science-project season", "Verix as a tool to verify and present IT projects for school and city stages", "Our own project is the first case"],
    ["Specialized schools (RFMSh, NIS) and IT clubs", "Pilot through our school and clubs in Almaty; one workshop per school", "Planned"],
    ["Olympiad and hackathon organizers", "Free listing in TalentMatch now; promoted listing later", "11 real programs listed"],
    ["Student social channels (Telegram, Instagram)", "Share a verified-skill card; ranking motivates friends to join", "Share feature built"],
    ["Language and region", "Kazakh, Russian and English; all 20 regional centers in onboarding", "Built"],
], [4.4, 8.6, 4.0])

# ── 3. Financial plan ──
h(doc, "3. Financial plan")
p(doc, "Verix is built so that running costs stay very low: one AI check costs about 4,500 tokens. At current Groq prices for gpt-oss-120b "
       "($0.15 per 1M input and $0.60 per 1M output tokens) this is about **$0.001 per check** — 1,000 checks ≈ $1.")
h(doc, "Cost structure (per year)", 2)
table(doc, ["Cost item", "Today (pilot)", "When we charge money", "Source / note"], [
    ["Hosting (Vercel)", "$0 (Hobby)", "$240 (Pro, $20/month)", "Hobby is non-commercial only, so Pro is required once we sell"],
    ["Database (Upstash Redis)", "$0 (500K commands/month free)", "≈ $25–75", "$0.20 per 100K commands above the free tier"],
    ["AI scoring and translation (Groq)", "$0 (free tier)", "≈ $10–30 for 10–30K checks", "$0.15 / $0.60 per 1M tokens"],
    ["Apple Developer Program", "$99", "$99", "Required for the App Store"],
    ["iOS builds (Codemagic)", "$0 (500 free minutes/month)", "$0–20", "$0.095 per minute above the free tier"],
    ["Domain (e.g. verix.kz)", "—", "≈ $15", "Estimate"],
    ["Workshops for schools, printed materials", "$0 (team volunteers)", "≈ $1,000", "Assumption"],
    ["Total", "≈ $100", "≈ $1,400–1,500", ""],
], [4.2, 3.6, 3.8, 5.4])

h(doc, "Revenue streams", 2)
table(doc, ["Stream", "Who pays", "Price (hypothesis to validate)", "Why they pay"], [
    ["School licence", "Specialized and private schools first", "150,000 ₸ per school per year", "Teacher dashboard, class reports, workshop for teachers"],
    ["Promoted opportunity", "Organizers of programs, IT companies", "50,000 ₸ per listing", "Reach students with verified skills"],
    ["Premium for students", "Student or parent (optional)", "990 ₸ per month", "Deeper AI review, CV export, extra checks"],
    ["Grants and partners", "Innovation and education programs", "Varies", "Social impact: equal access to opportunities"],
], [3.6, 4.0, 4.2, 5.2])
p(doc, "Core features stay **free for students**: proving skills must not depend on money.", italic=True)

h(doc, "Three-year forecast (conservative)", 2)
table(doc, ["", "Year 1 — pilot", "Year 2", "Year 3"], [
    ["Schools using Verix", "10 (free)", "30 (20 paying)", "80 (60 paying)"],
    ["Active students", "≈ 1,000", "≈ 5,000", "≈ 15,000"],
    ["School licences", "0 ₸", "3,000,000 ₸", "9,000,000 ₸"],
    ["Promoted listings", "0 ₸", "500,000 ₸ (10)", "1,500,000 ₸ (30)"],
    ["Premium (1% of students, 10 months)", "0 ₸", "≈ 500,000 ₸", "≈ 1,500,000 ₸"],
    ["Revenue", "0 ₸", "≈ 4,000,000 ₸", "≈ 12,000,000 ₸"],
    ["Costs (services + workshops + part-time support)", "≈ 50,000 ₸", "≈ 1,500,000 ₸", "≈ 6,000,000 ₸"],
    ["Result", "≈ −50,000 ₸", "≈ +2,500,000 ₸", "≈ +6,000,000 ₸"],
], [5.6, 3.6, 3.8, 4.0])
p(doc, "Assumptions: $1 ≈ 500 ₸; prices and conversion rates are hypotheses that we will test in the pilot and with the business mentor. "
       "To sell to schools we will register as an individual entrepreneur; public schools buy through state procurement, so we start with "
       "specialized and private schools. Year 3 includes paying a part-time support person.", size=9, italic=True)

h(doc, "Risks and how we reduce them", 2)
bullets(doc, [
    "**Schools do not buy** → start with free pilots, collect results, then sell to specialized and private schools first.",
    "**AI cost or limits grow** → caching, a fallback model and batch processing; cost per check is already ≈ $0.001.",
    "**Trust in AI scores** → open methodology and experiment, code-only scoring, teachers can see the evidence behind each score.",
    "**Privacy of minors** → minimal data, ranking shows only name and score, account deletion, no ads and no data selling.",
], size=10)

h(doc, "Sources", 2)
for s in [
    "Ministry of Education of Kazakhstan — results of the 2025–2026 academic year (gov.kz); Kazinform — number of grade 11 graduates.",
    "Bureau of National Statistics — number of general education schools (stat.gov.kz).",
    "Groq model pricing; Vercel plans (Hobby is non-commercial); Upstash Redis pricing; Codemagic billing docs (checked November 2026).",
    "Verix reliability experiment: github.com/romiisromie/verix/tree/main/research.",
]:
    p(doc, s, size=9, after=1)

doc.save(OUT / "Verix_Business_Canvas.docx")

# ════════════════════════ ВОПРОСЫ МЕНТОРУ (RU) ════════════════════════
m = Document(); base(m, 11)
p(m, "Verix — интервью с бизнес-ментором", bold=True, size=18, color=INK, after=2)
p(m, "Цель: получить отзыв предпринимателя или бизнес-специалиста и показать в Business Canvas, что мы изменили по его советам. 20–30 минут.", after=8)
h(m, "Кого позвать", 2)
bullets(m, [
    "предпринимателя или основателя стартапа (EdTech — идеально);",
    "сотрудника Astana Hub, IT-компании, бизнес-инкубатора;",
    "преподавателя бизнеса или экономики вуза; родителя-предпринимателя тоже подойдёт.",
])
h(m, "Перед встречей", 2)
bullets(m, ["показать Verix на телефоне (2 минуты): SkillProof, рейтинг, кабинет учителя;", "показать таблицу финансов из Business Canvas."])
h(m, "Вопросы", 2)
for i, q in enumerate([
    "Понятно ли с первого взгляда, какую проблему решает Verix и для кого?",
    "Кто, по-вашему, реально заплатит: школа, организаторы программ или родители? Почему?",
    "Реалистична ли цена 150 000 ₸ в год за школу? Сколько бы вы предложили?",
    "Как продавать школам: через директора, учителя информатики, акимат, гос. закупки?",
    "Какие расходы мы не учли?",
    "Что убрать или упростить, чтобы быстрее найти первых платящих клиентов?",
    "Какие риски вы видите (доверие к оценке ИИ, данные несовершеннолетних, конкуренты)?",
    "С кем нам стоит познакомиться (школы, программы, инвесторы, гранты)?",
], 1):
    p(m, f"{i}. {q}", after=3)
h(m, "Записать после встречи (это пойдёт в Canvas)", 2)
table(m, ["Кто (имя, должность, компания)", "Главный совет", "Что мы изменили"], [["", "", ""], ["", "", ""], ["", "", ""]], [5.5, 5.5, 5.5], size=10)
p(m, "Спросите разрешения указать имя и должность в документе. Если человек против — пишите только должность и сферу (например, «основатель EdTech-стартапа»).", italic=True, size=10)
m.save(OUT / "Verix_вопросы_ментору.docx")
print("ok", [f.name for f in OUT.iterdir()])
