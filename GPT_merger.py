#!/usr/bin/env python3
from pathlib import Path
from PyPDF2 import PdfMerger
import argparse, sys

def find_pdfs(folder: Path, ignore_prefix=("merged",)):
    pdfs = []
    for p in folder.iterdir():
        if p.is_file() and p.suffix.lower() == ".pdf":
            if not any(p.name.lower().startswith(pref.lower()) for pref in ignore_prefix):
                pdfs.append(p)
    return sorted(pdfs, key=lambda x: x.name.lower())

def merge_all(pdfs, out_path: Path):
    if not pdfs:
        print("Keine Eingabe-PDFs gefunden."); return
    merger = PdfMerger()
    try:
        for f in pdfs:
            merger.append(str(f))
        merger.write(str(out_path))
        print(f"OK: {len(pdfs)} PDFs → {out_path.name}")
    finally:
        merger.close()

def merge_pairs(pdfs, out_dir: Path, prefix="merged_", pad=None):
    if len(pdfs) < 2:
        print("Weniger als zwei PDFs – nichts zu paaren."); return
    out_dir.mkdir(parents=True, exist_ok=True)
    n_pairs = len(pdfs) // 2
    if pad is None:
        pad = len(str(n_pairs))
    idx = 1
    for i in range(0, len(pdfs)-1, 2):
        a, b = pdfs[i], pdfs[i+1]
        out_path = out_dir / f"{prefix}{str(idx).zfill(pad)}.pdf"
        merger = PdfMerger()
        try:
            merger.append(str(a))
            merger.append(str(b))
            merger.write(str(out_path))
            print(f"[{idx}/{n_pairs}] {a.name} + {b.name} → {out_path.name}")
        finally:
            merger.close()
        idx += 1
    if len(pdfs) % 2 == 1:
        rest = pdfs[-1]
        print(f"Hinweis: Ungerade Anzahl, übrig: {rest.name} (nicht gemerged).")

def main():
    ap = argparse.ArgumentParser(description="PDFs automatisch mergen (alle oder paarweise).")
    ap.add_argument("-d","--dir", default=".", help="Ordner mit PDFs (Standard: aktueller Ordner)")
    ap.add_argument("-m","--mode", choices=["all","pairs"], default="all",
                    help="Merge-Modus: 'all' (alle zu einer) oder 'pairs' (1&2, 3&4, ...)")
    ap.add_argument("-o","--output", default="mergedPdf.pdf",
                    help="Ausgabe-Datei (nur für mode=all)")
    ap.add_argument("--out-dir", default="merged_out",
                    help="Ausgabe-Ordner (nur für mode=pairs)")
    ap.add_argument("--prefix", default="merged_", help="Prefix für Paar-Ausgaben")
    ap.add_argument("--pad", type=int, default=None, help="Ziffern-Padding für Paar-Indizes")
    args = ap.parse_args()

    folder = Path(args.dir).expanduser().resolve()
    if not folder.exists():
        print(f"Ordner nicht gefunden: {folder}", file=sys.stderr); sys.exit(1)

    pdfs = find_pdfs(folder, ignore_prefix=("merged",))
    if not pdfs:
        print("Keine passenden PDFs gefunden."); sys.exit(0)

    if args.mode == "all":
        merge_all(pdfs, folder / args.output)
    else:
        merge_pairs(pdfs, folder / args.out_dir, prefix=args.prefix, pad=args.pad)

if __name__ == "__main__":
    main()
