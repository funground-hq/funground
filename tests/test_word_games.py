"""The four word games of the projects area, and their helper meaning.py (S-427, from spike 40).

The games are driven headless, through their own functions: the checks are the spike's drivers, ported. The helper's
download is tested with a fake opener (``meaning._open``), so no test uses the network. The games need the four big
word files (words.txt, vectors_numberbatch.bin, clue_words.txt, clue_vectors_numberbatch.bin). They are git-ignored, so
a test skips, with its reason, when they are not in data/ and cannot be downloaded.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import urllib.error
from pathlib import Path

import pytest

import funground
from funground.gallery import importing_beside

from conftest import ROOT

PROJECTS = ROOT / "examples" / "gallery" / "projects"
HELPER = PROJECTS / "meaning.py"


def load_module(path: Path, name: str):
    """Run a file as a module, with its own folder first on sys.path, and with f.run() doing nothing."""
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    real_run = funground.run
    funground.run = lambda *a, **k: None
    try:
        with importing_beside(path):
            spec.loader.exec_module(module)
    finally:
        funground.run = real_run
    return module


meaning = load_module(HELPER, "meaning_under_test")


# ---- the helper: the download, tested with a fake opener
class FakeResponse:
    def __init__(self, data: bytes):
        self.data = data

    def read(self):
        return self.data

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def make_fake_file(monkeypatch, content: bytes, name: str = "data/fake.txt"):
    """Put a small file into meaning.FILES, so a test never needs the big ones."""
    monkeypatch.setitem(meaning.FILES, name, (len(content), hashlib.sha256(content).hexdigest()))
    monkeypatch.setattr(meaning, "checked", set())


def test_the_table_keys_are_paths_beside_the_example_and_the_sizes_are_known():
    assert set(meaning.FILES) == {"data/words.txt", "data/vectors_numberbatch.bin"}
    every = meaning.every_file()           # One clue names its dictionary itself, so only it loads the 6 MB
    assert set(every) == set(meaning.FILES) | {"data/clue_words.txt", "data/clue_vectors_numberbatch.bin"}
    assert meaning.FILES["data/words.txt"][0] == 13045
    assert every["data/clue_vectors_numberbatch.bin"][0] == 6000000


def test_a_good_download_is_kept(tmp_path, monkeypatch, capsys):
    content = b"one two three\n"
    make_fake_file(monkeypatch, content)
    asked = []

    def opener(request, timeout):
        asked.append((request.full_url, request.get_header("User-agent"), timeout))
        return FakeResponse(content)

    monkeypatch.setattr(meaning, "_open", opener)
    path = meaning.fetch("data/fake.txt", folder=str(tmp_path))
    assert Path(path).read_bytes() == content
    assert asked == [(meaning.HUB + meaning.REVISION + "/fake.txt", "funground-word-games", 30)]
    assert capsys.readouterr().out.count("Downloading the word numbers") == 1
    assert not list((tmp_path / "data").glob("*.part"))


def test_a_wrong_checksum_is_refused_and_nothing_is_kept(tmp_path, monkeypatch):
    make_fake_file(monkeypatch, b"the right bytes\n")
    monkeypatch.setattr(meaning, "_open", lambda request, timeout: FakeResponse(b"the wrong bytes!\n"))
    with pytest.raises(ValueError):
        meaning.fetch("data/fake.txt", folder=str(tmp_path))
    assert list((tmp_path / "data").iterdir()) == []


def test_offline_gives_a_plain_sentence(tmp_path, monkeypatch):
    make_fake_file(monkeypatch, b"abc\n")

    def offline(request, timeout):
        raise urllib.error.URLError("no network")

    monkeypatch.setattr(meaning, "_open", offline)
    with pytest.raises(ConnectionError, match="Run the game once while you are online"):
        meaning.fetch("data/fake.txt", folder=str(tmp_path))
    assert not (tmp_path / "data" / "fake.txt").exists()
    assert not list((tmp_path / "data").glob("*.part"))


def test_a_good_copy_that_is_there_means_no_network(tmp_path, monkeypatch):
    content = b"already here\n"
    make_fake_file(monkeypatch, content)
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "fake.txt").write_bytes(content)

    def never(request, timeout):
        raise AssertionError("the network was used")

    monkeypatch.setattr(meaning, "_open", never)
    assert Path(meaning.fetch("data/fake.txt", folder=str(tmp_path))).read_bytes() == content
    assert Path(meaning.fetch("data/fake.txt", folder=str(tmp_path))).read_bytes() == content


def test_a_copy_with_a_wrong_checksum_is_downloaded_again(tmp_path, monkeypatch):
    content = b"good bytes\n"
    make_fake_file(monkeypatch, content)
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "fake.txt").write_bytes(b"bad  bytes\n")          # the right size, the wrong bytes
    monkeypatch.setattr(meaning, "_open", lambda request, timeout: FakeResponse(content))
    assert Path(meaning.fetch("data/fake.txt", folder=str(tmp_path))).read_bytes() == content


# ---- the games
def _have_the_word_files() -> str:
    """"" when the four big files are in data/ (downloading them if need be), else the reason they are not."""
    try:
        table = meaning.every_file(str(PROJECTS))
        for name in table:
            meaning.fetch(name, folder=str(PROJECTS), files=table)
    except ConnectionError as error:
        return f"the word files are not in examples/gallery/projects/data/ and cannot be downloaded: {error}"
    return ""


@pytest.fixture(scope="module")
def word_files():
    reason = _have_the_word_files()
    if reason:
        pytest.skip(reason)


def load_game(filename: str):
    game = load_module(PROJECTS / filename, "game_" + Path(filename).stem)
    game.setup()
    return game


@pytest.fixture(scope="module")
def one_clue(word_files):
    return load_game("12_one_clue.py")


@pytest.fixture(scope="module")
def odd(word_files):
    return load_game("13_odd_one_out.py")


@pytest.fixture(scope="module")
def dials(word_files):
    return load_game("14_meaning_dials.py")


@pytest.fixture(scope="module")
def steps(word_files):
    return load_game("15_meaning_steps.py")


@pytest.fixture(autouse=True)
def _window(monkeypatch):
    """Each test has a fresh sketch (conftest); give it a window, so a game can draw. No key is held down."""
    funground.size(900, 640)
    monkeypatch.setattr(funground, "key_down", lambda key: False)


@pytest.fixture
def press(monkeypatch):
    def pressing(game, key):
        monkeypatch.setattr(funground, "key", key, raising=False)
        game.key_pressed()
    return pressing


def test_the_games_use_only_numberbatch(word_files):
    for name in ("12_one_clue.py", "13_odd_one_out.py", "14_meaning_dials.py", "15_meaning_steps.py", "meaning.py"):
        source = (PROJECTS / name).read_text(encoding="utf-8")
        assert not re.search(r"\bMODEL\b", source) and "minilm" not in source.lower(), name
        assert '"glove"' not in source and '"mpnet"' not in source, name


def test_word_bridge_is_called_meaning_steps(word_files):
    source = (PROJECTS / "15_meaning_steps.py").read_text(encoding="utf-8")
    assert "Meaning steps" in source and "Word bridge" not in source and "word bridge" not in source.lower()


# ---- One clue
def test_one_clue_the_best_clue_wins_on_every_board(one_clue):
    g = one_clue
    for number in range(len(g.order)):
        g.start_board(number)
        result = g.judge(g.board["best_clue"])
        assert result["score"] == 3 and not result["lost"] and g.refusal(g.board["best_clue"]) is None, g.board


def test_one_clue_a_clue_that_picks_the_trap_loses(one_clue, press):
    g = one_clue
    g.start_board(0)
    g.total = g.rounds = 0
    clue = next(w for w in g.meanings.words if g.refusal(w) is None and g.board["trap"] in g.judge(w)["picks"])
    g.typed = ""
    for key in list(clue) + ["enter"]:
        press(g, key)
    assert g.result["lost"] and g.result["score"] == 0 and g.total == 0 and g.rounds == 1


def test_one_clue_each_kind_of_refusal_has_its_own_sentence(one_clue):
    g = one_clue
    g.start_board(0)
    words = g.board_words()
    holding = next(w for bw in words for w in g.meanings.words if bw in w and w != bw)
    inside = next(w for w in g.meanings.words for bw in words if w in bw and w != bw and len(w) >= 3)
    assert g.refusal("big cat") == g.REFUSAL["space"]
    assert g.refusal("blorp") == g.REFUSAL["unknown"]
    assert g.refusal("   ") == g.REFUSAL["empty"]
    assert g.refusal(g.board["targets"][0]) == g.REFUSAL["board"]
    assert g.refusal(holding) == g.REFUSAL["holds"]
    assert g.refusal(inside) == g.REFUSAL["holds"]
    assert len({g.REFUSAL[k] for k in ("space", "unknown", "board", "holds", "stem", "empty")}) == 6
    # a word with the same stem as a board word, and no containment, on some board
    for number in range(len(g.order)):
        g.start_board(number)
        pair = next(((w, bw) for w in g.meanings.words for bw in g.board_words()
                     if w != bw and bw not in w and w not in bw and g.stem(bw) == g.stem(w)), None)
        if pair:
            assert g.refusal(pair[0]) == g.REFUSAL["stem"], pair
            break


def test_one_clue_a_refused_clue_costs_nothing(one_clue, press):
    g = one_clue
    g.start_board(0)
    total, rounds = g.total, g.rounds
    g.typed = "blorp"
    press(g, "enter")
    assert g.result is None and g.message == g.REFUSAL["unknown"] and (g.total, g.rounds) == (total, rounds)


def test_one_clue_the_bars_drawn_equal_the_closeness_numbers(one_clue):
    g = one_clue
    g.start_board(0)
    result = g.judge(g.board["best_clue"])
    shown = set(result["picks"]) | set(g.board["targets"]) | {g.board["trap"]}
    assert {w for w, _ in result["top"]} == shown
    worst = max(abs(number - g.meanings.closeness(result["clue"], word)) for word, number in result["top"])
    assert worst == 0
    numbers = [number for _, number in result["top"]]
    assert numbers == sorted(numbers, reverse=True)


def test_one_clue_typing_reaches_play_clue_and_r_tries_again(one_clue, press):
    g = one_clue
    g.start_board(0)
    g.total = g.rounds = 0
    best = g.board["best_clue"]
    for key in ["x", "backspace"] + list(best.upper()[:2]) + list(best[2:]):
        press(g, key)
    assert g.typed == best
    press(g, "enter")
    assert g.result["clue"] == best and g.rounds == 1 and g.total == 3
    g.draw()
    shown_board = list(g.layout)
    press(g, "r")
    assert g.result is None and g.layout == shown_board and g.typed == ""
    press(g, "space")                      # nothing yet: no round is over
    g.typed = best
    press(g, "enter")
    press(g, "space")
    assert g.result is None and g.board_number == 1


def test_one_clue_a_missed_word_is_explained(one_clue):
    g = one_clue
    g.start_board(0)
    g.tries = 1                            # a practice try, so the score does not change
    clue = next(w for w in g.meanings.words if g.refusal(w) is None and 0 < g.judge(w)["score"] < 3)
    result = g.play_clue(clue)
    missed = result["missed"]
    assert missed["place"] >= 4 and missed["behind"] in result["picks"] and len(missed["near"]) == 3
    assert "closest to " + missed["word"] in g.why_line()
    g.draw()


# ---- Odd one out
def mine_averages(game, words):
    """The averages, worked out again here with Meanings.closeness."""
    return [sum(game.meanings.closeness(w, o) for o in words if o != w) / 3 for w in words]


def play_round(game, index):
    game.deck = list(game.rounds)
    game.position = index
    game.show_puzzle()


def click_card(game, i, monkeypatch):
    x, y, w, h = game.card_rect(i)
    monkeypatch.setattr(funground, "mouse_x", x + w / 2, raising=False)
    monkeypatch.setattr(funground, "mouse_y", y + h / 2, raising=False)
    game.mouse_clicked()


def test_odd_the_machine_picks_the_lowest_average_and_a_match_scores(odd, press):
    odd.score = odd.streak = odd.best_streak = 0
    play_round(odd, next(i for i, r in enumerate(odd.rounds) if r["kind"] == "clear"))
    mine = mine_averages(odd, odd.words)
    machine = mine.index(min(mine))
    press(odd, str(machine + 1))
    odd.draw()
    assert odd.machine_pick == machine and odd.learner_pick == machine
    assert (odd.score, odd.streak, odd.best_streak) == (1, 1, 1)


def test_odd_a_wrong_pick_does_not_score_and_ends_the_streak(odd, monkeypatch):
    play_round(odd, next(i for i, r in enumerate(odd.rounds) if r["kind"] == "clear"))
    mine = mine_averages(odd, odd.words)
    machine = mine.index(min(mine))
    before = odd.score
    click_card(odd, (machine + 1) % 4, monkeypatch)
    assert odd.score == before and odd.streak == 0 and odd.machine_pick == machine


def test_odd_the_bars_equal_the_averages(odd, monkeypatch):
    checked = 0
    for index in range(0, len(odd.rounds), 4):
        play_round(odd, index)
        click_card(odd, 0, monkeypatch)
        odd.draw()
        expected = mine_averages(odd, odd.words)
        assert len(odd.shown_averages) == 4
        assert max(abs(a - b) for a, b in zip(odd.shown_averages, expected)) < 1e-9
        checked += 1
    assert checked >= 10


def test_odd_the_two_meaning_line_and_the_deck_starting_again(odd, press, monkeypatch):
    play_round(odd, next(i for i, r in enumerate(odd.rounds) if r["kind"] == "two-meaning"))
    click_card(odd, 1, monkeypatch)
    word, meaning_text = [p.strip() for p in odd.puzzle["why"].split(":", 1)]
    assert odd.machine_line() == (f"{word} has two meanings ({meaning_text}). It is close to both groups, "
                                  f"so the machine left out {odd.words[odd.machine_pick]}.")
    play_round(odd, len(odd.rounds) - 1)
    click_card(odd, 0, monkeypatch)
    press(odd, "enter")
    assert odd.position == 0 and len(odd.deck) == len(odd.rounds) == 40


# ---- Meaning dials
def put(game, x, y):
    game.marker[:] = [x, y]
    game.place()


def test_dials_run_without_a_board_and_deal_only_checked_words(dials):
    for _ in range(3):
        dials.draw()
    assert dials.link is None
    with open(PROJECTS / "data" / "dial_words.json", encoding="utf-8") as file:
        checked = json.load(file)["numberbatch"]
    allowed = set(checked.get(dials.X_SCALE, []) + checked.get(dials.Y_SCALE, []))
    assert set(dials.pool) <= allowed and len(dials.deck) == dials.WORDS_A_ROUND


def test_dials_places_fill_0_to_100(dials):
    for places in (dials.place_x, dials.place_y):
        assert min(places.values()) == pytest.approx(0, abs=1e-9)
        assert max(places.values()) == pytest.approx(100, abs=1e-9)


def test_dials_a_marker_on_the_machines_spot_is_distance_0(dials):
    dials.PLAYERS = 1
    dials.new_round()
    dials.word = dials.deck[0]
    before = dials.totals[0]
    put(dials, *dials.machine_spot())
    assert dials.phase == "shown" and dials.totals[0] - before == pytest.approx(0, abs=1e-9)
    dials.draw()


def test_dials_the_opposite_corner_is_the_largest_distance(dials):
    for w in dials.pool:
        sx, sy = dials.place_x[w], dials.place_y[w]
        corner = (0 if sx > 50 else 100, 0 if sy > 50 else 100)
        far = dials.distance(corner, (sx, sy))
        grid = max(dials.distance((gx, gy), (sx, sy)) for gx in range(0, 101, 10) for gy in range(0, 101, 10))
        assert far >= grid - 1e-9


def test_dials_a_round_is_ten_words_and_each_placed_word_stays(dials):
    dials.PLAYERS = 1
    dials.new_round()
    spots = [(15 + 8 * i, 80 - 7 * i) for i in range(dials.WORDS_A_ROUND)]
    for spot in spots:
        put(dials, *spot)
        dials.go_on()
    assert dials.phase == "done"
    assert [dials.answers[w] for w in dials.deck] == [[s] for s in spots]
    dials.draw()
    dials.go_on()
    assert dials.phase == "place" and dials.turn == 0


def test_dials_two_players_place_in_turn(dials, press):
    dials.PLAYERS = 1
    dials.new_round()
    press(dials, "2")
    assert dials.PLAYERS == 2
    dials.word = dials.deck[0]
    spot = dials.machine_spot()
    put(dials, *spot)
    assert dials.phase == "place"
    put(dials, 0, 0)
    assert dials.phase == "shown" and dials.totals[0] < 1e-9
    assert dials.totals[1] == pytest.approx(dials.distance((0, 0), spot))
    dials.PLAYERS = 1


# ---- Meaning steps
def stand_at_start(game, pair):
    game.pair = pair
    game.route, game.steps, game.won, game.lost = [pair["start"]], 0, False, False
    game.options = game.options_for(pair["start"])


def test_steps_the_five_closest_leave_out_near_copies_and_hidden_words(steps):
    meanings = steps.meanings
    for pair in steps.pairs[:10]:
        for word in pair["route"]:
            five = meanings.closest(word, 5)
            assert len(five) == 5
            assert not any(meaning.near_copy(word, other) for other in five), (word, five)
            assert not any(other in meanings.hidden for other in five)
            numbers = [meanings.closeness(word, other) for other in five]
            assert numbers == sorted(numbers, reverse=True)


def test_steps_every_stored_route_wins_in_the_shortest_steps(steps):
    for pair in steps.pairs:
        stand_at_start(steps, pair)
        taken = [steps.step_to(w) for w in pair["route"][1:]]
        assert all(taken) and steps.won and steps.steps == pair["shortest"] and steps.route == pair["route"], pair


def test_steps_a_word_that_is_not_among_the_five_changes_nothing(steps):
    pair = steps.pairs[0]
    stand_at_start(steps, pair)
    steps.step_to(pair["route"][1])
    before = (list(steps.route), steps.steps, steps.won)
    shown = [w for w, _ in steps.options]
    outsider = next(w for w in steps.meanings.words if w not in shown and w != steps.route[-1])
    assert steps.step_to(outsider) is False
    assert (steps.route, steps.steps, steps.won) == before


def test_steps_back_adds_a_step_and_does_nothing_on_the_start_word(steps):
    pair = steps.pairs[0]
    stand_at_start(steps, pair)
    assert steps.back() is False and steps.steps == 0
    steps.step_to(pair["route"][1])
    assert steps.back() is True and steps.route == [pair["start"]] and steps.steps == 2
    assert steps.back() is False and steps.steps == 2


def test_steps_the_numbers_shown_are_the_closeness(steps):
    for pair in steps.pairs[:10]:
        for word in pair["route"]:
            for other, number in steps.options_for(word):
                assert number == steps.meanings.closeness(word, other)


def test_steps_the_step_limit_and_the_verdicts(steps, press, monkeypatch):
    pair = steps.pairs[0]
    stand_at_start(steps, pair)
    for w in pair["route"][1:]:
        steps.step_to(w)
    assert steps.won and steps.verdict().startswith("Perfect")
    stand_at_start(steps, pair)
    steps.step_to(pair["route"][1])
    steps.back()                           # two steps spent going nowhere
    for w in pair["route"][1:]:
        steps.step_to(w)
    assert steps.won and "2 more than the shortest" in steps.verdict()
    steps.draw()
    stand_at_start(steps, pair)
    while not steps.lost and steps.steps < 50:
        steps.step_to(pair["route"][1]) if len(steps.route) == 1 else steps.back()
    assert steps.lost and steps.steps == pair["shortest"] + steps.SPARE_STEPS
    assert steps.verdict().startswith("Out of steps")
    assert steps.step_to(steps.options[0][0]) is False and steps.back() is False
    steps.draw()


def test_steps_key_1_and_a_click_both_step(steps, press, monkeypatch):
    stand_at_start(steps, steps.pairs[0])
    steps.draw()
    press(steps, "1")
    steps.draw()
    _, x, y, _, _ = next(r for r in steps.rects if r[0] == "pick2")
    monkeypatch.setattr(funground, "mouse_x", x + 5, raising=False)
    monkeypatch.setattr(funground, "mouse_y", y + 5, raising=False)
    steps.mouse_clicked()
    assert len(steps.route) == 3 and steps.steps == 2
