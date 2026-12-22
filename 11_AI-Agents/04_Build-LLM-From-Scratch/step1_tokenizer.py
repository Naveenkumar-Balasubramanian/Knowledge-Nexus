"""Step 1 - Tokenizer: byte-level BPE (the method GPT-2 and most LLMs use), written from scratch.

An LLM never sees letters. It sees token ids. BPE (byte-pair encoding) builds the vocabulary:
  1. start with the 256 possible bytes (so ANY text, any language, can be encoded);
  2. count which pair of neighbouring tokens appears most often, e.g. ("t","h");
  3. give that pair a new id ("th" = 256) and replace it everywhere;
  4. repeat until the vocabulary is big enough.  Frequent words end up as one token.

Run it alone to see a demo:   python step1_tokenizer.py
"""
import json
import re
from collections import Counter
from pathlib import Path

# Split text into "words" first, so merges never glue a word to the next one (GPT-2 does the same).
# Pieces: optional space + letters | optional space + digits | optional space + other symbols | whitespace
SPLIT = re.compile(r" ?[A-Za-z]+| ?[0-9]+| ?[^\sA-Za-z0-9]+|\s+")


def _merge(ids, pair, new_id):
    """Replace every occurrence of `pair` in the list `ids` with `new_id`."""
    out, i = [], 0
    while i < len(ids):
        if i < len(ids) - 1 and ids[i] == pair[0] and ids[i + 1] == pair[1]:
            out.append(new_id)
            i += 2
        else:
            out.append(ids[i])
            i += 1
    return out


class BPETokenizer:
    def __init__(self):
        self.merges: dict[tuple[int, int], int] = {}            # (a, b) -> new id, in learning order
        self.vocab: dict[int, bytes] = {i: bytes([i]) for i in range(256)}
        self._cache: dict[str, list[int]] = {}

    # ------------------------------------------------------------ training
    def train(self, text: str, vocab_size: int, verbose: bool = False) -> None:
        assert vocab_size >= 256
        words = Counter(SPLIT.findall(text))                     # each distinct word once, with its count
        seqs = {w: list(w.encode("utf-8")) for w in words}
        for new_id in range(256, vocab_size):
            pairs = Counter()
            for w, n in words.items():
                s = seqs[w]
                for a, b in zip(s, s[1:]):
                    pairs[(a, b)] += n
            if not pairs:
                break
            best = max(pairs, key=pairs.get)
            self.merges[best] = new_id
            self.vocab[new_id] = self.vocab[best[0]] + self.vocab[best[1]]
            for w in words:
                if len(seqs[w]) > 1:
                    seqs[w] = _merge(seqs[w], best, new_id)
            if verbose and (new_id < 266 or new_id % 64 == 0):
                print(f"  merge {new_id}: {self.vocab[best[0]]!r} + {self.vocab[best[1]]!r} -> {self.vocab[new_id]!r}"
                      f"  (seen {pairs[best]:,} times)")
        self._cache.clear()

    # ------------------------------------------------------------ use
    def _encode_word(self, w: str) -> list[int]:
        if w in self._cache:
            return self._cache[w]
        ids = list(w.encode("utf-8"))
        while len(ids) > 1:
            # apply the merge that was learned EARLIEST among the pairs present (same order as training)
            ranks = [(self.merges.get(p, 1 << 30), p) for p in zip(ids, ids[1:])]
            rank, pair = min(ranks)
            if rank == 1 << 30:
                break
            ids = _merge(ids, pair, rank)
        self._cache[w] = ids
        return ids

    def encode(self, text: str) -> list[int]:
        out = []
        for w in SPLIT.findall(text):
            out.extend(self._encode_word(w))
        return out

    def decode(self, ids) -> str:
        return b"".join(self.vocab[int(i)] for i in ids).decode("utf-8", errors="replace")

    @property
    def size(self) -> int:
        return len(self.vocab)

    # ------------------------------------------------------------ save / load
    def save(self, path: Path) -> None:
        path.write_text(json.dumps({"merges": [[a, b, i] for (a, b), i in self.merges.items()]}))

    @classmethod
    def load(cls, path: Path) -> "BPETokenizer":
        tok = cls()
        for a, b, i in json.loads(Path(path).read_text())["merges"]:
            tok.merges[(a, b)] = i
            tok.vocab[i] = tok.vocab[a] + tok.vocab[b]
        return tok


if __name__ == "__main__":
    sample = ("the secure boot chain checks the signature of the next image. "
              "the boot ROM checks the bootloader, the bootloader checks the kernel. ") * 20
    tok = BPETokenizer()
    print("Training a 300-token vocabulary on a small sample:")
    tok.train(sample, 300, verbose=True)
    s = "the bootloader checks the kernel signature"
    ids = tok.encode(s)
    print(f"\ntext   : {s!r}  ({len(s.encode())} bytes)")
    print(f"tokens : {ids}  ({len(ids)} tokens)")
    print(f"pieces : {[tok.decode([i]) for i in ids]}")
    print(f"decoded: {tok.decode(ids)!r}  round-trip ok = {tok.decode(ids) == s}")
    print(f"emoji/other languages still work: {tok.decode(tok.encode('Öl 🚗 नमस्ते'))!r}")
