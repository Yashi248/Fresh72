"""Build the board_sweep.js pool from companies.csv.

Usage:
    python make_pool.py path/to/companies.csv            # prints the JS line to paste
    python make_pool.py path/to/companies.csv --workday  # prints Workday hosts instead

Rows with Daily Check = "Yes" and ATS in greenhouse/ashby/lever/smartrecruiters
become "g:slug", "a:slug", "l:slug", "s:slug".
"""
import csv
import re
import sys

PREFIX = {"greenhouse": "g", "ashby": "a", "lever": "l", "smartrecruiters": "s"}


def main():
    path = sys.argv[1]
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    if "--workday" in sys.argv:
        seen = set()
        for r in rows:
            m = re.match(r"https://([a-z0-9-]+)\.(wd\d+)\.myworkdayjobs\.com/(?:[a-z]{2}-[A-Z]{2}/)?([^/?#]+)",
                         r.get("Careers URL", ""), re.I)
            if m and (m.group(1).lower(), m.group(3).lower()) not in seen:
                seen.add((m.group(1).lower(), m.group(3).lower()))
                print(f"https://{m.group(1)}.{m.group(2)}.myworkdayjobs.com/robots.txt#{m.group(3)}   ({r['Company']})")
        return
    pool = [f"{PREFIX[r['ATS'].lower()]}:{r['Board Slug']}"
            for r in rows
            if r.get("Daily Check") == "Yes" and r.get("ATS", "").lower() in PREFIX and r.get("Board Slug")]
    print(f"// {len(pool)} boards")
    print('window.POOL = "' + ",".join(pool) + '".split(",");')


if __name__ == "__main__":
    main()
