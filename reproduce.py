"""Print the BitCan glyph table from the verified on-chain Stack reproducer."""

import hashlib
import re
import subprocess
import sys

TXID = "2a5525e24ac3beb36c736aa8de173e3f326d50d128ac7fa0147ea83cef30c133"
# Pin the full transaction, including the witness that carries the Python source.
SHA256 = "35fcfeb5ab4245d900424cee1d6aa74e1587ec11e961ae0f20e70de94cc8950b"


def fold(source):
    # Keep single diagonals on their own side of each square.
    top = ("  ", "\\ ", " /", "\\/")
    bottom = ("  ", "/ ", " \\", "/\\")
    source = source.replace(r"r' \/X'", f"({top!r} if i == 1 else {bottom!r})")
    return source.replace("' -'[n>>i&1]*3", "' -'[n>>i&1]*4")


if __name__ == "__main__":
    if sys.argv[1:] not in (["stack"], ["fold"]):
        sys.exit("Choose stack or fold")
    if not __debug__:
        sys.exit("Disable Python optimization to enable the word list checksum")

    url = f"https://mempool.space/api/tx/{TXID}/hex"
    tx = bytes.fromhex(subprocess.check_output(["curl", "-fsSL", url], text=True))
    if hashlib.sha256(tx).hexdigest() != SHA256:
        sys.exit("Transaction checksum mismatch")

    source, = re.findall(r"print[(][ -~]+", tx.decode("latin1"))
    exec(fold(source) if sys.argv[1] == "fold" else source, {})
