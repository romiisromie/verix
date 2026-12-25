"""Печатные анкеты (опрос потребности + SUS-тест) и таблица, которая сама считает результаты.
Запуск: python research/paper/build_survey.py → out/Verix_анкеты.docx, out/Verix_ответы.xlsx (нужен openpyxl)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from docx_helpers import new_document, para, heading, bullets, table
from survey_items import NEED, SUS, TASKS
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
N = 60  # строк под ответы

doc = new_document()
heading(doc, "АНКЕТА 1. Подтверждение IT-навыков", 1)
para(doc, "Анкета анонимная: имя и фамилию писать не нужно. Участие добровольное.   № ______", indent=False, space_after=8)
for i, q in enumerate(NEED, 1):
    para(doc, f"{i}. {q}", indent=False, align="left", space_after=3)
    para(doc, "Ответ: " + "_" * 58, indent=False, align="left", space_after=10)
heading(doc, "АНКЕТА 2. Удобство Verix (SUS)", 1, page_break=True)
para(doc, "Анкета анонимная.   № ______        Сайт: verix-khaki.vercel.app", indent=False, space_after=6)
para(doc, "Сначала выполните три задания без подсказок и отметьте, получилось ли:", indent=False)
for i, t in enumerate(TASKS, 1):
    para(doc, f"{i}) {t}   да / нет", indent=False, align="left")
para(doc)
para(doc, "Теперь отметьте одну цифру в каждой строке: 1 — совершенно не согласен, 5 — полностью согласен.", indent=False, space_after=4)
table(doc, ["№", "Утверждение", "1", "2", "3", "4", "5"], [[i, q, "☐", "☐", "☐", "☐", "☐"] for i, q in enumerate(SUS, 1)],
      widths=[1, 11.5, 1, 1, 1, 1, 1], size=12)
doc.save(OUT / "Verix_анкеты.docx")

wb = Workbook()
HEAD = PatternFill("solid", fgColor="E8EEF9"); wrap = Alignment(wrap_text=True, vertical="top")
def sheet(ws, header, widths):
    ws.append(header)
    for c, w in zip(ws[1], widths):
        c.font, c.fill, c.alignment = Font(bold=True), HEAD, wrap
        ws.column_dimensions[c.column_letter].width = w
    ws.row_dimensions[1].height = 110
    ws.freeze_panes = "B2"
def choices(ws, rng, items):
    dv = DataValidation(type="list", formula1='"' + ",".join(items) + '"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(rng)
last = N + 1

s = wb.active; s.title = "SUS"
sheet(s, ["№"] + [f"Задание {i}: {t}" for i, t in enumerate(TASKS, 1)] + [f"{i}. {q}" for i, q in enumerate(SUS, 1)] + ["Балл SUS"], [5] + [16] * 3 + [15] * 10 + [10])
for r in range(2, last + 1):
    s.cell(r, 1, r - 1)
    odd = "+".join(f"({c}{r}-1)" for c in "EGIKM"); even = "+".join(f"(5-{c}{r})" for c in "FHJLN")
    s.cell(r, 15, f'=IF(COUNT(E{r}:N{r})=10,({odd}+{even})*2.5,"")')
choices(s, f"B2:D{last}", ["да", "нет"]); choices(s, f"E2:N{last}", list("12345"))

n = wb.create_sheet("Опрос")
sheet(n, ["№"] + [f"{i}. {q}" for i, q in enumerate(NEED, 1)], [5, 10, 16, 16, 34, 18, 18, 18, 45])
for r in range(2, last + 1):
    n.cell(r, 1, r - 1)
choices(n, f"B2:B{last}", ["8", "9", "10", "11"]); choices(n, f"C2:C{last}", ["да", "нет"])
choices(n, f"D2:D{last}", ["да", "нет", "не знаю"]); choices(n, f"F2:F{last}", list("12345"))
choices(n, f"G2:G{last}", ["да", "частично", "нет"]); choices(n, f"H2:H{last}", ["да", "нет", "не знаю"])

t = wb.create_sheet("Итоги", 0)
t.column_dimensions["A"].width, t.column_dimensions["B"].width = 62, 16
S, Q = f"SUS!O2:O{last}", lambda c: f"Опрос!{c}2:{c}{last}"
pct = lambda c, v: f'=IF(COUNTA({Q(c)})=0,"",COUNTIF({Q(c)},"{v}")/COUNTA({Q(c)}))'
rows = [("SUS-ТЕСТ", None), ("Участников с полной анкетой", f"=COUNT({S})"),
        ("Средний балл SUS (выше 68 — лучше среднего)", f'=IF(COUNT({S})=0,"",AVERAGE({S}))'),
        ("Стандартное отклонение", f'=IF(COUNT({S})<2,"",STDEV({S}))'),
        ("Минимум", f'=IF(COUNT({S})=0,"",MIN({S}))'), ("Максимум", f'=IF(COUNT({S})=0,"",MAX({S}))')]
for i, c in enumerate("BCD", 1):
    rng = f"SUS!{c}2:{c}{last}"
    rows.append((f"Справились с заданием {i}", f'=IF(COUNTA({rng})=0,"",COUNTIF({rng},"да")/COUNTA({rng}))'))
rows += [("ОПРОС О ПОТРЕБНОСТИ", None), ("Ответов", f"=COUNTA({Q('C')})"),
         ("Делали свои IT-проекты", pct("C", "да")), ("Есть аккаунт GitHub", pct("D", "да")),
         ("Не могут доказать навыки («никак»)", pct("E", "*никак*")),
         ("Полезность оценки по коду, среднее из 5", f'=IF(COUNT({Q("F")})=0,"",AVERAGE({Q("F")}))'),
         ("Знают, где искать стажировки и гранты", pct("G", "да")), ("Хотят подборку возможностей", pct("H", "да"))]
for a, b in rows:
    t.append([a, b])
    if b is None: t.cell(t.max_row, 1).font = Font(bold=True)
    elif "COUNTIF" in b: t.cell(t.max_row, 2).number_format = "0%"
    elif "AVERAGE" in b or "STDEV" in b: t.cell(t.max_row, 2).number_format = "0.0"
wb.save(OUT / "Verix_ответы.xlsx")
print("ok")
