"""Fetch pinned BDG2 Git LFS objects. Existing files must pass verification."""
import hashlib
from pathlib import Path
from urllib.request import urlopen
import shutil

REV = '9b97ccbe90096aff42ed4fd6493bf7ae692d7118'
BASE = f'https://media.githubusercontent.com/media/buds-lab/building-data-genome-project-2/{REV}/data/'
FILES = {
    'metadata/metadata.csv': '992d0b29f24f96ad4332bc4dbb534b7bdd7dd2689aad093f94e93068ecddca02',
    'weather/weather.csv': 'a8189f1c6acdf3b9933a9e6354b8e7c1278cd56a7075929623a17565d44f04bd',
    'meters/cleaned/electricity_cleaned.csv': 'b6ffc9b4dfcefe5c753594730a08ae822b0d50fec6815abb8f185591e6c630a3'
}


def verify(download=False):
    for key, digest in FILES.items():
        dest = Path('datasets/raw') / Path(key).name
        tmp = dest.with_suffix('.part')
        if not dest.exists() and download:
            with urlopen(BASE + key, timeout=120) as reader, tmp.open('wb') as writer:
                shutil.copyfileobj(reader, writer)
        source = dest if dest.exists() or not download else tmp
        with source.open('rb') as fp:
            if hashlib.file_digest(fp, 'sha256').hexdigest() != digest:
                raise ValueError(f'Checksum mismatch for {source}')
        if source == tmp:
            tmp.replace(dest)


if __name__ == '__main__':
    verify(True)
