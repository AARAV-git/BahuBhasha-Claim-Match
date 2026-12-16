"""03_embed.py: Populate embeddings table via ParamClient (resumable)."""

import sqlite3

from backend.clients.param_client import ParamClient
from backend.db import repo


def embed_corpus(db: sqlite3.Connection, batch_size: int = 320) -> int:
    texts = [r[0] for r in db.execute("SELECT sentence FROM texts").fetchall()]
    custom = db.execute("SELECT text_a, text_b FROM custom_pairs").fetchall()
    for ta, tb in custom:
        texts.extend([ta, tb])

    client = ParamClient(db)
    for i in range(0, len(texts), batch_size):
        client.embed(texts[i : i + batch_size], purpose="index")
        print(f"Embedded {min(i + batch_size, len(texts))}/{len(texts)}", flush=True)
    return int(db.execute("SELECT COUNT(*) FROM embeddings").fetchone()[0])


if __name__ == "__main__":
    conn = repo.connect()
    total = embed_corpus(conn)
    print(f"Total cached embeddings: {total}")
