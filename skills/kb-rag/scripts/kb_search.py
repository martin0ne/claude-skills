#!/usr/bin/env python3
"""kb-rag — lexical retrieval (BM25) with provenance over a folder of documents.

Pure stdlib, zero API cost. Designed for Claude Code: Claude calls `search`,
gets top-k chunks with file:line provenance, and synthesizes an answer ONLY
from the returned chunks, citing sources.

Usage:
  kb_search.py search <folder> "query" [-k 5] [--full] [--json] [--ext .md .txt]
  kb_search.py index  <folder> [--ext .md .txt]     # force rebuild of the cache
  kb_search.py stats  <folder>                      # corpus overview

Index cache: <folder>/.kb-rag-index.json (auto-rebuilt when files change).
"""

import argparse
import json
import math
import os
import re
import sys
import unicodedata

INDEX_NAME = ".kb-rag-index.json"
DEFAULT_EXTS = {".md", ".txt", ".rst", ".csv", ".org", ".adoc"}
SKIP_DIRS = {".git", "node_modules", ".obsidian", "__pycache__", ".venv", "venv",
             "dist", "build", ".smart-env", ".trash", ".health"}
MAX_FILE_BYTES = 2 * 1024 * 1024
CHUNK_MAX_LINES = 50
CHUNK_MAX_WORDS = 450
PREFIX_MIN = 5  # min shared prefix length for inflection-tolerant matching (Polish)

WORD_RE = re.compile(r"\w+", re.UNICODE)


def tokenize(text):
    text = unicodedata.normalize("NFC", text.lower())
    return [t for t in WORD_RE.findall(text) if len(t) >= 2]


def collect_files(folder, exts):
    files = {}
    for root, dirs, names in os.walk(folder):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for name in names:
            if name.startswith("."):
                continue
            if os.path.splitext(name)[1].lower() not in exts:
                continue
            path = os.path.join(root, name)
            try:
                st = os.stat(path)
            except OSError:
                continue
            if st.st_size > MAX_FILE_BYTES:
                continue
            files[os.path.relpath(path, folder)] = st.st_mtime
    return files


def chunk_file(folder, relpath):
    """Split a file into chunks at markdown headings / size limits.

    Returns list of (start_line, end_line, text) with 1-based inclusive lines.
    """
    path = os.path.join(folder, relpath)
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return []

    chunks = []
    buf, buf_words, start = [], 0, 1
    for i, line in enumerate(lines, start=1):
        is_heading = line.startswith("#")
        if buf and (is_heading or len(buf) >= CHUNK_MAX_LINES or buf_words >= CHUNK_MAX_WORDS):
            text = "\n".join(buf).strip()
            if text:
                chunks.append((start, i - 1, text))
            buf, buf_words, start = [], 0, i
        buf.append(line)
        buf_words += len(line.split())
    text = "\n".join(buf).strip()
    if text:
        chunks.append((start, len(lines), text))
    return chunks


def build_index(folder, exts):
    files = collect_files(folder, exts)
    chunks, df = [], {}
    for relpath in sorted(files):
        for start, end, text in chunk_file(folder, relpath):
            tokens = tokenize(text)
            if not tokens:
                continue
            tf = {}
            for t in tokens:
                tf[t] = tf.get(t, 0) + 1
            for t in tf:
                df[t] = df.get(t, 0) + 1
            chunks.append({"file": relpath, "start": start, "end": end,
                           "len": len(tokens), "tf": tf})
    n = len(chunks)
    avgdl = (sum(c["len"] for c in chunks) / n) if n else 0.0
    return {"version": 1, "exts": sorted(exts), "files": files,
            "chunks": chunks, "df": df, "N": n, "avgdl": avgdl}


def load_or_build(folder, exts, force=False):
    index_path = os.path.join(folder, INDEX_NAME)
    if not force and os.path.exists(index_path):
        try:
            with open(index_path, encoding="utf-8") as f:
                idx = json.load(f)
            if (idx.get("version") == 1 and set(idx.get("exts", [])) == exts
                    and idx.get("files") == collect_files(folder, exts)):
                return idx, False
        except (json.JSONDecodeError, OSError):
            pass
    idx = build_index(folder, exts)
    try:
        with open(index_path, "w", encoding="utf-8") as f:
            json.dump(idx, f, ensure_ascii=False)
    except OSError as e:
        print(f"warning: could not write index cache: {e}", file=sys.stderr)
    return idx, True


def expand_term(q, vocabulary):
    """Inflection-tolerant matching: exact, or shared prefix >= PREFIX_MIN chars."""
    if len(q) < PREFIX_MIN:
        return {q} if q in vocabulary else set()
    matches = set()
    for t in vocabulary:
        if t == q:
            matches.add(t)
        elif len(t) >= PREFIX_MIN and (t.startswith(q) or q.startswith(t)):
            matches.add(t)
    return matches


def bm25_search(idx, query, k=5, k1=1.5, b=0.75):
    n, avgdl = idx["N"], idx["avgdl"]
    if not n:
        return []
    df, chunks = idx["df"], idx["chunks"]
    scores = [0.0] * n
    for q in set(tokenize(query)):
        terms = expand_term(q, df)
        if not terms:
            continue
        # document frequency of the expanded term group
        group_df = sum(1 for c in chunks if any(t in c["tf"] for t in terms))
        if not group_df:
            continue
        idf = math.log((n - group_df + 0.5) / (group_df + 0.5) + 1.0)
        for i, c in enumerate(chunks):
            tf = sum(c["tf"].get(t, 0) for t in terms)
            if not tf:
                continue
            denom = tf + k1 * (1 - b + b * c["len"] / avgdl)
            scores[i] += idf * (tf * (k1 + 1)) / denom
    ranked = sorted(((s, i) for i, s in enumerate(scores) if s > 0), reverse=True)
    return [(round(s, 3), chunks[i]) for s, i in ranked[:k]]


def chunk_text(folder, chunk):
    path = os.path.join(folder, chunk["file"])
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
        return "\n".join(lines[chunk["start"] - 1:chunk["end"]]).strip()
    except OSError:
        return "(file unreadable — re-run index)"


def snippet(text, query, width=320):
    """Show the region around the first query-term hit."""
    toks = [t for t in tokenize(query) if len(t) >= PREFIX_MIN] or tokenize(query)
    low = text.lower()
    pos = min((low.find(t[:PREFIX_MIN]) for t in toks if low.find(t[:PREFIX_MIN]) >= 0),
              default=0)
    start = max(0, pos - width // 4)
    out = text[start:start + width].strip()
    return ("…" if start else "") + out + ("…" if start + width < len(text) else "")


def cmd_search(args, exts):
    idx, rebuilt = load_or_build(args.folder, exts)
    results = bm25_search(idx, args.query, k=args.k)
    if args.json:
        payload = [{"score": s, "file": c["file"], "lines": f"{c['start']}-{c['end']}",
                    "text": chunk_text(args.folder, c)} for s, c in results]
        print(json.dumps(payload, ensure_ascii=False, indent=1))
        return
    if rebuilt:
        print(f"(index rebuilt: {idx['N']} chunks, {len(idx['files'])} files)\n")
    if not results:
        print("NO MATCHES — say so honestly; do not invent an answer.")
        return
    for rank, (s, c) in enumerate(results, 1):
        text = chunk_text(args.folder, c)
        print(f"[{rank}] score={s}  {c['file']}:{c['start']}-{c['end']}")
        body = text if args.full else snippet(text, args.query)
        print("    " + body.replace("\n", "\n    "))
        print()


def cmd_index(args, exts):
    idx, _ = load_or_build(args.folder, exts, force=True)
    print(f"indexed: {len(idx['files'])} files, {idx['N']} chunks "
          f"(cache: {os.path.join(args.folder, INDEX_NAME)})")


def cmd_stats(args, exts):
    idx, _ = load_or_build(args.folder, exts)
    print(f"files: {len(idx['files'])}  chunks: {idx['N']}  "
          f"vocab: {len(idx['df'])}  avg chunk tokens: {idx['avgdl']:.0f}")
    for f in sorted(idx["files"]):
        print(f"  {f}")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("folder", help="document folder (NOT the Obsidian vault)")
    common.add_argument("--ext", nargs="*", default=None,
                        help=f"extensions to index (default: {sorted(DEFAULT_EXTS)})")

    ps = sub.add_parser("search", parents=[common])
    ps.add_argument("query")
    ps.add_argument("-k", type=int, default=5)
    ps.add_argument("--full", action="store_true", help="print full chunks")
    ps.add_argument("--json", action="store_true")
    sub.add_parser("index", parents=[common])
    sub.add_parser("stats", parents=[common])

    args = p.parse_args()
    if not os.path.isdir(args.folder):
        sys.exit(f"error: not a folder: {args.folder}")
    exts = {e.lower() if e.startswith(".") else "." + e.lower()
            for e in (args.ext or DEFAULT_EXTS)}
    {"search": cmd_search, "index": cmd_index, "stats": cmd_stats}[args.cmd](args, exts)


if __name__ == "__main__":
    main()
