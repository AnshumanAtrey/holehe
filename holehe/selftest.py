"""Ask every site about made-up and well-known addresses, and see whether it can tell them apart."""

import secrets
import sys
from datetime import date

from holehe.core import __version__, check_email

MADE_UP = ("gmail.com", "outlook.com", "proton.me")  # some checks only go wrong at one mail provider
# placeholders people have registered everywhere
KNOWN = ("test@gmail.com", "test@example.com", "test@test.com", "admin@gmail.com", "test@hotmail.com", "abc@abc.com")

MEANING = {
    "works": "said no to the made-up addresses and yes to a known one",
    "yes only": "can confirm an account, cannot rule one out",
    "no known account": "said no to every address: right for the made-up ones, a yes is unproven",
    "blocked": "refused the address this ran from, may answer from a home connection",
    "no answer": "timed out, or replied in a way the check does not know",
    "WRONG": "said yes to a made-up address",
}


def verdict(made_up, known):
    """One of MEANING's keys, from one site's rows."""
    if any(row["exists"] for row in made_up):
        return "WRONG"
    found = any(row["exists"] for row in known)
    silent = [row for row in (*made_up, *known) if row["rateLimit"] or row["error"]]
    if any(row not in silent for row in made_up):  # one clean no is enough, a site may time out now and then
        if found:
            return "works"
        if any(row not in silent for row in known):
            return "no known account"
    elif found:
        return "yes only"
    return "blocked" if any(row["rateLimit"] for row in silent) else "no answer"


async def selftest(extra, timeout, proxy):
    """Print the table as Markdown. Returns 1, the exit code, if any site was wrong."""
    made_up = [f"{secrets.token_hex(7)}@{domain}" for domain in MADE_UP]
    runs = {}
    for number, email in enumerate((*made_up, *KNOWN, *extra), 1):
        print(f"address {number} of {len(made_up) + len(KNOWN) + len(extra)}", file=sys.stderr)
        for row in await check_email(email, timeout, proxy):
            runs.setdefault(row["name"], []).append(row)
    results = {name: verdict(rows[: len(made_up)], rows[len(made_up) :]) for name, rows in runs.items()}
    print(f"# Self-test of Holehe {__version__}, {date.today()}\n")
    print("| Result | Sites | Meaning |\n| --- | --- | --- |")
    for word, meaning in MEANING.items():
        print(f"| {word} | {list(results.values()).count(word)} | {meaning} |")
    print("\n| Site | Module | Asks through | Result | Why |\n| --- | --- | --- | --- | --- |")
    for name, word in sorted(results.items()):
        why = "" if word == "works" else next((row["reason"] for row in runs[name] if row["reason"]), "")
        why = " ".join(why.replace("|", "/").split())[:90]
        print(f"| {runs[name][0]['domain']} | {name} | {runs[name][0]['method']} | {word} | {why} |")
    return int("WRONG" in results.values())
