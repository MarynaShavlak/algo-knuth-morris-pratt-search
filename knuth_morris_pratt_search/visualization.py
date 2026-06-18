"""Візуалізації для навчального розбору алгоритму Кнута-Морріса-Пратта (KMP).

KMP працює у **дві фази**, і кожна має свій центральний образ:

**Фаза 1 — передобробка (таблиця ``lps``).** Новий герой розбору, якого не було
в наївному методі: рядок символів шаблону, а під ними — значення ``lps``,
**побудовані покроково**, з підсвічуванням збіжних 🔵 **префікса** й 🟣 **суфікса**
всередині шаблону та покажчиком ``length``.

* :func:`draw_lps_table` — готова таблиця ``lps`` (СИГНАТУРНИЙ кадр): символи +
  значення під ними + підсвічений приклад «префікс = суфікс»;
* :func:`draw_lps_build_step` — один крок побудови: ``i``, ``length``, порівняння
  ``pattern[i]`` vs ``pattern[length]`` і гілка ``set`` / ``fallback`` / ``zero``.

**Фаза 2 — пошук (текст ↔ шаблон).** Та сама візуальна мова, що в наївному
розборі, але шаблон **стрибає** за ``lps``, а курсор тексту ``i`` **монотонний**:

* :func:`draw_text_pattern` — головний кадр кроку пошуку: текст і шаблон на
  зміщенні ``i - j``, зелений «бордюр» уже звіреного префікса, курсори ``i``/``j``;
* :func:`draw_kmp_step` — рішення кроку: збіг (``i+1, j+1``) / стрибок
  (``j = lps[j-1]``, ``i`` на місці) / зсув ``i`` (``j == 0``);
* :func:`draw_search_evolution` — усі вирівнювання одне під одним зі **стрибками**;
* :func:`draw_vs_naive` — поряд: наївний зсув на 1 + перечитування проти KMP;
* :func:`draw_i_monotonic` — трек ``i``, що лише зростає, проти «пилки» наївного;
* :func:`draw_complexity` — криві :math:`n\\cdot m` / :math:`n^2` проти :math:`n+m`;
* :func:`draw_intuition` — ідея: не перечитувати вже звірений префікс.

Кольорова мова — єдина (див. :mod:`knuth_morris_pratt_search.style`): 🟢 збіг,
🔴 розбіжність, ⬜ ще не порівняно; 🔵 префікс і 🟣 суфікс у таблиці ``lps``.
Символи завжди моноширинні у підписаних комірках.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle

from .core import (
    Event,
    compute_lps,
    kmp_read_positions,
    kmp_search_steps,
    naive_read_positions,
)
from .i18n import t
from .style import (
    BADGE_EDGE,
    BADGE_FILL,
    BADGE_TXT,
    CELL_DIMMED,
    CELL_DIMMED_EDGE,
    CELL_DIMMED_TXT,
    CELL_MATCH,
    CELL_MATCH_EDGE,
    CELL_MISMATCH,
    CELL_MISMATCH_EDGE,
    CELL_NEUTRAL,
    CELL_NEUTRAL_EDGE,
    CELL_PREFIX,
    CELL_PREFIX_EDGE,
    CELL_SUFFIX,
    CELL_SUFFIX_EDGE,
    CELL_TEXT,
    CELL_WINDOW,
    CELL_WINDOW_EDGE,
    COMPARE_CURSOR,
    CURVE_KMP,
    CURVE_NAIVE_N2,
    CURVE_NAIVE_NM,
    GREEN_TXT,
    HEADER_TXT,
    IDX_PTR,
    JUMP_COLOR,
    LENGTH_PTR,
    LPS_EDGE,
    LPS_FILL,
    LPS_SET_TXT,
    LPS_TXT,
    MISS_COLOR,
    MUTED_TXT,
    REPEAT_TXT,
    SUBLABEL_TXT,
    TEXT_DARK,
    TEXT_FORMULA,
    configure_style,
)

# :func:`configure_style` лишається доступною з цього модуля задля зручності
# (приклади імпортують її саме звідси), але визначена в :mod:`…style`.

__all__ = [
    "configure_style",
    # таблиця lps (фаза 1)
    "draw_lps_table",
    "draw_lps_build_step",
    # пошук (фаза 2)
    "draw_alignment",
    "draw_text_pattern",
    "draw_kmp_step",
    "draw_search_evolution",
    # контраст із наївним
    "draw_vs_naive",
    "draw_i_monotonic",
    "draw_complexity",
    "draw_intuition",
    # текстові підписи/таблиці
    "lps_step_title",
    "lps_step_caption",
    "search_step_title",
    "search_step_caption",
    "step_title",
    "step_caption",
    "step_summary",
    "counters_line",
    "lps_trace_rows",
    "search_trace_rows",
    "print_lps_table",
    "print_search_trace",
    "print_result",
]

# ---------------------------------------------------------------------------
# Геометрія однієї комірки-символу (у даних-координатах осі)
# ---------------------------------------------------------------------------
_CW, _CH = 0.92, 0.92          # ширина/висота комірки (крок між центрами = 1.0)

#: Стилі станів комірки: (заливка, обведення, колір тексту, товщина рамки).
_STATE_STYLE = {
    "match":    (CELL_MATCH,    CELL_MATCH_EDGE,    CELL_TEXT,       2.4),
    "mismatch": (CELL_MISMATCH, CELL_MISMATCH_EDGE, CELL_TEXT,       2.6),
    "neutral":  (CELL_NEUTRAL,  CELL_NEUTRAL_EDGE,  CELL_TEXT,       1.4),
    "window":   (CELL_WINDOW,   CELL_WINDOW_EDGE,   CELL_TEXT,       1.4),
    "dimmed":   (CELL_DIMMED,   CELL_DIMMED_EDGE,   CELL_DIMMED_TXT, 1.0),
    "prefix":   (CELL_PREFIX,   CELL_PREFIX_EDGE,   CELL_TEXT,       2.2),
    "suffix":   (CELL_SUFFIX,   CELL_SUFFIX_EDGE,   CELL_TEXT,       2.2),
    "lps":      (LPS_FILL,      LPS_EDGE,           LPS_TXT,         1.6),
}


# ---------------------------------------------------------------------------
# Допоміжні форматувальники
# ---------------------------------------------------------------------------
def _char(ch: object) -> str:
    """Видимий символ для комірки (пробіл показуємо як ``␣``, щоб був видимий)."""
    s = str(ch)
    return "␣" if s == " " else s


def _char_cell(ax, x: float, y: float, ch: object, state: str, *,
               w: float = _CW, h: float = _CH, fs: float = 15.0,
               text_override: Optional[str] = None,
               text_color: Optional[str] = None) -> None:
    """Малює одну комірку-символ у заданому стані (моноширинний символ усередині)."""
    fill, edge, txt, lw = _STATE_STYLE[state]
    ax.add_patch(FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0,rounding_size=0.10",
        facecolor=fill, edgecolor=edge, linewidth=lw, zorder=2,
        mutation_aspect=1.0))
    shown = _char(ch) if text_override is None else text_override
    ax.text(x, y, shown, ha="center", va="center", fontsize=fs,
            color=text_color or txt, family="monospace", fontweight="bold", zorder=3)


def _strip_axes(ax) -> None:
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ("top", "right", "left", "bottom"):
        ax.spines[spine].set_visible(False)


# ===========================================================================
# ФАЗА 1 — таблиця lps (префіксна функція)
# ===========================================================================
def _lps_value_known_upto(event: Event) -> int:
    """До якого індексу (ексклюзивно) значення ``lps`` уже відомі на цій події."""
    kind = event["kind"]
    i = event["i"]
    M = int(event["M"])
    if kind == "init":
        return 1                       # відоме лише lps[0] = 0
    if kind == "final":
        return M
    if kind in ("set", "zero"):
        return int(i) + 1              # lps[i] щойно записано
    return int(i)                      # compare / fallback / advance: lps[i] ще не задано


def _lps_symbol_state(event: Event, p: int) -> str:
    """Стан комірки-символу шаблону на позиції ``p`` на кроці побудови ``lps``."""
    kind = event["kind"]
    M = int(event["M"])
    if kind == "init":
        return "neutral"
    if kind == "final":
        return "neutral"
    i = int(event["i"])
    length = int(event["length"])
    # активна комірка порівняння (поточний символ pattern[i])
    if kind in ("compare", "set", "fallback", "zero") and p == i:
        if kind == "set":
            return "match"
        if kind == "compare":
            return "match" if event["match"] else "mismatch"
        return "mismatch"              # fallback / zero — порівняння провалилося
    # суфікс pattern[i-length .. i) — лягає на префікс
    if (i - length) <= p < i:
        return "suffix"
    # префікс pattern[0 .. length)
    if 0 <= p < length:
        return "prefix"
    if p < i:
        return "neutral"               # уже опрацьовано, але не в поточному вікні
    return "neutral"


def _draw_lps_grid(ax, event: Event, *, fs: float = 15.0,
                   show_pointers: bool = True) -> None:
    """Малює дворядкову сітку «символи + значення lps» для події побудови.

    Верхній рядок — символи шаблону (підсвічені префікс/суфікс/активна комірка),
    нижній — значення ``lps``, відомі на цей момент (решта — ``?``). За
    ``show_pointers`` додає покажчики ``length`` (наступний символ префікса) та
    ``i`` (наступний символ суфікса) і місток-порівняння між ними.
    """
    pattern = str(event["pattern"])
    M = int(event["M"])
    lps = event["lps"]
    known = _lps_value_known_upto(event)
    set_idx = int(event["i"]) if event["kind"] in ("set", "zero") else None

    y_sym, y_lps = 1.15, 0.0

    # індекси над символами
    for p in range(M):
        ax.text(p, y_sym + _CH / 2 + 0.17, str(p), ha="center", va="bottom",
                fontsize=8, color=MUTED_TXT, zorder=3)
        _char_cell(ax, p, y_sym, pattern[p], _lps_symbol_state(event, p), fs=fs)

    # рядок значень lps
    for p in range(M):
        if p < known:
            txt = str(int(lps[p]))
            tcol = LPS_SET_TXT if p == set_idx else LPS_TXT
        else:
            txt = "?"
            tcol = MUTED_TXT
        _char_cell(ax, p, y_lps, "", "lps", fs=fs - 1,
                   text_override=txt, text_color=tcol)

    ax.text(-1.0, y_sym, t("Символ"), ha="right", va="center", fontsize=10.5,
            color=HEADER_TXT, fontweight="bold")
    ax.text(-1.0, y_lps, "lps", ha="right", va="center", fontsize=10.5,
            color=LPS_TXT, fontweight="bold", family="monospace")

    # покажчики length та i + місток порівняння
    if show_pointers and event["kind"] in ("compare", "set", "fallback", "zero"):
        i = int(event["i"])
        length = int(event["length"])
        # length: під коміркою length (наступний символ префікса)
        if length < M:
            ax.annotate(t("length"), xy=(length, y_sym - _CH / 2 - 0.04),
                        xytext=(length, y_sym - _CH / 2 - 0.62),
                        ha="center", va="top", fontsize=9.5, color=LENGTH_PTR,
                        fontweight="bold",
                        arrowprops=dict(arrowstyle="-|>", color=LENGTH_PTR, lw=2.0))
        # i: над коміркою i (поточний символ суфікса)
        ax.annotate("i", xy=(i, y_sym + _CH / 2 + 0.02),
                    xytext=(i, y_sym + _CH / 2 + 0.66),
                    ha="center", va="bottom", fontsize=10.5, color=IDX_PTR,
                    fontweight="bold",
                    arrowprops=dict(arrowstyle="-|>", color=IDX_PTR, lw=2.0))

    ax.set_xlim(-2.6, M - 0.2)
    ax.set_ylim(y_lps - _CH / 2 - 0.9, y_sym + _CH / 2 + 1.05)
    _strip_axes(ax)
    ax.set_aspect("equal", adjustable="box")


def draw_lps_table(
    pattern: str,
    lps: Optional[Sequence[int]] = None,
    *,
    highlight_index: Optional[int] = None,
    title: Optional[str] = None,
    figsize: Optional[Tuple[float, float]] = None,
):
    """СИГНАТУРНИЙ кадр: готова таблиця ``lps`` із підсвіченим «префікс = суфікс».

    Малює рядок символів шаблону й рядок значень ``lps`` під ними (як у конспекті).
    Для одного індексу (за замовчуванням — з найбільшим значенням ``lps``)
    підсвічує 🔵 **префікс** ``pattern[0..L)`` і 🟣 **суфікс** ``pattern[idx-L+1..idx]``
    однакової довжини ``L = lps[idx]`` — наочно показує, ЩО саме рахує таблиця.

    :param pattern: шаблон (послідовність символів).
    :param lps: готова таблиця; якщо ``None`` — рахується :func:`compute_lps`.
    :returns: об'єкт ``Figure``.
    """
    if lps is None:
        lps = compute_lps(pattern)
    M = len(pattern)
    if highlight_index is None and M:
        highlight_index = max(range(M), key=lambda k: lps[k])
    L = int(lps[highlight_index]) if (highlight_index is not None and M) else 0
    if L == 0:
        highlight_index = None

    if figsize is None:
        figsize = (max(6.6, M * 0.62 + 2.4), 3.4)
    fig, ax = plt.subplots(figsize=figsize)

    y_sym, y_lps = 1.15, 0.0
    prefix = set(range(L)) if highlight_index is not None else set()
    suffix = set(range(highlight_index - L + 1, highlight_index + 1)) if highlight_index is not None else set()

    for p in range(M):
        ax.text(p, y_sym + _CH / 2 + 0.17, str(p), ha="center", va="bottom",
                fontsize=8, color=MUTED_TXT, zorder=3)
        if p in suffix:
            st = "suffix"
        elif p in prefix:
            st = "prefix"
        else:
            st = "neutral"
        _char_cell(ax, p, y_sym, pattern[p], st, fs=15)
        _char_cell(ax, p, y_lps, "", "lps", fs=14, text_override=str(int(lps[p])),
                   text_color=(LPS_SET_TXT if p == highlight_index else LPS_TXT))

    ax.text(-1.0, y_sym, t("Символ"), ha="right", va="center", fontsize=10.5,
            color=HEADER_TXT, fontweight="bold")
    ax.text(-1.0, y_lps, "lps", ha="right", va="center", fontsize=10.5,
            color=LPS_TXT, fontweight="bold", family="monospace")

    if highlight_index is not None:
        # підписи-дужки під префіксом і над суфіксом
        ax.text((L - 1) / 2.0, y_sym + _CH / 2 + 0.62, t("префікс"),
                ha="center", va="bottom", fontsize=9.5, color=CELL_PREFIX_EDGE,
                fontweight="bold")
        sfx_center = (min(suffix) + max(suffix)) / 2.0
        ax.text(sfx_center, y_lps - _CH / 2 - 0.30, t("суфікс"),
                ha="center", va="top", fontsize=9.5, color=CELL_SUFFIX_EDGE,
                fontweight="bold")

    ax.set_xlim(-2.6, M - 0.2)
    ax.set_ylim(y_lps - _CH / 2 - 0.85, y_sym + _CH / 2 + 1.05)
    _strip_axes(ax)
    ax.set_aspect("equal", adjustable="box")

    if title is None:
        title = t("Префіксна функція (таблиця lps) для «{p}»").format(p=pattern)
    ax.set_title(title, fontsize=13)
    if highlight_index is not None:
        ax.text(0.5, -0.02, t("префікс = суфікс завдовжки {L}").format(L=L),
                transform=ax.transAxes, ha="center", va="top", fontsize=10.5,
                color=TEXT_FORMULA, fontweight="bold")
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    return fig


def draw_lps_build_step(
    event: Event,
    *,
    title: Optional[str] = None,
    show_counter: bool = True,
    figsize: Optional[Tuple[float, float]] = None,
):
    """Один крок побудови ``lps``: порівняння ``pattern[i]`` vs ``pattern[length]``.

    Показує сітку «символи + значення», підсвічений префікс/суфікс, покажчики
    ``length`` та ``i`` й вердикт гілки (``set`` / ``fallback`` / ``zero``).

    :param event: подія журналу :func:`…core.compute_lps_steps`.
    :returns: об'єкт ``Figure``.
    """
    M = int(event["M"])
    if figsize is None:
        figsize = (max(6.6, M * 0.62 + 2.4), 3.6)
    fig, ax = plt.subplots(figsize=figsize)
    _draw_lps_grid(ax, event)

    ax.set_title(lps_step_title(event) if title is None else title, fontsize=12.5)
    caption = lps_step_caption(event)
    if caption:
        ax.text(0.5, -0.04, caption, transform=ax.transAxes, ha="center", va="top",
                fontsize=10.5, color=_lps_caption_color(event), fontweight="bold")
    if show_counter:
        ax.text(0.5, -0.16, t("порівнянь (lps): {c}").format(c=event["comparisons"]),
                transform=ax.transAxes, ha="center", va="top", fontsize=9.5,
                color=TEXT_FORMULA)
    fig.tight_layout(rect=(0, 0.10, 1, 1))
    return fig


# ===========================================================================
# ФАЗА 2 — пошук (текст ↔ шаблон)
# ===========================================================================
def _search_pattern_state(event: Event, p: int) -> str:
    """Стан комірки шаблону на позиції ``p`` за подією пошуку."""
    kind = event["kind"]
    if kind == "match_found":
        return "match"
    j = event["j"]
    if kind == "init" or j is None:
        return "window"
    j = int(j)
    if kind == "compare":
        if p < j:
            return "match"
        if p == j:
            return "match" if event["match"] else "mismatch"
        return "window"
    # advance_both / shift / advance_i / not_found / final
    if p < j:
        return "match"                 # зелений «бордюр» уже звіреного префікса
    return "window"


def _search_text_state(event: Event, c: int) -> str:
    """Стан комірки тексту на позиції ``c`` за подією пошуку."""
    offset = event["offset"]
    M = int(event["M"])
    if offset is None:
        return "neutral"
    offset = int(offset)
    if c < offset:
        return "dimmed"                # позаду вікна
    if c >= offset + M:
        return "neutral"               # попереду вікна
    return _search_pattern_state(event, c - offset)   # у вікні: дзеркалимо шаблон


def draw_alignment(
    ax,
    event: Event,
    *,
    show_badge: bool = True,
    show_index: bool = True,
    show_cursor: bool = True,
    show_border: bool = True,
    value_fs: float = 15.0,
    col_window: Optional[Tuple[int, int]] = None,
) -> None:
    """Малює вирівнювання «текст ↔ шаблон» у стані події пошуку на осі ``ax``.

    Верхній рядок — **текст** (усі ``N`` символів), нижній — **шаблон**, зсунутий
    на зміщення ``offset = i - j`` (символ шаблону ``j`` стоїть під символом
    тексту ``i``). Уже звірений префікс ``pattern[0..j)`` зелений; за
    ``show_border`` він обведений зеленою рамкою — це «бордюр», який KMP зберігає
    при стрибку. Курсори ``i`` (над текстом) та ``j`` (під шаблоном) монотонно
    вказують на активний стовпець.

    :param col_window: ``(lo, hi)`` — показати лише стовпці тексту ``[lo, hi)``
        (індекси лишаються **абсолютними**, дані не змінюються — змінюється лише
        зона показу). Потрібно для довгого тексту конспекту: пошук читає лише
        перші кілька символів, тож решту приховуємо, а на краю ставимо «…».
    """
    text = str(event["text"])
    pattern = str(event["pattern"])
    N, M = int(event["N"]), int(event["M"])
    offset = event["offset"]
    i = event["i"]
    j = event["j"]
    kind = event["kind"]

    if col_window is None:
        lo, hi = 0, N
    else:
        lo, hi = max(0, col_window[0]), min(N, col_window[1])

    y_text, y_pat = 1.15, 0.0

    for c in range(lo, hi):
        _char_cell(ax, c, y_text, text[c], _search_text_state(event, c), fs=value_fs)
        if show_index:
            ax.text(c, y_text + _CH / 2 + 0.16, str(c), ha="center", va="bottom",
                    fontsize=7.5, color=MUTED_TXT, zorder=3)
    # позначки «…» на зрізаних краях вікна
    if lo > 0:
        ax.text(lo - 0.95, y_text, "…", ha="center", va="center", fontsize=value_fs,
                color=MUTED_TXT, fontweight="bold")
    if hi < N:
        ax.text(hi - 0.05, y_text, "…", ha="center", va="center", fontsize=value_fs,
                color=MUTED_TXT, fontweight="bold")

    if offset is not None:
        offset = int(offset)
        for p in range(M):
            if lo <= offset + p < hi:
                _char_cell(ax, offset + p, y_pat, pattern[p],
                           _search_pattern_state(event, p), fs=value_fs)
        # зелений «бордюр» уже звіреного префікса [0, j)
        jj = int(j) if j is not None else 0
        if show_border and jj > 0:
            rect = Rectangle(
                (offset - _CW / 2 - 0.05, y_pat - _CH / 2 - 0.05),
                jj - 1 + _CW + 0.10, _CH + 0.10,
                fill=False, edgecolor=CELL_MATCH_EDGE, linewidth=2.6,
                linestyle=(0, (4, 1.5)), zorder=4)
            rect.set_clip_on(True)
            ax.add_patch(rect)

    in_win = (i is not None) and (lo <= int(i) < hi)

    # курсор активного порівняння: місток текст ↔ шаблон
    if show_cursor and kind == "compare" and in_win:
        cx = int(i)
        col = CELL_MATCH_EDGE if event.get("match") else CELL_MISMATCH_EDGE
        ax.plot([cx, cx], [y_pat + _CH / 2 + 0.02, y_text - _CH / 2 - 0.02],
                color=col, lw=1.8, ls=(0, (3, 2)), zorder=1)

    # курсор i (над текстом) та j (під шаблоном)
    if show_cursor and in_win and kind not in ("init",):
        ax.annotate("i", xy=(int(i), y_text + _CH / 2 + 0.02),
                    xytext=(int(i), y_text + _CH / 2 + 0.52),
                    ha="center", va="bottom", fontsize=10, color=COMPARE_CURSOR,
                    fontweight="bold",
                    arrowprops=dict(arrowstyle="-|>", color=COMPARE_CURSOR, lw=1.8))
        if offset is not None and j is not None:
            jx = int(offset) + int(j)
            ax.annotate("j", xy=(jx, y_pat - _CH / 2 - 0.02),
                        xytext=(jx, y_pat - _CH / 2 - 0.52),
                        ha="center", va="top", fontsize=10, color=COMPARE_CURSOR,
                        fontweight="bold",
                        arrowprops=dict(arrowstyle="-|>", color=COMPARE_CURSOR, lw=1.8))

    ax.text(-0.95, y_text, t("текст"), ha="right", va="center", fontsize=10.5,
            color=HEADER_TXT, fontweight="bold")
    ax.text(-0.95, y_pat, t("шаблон"), ha="right", va="center", fontsize=10.5,
            color=HEADER_TXT, fontweight="bold")

    if show_badge:
        ax.text(-0.95, y_text + _CH / 2 + 0.78,
                t("шукаємо шаблон: «{p}»").format(p=pattern),
                ha="left", va="center", fontsize=11.0, color=BADGE_TXT,
                fontweight="bold", zorder=5, family="monospace",
                bbox=dict(boxstyle="round,pad=0.32", facecolor=BADGE_FILL,
                          edgecolor=BADGE_EDGE, linewidth=1.4))

    left = (-3.0 if lo == 0 else lo - 1.6)
    right = (N - 0.2 if hi == N else hi - 0.3)
    ax.set_xlim(left, right)
    top = y_text + _CH / 2 + (1.2 if show_badge else 0.75)
    bottom = y_pat - _CH / 2 - (0.85 if show_cursor else 0.4)
    ax.set_ylim(bottom, top)
    _strip_axes(ax)
    ax.set_aspect("equal", adjustable="box")


def _search_figsize(N: int, *, h: float = 3.6) -> Tuple[float, float]:
    return (max(7.6, N * 0.5 + 3.0), h)


def draw_text_pattern(
    event: Event,
    *,
    title: Optional[str] = None,
    show_counters: bool = True,
    col_window: Optional[Tuple[int, int]] = None,
    figsize: Optional[Tuple[float, float]] = None,
):
    """Головний кадр кроку пошуку: вирівнювання «текст ↔ шаблон» + вердикт + лічильники.

    :param event: подія журналу :func:`…core.kmp_search_steps`.
    :param col_window: ``(lo, hi)`` — показати лише стовпці тексту ``[lo, hi)``
        (для довгого тексту конспекту). Див. :func:`draw_alignment`.
    :returns: об'єкт ``Figure``.
    """
    N = int(event["N"])
    span = N if col_window is None else min(N, col_window[1]) - max(0, col_window[0])
    if figsize is None:
        figsize = _search_figsize(span)
    fig, ax = plt.subplots(figsize=figsize)
    draw_alignment(ax, event, col_window=col_window)
    ax.set_title(search_step_title(event) if title is None else title, fontsize=13)

    caption = search_step_caption(event)
    if caption:
        ax.text(0.5, -0.02, caption, transform=ax.transAxes, ha="center", va="top",
                fontsize=10.5, color=_search_caption_color(event), fontweight="bold")
    if show_counters:
        ax.text(0.5, -0.13, counters_line(event), transform=ax.transAxes,
                ha="center", va="top", fontsize=9.5, color=TEXT_FORMULA)
    fig.tight_layout(rect=(0, 0.10, 1, 1))
    return fig


def _synth_search_event(base: Event, *, i: int, j: int, kind: str,
                        match=None) -> Event:
    """Синтезує подію пошуку для довільного стану (offset = i - j) задля малювання."""
    e = dict(base)
    e.update(kind=kind, i=i, j=j, offset=i - j, match=match)
    return e


def draw_kmp_step(
    event: Event,
    *,
    figsize: Optional[Tuple[float, float]] = None,
):
    """Кадр РІШЕННЯ одного кроку пошуку (сигнатурний для розбіжності зі стрибком).

    * **shift** (розбіжність за ``j != 0``) — два вирівнювання: зверху стан на
      розбіжності (червоний символ ``j_старе``), знизу — після стрибка ``j =
      lps[j-1]`` (шаблон перестрибнув уперед, зелений префікс **збережено**), зі
      стрілкою стрибка й величиною ``+jump``;
    * **advance_both** / **match_found** — збіг → ``i+1, j+1`` (одне вирівнювання);
    * **advance_i** — розбіжність за ``j == 0`` → ``i+1`` (одне вирівнювання).

    :param event: подія журналу :func:`…core.kmp_search_steps`.
    :returns: об'єкт ``Figure``.
    """
    N = int(event["N"])
    kind = event["kind"]

    if kind == "shift":
        i = int(event["i"])
        j_new = int(event["j"])
        jump = int(event["jump"])
        j_old = j_new + jump
        text = str(event["text"])
        pattern = str(event["pattern"])

        ev_top = _synth_search_event(event, i=i, j=j_old, kind="compare", match=False)
        ev_bot = _synth_search_event(event, i=i, j=j_new, kind="shift")

        if figsize is None:
            figsize = (max(8.0, N * 0.5 + 3.0), 5.0)
        fig, (ax_top, ax_bot) = plt.subplots(2, 1, figsize=figsize)
        draw_alignment(ax_top, ev_top, show_badge=True, show_index=True, show_cursor=True)
        ax_top.set_title(
            t("Розбіжність на i = {i}, j = {j}: стрибок шаблону").format(i=i, j=j_old),
            fontsize=12)
        draw_alignment(ax_bot, ev_bot, show_badge=False, show_index=True, show_cursor=True)
        ax_bot.set_title(
            t("шаблон стрибає вперед на {d} (j: {j0}→{j1}); i не змінюється").format(
                d=jump, j0=j_old, j1=j_new), fontsize=12)

        # стрілка стрибка під нижнім вирівнюванням
        off_old, off_new = i - j_old, i - j_new
        ax_bot.annotate("", xy=(off_new, -1.15), xytext=(off_old, -1.15),
                        arrowprops=dict(arrowstyle="-|>", color=JUMP_COLOR, lw=2.4),
                        zorder=5)
        ax_bot.text((off_old + off_new) / 2.0, -1.32,
                    t("стрибок +{d}").format(d=jump), ha="center", va="top",
                    fontsize=10, color=JUMP_COLOR, fontweight="bold")
        ax_bot.set_ylim(-1.7, ax_bot.get_ylim()[1])

        fig.suptitle(
            t("вже звірений префікс завдовжки {j} лягає на свій суфікс").format(j=j_new),
            fontsize=13, fontweight="bold", color=GREEN_TXT)
        fig.tight_layout(rect=(0, 0.02, 1, 0.95))
        return fig

    # одиночне вирівнювання + вердикт
    if figsize is None:
        figsize = _search_figsize(N, h=3.6)
    fig, ax = plt.subplots(figsize=figsize)
    draw_alignment(ax, event)
    ax.set_title(search_step_title(event), fontsize=13)
    caption = search_step_caption(event)
    if caption:
        ax.text(0.5, -0.04, caption, transform=ax.transAxes, ha="center", va="top",
                fontsize=11, color=_search_caption_color(event), fontweight="bold")
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    return fig


# ---------------------------------------------------------------------------
# Драбинка вирівнювань зі стрибками за lps
# ---------------------------------------------------------------------------
def _collect_search_aligns(events: List[Event]) -> List[Dict]:
    """Зводить журнал пошуку в список вирівнювань (рядки одне зміщення = один рядок)."""
    aligns: List[Dict] = []
    cur: Optional[Dict] = None
    for e in events:
        if e["kind"] != "compare":
            continue
        off = int(e["offset"])
        if cur is None or cur["offset"] != off:
            cur = {"offset": off, "results": {}, "start_j": int(e["j"]),
                   "maxj": -1, "is_match": False, "comparisons": 0}
            aligns.append(cur)
        j = int(e["j"])
        cur["results"][j] = bool(e["match"])
        cur["maxj"] = max(cur["maxj"], j)
        cur["comparisons"] += 1
    # позначаємо вирівнювання, де стався повний збіг
    last_off = None
    for e in events:
        if e["kind"] == "match_found":
            last_off = int(e["i"]) - int(e["j"])
    if last_off is not None:
        for al in aligns:
            if al["offset"] == last_off:
                al["is_match"] = True
    return aligns


def draw_search_evolution(
    events: List[Event],
    suptitle: Optional[str] = None,
    *,
    figsize: Optional[Tuple[float, float]] = None,
):
    """Усі вирівнювання одне під одним: шаблон **стрибає** за ``lps`` (не на 1).

    Верхній рядок — текст. Нижче — один рядок на кожне зміщення ``offset = i - j``:
    шаблон на цьому зміщенні, символи ``[0, start_j)`` зелені (успадкований
    «бордюр» після стрибка), далі зелені до збігу / червоний на розбіжності, решта
    світлі. На відміну від наївного ковзання на 1, зміщення зростає **стрибками**,
    а зелений префікс зберігається — ось чим KMP економить порівняння.

    :returns: об'єкт ``Figure``.
    """
    text = str(events[0]["text"])
    pattern = str(events[0]["pattern"])
    N, M = int(events[0]["N"]), int(events[0]["M"])
    aligns = _collect_search_aligns(events)
    nrows = max(1, len(aligns))
    last = events[-1]

    if figsize is None:
        figsize = (max(7.4, N * 0.5 + 3.4), nrows * 0.66 + 2.0)
    fig, ax = plt.subplots(figsize=figsize)
    w = h = 0.84
    y_text = nrows + 0.5

    for c in range(N):
        _char_cell(ax, c, y_text, text[c], "neutral", w=w, h=h, fs=12)
        ax.text(c, y_text + h / 2 + 0.12, str(c), ha="center", va="bottom",
                fontsize=7, color=MUTED_TXT)
    ax.text(-1.6, y_text, t("текст"), ha="right", va="center", fontsize=9.5,
            color=HEADER_TXT, fontweight="bold")

    prev_off = None
    for r, al in enumerate(aligns):
        off = al["offset"]
        start_j = al["start_j"]
        y = nrows - 1 - r
        for p in range(M):
            res = al["results"].get(p)
            if al["is_match"]:
                st = "match"
            elif p < start_j:
                st = "match"           # успадкований зелений префікс після стрибка
            elif res is True:
                st = "match"
            elif res is False:
                st = "mismatch"
            else:
                st = "window"
            _char_cell(ax, off + p, y, pattern[p], st, w=w, h=h, fs=12)
        ax.text(-1.6, y, t("зміщення {o}").format(o=off), ha="right", va="center",
                fontsize=9.0, color=COMPARE_CURSOR, fontweight="bold")
        tail = (t("збіг!") if al["is_match"]
                else t("{k} порівн.").format(k=al["comparisons"]))
        col = GREEN_TXT if al["is_match"] else TEXT_FORMULA
        ax.text(N - 0.3, y, tail, ha="left", va="center", fontsize=9, color=col,
                fontweight="bold")
        # величина стрибка від попереднього зміщення
        if prev_off is not None and off - prev_off > 0:
            ax.text(-1.6, y + 0.5, t("стрибок +{d}").format(d=off - prev_off),
                    ha="right", va="center", fontsize=8, color=JUMP_COLOR)
        prev_off = off

    ax.text((N - 1) / 2.0, -1.15,
            t("усього порівнянь: {c}  ·  i ніколи не відкочується").format(
                c=last["comparisons"]),
            ha="center", va="top", fontsize=10.5, color=TEXT_FORMULA, fontweight="bold")

    if suptitle is None:
        suptitle = t("Пошук KMP: вирівнювання зі стрибками за lps")
    ax.set_title(suptitle, fontsize=13)
    ax.set_xlim(-4.0, N + 2.6)
    ax.set_ylim(-1.6, y_text + 0.9)
    _strip_axes(ax)
    ax.set_aspect("equal", adjustable="box")
    fig.tight_layout()
    return fig


# ===========================================================================
# Контраст із наївним методом
# ===========================================================================
def _collect_naive_aligns(text: str, pattern: str) -> List[Dict]:
    """Вирівнювання наївного методу (ковзання на 1) — для контрастної драбинки."""
    M, N = len(pattern), len(text)
    aligns: List[Dict] = []
    if M == 0:
        return aligns
    for i in range(N - M + 1):
        al = {"offset": i, "results": {}, "maxj": -1, "is_match": False,
              "comparisons": 0}
        j = 0
        while j < M:
            is_match = text[i + j] == pattern[j]
            al["results"][j] = is_match
            al["maxj"] = j
            al["comparisons"] += 1
            if not is_match:
                break
            j += 1
        if j == M:
            al["is_match"] = True
        aligns.append(al)
        if j == M:
            break
    return aligns


def _draw_aligns_stack(ax, text: str, pattern: str, aligns: List[Dict],
                       note: str, *, title: str, inherit_green: bool):
    """Малює стек вирівнювань (спільний для наївного та KMP боків ``draw_vs_naive``)."""
    M, N = len(pattern), len(text)
    nrows = max(1, len(aligns))
    w = h = 0.8
    y_text = nrows + 0.5

    for c in range(N):
        _char_cell(ax, c, y_text, text[c], "neutral", w=w, h=h, fs=11)
        ax.text(c, y_text + h / 2 + 0.1, str(c), ha="center", va="bottom",
                fontsize=6.5, color=MUTED_TXT)

    for r, al in enumerate(aligns):
        off = al["offset"]
        start_j = al.get("start_j", 0) if inherit_green else 0
        y = nrows - 1 - r
        for p in range(M):
            res = al["results"].get(p)
            if al["is_match"]:
                st = "match"
            elif inherit_green and p < start_j:
                st = "match"
            elif res is True:
                st = "match"
            elif res is False:
                st = "mismatch"
            else:
                st = "window"
            _char_cell(ax, off + p, y, pattern[p], st, w=w, h=h, fs=11)

    ax.set_title(title, fontsize=12)
    ax.text((N - 1) / 2.0, -0.95, note,
            ha="center", va="top", fontsize=9.5, color=TEXT_FORMULA, fontweight="bold")
    ax.set_xlim(-1.5, N + 0.5)
    ax.set_ylim(-1.4, y_text + 0.8)
    _strip_axes(ax)
    ax.set_aspect("equal", adjustable="box")


def draw_vs_naive(
    text: str,
    pattern: str,
    *,
    figsize: Optional[Tuple[float, float]] = None,
):
    """Поряд: наївний (зсув на 1, перечитування) проти KMP (стрибок за ``lps``).

    Зверху — драбинка наївного методу: щоразу зсув на одну позицію, символи
    звіряються заново. Знизу — KMP: зміщення стрибає за ``lps``, а вже звірений
    зелений префікс зберігається. Під кожним боком — кількість порівнянь;
    KMP робить їх істотно менше.

    :returns: об'єкт ``Figure``.
    """
    from .core import count_kmp_comparisons, count_naive_comparisons

    naive_aligns = _collect_naive_aligns(text, pattern)
    _, events = kmp_search_steps(text, pattern)
    kmp_aligns = _collect_search_aligns(events)

    naive_c = count_naive_comparisons(text, pattern)
    kmp = count_kmp_comparisons(text, pattern)

    nrows = max(len(naive_aligns), len(kmp_aligns), 1)
    N = len(text)
    if figsize is None:
        figsize = (max(7.8, N * 0.5 + 2.6), nrows * 0.92 + 2.6)
    fig, (ax_top, ax_bot) = plt.subplots(2, 1, figsize=figsize)

    _draw_aligns_stack(ax_top, text, pattern, naive_aligns,
                       t("наївний: {c} порівнянь").format(c=naive_c),
                       title=t("Наївний: зсув на 1, перечитування"), inherit_green=False)
    _draw_aligns_stack(ax_bot, text, pattern, kmp_aligns,
                       t("KMP: {c} порівнянь (lps {l} + пошук {s})").format(
                           c=kmp["total"], l=kmp["lps"], s=kmp["search"]),
                       title=t("KMP: стрибок за lps, i ніколи назад"), inherit_green=True)

    fig.suptitle(t("Наївний проти KMP на «{t}» / «{p}»").format(t=text, p=pattern),
                 fontsize=13.5, fontweight="bold")
    fig.text(0.5, 0.012,
             t("i у KMP жодного разу не відкотився ✓ (на відміну від наївного)"),
             ha="center", va="bottom", fontsize=10.5, color=GREEN_TXT, fontweight="bold")
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    return fig


def draw_i_monotonic(
    text: str,
    pattern: str,
    *,
    figsize: Tuple[float, float] = (8.0, 4.6),
):
    """Трек прочитаного індексу тексту: KMP лише зростає, наївний — «пилка».

    Лінія KMP (зелена) — індекс ``i`` на кожному порівнянні: **не спадає ніколи**.
    Лінія наївного (червона) — індекс ``i + j``: після кожної розбіжності
    «відкочується» назад (наївний перечитує вже звірені символи).

    :returns: об'єкт ``Figure``.
    """
    kmp_pos = kmp_read_positions(text, pattern)
    naive_pos = naive_read_positions(text, pattern)

    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(range(1, len(naive_pos) + 1), naive_pos, color=MISS_COLOR, lw=2.0,
            marker="o", markersize=3.5, label=t("наївний: i+j «відкочується»"))
    ax.plot(range(1, len(kmp_pos) + 1), kmp_pos, color=GREEN_TXT, lw=2.4,
            marker="s", markersize=3.5, label=t("KMP: i лише зростає"))

    ax.set_title(t("Індекс тексту: KMP не відкочується, наївний — «пилка»"), fontsize=12.5)
    ax.set_xlabel(t("номер порівняння"), fontsize=11, color=HEADER_TXT)
    ax.set_ylabel(t("прочитаний індекс тексту"), fontsize=11, color=HEADER_TXT)
    ax.legend(loc="upper left", fontsize=10, frameon=True, framealpha=0.92)
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.margins(x=0.02)
    ax.set_ylim(bottom=-0.5)
    fig.tight_layout()
    return fig


def draw_complexity(
    n_max: int = 60,
    *,
    m_ratio: float = 0.5,
    figsize: Tuple[float, float] = (7.8, 5.2),
):
    """Графік: наївний :math:`n\\cdot m` / :math:`n^2` проти KMP :math:`n + m`.

    Червона крива — наївний найгірший випадок :math:`n^2` (``m ≈ n``). Помаранчева
    — типовий наївний :math:`n\\cdot m` (тут ``m = m_ratio · n``). Зелена — KMP
    :math:`n + m`: лінійна, тож на великих ``n`` практично притиснута до осі.

    :returns: об'єкт ``Figure``.
    """
    n = np.arange(1, n_max + 1, dtype=float)
    m = np.maximum(1.0, m_ratio * n)
    naive_nm = n * m
    naive_n2 = n * n
    kmp = n + m

    fig, ax = plt.subplots(figsize=figsize)
    ax.plot(n, naive_n2, color=CURVE_NAIVE_N2, linewidth=2.6,
            label=t("наївний — найгірший ≈ n² (m ≈ n)"))
    ax.plot(n, naive_nm, color=CURVE_NAIVE_NM, linewidth=2.6,
            label=t("наївний — типовий ≈ n·m"))
    ax.plot(n, kmp, color=CURVE_KMP, linewidth=3.0,
            label=t("KMP ≈ n + m (лінійний)"))

    ax.set_title(t("Скільки порівнянь? KMP O(n+m) проти наївного O(n·m)/O(n²)"),
                 fontsize=12.5)
    ax.set_xlabel(t("довжина тексту n"), fontsize=11, color=HEADER_TXT)
    ax.set_ylabel(t("кількість порівнянь (приблизно)"), fontsize=11, color=HEADER_TXT)
    ax.legend(loc="upper left", fontsize=10, frameon=True, framealpha=0.92)
    ax.grid(True, linestyle=":", alpha=0.45)
    ax.margins(x=0.01)
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    return fig


def draw_intuition(
    pattern: str = "ABAB",
    text: str = "ABABDABACDABABCABAB",
    search_pattern: str = "ABABCABAB",
    *,
    figsize: Optional[Tuple[float, float]] = None,
):
    """Ілюстрація для розділу «Інтуїція»: ідея — не перечитувати звірений префікс.

    Зверху — маленька таблиця ``lps`` (фаза передобробки), знизу — один крок
    пошуку, де KMP, замість почати з нуля, **пам'ятає** вже звірений префікс і
    стрибає за ``lps``.

    :returns: об'єкт ``Figure``.
    """
    if figsize is None:
        figsize = (max(8.0, len(text) * 0.5 + 3.0), 5.4)
    fig = plt.figure(figsize=figsize)
    ax_top = fig.add_subplot(2, 1, 1)
    ax_bot = fig.add_subplot(2, 1, 2)

    # верх: маленька таблиця lps
    lps = compute_lps(pattern)
    M = len(pattern)
    y_sym, y_lps = 1.1, 0.0
    hl = max(range(M), key=lambda k: lps[k]) if M else None
    L = int(lps[hl]) if hl is not None else 0
    prefix = set(range(L))
    suffix = set(range(hl - L + 1, hl + 1)) if hl is not None else set()
    for p in range(M):
        st = "suffix" if p in suffix else ("prefix" if p in prefix else "neutral")
        _char_cell(ax_top, p, y_sym, pattern[p], st, fs=14)
        _char_cell(ax_top, p, y_lps, "", "lps", fs=13, text_override=str(int(lps[p])),
                   text_color=LPS_TXT)
    ax_top.text(-1.0, y_sym, t("Символ"), ha="right", va="center", fontsize=10,
                color=HEADER_TXT, fontweight="bold")
    ax_top.text(-1.0, y_lps, "lps", ha="right", va="center", fontsize=10,
                color=LPS_TXT, fontweight="bold", family="monospace")
    ax_top.set_xlim(-2.6, M - 0.2)
    ax_top.set_ylim(-0.7, y_sym + 0.7)
    _strip_axes(ax_top)
    ax_top.set_aspect("equal", adjustable="box")
    ax_top.set_title(t("Таблиця lps для «{p}»").format(p=pattern), fontsize=11.5)

    # низ: перший стрибок у пошуку
    _, events = kmp_search_steps(text, search_pattern)
    shift = next((e for e in events if e["kind"] == "shift"), None)
    if shift is None:
        pick = next((e for e in events if e["kind"] == "compare"), events[0])
        draw_alignment(ax_bot, pick, show_badge=True)
    else:
        i = int(shift["i"])
        j_new = int(shift["j"])
        ev = _synth_search_event(shift, i=i, j=j_new, kind="shift")
        draw_alignment(ax_bot, ev, show_badge=True)
    ax_bot.set_title(t("Ідея KMP: не перечитувати вже звірений префікс"), fontsize=11.5)

    fig.text(0.5, 0.015,
             t("наївний почав би з нуля; KMP пам'ятає префікс і стрибає за lps"),
             ha="center", va="bottom", fontsize=10, color=SUBLABEL_TXT)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    return fig


# ===========================================================================
# Текстові заголовки / підписи / таблиці кроків
# ===========================================================================
def lps_step_title(event: Event) -> str:
    """Заголовок кадру для події побудови ``lps``."""
    kind = event["kind"]
    if kind == "init":
        return t("Старт: lps[0] = 0 (один символ не має власного префікса-суфікса)")
    if kind == "final":
        return t("Готово: lps = {lps}").format(lps=list(event["lps"]))
    return t("Крок i = {i}, length = {L}").format(i=event["i"], L=event["length"])


def lps_step_caption(event: Event) -> str:
    """Підпис-вердикт під кадром побудови ``lps``."""
    kind = event["kind"]
    if kind == "compare":
        return t("порівнюємо pattern[{i}] = «{ci}» і pattern[{L}] = «{cl}»").format(
            i=event["i"], ci=_char(event["char_i"]), L=event["length"],
            cl=_char(event["char_len"]))
    if kind == "set":
        L = int(event["length"])
        return t("«{ci}» = «{cl}» → збіг: length = {L}, lps[{i}] = {L}").format(
            ci=_char(event["char_i"]), cl=_char(event["char_len"]), L=L, i=event["i"])
    if kind == "fallback":
        L = int(event["length"])
        return t("«{ci}» ≠ «{cl}», length = {L} ≠ 0 → відкочуємо length = lps[{L1}] = {nl} (i не рухається)").format(
            ci=_char(event["char_i"]), cl=_char(event["char_len"]), L=L, L1=L - 1,
            nl=event["new_length"])
    if kind == "zero":
        return t("«{ci}» ≠ «{cl}», length = 0 → lps[{i}] = 0").format(
            ci=_char(event["char_i"]), cl=_char(event["char_len"]), i=event["i"])
    return ""


def _lps_caption_color(event: Event) -> str:
    kind = event["kind"]
    if kind == "set" or (kind == "compare" and event.get("match")):
        return GREEN_TXT
    if kind in ("fallback", "zero") or (kind == "compare" and not event.get("match")):
        return MISS_COLOR
    return TEXT_FORMULA


def search_step_title(event: Event) -> str:
    """Заголовок кадру для події пошуку."""
    kind = event["kind"]
    if kind == "init":
        return t("Старт: шукаємо «{p}» у тексті").format(p=event["pattern"])
    if kind == "compare":
        return t("Порівняння на i = {i}, j = {j}").format(i=event["i"], j=event["j"])
    if kind == "advance_both":
        return t("Порівняння на i = {i}, j = {j}").format(i=event["i"], j=event["j"])
    if kind == "shift":
        jump = int(event["jump"])
        j_old = int(event["j"]) + jump
        return t("Розбіжність на i = {i}, j = {j}: стрибок шаблону").format(
            i=event["i"], j=j_old)
    if kind == "advance_i":
        return t("Розбіжність на i = {i}, j = 0: зсуваємо i").format(i=int(event["i"]) - 1)
    if kind == "match_found":
        return t("Повний збіг: шаблон знайдено на позиції {p}").format(p=event["result"])
    if kind == "not_found":
        return t("Шаблон не знайдено")
    if int(event["result"]) >= 0:
        return t("Готово: знайдено на позиції {i}").format(i=event["result"])
    return t("Готово: шаблон відсутній (-1)")


def search_step_caption(event: Event) -> str:
    """Підпис-вердикт під кадром пошуку."""
    kind = event["kind"]
    if kind == "compare":
        tc, pc = _char(event["text_char"]), _char(event["pattern_char"])
        if event["match"]:
            return t("text[{i}] = «{tc}» = pattern[{j}] → збіг, далі i+1, j+1").format(
                i=event["i"], tc=tc, j=event["j"])
        # розбіжність: дивимось, що буде далі (стрибок чи зсув) — за j
        j = int(event["j"])
        if j != 0:
            lps = event["lps"]
            nj = int(lps[j - 1])
            return t("text[{i}] = «{tc}» ≠ «{pc}» = pattern[{j}] → j = lps[{j1}] = {nj} (i на місці)").format(
                i=event["i"], tc=tc, pc=pc, j=j, j1=j - 1, nj=nj)
        return t("text[{i}] = «{tc}» ≠ «{pc}» = pattern[{j}], j = 0 → i+1").format(
            i=event["i"], tc=tc, pc=pc, j=j)
    if kind == "shift":
        jump = int(event["jump"])
        j_new = int(event["j"])
        j_old = j_new + jump
        return t("шаблон стрибає вперед на {d} (j: {j0}→{j1}); i не змінюється").format(
            d=jump, j0=j_old, j1=j_new)
    if kind == "match_found":
        return t("усі {M} символів шаблону збіглися → повертаємо {i}").format(
            M=event["M"], i=event["result"])
    if kind == "not_found":
        return t("жодне вирівнювання не підійшло → повертаємо -1")
    return ""


def _search_caption_color(event: Event) -> str:
    kind = event["kind"]
    if kind in ("match_found",) or (kind == "compare" and event.get("match")) \
            or (kind == "final" and int(event["result"]) >= 0):
        return GREEN_TXT
    if kind in ("shift", "advance_i", "not_found") \
            or (kind == "compare" and not event.get("match")) \
            or (kind == "final" and int(event["result"]) < 0):
        return MISS_COLOR
    return TEXT_FORMULA


def counters_line(event: Event) -> str:
    """Рядок лічильників пошуку (порівняння + ознака монотонності ``i``)."""
    return t("порівнянь: {c}  ·  i не відкочується ✓").format(c=event["comparisons"])


# --- універсальний диспетчер (для обох фаз) --------------------------------
def step_title(event: Event) -> str:
    """Заголовок кадру для будь-якої події (диспетч за ``phase``)."""
    return lps_step_title(event) if event.get("phase") == "lps" else search_step_title(event)


def step_caption(event: Event) -> str:
    """Підпис-вердикт для будь-якої події (диспетч за ``phase``)."""
    return lps_step_caption(event) if event.get("phase") == "lps" else search_step_caption(event)


def step_summary(event: Event) -> str:
    """Текстовий підсумок однієї події (заголовок + вердикт)."""
    title = step_title(event)
    caption = step_caption(event)
    return f"{title}: {caption}" if caption else title


# ---------------------------------------------------------------------------
# Таблиці кроків / підсумки для консолі та README
# ---------------------------------------------------------------------------
def lps_trace_rows(events: List[Event]) -> List[Tuple]:
    """Рядки таблиці побудови ``lps``: ``(i, length, pattern[i], pattern[length], вердикт)``.

    Один рядок на кожне порівняння символів (подія ``compare``), із вердиктом тієї
    гілки (``set``/``fallback``/``zero``), що спрацювала одразу після нього.
    """
    rows: List[Tuple] = []
    for k, e in enumerate(events):
        if e["kind"] != "compare":
            continue
        nxt = events[k + 1] if k + 1 < len(events) else {}
        nk = nxt.get("kind")
        if nk == "set":
            verdict = t("збіг «{c}» → length={L}, lps[{i}]={L}").format(
                c=_char(e["char_i"]), L=int(nxt["length"]), i=int(e["i"]))
        elif nk == "fallback":
            verdict = t("розбіжність, відкіт length = lps[{L1}] = {nl}").format(
                L1=int(e["length"]) - 1, nl=int(nxt["new_length"]))
        else:  # zero
            verdict = t("розбіжність при length=0 → lps[{i}]=0").format(i=int(e["i"]))
        rows.append((int(e["i"]), int(e["length"]), _char(e["char_i"]),
                     _char(e["char_len"]), verdict))
    return rows


def search_trace_rows(events: List[Event]) -> List[Tuple]:
    """Рядки таблиці пошуку: ``(i, j, text_char, pattern_char, вердикт)``.

    Один рядок на кожне посимвольне порівняння (подія ``compare``).
    """
    rows: List[Tuple] = []
    for e in events:
        if e["kind"] != "compare":
            continue
        j = int(e["j"])
        if e["match"]:
            verdict = t("збіг (i+1, j+1)")
        elif j != 0:
            verdict = t("стрибок j=lps[j-1]")
        else:
            verdict = t("зсув i (j=0)")
        rows.append((int(e["i"]), j, _char(e["text_char"]),
                     _char(e["pattern_char"]), verdict))
    return rows


def print_lps_table(pattern: str) -> None:
    """Друкує таблицю ``lps`` шаблону у форматі конспекту (Індекс / Символ / lps)."""
    lps = compute_lps(pattern)
    idx = "  ".join(f"{i:>2}" for i in range(len(pattern)))
    sym = "  ".join(f"{_char(c):>2}" for c in pattern)
    val = "  ".join(f"{v:>2}" for v in lps)
    # підписи рядків доповнюємо до спільної ширини, щоб стовпці значень
    # лишались вирівняними обома мовами (en-підпис «Index» коротший за «Symbol»)
    li, ls = t("Індекс"), t("Символ")
    w = max(len(li), len(ls), len("lps"))
    print(f"{li:<{w}}: {idx}")
    print(f"{ls:<{w}}: {sym}")
    print(f"{'lps':<{w}}: {val}")


def print_search_trace(events: List[Event]) -> None:
    """Друкує таблицю кроків пошуку (i, j, символи, вердикт) у консоль."""
    head = "  i  | j  | text | pat | " + t("вердикт")
    print(head)
    print("  " + "-" * (len(head) - 2))
    for i, j, tc, pc, verdict in search_trace_rows(events):
        print(f"  {i:>2} | {j:>2} |  {tc:^3} | {pc:^3} | {verdict}")


def print_result(events: List[Event]) -> None:
    """Друкує підсумок пошуку: текст, шаблон, таблиця lps, результат і лічильники."""
    first, last = events[0], events[-1]
    print(t("Текст:   {s}").format(s=first["text"]))
    print(t("Шаблон:  {p}").format(p=first["pattern"]))
    print(t("Таблиця lps: {lps}").format(lps=list(first["lps"])))
    r = int(last["result"])
    if r >= 0:
        print(t("Результат: знайдено на позиції {r}   ·   порівнянь: {c}").format(
            r=r, c=last["comparisons"]))
    else:
        print(t("Результат: шаблон не знайдено (-1)   ·   порівнянь: {c}").format(
            c=last["comparisons"]))
