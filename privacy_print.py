"""Desk for synthetic editorial pages, revisions, and circulation history."""
import argparse
import json
import sqlite3


def newsroom(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript("""
        CREATE TABLE IF NOT EXISTS page (
            edition TEXT, revision TEXT, column_name TEXT, content TEXT NOT NULL,
            PRIMARY KEY (edition, revision, column_name)
        );
        CREATE TABLE IF NOT EXISTS circulation (
            entry INTEGER PRIMARY KEY,
            edition TEXT, revision TEXT, column_name TEXT, destination TEXT NOT NULL,
            FOREIGN KEY (edition, revision, column_name) REFERENCES page
        );
    """)
    return db


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="newsroom.db")
    actions = parser.add_subparsers(dest="action", required=True)
    for name, arguments in (("compose", ("edition", "revision", "column_name", "content")),
                            ("circulate", ("edition", "revision", "column_name", "destination")),
                            ("show", ("edition", "revision"))):
        sub = actions.add_parser(name)
        for argument in arguments:
            sub.add_argument(argument)
    args = parser.parse_args()
    revision = (args.edition, args.revision)
    with newsroom(args.db) as db:
        if args.action == "compose":
            db.execute("INSERT INTO page VALUES (?, ?, ?, ?)", (*revision, args.column_name, args.content))
        elif args.action == "circulate":
            db.execute("INSERT INTO circulation(edition,revision,column_name,destination) VALUES (?,?,?,?)",
                       (*revision, args.column_name, args.destination))
        columns = db.execute("SELECT * FROM page WHERE edition=? AND revision=? ORDER BY column_name", revision)
        runs = db.execute("SELECT * FROM circulation WHERE edition=? AND revision=? ORDER BY entry", revision)
        print(json.dumps({"columns": [dict(row) for row in columns],
                          "circulation": [dict(row) for row in runs]}))


if __name__ == "__main__":
    main()
