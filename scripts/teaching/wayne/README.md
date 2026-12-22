# Wayne State faculty archive, 22 December 2026

[Department index and evidence guide](https://github.com/isomorphisms/flexible-pipes/tree/blackball/teaching-statements-wayne-2026-12-22/scripts/teaching/wayne)

The 34 parts in [sealed](sealed) contain one authenticated, encrypted ZIP. It holds 1,815 distinct captures, their searchable text, an offline index and four tab-separated tables. Some originals include personal contact details. Keep the key and the reading copy private. This branch keeps the large files separate from the research tables.

[restore.py](restore.py) accepts the sealed directory and a path to the key supplied inside the private reading copy. It requires Python 3 and cryptography. It verifies the archive and every document against its captured SHA-256 digest. The optional --output argument names a new ZIP. Without it the program verifies in memory.

The SHA-256 digest of the concatenated sealed parts in numeric order is `127c5114c4af025ce06d29096bb224f1f8ccb4db7647cfb2801d32ef188085c2`. The archive contains the source bytes and text derivatives. It does not contain the key.
