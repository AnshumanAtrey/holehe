"""How a check talks to a site, and the only three ways it can end: used, not used, no answer."""

import secrets
from functools import partial, wraps

import anyio
from curl_cffi import requests
from curl_cffi.requests.exceptions import ConnectionError as NoConnection
from curl_cffi.requests.exceptions import RequestException, Timeout

TIMEOUT = 10
REFUSED = (403, 429, 503)


class NoAnswer(Exception):
    """The site did not say. Never read as "not used"."""


class Blocked(NoAnswer):
    """The site refused this address: a later try or another IP may get an answer."""


class Used(dict):
    """A yes that came with details, e.g. Used(username="jo", phoneNumber="0*******78")."""


class Web:
    """One site's private browser session: a real browser's TLS and headers, and its own cookies.

    curl_cffi runs in a worker thread, so the same check works under asyncio and trio.
    """

    def __init__(self, timeout=TIMEOUT, proxy=None, browser="chrome"):
        self.options = {"timeout": timeout, "proxy": proxy}
        self.session = requests.Session(impersonate=browser, use_thread_local_curl=False, **self.options)
        self.last = "no reply"

    @property
    def cookies(self):
        return self.session.cookies

    async def request(self, method, url, allow=(), **kwargs):
        """`allow` names the refusal codes this site also uses for a real answer."""
        call = partial(self.session.request, method, url, **kwargs)
        for last_try in (False, True):
            try:
                response = await anyio.to_thread.run_sync(call, abandon_on_cancel=True)
                break
            except Timeout as exc:
                raise NoAnswer(f"no reply in {self.options['timeout']} seconds") from exc
            except RequestException as exc:  # only a dropped connection is worth one more try
                if last_try or not isinstance(exc, NoConnection):
                    raise NoAnswer(str(exc).split(". See ")[0]) from exc
        self.last = f"HTTP {response.status_code}"
        if response.status_code in REFUSED and response.status_code not in allow:
            raise Blocked(self.last)
        return response

    async def get(self, url, **kwargs):
        return await self.request("GET", url, **kwargs)

    async def post(self, url, **kwargs):
        return await self.request("POST", url, **kwargs)

    async def put(self, url, **kwargs):
        return await self.request("PUT", url, **kwargs)


def site(domain, method, browser="chrome"):
    """Turn `async def name(email, web) -> True | False | Used` into a Holehe module.

    The module is called the way Holehe's always were, `await name(email, client, out)`, and appends one row to `out`.
    `client` may be a Web, whose timeout and proxy are used; any other client (older code passes httpx) is ignored.
    `browser` is the one to pass for, where Chrome is refused.
    Any other return value, an exception or a refusal is "no answer", with the reason in the row.
    A yes counts only if the site does not also say yes to a made-up address at the same mail domain: some sites know
    a whole company at once, and some start saying yes to everybody.
    """

    def wrap(ask):
        @wraps(ask)
        async def check(email, client=None, out=None):
            row = {
                "name": ask.__name__,
                "domain": domain,
                "method": method,
                "frequent_rate_limit": False,
                "rateLimit": False,
                "error": False,
                "exists": False,
                "emailrecovery": None,
                "phoneNumber": None,
                "others": None,
                "reason": None,
            }
            web = Web(**(client.options if isinstance(client, Web) else {}), browser=browser)

            async def answer_for(address):
                web.cookies.clear()  # a stranger again, but the connection is kept
                with anyio.fail_after(web.options["timeout"] * 2):
                    answer = await ask(address, web)
                if answer is not True and answer is not False and not isinstance(answer, Used):
                    raise NoAnswer(f"unexpected reply ({web.last})")
                return answer

            async def says_yes_to_anyone():
                try:
                    return await answer_for(f"{secrets.token_hex(8)}@{email.rpartition('@')[2]}") is not False
                except Exception:  # no second opinion, so the first one stands
                    return False

            try:
                answer = await answer_for(email)
                if answer is not False and await says_yes_to_anyone():
                    raise NoAnswer("says yes to every address at this mail domain")
                row["exists"] = answer is not False
                if isinstance(answer, Used):
                    row["emailrecovery"] = answer.pop("emailrecovery", None)
                    row["phoneNumber"] = answer.pop("phoneNumber", None)
                    row["others"] = {k: v for k, v in answer.items() if v not in (None, "")} or None
            except Blocked as exc:
                row.update(rateLimit=True, reason=str(exc))
            except TimeoutError:
                row.update(error=True, reason="took too long")
            except Exception as exc:  # a site that changed must not stop the other checks
                reason = str(exc) if isinstance(exc, NoAnswer) else f"unexpected reply ({web.last}, {exc!r})"
                row.update(error=True, reason=reason[:200])
            if out is not None:
                out.append(row)
            return row

        check.domain, check.method = domain, method
        return check

    return wrap
