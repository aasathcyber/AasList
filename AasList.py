#!/usr/bin/env python3
"""
AasList - simple crunch-like wordlist generator (educational / ethical use only)

Features:
- custom charset
- min/max length generation
- mask patterns ( ?l ?u ?d ?s ?c )
- stream to stdout or file
- limit number of entries
"""
from itertools import product
import argparse
import sys
import string
import time

# predefined tokens
TOKENS = {
    '?l': string.ascii_lowercase,
    '?u': string.ascii_uppercase,
    '?d': string.digits,
    '?s': '!@#$%^&*()-_=+[]{};:,.<>?/\\|`~',  # basic symbols
}

def parse_mask(mask_str, custom_charset=None):
    """
    Convert mask like '?l?l?d' or 'ab?d?l' into sequence of charsets.
    If a literal character appears, treat it as fixed-position (single char).
    Use '?c' to insert custom_charset.
    """
    i = 0
    out = []
    while i < len(mask_str):
        if mask_str[i] == '?' and i + 1 < len(mask_str):
            token = mask_str[i:i+2]
            if token == '?c':
                if not custom_charset:
                    raise ValueError("Mask uses ?c but no --custom provided")
                out.append(custom_charset)
            elif token in TOKENS:
                out.append(TOKENS[token])
            else:
                # unknown token, treat literally
                out.append(token)
            i += 2
        else:
            # literal char
            out.append(mask_str[i])
            i += 1
    return out

def generate_from_mask(mask_seq, limit=None):
    """
    mask_seq: list where each element is either:
      - a string of characters (charset)
      - a single fixed character
    This function yields strings.
    """
    # For cartesian product, replace fixed single chars with a 1-element list
    pools = []
    for entry in mask_seq:
        if len(entry) == 1 and entry not in TOKENS.values():
            # fixed char (but careful: some charsets longer than 1 could be length1)
            pools.append([entry])
        else:
            # treat as iterable of characters
            pools.append(list(entry))
    count = 0
    for tup in product(*pools):
        yield ''.join(tup)
        count += 1
        if limit and count >= limit:
            return

def generate_by_length(charset, min_len, max_len, limit=None):
    """
    Generate all words from min_len to max_len (inclusive) using the charset.
    Yields strings. Use limit to stop early.
    """
    count = 0
    for L in range(min_len, max_len + 1):
        for tup in product(charset, repeat=L):
            yield ''.join(tup)
            count += 1
            if limit and count >= limit:
                return

def write_stream(generator, out_handle, chunk=1000):
    """Write items from generator to out_handle in chunks for speed."""
    buf = []
    total = 0
    t0 = time.time()
    for item in generator:
        buf.append(item + "\n")
        if len(buf) >= chunk:
            out_handle.write(''.join(buf))
            out_handle.flush()
            total += len(buf)
            buf = []
    if buf:
        out_handle.write(''.join(buf))
        out_handle.flush()
        total += len(buf)
    t1 = time.time()
    # return total written lines and elapsed time
    return total, t1 - t0

def main():
    p = argparse.ArgumentParser(prog="AasList", description="AasList - simple crunch-like wordlist generator")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--charset', '-c', help="Characters to use (e.g. abc123) along with --min/--max", type=str)
    group.add_argument('--mask', '-m', help="Mask pattern e.g. '?l?l?d?d' or 'admin?d?d'", type=str)
    p.add_argument('--min', type=int, default=1, help="Minimum length (with --charset)")
    p.add_argument('--max', type=int, default=4, help="Maximum length (with --charset)")
    p.add_argument('--custom', help="Custom charset for ?c token in mask", default=None)
    p.add_argument('--outfile', '-o', help="Write output to file (default stdout)", default=None)
    p.add_argument('--limit', '-n', type=int, help="Stop after N entries", default=None)
    p.add_argument('--chunk', type=int, default=1000, help="Write chunk size (lines) for buffered output")
    p.add_argument('--show-count', action='store_true', help="Show an estimated count (may be huge) then exit")
    args = p.parse_args()

    out = sys.stdout
    if args.outfile:
        try:
            out = open(args.outfile, 'w', buffering=1)
        except Exception as e:
            print("Error opening outfile:", e, file=sys.stderr)
            sys.exit(1)

    try:
        if args.mask:
            mask_seq = parse_mask(args.mask, args.custom)
            # estimate count for show-count
            est = 1
            for e in mask_seq:
                # treat fixed char as 1
                est *= len(e)
            if args.show_count:
                print(est)
                return
            generator = generate_from_mask(mask_seq, limit=args.limit)
        else:
            # charset mode
            if not args.charset:
                raise ValueError("Must provide --charset with charset mode")
            cs = list(args.charset)
            # quick estimate
            est = sum(len(cs) ** L for L in range(args.min, args.max + 1))
            if args.show_count:
                print(est)
                return
            generator = generate_by_length(cs, args.min, args.max, limit=args.limit)

        written, elapsed = write_stream(generator, out, chunk=args.chunk)
        # If writing to stdout (a pipe), don't print final stats to avoid screwing pipe output.
        if args.outfile:
            print(f"Done. Wrote ~{written} chunks (chunk size {args.chunk}). Time: {elapsed:.2f}s")
    finally:
        if args.outfile and out is not sys.stdout:
            out.close()

if __name__ == "__main__":
    main()
