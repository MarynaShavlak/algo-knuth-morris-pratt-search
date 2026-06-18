"""Приклад 6 — ПОВНЕ покрокове трасування КОНСПЕКТ-прикладу (дві фази).

Розбирає той самий приклад, що й конспект — пошук шаблону ``"алг"`` у тексті
``"Цей алгоритм …"`` — але **повністю** й у дві фази, кожен крок окремим
зображенням «код ↔ дані» з детальним поясненням під ним:

* **Фаза 1 — передобробка**: побудова таблиці ``lps`` шаблону пошуку ``"алг"``
  (``compute_lps``);
* **Фаза 2 — пошук**: сам ``kmp_search`` тексту конспекту (вікновано — пошук
  читає лише початок довгого тексту; індекс ``i`` лише зростає).

Окрім картинок, приклад САМ генерує markdown-фрагмент усіх кроків і вставляє його
в README між маркерами ``<!-- WALKTHROUGH:START -->`` і ``<!-- WALKTHROUGH:END -->``
(для ``uk`` — у ``README.md``, для ``en`` — у ``README.en.md``). Усі числа
(лічильники, індекси, значення ``lps``) беруться з журналів подій ``core`` —
**єдиного джерела правди**; повторний запуск дає байтово той самий результат.

Кількість кадрів кожної фази обчислюється з журналу й перевіряється ``assert``
(окремо для фази lps і фази пошуку), як і порядок кадрів.

Запуск:  ``python examples/06_full_walkthrough.py``      (uk → docs/images/walkthrough/)
         ``python examples/06_full_walkthrough.py en``   (en → docs/images/en/walkthrough/)
"""

# _common ПЕРШИМ: налаштовує Agg, sys.path і мову до імпорту matplotlib.pyplot
from _common import IMG_DIR, LANG, print_saved_location, save_figure  # noqa: F401
from _searches import RAW, KONSPECT_PATTERN

import os

import matplotlib.pyplot as plt  # noqa: E402

from knuth_morris_pratt_search.core import compute_lps_steps, kmp_search_steps  # noqa: E402
from knuth_morris_pratt_search.visualization import (  # noqa: E402
    configure_style,
    lps_step_title,
    search_step_title,
)
from knuth_morris_pratt_search.walkthrough import (  # noqa: E402
    _HL_LPS,
    _HL_SEARCH,
    render_code_step,
)

PATTERN = KONSPECT_PATTERN
TEXT = RAW
_WINDOW = (0, 10)            # пошук читає лише початок тексту конспекту

_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
_SUBDIR = "walkthrough"
_IMG_PREFIX = ("docs/images/en/" if LANG == "en" else "docs/images/") + _SUBDIR + "/"
_README = "README.en.md" if LANG == "en" else "README.md"
_START, _END = "<!-- WALKTHROUGH:START -->", "<!-- WALKTHROUGH:END -->"


def _char(ch: str) -> str:
    return "␣" if ch == " " else ch


# Текстові шаблони пояснень — окремо для кожної мови (обидва переклади тут, тож
# блок повністю самодостатній і байтово-стабільний). Числа підставляються з подій.
_TEXT = {
    "uk": {
        "step": "Крок",
        "generating": "Генерую повне покрокове трасування «код ↔ дані» (дві фази)…",
        "saved": "  збережено {n} кадрів у {sub}",
        "readme": "  README-блок ({doc}) оновлено між маркерами WALKTHROUGH.",
        "phase1": "### Фаза 1 — передобробка: таблиця `lps` шаблону «алг»",
        "phase2": "### Фаза 2 — пошук «алг» у тексті конспекту",
        "lps_init": (
            "Фаза 1 — **передобробка**. Будуємо таблицю `lps` шаблону «{p}» "
            "(довжина {m}) — з самого шаблону, не торкаючись тексту. За означенням "
            "`lps[0] = 0`: один символ не має власного префікса, що є суфіксом. "
            "Починаємо з `length = 0`, `i = 1`."
        ),
        "lps_set": (
            "Крок `i = {i}`, `length = {L0}`. Порівнюємо `pattern[{i}] = «{ci}»` і "
            "`pattern[{L0}] = «{cl}»` — символи **збіглися**. Подовжуємо збіжний "
            "префікс: `length = {L}`, записуємо `lps[{i}] = {L}` (синій префікс і "
            "бузковий суфікс — однакові)."
        ),
        "lps_fallback": (
            "Крок `i = {i}`, `length = {L0}`. `pattern[{i}] = «{ci}»` ≠ "
            "`pattern[{L0}] = «{cl}»`, але `length = {L0} ≠ 0`. **Відкочуємо** "
            "`length = lps[{L1}] = {nl}` і перевіряємо знову — БЕЗ просування `i` "
            "(саме цей крок уникає зайвих перевірок)."
        ),
        "lps_zero": (
            "Крок `i = {i}`, `length = 0`. `pattern[{i}] = «{ci}»` ≠ "
            "`pattern[0] = «{cl}»`, а `length = 0` — власного префікса-суфікса немає. "
            "Записуємо `lps[{i}] = 0` й переходимо до наступного індексу."
        ),
        "lps_final": (
            "Таблицю `lps` побудовано: `{lps}` — за {c} порівнянь символів шаблону. "
            "Для «алг» вона тривіальна (усі символи різні), але саме вона керує "
            "стрибками у фазі пошуку."
        ),
        "search_init": (
            "Фаза 2 — **пошук**. Шукаємо «{p}» у тексті (таблиця `lps = {lps}`). "
            "Починаємо з `i = 0`, `j = 0`. Ключовий інваріант: курсор тексту `i` "
            "рухатиметься **лише вперед**. (Текст довгий — показуємо його початок.)"
        ),
        "search_advance_both": (
            "`i = {i}`, `j = {j}`. `main_string[{i}] = «{tc}»` = `pattern[{j}] = «{pc}»` "
            "— **збіг**: просуваємо обидва індекси (`i = {i1}`, `j = {j1}`). Зелений "
            "«бордюр» уже звіреного префікса росте."
        ),
        "search_shift": (
            "`i = {i}`, `j = {j}`. `main_string[{i}] = «{tc}»` ≠ `pattern[{j}] = «{pc}»`, "
            "але `j = {j} ≠ 0`. **Стрибок**: `j = lps[{j1}] = {nj}` — шаблон "
            "перестрибує вперед на {d}, а `i` **лишається на місці** (жоден символ "
            "тексту не перечитується)."
        ),
        "search_advance_i": (
            "`i = {i}`, `j = 0`. `main_string[{i}] = «{tc}»` ≠ `pattern[0] = «{pc}»`, "
            "і `j = 0` — просто зсуваємо `i = {i1}` і порівнюємо з початку шаблону. "
            "(Тут KMP поводиться як наївний — але індекс `i` усе одно лише зростає.)"
        ),
        "search_match": (
            "`j` досягло `M = {M}` — усі символи шаблону збіглися. Повертаємо позицію "
            "початку `i - j = {r}`. Підсумок: {c} порівнянь, індекс `i` **жодного "
            "разу не відкотився** — у цьому й перевага KMP над наївним методом."
        ),
        "search_notfound": (
            "Прохід тексту завершено, повного збігу не сталося. Повертаємо `-1` "
            "за {c} порівнянь."
        ),
    },
    "en": {
        "step": "Step",
        "generating": "Generating the full step-by-step code ↔ data trace (two phases)…",
        "saved": "  saved {n} frames to {sub}",
        "readme": "  README block ({doc}) updated between the WALKTHROUGH markers.",
        "phase1": "### Phase 1 — preprocessing: the `lps` table of pattern «алг»",
        "phase2": "### Phase 2 — searching for «алг» in the konspekt text",
        "lps_init": (
            "Phase 1 — **preprocessing**. We build the `lps` table of the pattern "
            "«{p}» (length {m}) from the pattern alone, without touching the text. "
            "By definition `lps[0] = 0`: a single character has no proper prefix that "
            "is also a suffix. We start with `length = 0`, `i = 1`."
        ),
        "lps_set": (
            "Step `i = {i}`, `length = {L0}`. We compare `pattern[{i}] = «{ci}»` and "
            "`pattern[{L0}] = «{cl}»` — the characters **match**. We extend the "
            "matched prefix: `length = {L}`, set `lps[{i}] = {L}` (the blue prefix and "
            "the purple suffix are equal)."
        ),
        "lps_fallback": (
            "Step `i = {i}`, `length = {L0}`. `pattern[{i}] = «{ci}»` ≠ "
            "`pattern[{L0}] = «{cl}»`, but `length = {L0} ≠ 0`. We **fall back** "
            "`length = lps[{L1}] = {nl}` and check again — WITHOUT advancing `i` "
            "(this very step avoids redundant checks)."
        ),
        "lps_zero": (
            "Step `i = {i}`, `length = 0`. `pattern[{i}] = «{ci}»` ≠ "
            "`pattern[0] = «{cl}»`, and `length = 0` — there is no proper "
            "prefix-suffix. We set `lps[{i}] = 0` and move on to the next index."
        ),
        "lps_final": (
            "The `lps` table is built: `{lps}` — in {c} character comparisons. For "
            "«алг» it is trivial (all characters differ), yet it is exactly what "
            "drives the jumps in the search phase."
        ),
        "search_init": (
            "Phase 2 — **search**. We look for «{p}» in the text (table "
            "`lps = {lps}`). We start with `i = 0`, `j = 0`. The key invariant: the "
            "text cursor `i` will only move **forward**. (The text is long — we show "
            "its beginning.)"
        ),
        "search_advance_both": (
            "`i = {i}`, `j = {j}`. `main_string[{i}] = «{tc}»` = `pattern[{j}] = «{pc}»` "
            "— a **match**: we advance both indices (`i = {i1}`, `j = {j1}`). The green "
            "«border» of the already-matched prefix grows."
        ),
        "search_shift": (
            "`i = {i}`, `j = {j}`. `main_string[{i}] = «{tc}»` ≠ `pattern[{j}] = «{pc}»`, "
            "but `j = {j} ≠ 0`. A **jump**: `j = lps[{j1}] = {nj}` — the pattern leaps "
            "forward by {d}, while `i` **stays put** (no text character is re-read)."
        ),
        "search_advance_i": (
            "`i = {i}`, `j = 0`. `main_string[{i}] = «{tc}»` ≠ `pattern[0] = «{pc}»`, "
            "and `j = 0` — we simply advance `i = {i1}` and compare from the start of "
            "the pattern. (Here KMP behaves like the naive method — but `i` still only "
            "grows.)"
        ),
        "search_match": (
            "`j` reached `M = {M}` — all pattern characters matched. We return the "
            "start position `i - j = {r}`. Summary: {c} comparisons, and the index `i` "
            "**never rolled back** — that is exactly KMP's edge over the naive method."
        ),
        "search_notfound": (
            "The pass over the text is finished without a full match. We return `-1` "
            "after {c} comparisons."
        ),
    },
}
T = _TEXT[LANG]


# ---------------------------------------------------------------------------
# Побудова кадрів кожної фази з журналу (init + порівняння + кульмінація)
# ---------------------------------------------------------------------------
def _lps_frames(pattern: str):
    """Кадри фази lps: init + кожне порівняння (з його гілкою) + final."""
    lps, events = compute_lps_steps(pattern)
    frames = []
    for e in events:
        if e["kind"] == "init":
            frames.append(("init", e, dict(_HL_LPS["init"])))
        elif e["kind"] == "compare":
            length = int(e["length"])
            branch = "set" if e["match"] else ("fallback" if length != 0 else "zero")
            hl = dict(_HL_LPS["compare"]); hl.update(_HL_LPS[branch])
            frames.append((branch, e, hl))
        elif e["kind"] == "final":
            frames.append(("final", e, dict(_HL_LPS["final"])))
    return lps, events, frames


def _search_frames(text: str, pattern: str):
    """Кадри фази пошуку: init + кожне порівняння (з гілкою) + match/notfound."""
    result, events = kmp_search_steps(text, pattern)
    frames = []
    for e in events:
        if e["kind"] == "init":
            frames.append(("init", e, dict(_HL_SEARCH["init"])))
        elif e["kind"] == "compare":
            j = int(e["j"])
            branch = ("advance_both" if e["match"]
                      else ("shift" if j != 0 else "advance_i"))
            hl = dict(_HL_SEARCH["compare"]); hl.update(_HL_SEARCH[branch])
            frames.append((branch, e, hl))
        elif e["kind"] in ("match_found", "not_found"):
            key = "final_found" if e["kind"] == "match_found" else "final_miss"
            frames.append((e["kind"], e, dict(_HL_SEARCH[key])))
    return result, events, frames


# ---------------------------------------------------------------------------
# Пояснення кадру — усі числа з події журналу
# ---------------------------------------------------------------------------
def explain_lps(branch: str, e, lps) -> str:
    if branch == "init":
        return T["lps_init"].format(p=e["pattern"], m=int(e["M"]))
    if branch == "final":
        return T["lps_final"].format(lps=list(e["lps"]), c=int(e["comparisons"]))
    i, L0 = int(e["i"]), int(e["length"])
    ci, cl = _char(e["char_i"]), _char(e["char_len"])
    if branch == "set":
        return T["lps_set"].format(i=i, L0=L0, ci=ci, cl=cl, L=L0 + 1)
    if branch == "fallback":
        return T["lps_fallback"].format(i=i, L0=L0, ci=ci, cl=cl, L1=L0 - 1,
                                        nl=int(e["new_length"]))
    return T["lps_zero"].format(i=i, ci=ci, cl=cl)


def explain_search(branch: str, e) -> str:
    if branch == "init":
        return T["search_init"].format(p=e["pattern"], lps=list(e["lps"]))
    if branch == "match_found":
        return T["search_match"].format(M=int(e["M"]), r=int(e["result"]),
                                        c=int(e["comparisons"]))
    if branch == "not_found":
        return T["search_notfound"].format(c=int(e["comparisons"]))
    i, j = int(e["i"]), int(e["j"])
    tc, pc = _char(e["text_char"]), _char(e["pattern_char"])
    if branch == "advance_both":
        return T["search_advance_both"].format(i=i, j=j, tc=tc, pc=pc, i1=i + 1, j1=j + 1)
    if branch == "shift":
        nj = int(e["lps"][j - 1])
        return T["search_shift"].format(i=i, j=j, tc=tc, pc=pc, j1=j - 1, nj=nj, d=j - nj)
    return T["search_advance_i"].format(i=i, tc=tc, pc=pc, i1=i + 1)


# ---------------------------------------------------------------------------
# Рендер кадрів у файли + збірка markdown-блоку
# ---------------------------------------------------------------------------
def _make_step(branch: str, event, hl, *, panel: str, col_window=None) -> dict:
    title = lps_step_title(event) if panel == "lps" else search_step_title(event)
    return {"kind": branch, "panel": panel, "event": event, "hl": hl,
            "title": title, "caption": "", "col_window": col_window}


def render_phase(frames, panel: str, prefix: str, *, col_window=None) -> int:
    """Зберігає кадри фази у файли ``walkthrough/{prefix}_NN.png``; повертає їх число."""
    for nn, (branch, event, hl) in enumerate(frames):
        step = _make_step(branch, event, hl, panel=panel, col_window=col_window)
        fig = render_code_step(step)
        save_figure(fig, f"{_SUBDIR}/{prefix}_{nn:02d}.png")
        plt.close(fig)
    return len(frames)


def build_markdown(lps_frames, lps, search_frames) -> str:
    parts = [T["phase1"]]
    for nn, (branch, e, _hl) in enumerate(lps_frames):
        img = f"{_IMG_PREFIX}lps_{nn:02d}.png"
        alt = lps_step_title(e)
        parts.append(f"#### {T['step']} L{nn:02d}\n\n![{alt}]({img})\n\n"
                     f"{explain_lps(branch, e, lps)}")
    parts.append(T["phase2"])
    for nn, (branch, e, _hl) in enumerate(search_frames):
        img = f"{_IMG_PREFIX}search_{nn:02d}.png"
        alt = search_step_title(e)
        parts.append(f"#### {T['step']} S{nn:02d}\n\n![{alt}]({img})\n\n"
                     f"{explain_search(branch, e)}")
    return "\n\n".join(parts) + "\n"


def update_readme(block: str) -> str:
    """Ідемпотентно вставляє ``block`` між маркерами WALKTHROUGH у README."""
    path = os.path.join(_ROOT, _README)
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    if _START not in text or _END not in text:
        raise SystemExit(f"маркери {_START}/{_END} не знайдено у {_README}")
    head = text.split(_START, 1)[0]
    tail = text.split(_END, 1)[1]
    new_text = f"{head}{_START}\n\n{block}\n{_END}{tail}"
    if new_text != text:                      # не торкаємось файлу, якщо нічого не змінилось
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new_text)
    return path


def main() -> None:
    configure_style()
    print(T["generating"])

    lps, lps_events, lps_frames = _lps_frames(PATTERN)
    result, search_events, search_frames = _search_frames(TEXT, PATTERN)

    # --- інваріанти кількості та порядку кадрів (окремо для кожної фази) ------
    lps_cmp = sum(1 for e in lps_events if e["kind"] == "compare")
    expected_lps = ["init"] + [
        ("set" if e["match"] else ("fallback" if int(e["length"]) != 0 else "zero"))
        for e in lps_events if e["kind"] == "compare"
    ] + ["final"]
    assert len(lps_frames) == lps_cmp + 2, (len(lps_frames), lps_cmp)
    assert [b for b, _e, _h in lps_frames] == expected_lps, "порядок lps-кадрів"

    search_cmp = sum(1 for e in search_events if e["kind"] == "compare")
    expected_search = ["init"] + [
        ("advance_both" if e["match"] else ("shift" if int(e["j"]) != 0 else "advance_i"))
        for e in search_events if e["kind"] == "compare"
    ] + ["match_found" if result >= 0 else "not_found"]
    assert len(search_frames) == search_cmp + 2, (len(search_frames), search_cmp)
    assert [b for b, _e, _h in search_frames] == expected_search, "порядок пошук-кадрів"

    # --- 1) кожен кадр — окремим файлом ---------------------------------------
    n_lps = render_phase(lps_frames, "lps", "lps")
    n_search = render_phase(search_frames, "search", "search", col_window=_WINDOW)
    print(T["saved"].format(n=n_lps + n_search, sub=os.path.join(_SUBDIR, "")))

    # --- 2) авто-генерація README-блоку (ідемпотентно, між маркерами) ---------
    block = build_markdown(lps_frames, lps, search_frames)
    update_readme(block)
    print(T["readme"].format(doc=_README))

    print_saved_location()


if __name__ == "__main__":
    main()
