#!/usr/bin/env python3
"""Fetch only the five verified, optional recipe/brush files; never execute them."""
import argparse
from hashlib import sha256
from pathlib import Path
import tempfile
from urllib.request import urlopen

BASE = "https://raw.githubusercontent.com/"
LEMO = "lemomo-ai/lemo-opuscar/439b98af08b04400f8fd8a8dd19cd773c0c96532/"
SHOT = "Vincentwei1021/video-shotcraft/c358f0c84e17d731fd4b16a96b4389675c8dc4bd/"
FILES = {
    "lemo-cat.json":(LEMO+"styleboard/catalog.json","226ee78b33b0aaa64b1250b55b3e7eaa5bddbc0c02118c692448fc07df83e418"),
    "lemo-ink.js":(LEMO+"styles/ink-wash/demo/ink.js","5edbfcd8b53325e4b3107ddb2952cb297636e4c35bab513fbbd0635c5f559e41"),
    "lemo-core.js":(LEMO+"core/lib.js","f6aafa10a156d52b066a39b9445b4d23f3261b326042a92b95bdea4ba71bac24"),
    "shot-library.json":(SHOT+"gallery/api/library.json","1adcdf77a3681eac6f94a3c180dcd52f7483e84f4ac33b8aef013b48a12ed590"),
    "shot-plan.json":(SHOT+"videos/readme-workflow/shot-plan.json","be1a4b6e980f3ee7ae82d32e76b1ecd083ca95e930632167cb7c0292805ba03c"),
}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out",type=Path,help="new directory under an existing parent")
    a=ap.parse_args()
    if a.out.exists() or a.out.is_symlink() or not a.out.parent.is_dir():
        ap.error("choose a new directory under an existing parent")
    with tempfile.TemporaryDirectory(prefix="pen-recipes-",dir=a.out.parent) as td:
        for name,(url,digest) in FILES.items():
            with urlopen(BASE+url,timeout=25) as f:
                data=f.read(3_000_001)
            if len(data)>3_000_000 or sha256(data).hexdigest()!=digest:
                raise ValueError("upstream checksum mismatch: "+name)
            Path(td,name).write_bytes(data)
        a.out.mkdir()
        for name in FILES:
            Path(td,name).rename(a.out/name)
    print(f"Verified {len(FILES)} files in {a.out}; nothing was executed.")

if __name__=="__main__":
    main()
