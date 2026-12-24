from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .client import BBDCClient, BBDCError
from .protocol import sign_content, generate_sign
from .session import Session
from .store import DATA_DIR, LocalStore, WordPack
from .sync import sync_progress


def cmd_books(args):
    client = BBDCClient(Session.load_or_guest())
    data = client.get_guest_wordbooks()
    if args.json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    books = data.get("books", [])
    q = (args.query or "").lower()
    shown = 0
    for b in books:
        if q and q not in (b.get("name", "") + b.get("code", "")).lower():
            continue
        print(f"{b.get('code',''):<14} {b.get('name',''):<32} {b.get('count','')!s:>6} 词  v{b.get('version','')}")
        shown += 1
        if args.limit and shown >= args.limit:
            break


def cmd_select(args):
    client = BBDCClient(Session.load_or_guest())
    data = client.get_guest_wordbooks()
    book = next((b for b in data.get("books", []) if b.get("code") == args.code), None)
    if not book:
        print("找不到词书:", args.code, file=sys.stderr)
        return 2
    client.select_wordbook(book)
    plan = client.get_studyplan()
    LocalStore().set_setting("selected_book", book)
    print(json.dumps({"book": {k: book.get(k) for k in ("code", "name", "count", "version")}, "studyplan": plan}, ensure_ascii=False, indent=2))
    return 0


def cmd_plan(args):
    client = BBDCClient(Session.load_or_guest())
    book = LocalStore().get_setting("selected_book") or {"id": 843, "type": 0}
    print(json.dumps(client.get_studyplan(book.get("id", 843), book.get("type", 0)), ensure_ascii=False, indent=2))


def cmd_sync(args):
    client = BBDCClient(Session.load_or_guest())
    store = LocalStore()
    pack = WordPack.load()
    book = store.get_setting("selected_book") or pack.book
    result = sync_progress(client, store, pack, book)
    result.pop("state", None)
    print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_search(args):
    pack = WordPack.load()
    for w in pack.search(args.query, limit=args.limit):
        print(f"{w['word']:<16} {w['phonetic']:<18} {w['short_meaning']}")


def cmd_sign(args):
    params = dict(arg.split("=", 1) for arg in args.params)
    print("content:", sign_content(params))
    print("sign:", generate_sign(params, args.secret))


def main(argv=None):
    p = argparse.ArgumentParser(prog="bbdc", description="BBDC reverse-engineered API client")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("books", help="fetch the official wordbook catalogue")
    b.add_argument("--query", "-q", default="")
    b.add_argument("--limit", type=int, default=0)
    b.add_argument("--json", action="store_true")
    b.set_defaults(fn=cmd_books)
    s = sub.add_parser("select", help="select a wordbook and show its studyplan")
    s.add_argument("code")
    s.set_defaults(fn=cmd_select)
    pl = sub.add_parser("plan", help="fetch the current studyplan")
    pl.set_defaults(fn=cmd_plan)
    sy = sub.add_parser("sync", help="upload local book progress to the official API")
    sy.set_defaults(fn=cmd_sync)
    se = sub.add_parser("search", help="search the local demo dictionary")
    se.add_argument("query")
    se.add_argument("--limit", type=int, default=20)
    se.set_defaults(fn=cmd_search)
    sg = sub.add_parser("sign", help="show the deterministic sign for key=value params")
    sg.add_argument("secret")
    sg.add_argument("params", nargs="+")
    sg.set_defaults(fn=cmd_sign)
    args = p.parse_args(argv)
    try:
        return args.fn(args)
    except BBDCError as e:
        print(f"API error [{e.code}]: {e.message}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main() or 0)
