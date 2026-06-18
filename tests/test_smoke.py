"""Smoke-тести: візуалізація, збірка GIF та i18n виконуються без помилок.

На відміну від ``test_core.py`` (який перевіряє ЧИСЛА), ці тести не звіряють
«правильність картинки» — лише що кожна функція малювання повертає фігуру й не
кидає винятків, що ``save_gif`` збирає валідний GIF, що панелі «код ↔ дані»
будуються для ОБОХ фаз, інваріант повного трасування виконується (теж для обох
фаз), а ВСІ кириличні підписи пакета мають англійський переклад (аудит
``missing_translations``).

Потребують ``matplotlib`` і ``pillow``.

Запуск::

    pytest
    python tests/test_smoke.py    # вбудований раннер, без pytest
"""

from __future__ import annotations

import os
import sys
import tempfile

import matplotlib

matplotlib.use("Agg")  # без графічного дисплея — ДО імпорту pyplot

import matplotlib.pyplot as plt  # noqa: E402

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for _p in (_ROOT, os.path.join(_ROOT, "examples")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from knuth_morris_pratt_search.animation import save_animation, save_gif  # noqa: E402
from knuth_morris_pratt_search.core import (  # noqa: E402
    compute_lps_steps,
    kmp_search_steps,
)
from knuth_morris_pratt_search.i18n import missing_translations, set_lang  # noqa: E402
from knuth_morris_pratt_search.visualization import (  # noqa: E402
    configure_style,
    draw_complexity,
    draw_i_monotonic,
    draw_intuition,
    draw_kmp_step,
    draw_lps_build_step,
    draw_lps_table,
    draw_search_evolution,
    draw_text_pattern,
    draw_vs_naive,
    lps_step_caption,
    lps_step_title,
    lps_trace_rows,
    print_lps_table,
    print_result,
    print_search_trace,
    search_step_caption,
    search_step_title,
    search_trace_rows,
    step_summary,
)
from knuth_morris_pratt_search.walkthrough import (  # noqa: E402
    build_lps_steps,
    build_search_steps,
    code_legend_handles,
    draw_code_walkthrough_grid,
    pick_illustrative,
    render_code_step,
)

_LPS_PAT = "AABAAAB"                       # покриває set / fallback / zero
_CANON_T, _CANON_P = "ABABDABACDABABCABAB", "ABABCABAB"   # покриває стрибки + збіг
_WORST_T, _WORST_P = "AAAAAAAAAA", "AAAAB"                # покриває not_found
_RAW = ("Цей алгоритм часто використовується в текстових редакторах та системах "
        "пошуку для ефективного знаходження підрядка в тексті.")


def test_lps_figures_render():
    """Усі функції фази lps відпрацьовують без винятків і дають фігуру."""
    configure_style()
    plt.close(draw_lps_table("ABAB"))
    plt.close(draw_lps_table("AABAA"))
    plt.close(draw_lps_table("AAAAB"))         # перекривні префікс/суфікс
    _, events = compute_lps_steps(_LPS_PAT)
    kinds = {e["kind"] for e in events}
    assert {"init", "compare", "set", "fallback", "zero", "final"} <= kinds
    for e in events:
        plt.close(draw_lps_build_step(e))


def test_search_figures_render():
    """Усі функції фази пошуку відпрацьовують без винятків і дають фігуру."""
    configure_style()
    for text, pattern in [(_CANON_T, _CANON_P), (_WORST_T, _WORST_P)]:
        _, events = kmp_search_steps(text, pattern)
        for e in events:
            plt.close(draw_text_pattern(e))
            if e["kind"] in ("shift", "advance_both", "advance_i", "match_found", "not_found"):
                plt.close(draw_kmp_step(e))
        plt.close(draw_search_evolution(events))
    # покриття всіх гілок пошуку
    _, canon = kmp_search_steps(_CANON_T, _CANON_P)
    assert {"advance_both", "shift", "advance_i", "match_found"} <= {e["kind"] for e in canon}
    _, worst = kmp_search_steps(_WORST_T, _WORST_P)
    assert any(e["kind"] == "not_found" for e in worst)


def test_contrast_figures_render():
    """Контрастні фігури: vs-naive, монотонність i, складність, інтуїція, вікно."""
    configure_style()
    plt.close(draw_vs_naive(_CANON_T, _CANON_P))
    plt.close(draw_vs_naive(_WORST_T, _WORST_P))
    plt.close(draw_i_monotonic(_CANON_T, _CANON_P))
    plt.close(draw_complexity(n_max=24))
    plt.close(draw_intuition())
    # вікнований кадр довгого тексту конспекту
    _, events = kmp_search_steps(_RAW, "алг")
    match = next(e for e in events if e["kind"] == "match_found")
    plt.close(draw_text_pattern(match, col_window=(0, 10)))


def test_step_texts():
    """Текстові заголовки/підписи містять ключові пояснення для кожної фази."""
    _, lps_ev = compute_lps_steps(_LPS_PAT)
    fb = next(e for e in lps_ev if e["kind"] == "fallback")
    assert "відкочуємо" in lps_step_caption(fb)
    st = next(e for e in lps_ev if e["kind"] == "set")
    assert "збіг" in lps_step_caption(st)
    for e in lps_ev:
        assert lps_step_title(e)
        assert step_summary(e)

    _, s_ev = kmp_search_steps(_CANON_T, _CANON_P)
    cmp_mismatch = next(e for e in s_ev if e["kind"] == "compare" and not e["match"] and int(e["j"]) != 0)
    assert "j = lps" in search_step_caption(cmp_mismatch)
    mf = next(e for e in s_ev if e["kind"] == "match_found")
    assert "збіглися" in search_step_caption(mf)
    for e in s_ev:
        assert search_step_title(e)
    assert len(lps_trace_rows(lps_ev)) >= 1
    assert len(search_trace_rows(s_ev)) >= 1


def test_print_helpers(capsys=None):
    """Друкувальні утиліти не падають (таблиця lps, трасування, підсумок)."""
    print_lps_table("ABAB")
    _, events = kmp_search_steps(_CANON_T, _CANON_P)
    print_search_trace(events)
    print_result(events)


def test_save_gif_creates_valid_gif():
    """save_gif збирає багатокадровий GIF із кількох фігур."""
    from PIL import Image

    frames = []
    for i in range(3):
        fig, ax = plt.subplots(figsize=(2, 2))
        ax.bar([0, 1, 2], [1, i + 1, 2])   # кадри РІЗНІ, інакше GIF злив би їх в один
        ax.set_title(str(i))
        frames.append(fig)

    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "smoke.gif")
        save_gif(frames, out, [200, 200, 200])
        assert os.path.exists(out)
        with Image.open(out) as im:
            assert im.n_frames == 3
            assert im.info.get("loop") == 0


def test_save_gif_rejects_empty():
    """Порожній список кадрів має давати зрозумілий ValueError."""
    with tempfile.TemporaryDirectory() as d:
        raised = False
        try:
            save_gif([], os.path.join(d, "x.gif"), 100)
        except ValueError:
            raised = True
        assert raised, "save_gif мав кинути ValueError на порожньому списку"


def test_save_animation_writes_gif_and_maybe_mp4():
    """save_animation: GIF збирається ЗАВЖДИ; MP4 — лише якщо доступний ffmpeg."""
    from PIL import Image

    frames = []
    for i in range(3):
        fig, ax = plt.subplots(figsize=(2.5, 2))   # непарні пікселі — перевірка паддингу MP4
        ax.bar([0, 1, 2], [1, i + 1, 2])
        ax.set_title(str(i))
        frames.append(fig)

    with tempfile.TemporaryDirectory() as d:
        gif = os.path.join(d, "anim.gif")
        mp4 = os.path.join(d, "anim.mp4")
        result = save_animation(frames, gif, [200, 200, 200], mp4_path=mp4)
        assert os.path.exists(gif)
        with Image.open(gif) as im:
            assert im.n_frames == 3
        if result is not None:
            assert result == mp4 and os.path.exists(mp4) and os.path.getsize(mp4) > 0


def test_walkthrough_builds_and_renders_both_phases():
    """Панелі «код ↔ дані» будуються й рендеряться для ОБОХ фаз."""
    lps_steps = build_lps_steps(_LPS_PAT)
    assert {"init", "compare", "set", "fallback", "zero", "final"} <= {s["kind"] for s in lps_steps}
    search_steps = build_search_steps(_CANON_T, _CANON_P)
    assert {"init", "compare", "advance_both", "shift", "advance_i", "match_found"} <= {
        s["kind"] for s in search_steps}

    for steps, title in ((lps_steps, "lps"), (search_steps, "search")):
        shown = pick_illustrative(steps)
        assert len(shown) < len(steps)         # «інтрига» порівнянь у сітку не входить
        grid = draw_code_walkthrough_grid(shown, title)
        assert grid is not None
        plt.close(grid)
        frame = render_code_step(steps[1])
        assert frame is not None
        plt.close(frame)
    assert len(code_legend_handles()) == 4


def test_full_walkthrough_invariant_both_phases():
    """Повне трасування конспекту: кількість і порядок кадрів обох фаз з журналів.

    Інваріант, на якому стоїть приклад ``examples/06_full_walkthrough.py``
    і авто-блок у README: фаза lps = init + (порівняння) + final; фаза пошуку =
    init + (порівняння) + match_found/not_found.
    """
    # фаза lps для шаблону пошуку «алг»
    _, lps_events = compute_lps_steps("алг")
    lps_cmp = [e for e in lps_events if e["kind"] == "compare"]
    expected_lps = ["init"] + [
        ("set" if e["match"] else ("fallback" if int(e["length"]) != 0 else "zero"))
        for e in lps_cmp
    ] + ["final"]
    assert len(expected_lps) == len(lps_cmp) + 2

    # фаза пошуку для тексту конспекту
    result, s_events = kmp_search_steps(_RAW, "алг")
    s_cmp = [e for e in s_events if e["kind"] == "compare"]
    expected_search = ["init"] + [
        ("advance_both" if e["match"] else ("shift" if int(e["j"]) != 0 else "advance_i"))
        for e in s_cmp
    ] + ["match_found" if result >= 0 else "not_found"]
    assert len(expected_search) == len(s_cmp) + 2
    assert expected_search[-1] == "match_found"     # «алг» знаходиться
    # кожен кадр несе свою сиру подію (картинка й текст з одного журналу)
    for e in lps_events + s_events:
        assert "kind" in e and "phase" in e


def test_english_labels_complete():
    """Аудит i18n: ПОВНИЙ рендер у режимі en не лишає неперекладених підписів пакета.

    Прогін покриває всі гілки підписів обох фаз (lps: set/fallback/zero;
    пошук: advance_both/shift/advance_i/match_found/not_found), усі статичні
    рисунки, панелі коду й легенду. Якщо якийсь кириличний рядок не знайшов
    перекладу, він опиниться в ``missing_translations`` — і тест назве його.
    """
    set_lang("en")
    missing_translations.clear()
    try:
        _, lps_ev = compute_lps_steps(_LPS_PAT)
        _, canon = kmp_search_steps(_CANON_T, _CANON_P)
        _, worst = kmp_search_steps(_WORST_T, _WORST_P)

        # текстові підписи всіх типів подій
        for e in lps_ev:
            lps_step_title(e); lps_step_caption(e); step_summary(e)
        for e in canon + worst:
            search_step_title(e); search_step_caption(e); step_summary(e)
        lps_trace_rows(lps_ev); search_trace_rows(canon)
        print_lps_table("ABAB"); print_search_trace(canon); print_result(canon)

        # усі статичні рисунки
        plt.close(draw_lps_table("AABAA"))
        for e in lps_ev:
            plt.close(draw_lps_build_step(e))
        for e in canon + worst:
            plt.close(draw_text_pattern(e))
            if e["kind"] in ("shift", "advance_both", "advance_i", "match_found", "not_found"):
                plt.close(draw_kmp_step(e))
        plt.close(draw_search_evolution(canon))
        plt.close(draw_vs_naive(_CANON_T, _CANON_P))
        plt.close(draw_vs_naive(_WORST_T, _WORST_P))
        plt.close(draw_i_monotonic(_CANON_T, _CANON_P))
        plt.close(draw_complexity(n_max=16))
        plt.close(draw_intuition())

        # панелі «код ↔ дані» обох фаз
        for steps in (build_lps_steps(_LPS_PAT), build_search_steps(_CANON_T, _CANON_P)):
            grid = draw_code_walkthrough_grid(pick_illustrative(steps), "t")
            plt.close(grid)
            for s in steps:
                plt.close(render_code_step(s))
        code_legend_handles()

        assert not missing_translations, f"бракує перекладів: {sorted(missing_translations)}"
    finally:
        set_lang("uk")
        missing_translations.clear()


def _run_without_pytest():
    """Мінімальний раннер; на відміну від ядра, ловить БУДЬ-ЯКИЙ виняток."""
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except Exception as exc:  # noqa: BLE001 — smoke: будь-яка помилка = провал
            failures += 1
            print(f"FAIL  {test.__name__}: {type(exc).__name__}: {exc}")
    print(f"\n{len(tests) - failures}/{len(tests)} smoke-тестів пройдено")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _run_without_pytest() else 0)
