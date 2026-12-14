"""Optional public replication. Download into temporary storage, retain aggregates only."""

from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile
import hashlib
import shutil
import subprocess
import sys

SOURCE = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
MEMBER = "online_retail_II.xlsx"
CREDIT = "Daqing Chen · [Online Retail II](https://doi.org/10.24432/C5CG6D) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both worksheets were combined and purchase days aggregated."
ROOT = Path(__file__).resolve().parent


def main():
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        archive = folder / "download.zip"
        digest = hashlib.sha256()
        with urlopen(SOURCE, timeout=90) as source, archive.open("wb") as output:
            if not source.geturl().startswith("https://"):
                raise ValueError("Use a secure source")
            while block := source.read(1024 * 512):
                if output.tell() + len(block) > 100 * 1024**2:
                    raise ValueError("Unexpected archive size")
                digest.update(block)
                output.write(block)
        with ZipFile(archive) as bundle:
            members = [m for m in bundle.infolist() if Path(m.filename).name == MEMBER]
            if len(members) != 1 or members[0].file_size > 350 * 1024**2:
                raise ValueError("Expected a single data file")
            with bundle.open(members[0]) as raw, (folder / MEMBER).open("wb") as out:
                shutil.copyfileobj(raw, out)
        subprocess.run(
            [sys.executable, str(ROOT / "run.py"), "--workbook", MEMBER],
            check=True,
            cwd=folder,
        )
        report = folder / "reports"
        dest = ROOT / "reports" / "public"
        dest.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(report / "chart.png", dest / "chart.png")
        shutil.copyfile(report / "cohorts.png", dest / "cohorts.png")
        content = (report / "results.md").read_text(encoding="utf8")
        trailer = f"\n## Source\n\n{CREDIT}\n\nArchive SHA-256 `{digest.hexdigest()}`\n"
        (dest / "results.md").write_text(content + trailer, encoding="utf8")


if __name__ == "__main__":
    main()
