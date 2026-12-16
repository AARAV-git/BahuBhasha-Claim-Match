"""01_prepare.py: Convert IN22-Gen_test.csv to Unicode-NFC long-format CSV with dev/test split."""

import hashlib
import pathlib

import pandas as pd

from backend.core.script_detect import lang_for_column
from backend.db.repo import norm, thash

RAW_PATH = pathlib.Path("data/raw/IN22-Gen_test.csv")
OUT_PATH = pathlib.Path("data/processed/long_format.csv")


def prepare(raw_path: pathlib.Path = RAW_PATH, out_path: pathlib.Path = OUT_PATH) -> pd.DataFrame:
    df = pd.read_csv(raw_path)
    lang_cols = [c for c in df.columns if len(c) == 8 and c[3] == "_"]

    rows = []
    for sid, row in df.iterrows():
        # Split deterministically by context so all translations of a sentence stay on one side
        split = (
            "dev"
            if int(hashlib.md5(str(row["context"]).encode("utf-8")).hexdigest(), 16) % 2 == 0
            else "test"
        )
        domain = str(row.get("domain", ""))
        source = str(row.get("source", ""))
        for col in lang_cols:
            val = row[col]
            if isinstance(val, str) and val.strip():
                lang_code, script = lang_for_column(col)
                clean = norm(val)
                rows.append(
                    {
                        "sentence_id": int(sid),
                        "lang_code": lang_code,
                        "script": script,
                        "domain": domain,
                        "source": source,
                        "split": split,
                        "sentence": clean,
                        "text_hash": thash(clean),
                    }
                )

    out_df = pd.DataFrame(rows)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_df.to_csv(out_path, index=False, encoding="utf-8")
    return out_df


if __name__ == "__main__":
    result = prepare()
    print(f"Prepared {len(result)} rows -> {OUT_PATH}")
