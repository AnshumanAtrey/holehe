# Holehe

**Find which sites an email address is registered on, without its owner being told.**

[![tests](https://github.com/AnshumanAtrey/holehe/actions/workflows/ci.yml/badge.svg)](https://github.com/AnshumanAtrey/holehe/actions/workflows/ci.yml)
[![self-test](https://github.com/AnshumanAtrey/holehe/actions/workflows/selftest.yml/badge.svg)](https://github.com/AnshumanAtrey/holehe/blob/main/STATUS.md)
[![licence](https://img.shields.io/badge/licence-GPL--3.0-blue)](https://github.com/AnshumanAtrey/holehe/blob/main/LICENSE.md)

This is the maintained continuation of [megadose/holehe](https://github.com/megadose/holehe), whose last change was
merged in September 2024. Same command, same Python calls, new engine, and 104 sites that answer.

```console
$ holehe test@example.com --only-used

[+] adobe.com
[+] id.atlassian.com  sign_in: slack
[+] deezer.com  profile: unfinished
[+] eventbrite.com  user_id: 1585477192  email_verified: False  sign_in_methods: password
[+] spotify.com
[+] zoho.com  account: closed by Zoho
...
104 websites checked in 20.8 seconds, 90 answered
```

## Why the original stopped working

On 27 December 2026 every site in Holehe 1.61 and in this version was asked about made-up addresses and about
placeholder addresses such as `test@gmail.com`, which people have registered almost everywhere. Both versions ran from a
home connection in India and through a server in the United States. The table counts what worked at least once.

| | Holehe 1.61 | This version |
| --- | --- | --- |
| Sites tested | 119 | 104 |
| Told a registered address from a made-up one | 17 | 102 |
| Said "not used" to every address | 22 | 0 |
| Never gave an answer | 78 | 0 |

In the old version two more sites were erratic. In this one, GitHub and Apple make up the rest: they can confirm an
account but never rule one out. Four old checks that use password recovery were left out of the test.

The third row is the dangerous one. At 17 of those 22 sites the old check was reading an error page, an unrelated page, a
redirect or nothing at all, and reported it as "this person has no account".

## What is different

- **It never guesses.** A site says used, not used, or nothing. A reply the check does not recognise is "no answer" with
  the reason, never "not used". Any.do, for example, says no to everybody while it is limiting your connection. That is
  reported as blocked.
- **Every yes is checked twice.** The site is asked again about a made-up address at the same mail domain. If it says
  yes to that too, the hit is dropped. Outlook does that for everybody at outlook.com, and Atlassian for some company
  domains. If the second question gets no answer, the first yes stands.
- **It is quiet.** No password reset, no login code, no log-in attempt and no finished sign-up is ever sent. Every
  request was read before it went in, and a fresh mailbox put through 101 of the checks received no mail.
- **It looks like Chrome.** Each site gets its own session with Chrome's TLS fingerprint and headers
  ([curl_cffi](https://github.com/lexiforest/curl_cffi)). For six dead checks that was the whole repair. Tumblr turns
  Chrome away from servers, so it gets Safari's.
- **It tests itself.** `holehe --selftest` proves every site on your own connection. The same test runs here every week
  and writes [STATUS.md](https://github.com/AnshumanAtrey/holehe/blob/main/STATUS.md).
- **It does not update itself.** Holehe 1.61 ran `pip install --upgrade` without asking when a new version was out.

## Install

Python 3.10 or newer. If you have the old Holehe, remove it first, because both provide the `holehe` command.

```bash
pip uninstall holehe
pip install holehe-ng
```

Where pip says `externally-managed-environment` (Kali, Debian, Ubuntu), use `pipx install holehe-ng` instead.

With Docker:

```bash
docker build -t holehe https://github.com/AnshumanAtrey/holehe.git
docker run --rm holehe someone@example.com
```

As an API, with nothing to install: https://apify.com/anshumanatrey/holehe-email-osint?fpr=free-access

## Use

```bash
holehe someone@example.com                  # one address, or several
holehe someone@example.com --only-used      # only the sites that know it
holehe someone@example.com --json           # JSON and nothing else
holehe someone@example.com --csv            # a CSV file in this folder
holehe someone@example.com --proxy http://user:pass@host:port
holehe --selftest                           # which sites work from here?
```

| Mark | Meaning |
| --- | --- |
| `[+]` | The address is used there |
| `[-]` | The address is not used there |
| `[x]` | The site refused your connection. Try later or from another address |
| `[!]` | No answer: a timeout, or a reply the check does not know |

Some sites refuse servers and some are blocked in some countries. If many lines are `[x]`, use a home connection or
`--proxy`.

## Use from Python

Works under asyncio and trio.

```python
import asyncio
from holehe.core import check_email

rows = asyncio.run(check_email("someone@example.com"))
print([row["domain"] for row in rows if row["exists"]])
```

Code written for Holehe 1.x keeps working for the sites that are still here. The client you pass is ignored:

```python
import httpx, trio
from holehe.modules.music.spotify import spotify


async def main():
    out = []
    async with httpx.AsyncClient() as client:
        await spotify("someone@example.com", client, out)
    print(out)


trio.run(main)
```

Each site gives one row:

```json
{
  "name": "spotify",
  "domain": "spotify.com",
  "method": "register",
  "frequent_rate_limit": false,
  "rateLimit": false,
  "error": false,
  "exists": true,
  "emailrecovery": null,
  "phoneNumber": null,
  "others": null,
  "reason": null
}
```

`exists` only means something when `rateLimit` and `error` are both false. `reason` says why there is no answer.

## Sites

[STATUS.md](https://github.com/AnshumanAtrey/holehe/blob/main/STATUS.md) lists all of them with the result
of the latest weekly test. It runs on GitHub's servers, which a few sites refuse: on 27 December 2026, 92 of the 104
worked from there and none was wrong. Checking many addresses in a row makes more sites refuse for a while.

**Missing on purpose**

- No quiet check that works was found for Instagram, Snapchat, Discord, Amazon, eBay, Imgur and Facebook. Discord, for
  example, only looks at the address once a sign-up is complete.
- Duolingo, Wattpad, BBC, Kick and Envato do reply, but they said "not used" for every well-known address tried.

A check for any of them is welcome if it is quiet and passes the self-test.

## Add or repair a site

One small file in `holehe/modules/<category>/`, named after its function:

```python
from holehe.web import site


@site("example.com", "register")
async def example(email, web):
    response = await web.post("https://example.com/api/check-email", json={"email": email})
    return response.json().get("taken")  # True, False, or anything else for "no answer"
```

Return `Used(username="jo")` to add details. Then run `holehe --selftest`. A new site is accepted if it says yes to a
registered address, no to a made-up one, and sends the owner nothing.

## Credits

Maintained by [Anshuman Atrey](https://atrey.dev).

- [megadose](https://github.com/megadose) wrote Holehe and had the idea. This is an independent continuation, not
  endorsed by the original author.
- [user-scanner](https://github.com/kaifcodec/user-scanner) by Kaif: many of the checks here were adapted from it (MIT,
  see [NOTICE.md](https://github.com/AnshumanAtrey/holehe/blob/main/NOTICE.md)). It covers more sites and
  also searches usernames.

## Licence

[GPL-3.0](https://github.com/AnshumanAtrey/holehe/blob/main/LICENSE.md), like the original. Use it on addresses
you are allowed to investigate, and follow the law where you are.
