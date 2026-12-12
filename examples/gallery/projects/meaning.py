"""How close two words are in meaning, in plain Python. A second file that the word games import.

This is not an example of its own. The games import it with from meaning import Meanings. Keep it in the same folder as
the games, with the data folder beside it.

A model made the numbers: every word in data/words.txt has a list of them, its vector, kept as whole numbers from -127
to 127 in data/vectors_numberbatch.bin (one byte each, word after word). The model is ConceptNet Numberbatch. This file
does only sums. The closeness of two words is the dot product of their two lists, each scaled to length 1: multiply the
numbers in pairs and add them up, the same sum as the neuron's in Lemon or orange. It is about 0 for words with nothing
in common, and 1 for the same word.

    meanings = Meanings()                 # or Meanings(clues=CLUE_FILES) to know 20,000 more words
    meanings.closeness("lion", "tiger")   # a number from about 0 to 1
    meanings.closest("lion", 5)           # the five closest words, without near-copies such as "lions"

One clue also gives the files of its clue dictionary (20,000 more everyday words, CLUE_FILES in 12_one_clue.py), so
the machine knows those words too and a player may type them. They are named in One clue, not here, so the other games
never load them (in Play, a game's files are fetched when it opens). The games still choose and show only the words
of words.txt.

Some words are hidden (data/hidden.txt: a rude second meaning, a hurtful word, or a word that is a poor clue). They are
never shown as a neighbour. closest() skips them, and left_out() says whether it did, so a game can say "some words
are left out". A player may still type one as a clue.

The big files are not kept with funground. The first time a game needs them, fetch() downloads them from the Hugging
Face Hub, checks them and keeps them in data/. After that the game works offline. To fetch every game's files before
you play, run python meaning.py once.

The word numbers are from ConceptNet Numberbatch 19.08, by Luminoso Technologies, Inc. (CC BY-SA 4.0). The files in
data/ are a changed copy of them (8-bit whole numbers, for the words of the games), so they carry CC BY-SA 4.0 too.
"""
import ast
import glob
import hashlib
import os
from array import array
from operator import mul
from urllib.request import Request, urlopen

HERE = os.path.dirname(os.path.abspath(__file__))

# Where the four big files come from: the Hub repository, pinned to the commit that holds them (uploaded 12 Dec 2026).
HUB = "https://huggingface.co/funground-hq/word-games-numberbatch/resolve/"
REVISION = "b03e70bad98936200f099ad325e1e55e5ac3c04f"

# Each file every game needs, by its path beside this file: (its size in bytes, its SHA-256). A file is kept only if
# both are right. One clue's dictionary is in the same form, in 12_one_clue.py.
FILES = {
    "data/words.txt": (13045, "e76ee4a14daaaf73144b0d3890243a2fea3164d2923cabe5a3e0f762ec4ccfa6"),
    "data/vectors_numberbatch.bin": (611700, "3e329f380a81964633234841c70c64bdcfd179c325d63ef4f19ad4e977a90a3c"),
}

_open = urlopen        # the tests put a fake in its place, so they never use the network
checked = set()        # the files whose SHA-256 has been checked in this run

ENDINGS = [("ness", ""), ("ing", ""), ("est", ""), ("ies", "y"), ("ied", "y"), ("ed", ""), ("er", ""), ("ly", ""),
           ("es", ""), ("s", "")]


def size_text(size):
    """A size for people: 13 KB, or 0.6 MB."""
    if size < 100_000:
        return "%d KB" % round(size / 1000)
    return "%.1f MB" % (size / 1_000_000)


def sha256_of(path):
    """The SHA-256 of a file, as text."""
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1_000_000), b""):
            digest.update(block)
    return digest.hexdigest()


def have(path, name, files=FILES):
    """True if the file is there, with the right size and (checked once in each run) the right SHA-256."""
    size, sha = files[name]
    if not os.path.isfile(path) or os.path.getsize(path) != size:
        return False
    if path not in checked:
        if sha256_of(path) != sha:
            return False
        checked.add(path)
    return True


def download(name, path, files=FILES):
    """Download one file from the Hub and keep it at path, only if it is the right file."""
    size, sha = files[name]
    url = HUB + REVISION + "/" + name.split("/")[-1]
    print("Downloading the word numbers (%s), once: after this the game works offline." % size_text(size))
    request = Request(url, headers={"User-Agent": "funground-word-games"})
    try:
        with _open(request, timeout=30) as response:
            data = response.read()
    except OSError as error:               # no network, a timeout or a refusal
        raise ConnectionError("The word numbers (%s) are not on this computer yet, and they could not be "
                              "downloaded (%s). Run the game once while you are online. After that it uses the copy "
                              "in data/." % (name.split("/")[-1], error)) from error
    part = path + ".part"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    try:
        with open(part, "wb") as file:
            file.write(data)
        if len(data) != size or hashlib.sha256(data).hexdigest() != sha:
            raise ValueError("The download of %s is not the file it should be (its size or its SHA-256 is wrong), "
                             "so it was not kept." % name.split("/")[-1])
        os.replace(part, path)
    finally:
        if os.path.exists(part):           # never leave a .part file behind
            os.remove(part)
    checked.add(path)


def fetch(name, folder=HERE, files=FILES):
    """The path of the file called name (such as "data/words.txt"), downloading it first if it is not there. files is
    the table that gives its size and SHA-256."""
    path = os.path.join(folder, *name.split("/"))
    if not have(path, name, files):
        download(name, path, files)
    return path


def every_file(folder=HERE):
    """FILES and the CLUE_FILES table of each game beside this file, in one table: what python meaning.py fetches."""
    found = dict(FILES)
    for game in sorted(glob.glob(os.path.join(folder, "*.py"))):
        with open(game, encoding="utf-8") as file:
            for part in ast.parse(file.read()).body:
                if isinstance(part, ast.Assign) and [getattr(t, "id", "") for t in part.targets] == ["CLUE_FILES"]:
                    found.update(ast.literal_eval(part.value))
    return found


def stem(word):
    """A small rule for a word's stem: one ending off, i to y, a doubled last letter once, no final e."""
    w = word.lower()
    for end, put in ENDINGS:
        if w.endswith(end) and len(w) - len(end) >= 3:
            w = w[: len(w) - len(end)] + put
            break
    if w.endswith("i"):
        w = w[:-1] + "y"
    if len(w) > 3 and w[-1] == w[-2] and w[-1] not in "aeiouls":
        w = w[:-1]
    if w.endswith("e") and len(w) > 3:
        w = w[:-1]
    return w


def near_copy(a, b):
    """Two words that are nearly the same word: one holds the other (rain, train), or they share a stem (run, running)."""
    return a in b or b in a or stem(a) == stem(b)


def read_words(path):
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def read_vectors(path, words):
    """Each word's list of numbers, from a file of whole numbers -127 to 127, one byte each, word after word."""
    with open(path, "rb") as f:
        numbers = array("b", f.read())
    size = len(numbers) // len(words)
    return {w: numbers[i * size:(i + 1) * size] for i, w in enumerate(words)}


class Meanings:
    def __init__(self, clues=None, folder=HERE):
        """clues, if given, is a table like FILES with a clue dictionary: a words file (.txt) and its vectors (.bin)."""
        self.words = read_words(fetch("data/words.txt", folder))
        self.vectors = read_vectors(fetch("data/vectors_numberbatch.bin", folder), self.words)
        if clues:
            words_name = [name for name in clues if name.endswith(".txt")][0]
            vectors_name = [name for name in clues if name.endswith(".bin")][0]
            clue_words = read_words(fetch(words_name, folder, clues))
            self.vectors.update(read_vectors(fetch(vectors_name, folder, clues), clue_words))
        self.lengths = {w: sum(map(mul, v, v)) ** 0.5 for w, v in self.vectors.items()}
        hidden_file = os.path.join(folder, "data/hidden.txt")
        self.hidden = set(read_words(hidden_file)) if os.path.exists(hidden_file) else set()
        self.skipped = {}

    def knows(self, word):
        return word in self.vectors

    def closeness(self, a, b):
        """The dot product of the two words' vectors, each scaled to length 1."""
        return sum(map(mul, self.vectors[a], self.vectors[b])) / (self.lengths[a] * self.lengths[b])

    def closest(self, word, n=5):
        """The n words closest to word, closest first, leaving out the word itself, its near-copies and hidden words."""
        scored = sorted(((self.closeness(word, other), other) for other in self.words
                         if not near_copy(word, other)), reverse=True)
        shown = [other for _, other in scored if other not in self.hidden][:n]
        self.skipped[word, n] = any(other in self.hidden for _, other in scored[:n])
        return shown

    def left_out(self, word, n=5):
        """True if closest(word, n) skipped a hidden word that would have been among the n."""
        if (word, n) not in self.skipped:
            self.closest(word, n)
        return self.skipped[word, n]


if __name__ == "__main__":
    table = every_file()
    for file_name in table:
        fetch(file_name, files=table)
    print("The word numbers are in the data folder.")
