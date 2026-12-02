"""Build the optional WBSM Browser Runtime ZIP from the pinned package manifest."""

import argparse
import hmac
import os
from pathlib import Path
import tempfile
from urllib.parse import urlsplit
from zipfile import ZIP_STORED, ZipFile

from browser_runtime import WINDOWS_X64, _download, _file_digest


def build_zip(output, cache=None):
    output = Path(output).absolute()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".browser-zip-", dir=output.parent) as directory:
        work = Path(directory)
        pending = work / "runtime.zip"
        with ZipFile(pending, "w", ZIP_STORED) as bundle:
            for artifact in (*WINDOWS_X64["artifacts"], WINDOWS_X64["browser"]):
                name = urlsplit(artifact["url"]).path.rsplit("/", 1)[-1]
                staged = work / name
                if cache is not None:
                    with (Path(cache) / name).open("rb") as source, staged.open("xb") as destination:
                        while chunk := source.read(1024 * 1024):
                            destination.write(chunk)
                    if not hmac.compare_digest(_file_digest(staged).hex(), artifact["sha256"]):
                        raise ValueError(f"{name}: cached package SHA-256 mismatch")
                else:
                    _download(artifact, staged, lambda phase, detail: print(f"{phase}: {detail}"))
                bundle.write(staged, name)
                staged.unlink()
        os.replace(pending, output)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cache", type=Path, help="Directory with previously downloaded upstream archives")
    args = parser.parse_args()
    print(build_zip(args.output, args.cache))
