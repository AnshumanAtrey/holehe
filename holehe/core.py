import csv
import importlib
import json
import os
import pkgutil
import re
import sys
import time
from argparse import ArgumentParser

import anyio

from holehe.web import TIMEOUT, Web

__version__ = "2.1.2"

EMAIL_FORMAT = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
AT_ONCE = 30
CREDIT = "Holehe by megadose, continued at https://github.com/AnshumanAtrey/holehe"


def import_submodules(package, recursive=True):
    """Get all the holehe submodules"""
    if isinstance(package, str):
        package = importlib.import_module(package)
    results = {}
    for _, name, is_pkg in pkgutil.iter_modules(package.__path__):
        full_name = package.__name__ + "." + name
        try:
            results[full_name] = importlib.import_module(full_name)
        except ImportError:  # left behind by Holehe 1.x, see get_functions
            continue
        if recursive and is_pkg:
            results.update(import_submodules(full_name))
    return results


def get_functions(modules, args=None):
    """The sites among the modules. pip leaves the files of Holehe 1.x in place when this version is installed over it,
    so only what `@site` made counts."""
    functions = [getattr(module, name.split(".")[-1], None) for name, module in modules.items()]
    return [function for function in functions if hasattr(function, "domain")]


def is_email(email):
    return bool(re.fullmatch(EMAIL_FORMAT, email))


async def launch_module(module, email, client, out):
    """Kept for code written against Holehe 1.x: a module now catches its own errors."""
    await module(email, client, out)


async def check_email(email, timeout=TIMEOUT, proxy=None, websites=None, at_once=AT_ONCE):
    """Ask every site about one address. Returns one row per site, sorted by name. Works under asyncio and trio."""
    websites = websites or get_functions(import_submodules("holehe.modules"))
    out, client, limit = [], Web(timeout, proxy), anyio.Semaphore(at_once)

    async def ask(website):
        async with limit:
            await website(email, client, out)

    async with anyio.create_task_group() as tasks:
        for website in websites:
            tasks.start_soon(ask, website)
    return sorted(out, key=lambda row: row["name"])


def details(row):
    others = dict(row["others"] or {})
    known = {"recovery": row["emailrecovery"], "phone": row["phoneNumber"], **others}
    return "  ".join(f"{key}: {value}" for key, value in known.items() if value is not None)


def print_result(email, rows, seconds, only_used=False, color=True):
    def paint(text, code):
        return f"\033[{code}m{text}\033[0m" if color else text

    print(f"\n{'*' * (len(email) + 6)}\n   {email}\n{'*' * (len(email) + 6)}")
    for row in rows:
        if row["exists"]:
            print((paint(f"[+] {row['domain']}", 32) + "  " + details(row)).rstrip())
        elif only_used:
            continue
        elif row["rateLimit"]:
            print(paint(f"[x] {row['domain']}", 33), row["reason"])
        elif row["error"]:
            print(paint(f"[!] {row['domain']}", 31), row["reason"])
        else:
            print(paint(f"[-] {row['domain']}", 35))
    unanswered = sum(row["rateLimit"] or row["error"] for row in rows)
    print(
        "\n" + paint("[+] Email used", 32) + ", " + paint("[-] Email not used", 35) + ", "
        + paint("[x] Blocked, no answer", 33) + ", " + paint("[!] No answer", 31)
    )  # fmt: skip
    print(f"{len(rows)} websites checked in {seconds:.1f} seconds, {len(rows) - unanswered} answered")


def export_csv(email, rows):
    name = f"holehe_{time.time():.0f}_{email}_results.csv"
    with open(name, "w", encoding="utf8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"All results have been exported to {name}")


async def maincore(args):
    if args.selftest:
        from holehe.selftest import selftest

        return await selftest(args.email, args.timeout, args.proxy)
    found = {}
    for email in args.email:
        start = time.time()
        rows = found[email] = await check_email(email, args.timeout, args.proxy)
        if not args.json:
            print_result(email, rows, time.time() - start, args.onlyused, not args.nocolor and sys.stdout.isatty())
        if args.csvoutput:
            export_csv(email, rows)
    if args.json:
        print(json.dumps(found, indent=2, ensure_ascii=False))
    else:
        print(CREDIT)


def main():
    parser = ArgumentParser(prog="holehe", description=f"holehe v{__version__}: which sites know this email?")
    parser.add_argument("email", nargs="*", metavar="EMAIL", help="target email, one or more")
    parser.add_argument("--only-used", action="store_true", dest="onlyused", help="show only the sites that know it")
    parser.add_argument("--no-color", action="store_true", dest="nocolor", help="no colours in the output")
    parser.add_argument("--no-clear", action="store_true", help="accepted for 1.x scripts: the screen is never cleared")
    parser.add_argument(
        "-NP", "--no-password-recovery", action="store_true", help="accepted for 1.x scripts: recovery is never used"
    )
    parser.add_argument("-C", "--csv", action="store_true", dest="csvoutput", help="write the results to a CSV file")
    parser.add_argument("-J", "--json", action="store_true", help="print the results as JSON and nothing else")
    parser.add_argument("-T", "--timeout", type=int, default=TIMEOUT, help=f"seconds per request (default {TIMEOUT})")
    parser.add_argument("-P", "--proxy", help="send everything through this proxy, e.g. http://user:pass@host:port")
    parser.add_argument(
        "--selftest", action="store_true", help="prove every site with made-up and known addresses, print the table"
    )
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args()
    if not args.email and not args.selftest:
        parser.error("give me an email, e.g. holehe email@example.com")
    for email in args.email:
        if not is_email(email):
            parser.error(f"not an email address: {email}")
    os.system("")  # turns on colours in the old Windows console
    sys.exit(anyio.run(maincore, args))
