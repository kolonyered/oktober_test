#!/usr/bin/env python3
from pathlib import Path
import argparse, csv, sys, time, uuid

def list_pdfs(folder: Path, sort_by: str):
    pdfs = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]
    if sort_by == "name":
        pdfs.sort(key=lambda p: p.name.lower())
    elif sort_by == "mtime":
        pdfs.sort(key=lambda p: p.stat().st_mtime)
    else:
        raise ValueError("sort_by muss 'name' oder 'mtime' sein.")
    return pdfs

def two_phase_rename(pairs, dry_run=False):
    """pairs: list of (src_path, final_path)"""
    # 1) temp rename to avoid collisions
    temp_map = {}
    for src, dst in pairs:
        tmp = src.with_name(f".tmp_ren_{uuid.uuid4().hex}.pdf")
        if dry_run:
            print(f"[DRY] {src.name}  ->(tmp)->  {tmp.name}")
        else:
            src.rename(tmp)
        temp_map[tmp] = dst

    # 2) final rename
    for tmp, dst in temp_map.items():
        if dst.exists() and tmp != dst:
            # sehr selten, aber sichern
            raise FileExistsError(f"Zieldatei existiert bereits: {dst}")
        if dry_run:
            print(f"[DRY] {tmp.name}  ->  {dst.name}")
        else:
            tmp.rename(dst)

def main():
    ap = argparse.ArgumentParser(description="PDFs in 'pdf1.pdf', 'pdf2.pdf', ... umbenennen.")
    ap.add_argument("folder", nargs="?", default=".", help="Ordner mit PDFs (Standard: aktueller Ordner)")
    ap.add_argument("--prefix", default="pdf", help="Namenspräfix (Standard: pdf)")
    ap.add_argument("--start", type=int, default=1, help="Startindex (Standard: 1)")
    ap.add_argument("--sort", choices=["name","mtime"], default="name", help="Sortierung: name oder mtime")
    ap.add_argument("--dry-run", action="store_true", help="Nur anzeigen, nichts umbenennen")
    ap.add_argument("--pad", type=int, default=None, help="Ziffern auffüllen (z.B. 3 -> pdf001.pdf)")
    ap.add_argument("--log", default="rename_log.csv", help="Datei für die Umbenennungs-Liste")
    args = ap.parse_args()

    folder = Path(args.folder).expanduser().resolve()
    if not folder.exists():
        print(f"Ordner nicht gefunden: {folder}", file=sys.stderr); sys.exit(1)

    pdfs = list_pdfs(folder, args.sort)
    if not pdfs:
        print("Keine PDFs gefunden."); sys.exit(0)

    count = len(pdfs)
    pad = args.pad if args.pad is not None else len(str(args.start + count - 1))

    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
    pairs = []
    for i, src in enumerate(pdfs, start=args.start):
        target_name = f"{args.prefix}{str(i).zfill(pad)}.pdf"
        dst = src.with_name(target_name)
        pairs.append((src, dst))

    # Prüfen, ob sich das Ziel bereits exakt deckt (z.B. schon richtig benannt)
    pairs = [(s, d) for (s, d) in pairs if s.name != d.name]
    if not pairs:
        print("Alles bereits passend benannt."); sys.exit(0)

    # Log schreiben
    if not args.dry_run:
        with open(folder / args.log, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["timestamp", "source", "target", "sort", "prefix", "start", "pad"])
            for (s, d) in pairs:
                w.writerow([timestamp, s.name, d.name, args.sort, args.prefix, args.start, pad])

    # Umbenennen (zweiphasig gegen Kollisionen)
    try:
        two_phase_rename(pairs, dry_run=args.dry_run)
    except Exception as e:
        print(f"Fehler: {e}", file=sys.stderr); sys.exit(2)

    print(("(DRY RUN) " if args.dry_run else "") + f"Fertig: {len(pairs)} PDFs verarbeitet.")
    if not args.dry_run:
        print(f"Protokoll: {folder / args.log}")

if __name__ == "__main__":
    main()
