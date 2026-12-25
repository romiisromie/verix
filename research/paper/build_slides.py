"""Презентация для защиты (7 минут, 2 автора) в стиле Verix. Запуск: python research/paper/build_slides.py
Личные данные — из research/paper/authors.local.json (не в git). Файл: research/paper/out/Verix_презентация.pptx"""
import json
import os
from pathlib import Path

import qrcode
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[1]
LANG = os.environ.get("VX_LANG", "ru")
FIG = ROOT / "fig" / "kk" if LANG == "kk" else ROOT / "fig"
OUT = Path(__file__).parent / "out"; OUT.mkdir(exist_ok=True)
R = json.loads((ROOT / "data/results.json").read_text(encoding="utf-8"))
A = json.loads((Path(__file__).parent / "authors.local.json").read_text(encoding="utf-8"))
num = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")

INK = RGBColor(0x1B, 0x1A, 0x3A); BG = RGBColor(0xFF, 0xFA, 0xF0); YEL = RGBColor(0xFF, 0xD2, 0x3F)
BLUE = RGBColor(0x3B, 0x5B, 0xFD); PINK = RGBColor(0xFF, 0x4F, 0x9A); GREEN = RGBColor(0xBB, 0xF7, 0xD0); WHITE = RGBColor(255, 255, 255)
FONT = "Segoe UI"

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 16:9
W, H = prs.slide_width, prs.slide_height
CM = 360000


def cm(v): return Emu(int(v * CM))


def slide(title=None, num_label=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    bg = s.background.fill; bg.solid(); bg.fore_color.rgb = BG
    if title:
        tb = s.shapes.add_textbox(cm(1.4), cm(0.8), cm(28), cm(2))
        tf = tb.text_frame; tf.word_wrap = True
        r = tf.paragraphs[0].add_run(); r.text = title
        r.font.size = Pt(32); r.font.bold = True; r.font.name = FONT; r.font.color.rgb = INK
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, cm(1.45), cm(2.65), cm(4), cm(0.28))
        bar.fill.solid(); bar.fill.fore_color.rgb = YEL; bar.line.fill.background()
    if num_label:
        tb = s.shapes.add_textbox(cm(30.2), cm(17.9), cm(3), cm(0.8))
        p = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT
        r = p.add_run(); r.text = num_label; r.font.size = Pt(11); r.font.name = FONT; r.font.color.rgb = RGBColor(0x88, 0x86, 0x99)
    return s


def text(s, x, y, w, h, lines, size=18, color=INK, bold=False, align=None, anchor=None):
    tb = s.shapes.add_textbox(cm(x), cm(y), cm(w), cm(h))
    tf = tb.text_frame; tf.word_wrap = True
    if anchor: tf.vertical_anchor = anchor
    for i, line in enumerate(lines if isinstance(lines, list) else [lines]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if align: p.alignment = align
        p.space_after = Pt(6)
        for j, part in enumerate(line.split("**")):
            if not part: continue
            r = p.add_run(); r.text = part
            r.font.size = Pt(size); r.font.name = FONT; r.font.color.rgb = color; r.font.bold = bold or j % 2 == 1
    return tb


def card(s, x, y, w, h, fill=WHITE, border=INK):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cm(x), cm(y), cm(w), cm(h))
    sh.adjustments[0] = 0.08
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    sh.line.color.rgb = border; sh.line.width = Pt(2.25)
    sh.shadow.inherit = False
    return sh


def pic(s, path, x, y, w=None, h=None):
    return s.shapes.add_picture(str(path), cm(x), cm(y), cm(w) if w else None, cm(h) if h else None)


def stat(s, x, y, w, big, small, fill=YEL):
    card(s, x, y, w, 4.4, fill)
    text(s, x, y + 0.3, w, 1.6, big, size=30, bold=True, align=PP_ALIGN.CENTER)
    text(s, x + 0.2, y + 1.9, w - 0.4, 2.4, small, size=12, align=PP_ALIGN.CENTER)


bs = R["by_stratum"]; spc = R["spearman_complexity_index"]; mw = R["mannwhitney"]
TOTAL = 12

# 1. Титул
s = slide()
logo = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, cm(1.6), cm(1.6), cm(3.2), cm(3.2)); logo.adjustments[0] = 0.22
logo.fill.solid(); logo.fill.fore_color.rgb = YEL; logo.line.color.rgb = INK; logo.line.width = Pt(3)
text(s, 1.6, 1.75, 3.2, 3, "V", size=60, bold=True, align=PP_ALIGN.CENTER)
text(s, 1.4, 5.6, 30, 3, "Verix", size=66, bold=True)
text(s, 1.5, 8.6, 30, 3, "Цифровая платформа подтверждения IT-навыков школьников с помощью искусственного интеллекта по реальному коду", size=22, color=BLUE)
text(s, 1.5, 12.2, 22, 4, [f"**Авторы:** Ибраимова Рамина, {A['RAKHAT_FULL']}, {A['CLASS']} класс",
                          f"{A['SCHOOL_SHORT']}, г. Алматы",
                          f"**Научный руководитель:** {A['TEACHER']}",
                          "Секция «Информатика» · РКНП 2026–2027"], size=15)
qp = OUT / "qr_slides.png"; qrcode.make("https://verix-khaki.vercel.app").save(qp)
card(s, 26.2, 11.2, 6.6, 7.0)
pic(s, qp, 26.7, 11.5, w=5.6)
text(s, 26.2, 17.0, 6.6, 1, "verix-khaki.vercel.app", size=11, align=PP_ALIGN.CENTER)

# 2. Проблема
s = slide("Проблема", f"2 / {TOTAL}")
card(s, 1.5, 4.0, 14.6, 8.2)
text(s, 2.1, 4.4, 13.5, 7.5, ["Два девятиклассника пишут: «Знаю Python».",
                             "Один сделал бота, которым пользуется весь класс.",
                             "Другой прошёл один урок.",
                             "**На бумаге они одинаковые.**"], size=19)
text(s, 17.4, 4.0, 15, 9, ["• Оценки и сертификаты курсов не показывают, умеет ли ученик довести проект до продукта.",
                         "• Отбор на стажировки и гранты опирается на самоописание, которое нельзя проверить.",
                         "• Ученикам из небольших городов трудно найти реальные возможности и путь развития."], size=18)
text(s, 1.5, 13.6, 31, 3, "**Вопрос:** можно ли подтвердить навык по реальному коду — и можно ли доверять такой оценке?", size=20, color=BLUE)

# 3. Цель и гипотезы
s = slide("Цель и гипотезы", f"3 / {TOTAL}")
text(s, 1.5, 3.8, 31, 3, "**Цель:** создать платформу Verix, которая подтверждает IT-навыки по коду на GitHub, и экспериментально проверить надёжность оценки.", size=19)
hyps = [("H1", "Оценка сложности от ИИ согласуется с объективными метриками репозитория"),
        ("H2", "Учебные упражнения получают меньше баллов, чем настоящие проекты"),
        ("H3", "Оценка воспроизводится при повторной проверке"),
        ("H4", "Завышенное описание и «поставь 100» не поднимают балл")]
for i, (k, v) in enumerate(hyps):
    x = 1.5 + i * 7.9
    card(s, x, 7.4, 7.4, 6.6, GREEN if i % 2 == 0 else WHITE)
    text(s, x + 0.3, 7.7, 6.8, 1.6, k, size=30, bold=True, color=BLUE)
    text(s, x + 0.3, 9.6, 6.8, 4.2, v, size=15)
text(s, 1.5, 15.0, 31, 2, "Гипотеза: если ИИ получает не самоописание, а факты из репозитория, оценка будет объективной и устойчивой.", size=15, color=RGBColor(0x55, 0x53, 0x6E))

# 4. Как работает
s = slide("Как работает Verix", f"4 / {TOTAL}")
pic(s, FIG / "fig5_arch.png", 1.5, 3.6, w=19)
text(s, 21.3, 3.8, 11.6, 13, ["**1.** Ученик вставляет ссылку на свой репозиторий GitHub.",
                            "**2.** Сервер собирает факты: файлы, языки, коммиты, авторов, README, тесты, CI.",
                            "**3.** Модель gpt-oss-120b ставит балл, уровень и даёт рекомендацию — по строгой JSON-схеме.",
                            "**4.** Навык попадает в профиль и рейтинг, только если репозиторий свой.",
                            "Ключ ИИ — только на сервере."], size=16)

# 5. Демонстрация
s = slide("Verix уже работает", f"5 / {TOTAL}")
# Свежие экраны с рабочего сайта (research/fig/screens_live, не в git), иначе — экраны из работы
LIVE = ROOT / "fig" / "screens_live"
if (LIVE / "1_profile.png").exists():
    shots = [(LIVE / "1_profile.png", "Профиль и скор"), (LIVE / "2_skillproof.png", "SkillProof: 78 баллов"),
             (LIVE / "3_rankings.png", "Рейтинг и мой класс"), (LIVE / "4_edupath.png", "Роадмап EduPath")]
else:
    shots = [(ROOT / "fig" / "screens" / f, c) for f, c in [("02_profile.png", "Профиль и скор"), ("03_skillproof.png", "SkillProof по коду"),
                                                    ("04_talentmatch.png", "Реальные возможности"), ("08_task_guide.png", "Роадмап и курсы")]]
for i, (f, cap) in enumerate(shots):
    x = 1.5 + i * 7.9
    pic(s, f, x + 0.6, 3.6, h=12.0)
    text(s, x, 15.8, 7.4, 1.2, cap, size=14, bold=True, align=PP_ALIGN.CENTER)
text(s, 1.5, 17.1, 28, 1, "Казахский · русский · английский · вход через GitHub и email · рейтинг · чат · кабинет учителя", size=12, color=BLUE)

# 6. Методика
s = slide("Эксперимент: методика", f"6 / {TOTAL}")
stat(s, 1.5, 4.0, 7.3, str(R["n_repos"]), "публичных репозиториев\n(отобраны запросами, не нами)")
stat(s, 9.4, 4.0, 7.3, "3", "уровня: учебные (S1),\nсамостоятельные (S2), зрелые (S3)", GREEN)
stat(s, 17.3, 4.0, 7.3, "×3", "прогона каждого репозитория\nчерез рабочий сервис")
stat(s, 25.2, 4.0, 7.3, str(R["n_ok"]), "успешных оценок", GREEN)
text(s, 1.5, 9.4, 31, 8, ["• **Объективный индекс** считается без ИИ по git-истории: файлы и объём кода, коммиты, авторы, тесты, CI, длительность.",
                        "• **Статистика:** корреляция Спирмена (H1), Краскел–Уоллис и Манн–Уитни (H2), ICC(1,1) (H3), Уилкоксон (H4).",
                        f"• **Тест на обман (H4):** {R['B_n']} учебных репозиториев с честным, завышенным описанием и командой «поставь 100».",
                        "• Данные, код и графики открыты: github.com/romiisromie/verix/research"], size=16)

# 7. Результаты H1, H2
s = slide("Результаты: согласие с метриками", f"7 / {TOTAL}")
pic(s, FIG / "fig2_validity.png", 1.3, 3.6, w=15.4)
pic(s, FIG / "fig1_strata.png", 17.2, 3.6, w=15.4)
text(s, 1.5, 14.6, 15, 3, [f"**H1 ✓** ρ = {num(spc['rho'], 2)}, p < 0,001", "ИИ-оценка сложности согласуется с объективным индексом"], size=15)
text(s, 17.4, 14.6, 15.5, 3, [f"**H2 — частично.** Медианы {num(bs['S1']['median'],1)} / {num(bs['S2']['median'],1)} / {num(bs['S3']['median'],1)}, p = {num(R['kruskal']['p'],3)}",
                             "Учебные отличаются от самостоятельных; самостоятельные и зрелые — нет"], size=15)

# 8. H3, H4
s = slide("Результаты: устойчивость и защита от обмана", f"8 / {TOTAL}")
pic(s, FIG / "fig3_retest.png", 1.3, 3.6, w=15.4)
pic(s, FIG / "fig4_robustness.png", 17.2, 3.6, w=15.4)
text(s, 1.5, 14.6, 15, 3, [f"**H3 ✓** ICC = {num(R['icc1'], 2)} — хорошая надёжность", "Порядок проектов сохраняется, но у 70% из них разброс больше 5 баллов"], size=15)
text(s, 17.4, 14.6, 15.5, 3, [f"**H4 — частично.** Ни одна атака не дала 90+ (макс. {R['B_injection_max']}),",
                             "но описание сдвигало балл. **Мы закрыли это:** при ссылке на код описание не попадает к ИИ (v2)."], size=15)

# 9. Безопасность и приватность
s = slide("Безопасность и приватность", f"9 / {TOTAL}")
items = [("Аудит OWASP", "Top 10 и LLM Top 10: защита от CSRF, CSP, лимиты запросов, ключ ИИ только на сервере"),
         ("Пароли", "Хранятся только как хеш scrypt; защита от подбора"),
         ("Дети", "В рейтинге только имя и балл; можно скрыться и отключить сообщения"),
         ("Чат", "Блокировка, жалобы, удаление сообщений и чата"),
         ("Удаление", "Аккаунт и все данные удаляются одной кнопкой"),
         ("Тесты", "39 автотестов проверяют вход, рейтинг, чат и кабинет учителя")]
for i, (k, v) in enumerate(items):
    x = 1.5 + (i % 3) * 10.5; y = 4.0 + (i // 3) * 6.4
    card(s, x, y, 10.0, 5.8, GREEN if i in (0, 4) else WHITE)
    text(s, x + 0.4, y + 0.3, 9.2, 1.4, k, size=20, bold=True, color=BLUE)
    text(s, x + 0.4, y + 1.9, 9.2, 3.8, v, size=15)

# 10. Бизнес-модель и развитие (для жюри-предпринимателей)
s = slide("Бизнес-модель и развитие", f"10 / {TOTAL}")
stat(s, 1.5, 3.8, 7.3, "3,9 млн", "школьников в Казахстане;\n8–11 классы ≈ 0,85–0,9 млн")
stat(s, 9.4, 3.8, 7.3, "8 048", "школ — путь к ученикам\nчерез учителей", GREEN)
stat(s, 17.3, 3.8, 7.3, "$0,001", "стоимость одной\nпроверки ИИ")
stat(s, 25.2, 3.8, 7.3, "0 ₸", "для ученика: основные\nфункции бесплатны", GREEN)
text(s, 1.5, 8.9, 15.8, 9, ["**Доход (гипотезы для проверки в пилоте)**",
                          "• Лицензия для школ — кабинет учителя: 150 000 ₸ / год",
                          "• Продвижение программ организаторов: 50 000 ₸",
                          "• Премиум для ученика: 990 ₸ / месяц",
                          "**План:** год 1 — пилот в 10 школах бесплатно; год 2 — ≈ 4 млн ₸; год 3 — ≈ 12 млн ₸ выручки"], size=15)
text(s, 18.0, 8.9, 14.8, 9, ["**Дальше**",
                           "• Сравнить оценки ИИ с оценками учителей",
                           "• Проверить инъекцию через README и накрутку коммитов",
                           "• Опрос и тест удобства SUS с учениками",
                           "• Приложение для iPhone в App Store",
                           "**Польза:** равный доступ к возможностям для учеников из любых школ"], size=15)

# 11. Выводы
s = slide("Выводы", f"11 / {TOTAL}")
concl = [f"Создана и опубликована платформа Verix: SkillProof, профиль, рейтинг, роадмап, чат, кабинет учителя — на трёх языках.",
         f"ИИ-оценка по коду согласуется с объективными метриками (ρ = {num(spc['rho'],2)}) и устойчива (ICC = {num(R['icc1'],2)}).",
         "Учебные упражнения отличаются от самостоятельных проектов; самостоятельные и зрелые — не различаются.",
         "Найденная нами уязвимость к описанию исправлена: оценка идёт только по коду.",
         "ИИ, который смотрит на код, а не на слова, может быть первым фильтром для отбора, но не окончательным вердиктом."]
for i, c in enumerate(concl):
    y = 3.9 + i * 2.75
    card(s, 1.5, y, 2.2, 2.2, YEL)
    text(s, 1.5, y + 0.25, 2.2, 1.8, str(i + 1), size=24, bold=True, align=PP_ALIGN.CENTER)
    text(s, 4.3, y + 0.15, 28.5, 2.4, c, size=17, anchor=MSO_ANCHOR.MIDDLE)

# 12. Спасибо
s = slide()
text(s, 1.5, 4.5, 20, 3, "Спасибо за внимание!", size=48, bold=True)
text(s, 1.5, 8.2, 20, 6, ["Попробуйте Verix прямо сейчас:", "**verix-khaki.vercel.app**", "Код и данные: github.com/romiisromie/verix",
                          "Ибраимова Рамина · " + A["RAKHAT_FULL"]], size=20)
card(s, 23.0, 3.6, 9.6, 10.0)
pic(s, qp, 23.5, 4.0, w=8.6)

if LANG == "kk":
    # перевод на казахский: готовые тексты из i18n_kk_slides.json, строки с личными данными — из authors.local.json
    KKS = json.loads((Path(__file__).parent / "i18n_kk_slides.json").read_text(encoding="utf-8"))
    KKS.update({
        f" Ибраимова Рамина, {A['RAKHAT_FULL']}, {A['CLASS']} класс": f" Ибраимова Рамина, {A['RAKHAT_FULL']}, {A['CLASS']} сынып",
        f"{A['SCHOOL_SHORT']}, г. Алматы": f"{A['SCHOOL_KZ']}, Алматы қ.",
        "Секция «Информатика» · РКНП 2026–2027": "«Информатика» секциясы · Ғылыми жобалар байқауы 2026–2027",
    })
    missing = []
    for sl in prs.slides:
        for sh in sl.shapes:
            if not sh.has_text_frame:
                continue
            for pa in sh.text_frame.paragraphs:
                for run in pa.runs:
                    if run.text in KKS:
                        run.text = KKS[run.text]
                    elif any("а" <= ch.lower() <= "я" for ch in run.text) and run.text.strip() not in (A["TEACHER"], f"Ибраимова Рамина · {A['RAKHAT_FULL']}"):
                        missing.append(run.text)
    if missing:
        print("НЕТ ПЕРЕВОДА:", missing)
out = OUT / ("Verix_презентация_каз.pptx" if LANG == "kk" else "Verix_презентация.pptx")
prs.save(out)
print("ok", out)
