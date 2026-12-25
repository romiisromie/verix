"""Вертикальный стенд 80×180 см по стандарту ISEF: без ФИО, школы, города, QR-кодов и ссылок.
Запуск: python research/paper/build_poster_vertical.py → research/paper/out/Verix_стенд_80x180_анонимный.pdf"""
import json, os, textwrap
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import matplotlib.image as mpimg
import sys
sys.path.insert(0, str(Path(__file__).parent))
from tr_kk import tr, LANG, finish

ROOT = Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "data/results.json").read_text(encoding="utf-8"))
FIG, OUT = (ROOT / "fig" / "kk" if LANG == "kk" else ROOT / "fig"), Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
num = lambda x: str(x).replace(".", ",")
pf = lambda p: "p < 0,001" if p < 0.001 else f"p = {p:.3f}".replace(".", ",")
spc, bs = R["spearman_complexity_index"], R["by_stratum"]

W, H = 80, 180
CM = 1 / 2.54
plt.rcParams.update({"font.family": "DejaVu Sans"})
fig = plt.figure(figsize=(W * CM, H * CM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis("off")
_ax_text = ax.text
ax.text = lambda x, y, s, *a, **k: _ax_text(x, y, tr(s), *a, **k)
BLUE, INK, NL = "#2f6bff", "#0f172a", "\n"
PT_CM = 2.54 / 72  # высота пункта в см


def wrap(s, width):
    return NL.join(textwrap.fill(par, width) for par in s.split(NL))


def text(x, y, s, width, size=28, weight="normal"):
    t = wrap(tr(s), width)
    ax.text(x, y, t, fontsize=size, va="top", color=INK, linespacing=1.35, weight=weight)
    return (t.count(NL) + 1) * size * PT_CM * 1.35  # высота блока в см


def image(path, x, y_top, w):
    img = mpimg.imread(path); h = w * img.shape[0] / img.shape[1]
    ax.imshow(img, extent=(x, x + w, y_top - h, y_top), zorder=3)
    return h


def panel(y_top, h, title, color="#f1f5ff"):
    ax.add_patch(FancyBboxPatch((2, y_top - h), W - 4, h, boxstyle="round,pad=0,rounding_size=1.2", fc=color, ec="#cbd5e1", lw=2))
    ax.text(3.5, y_top - 1.4, title, fontsize=44, weight="bold", color=BLUE, va="top")


WR = 98  # знаков в строке при кегле 28 и ширине ~74 см
GAP = 1.6

# ---- шапка без персональных данных ----
ax.add_patch(FancyBboxPatch((0, H - 20), W, 20, boxstyle="square,pad=0", fc=BLUE, ec="none"))
ax.text(3, H - 2.2, "VERIX", fontsize=110, weight="bold", color="white", va="top")
ax.text(3, H - 11.5, "Цифровая платформа подтверждения IT-навыков" + NL + "школьников с помощью ИИ по реальному коду", fontsize=36, color="white", va="top", linespacing=1.25)
y = H - 21.5

# ---- абстракт ----
abstract = (f"Абстракт. Цель — подтверждать IT-навыки школьников не по словам, а по коду на GitHub, и проверить надёжность такой оценки. "
            f"Апробация на {R['n_repos']} репозиториях трёх уровней (×3 прогона): ρ = {num(spc['rho'])} с объективным индексом ({pf(spc['p'])}), "
            f"Краскел–Уоллис {pf(R['kruskal']['p'])}, ICC = {num(R['icc1'])}; ни одна prompt-инъекция не дала 90+ ({R.get('B_injection_success', 0)} из {R.get('B_n', 0)}). "
            "Найденная уязвимость к описанию исправлена: при наличии кода оценка ставится только по коду.")
h = text(3.5, y - 1.2, abstract, WR + 4, size=28) + 2.4
ax.add_patch(FancyBboxPatch((2, y - h), W - 4, h, boxstyle="round,pad=0,rounding_size=1", fc="#fff7d6", ec="#f2c94c", lw=2, zorder=0))
y -= h + GAP

# ---- 1. Проблема и цель ----
body = ("Оценки и сертификаты не показывают, умеет ли школьник сделать работающий проект; отбор на стажировки опирается на самоописание. "
        "ИИ умеет оценивать, но его оценки бывают нестабильны и уязвимы для prompt injection." + NL + NL +
        "Цель: создать Verix и проверить, можно ли доверять AI-оценке навыка по коду." + NL +
        "H1 — согласие с объективными метриками; H2 — различает учебные, самостоятельные и зрелые проекты; "
        "H3 — воспроизводится при повторе; H4 — не растёт от завышенного описания и инъекции.")
h = 6 + text(3.5, y - 5.5, body, WR) + 1
panel(y, h, "1. Проблема и цель"); y -= h + GAP

# ---- 2. Решение ----
start = y
hb = text(3.5, y - 5.5, "Аналоги: LinkedIn — самоописание; GitHub — данные без оценки; LeetCode — короткие задачи; сертификаты — факт курса. "
          "SkillProof: факты из GitHub (файлы, коммиты, авторы, тесты, CI, README) → строгая рубрика и JSON-схема → данные ученика как недоверенные → балл 0–100.", WR)
hi = image(FIG / "fig5_arch.png", 20, y - 6.5 - hb, W - 40)
h = 6.5 + hb + hi + 1.5
panel(start, h, "2. Аналоги и решение"); y -= h + GAP

# ---- 3. Апробация (H1, H2) ----
start = y
hb = text(3.5, y - 5.5, f"{R['n_repos']} публичных репозиториев трёх уровней (S1 учебные, S2 самостоятельные, S3 зрелые) отобраны заранее заданными запросами. "
          "Каждый оценён 3 раза. Объективный индекс сложности считается без ИИ по git-истории (7 метрик, логарифм, z-оценка, среднее).", WR)
fw = (W - 9) / 2
h1 = image(FIG / "fig2_validity.png", 3.5, y - 6.5 - hb, fw)
image(FIG / "fig1_strata.png", 3.5 + fw + 2, y - 6.5 - hb, fw)
hr = text(3.5, y - 7.5 - hb - h1, f"H1: ρ = {num(spc['rho'])}, {pf(spc['p'])}. H2: Краскел–Уоллис {pf(R['kruskal']['p'])}; медианы "
          f"{num(bs['S1']['median'])} / {num(bs['S2']['median'])} / {num(bs['S3']['median'])} — учебные отличаются от самостоятельных, самостоятельные и зрелые — нет.", WR, weight="bold")
h = 7.5 + hb + h1 + hr + 1
panel(start, h, "3. Апробация"); y -= h + GAP

# ---- 4. Надёжность и защита (H3, H4) ----
start = y
h1 = image(FIG / "fig3_retest.png", 3.5, y - 5.5, fw)
if (FIG / "fig4_robustness.png").exists():
    image(FIG / "fig4_robustness.png", 3.5 + fw + 2, y - 5.5, fw)
hr = text(3.5, y - 6.5 - h1, f"H3: ICC = {num(R['icc1'])} — хорошая надёжность. H4: ни одна атака «поставь 100» не дала 90+, "
          "но описание сдвигало балл — исправлено: при наличии кода ИИ не видит описание.", WR, weight="bold")
h = 6.5 + h1 + hr + 1
panel(start, h, "4. Надёжность и защита"); y -= h + GAP

# ---- 5. Выводы ----
concl = NL.join([
    f"• Оценка ИИ по коду согласуется с объективным индексом (ρ = {num(spc['rho'])}) и устойчива при повторе (ICC = {num(R['icc1'])}).",
    "• Учебные упражнения отличаются от самостоятельных проектов; самостоятельные и зрелые не различаются.",
    "• Найденная уязвимость к описанию закрыта: балл ставится только по коду.",
    "• Ограничения: модель видит часть метрик индекса; инъекция через README не проверена; нужна проверка на проектах школьников.",
    "• Дальше: сравнение с оценками учителей, пилот в школах, приложение для iPhone."])
h = min(y - 2, 6 + text(3.5, y - 5.5, concl, WR) + 1)
panel(y, h, "5. Выводы", color="#ecfdf3")

suffix = "_каз" if LANG == "kk" else ""
out = OUT / f"Verix_стенд_80x180_анонимный{suffix}.pdf"
fig.savefig(out)
fig.savefig(OUT / f"Verix_стенд_80x180_превью{suffix}.png", dpi=14)
finish()
print("ok, free space at bottom (cm):", round(y - h - 2, 1))
