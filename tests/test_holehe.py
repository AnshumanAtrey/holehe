import csv
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import anyio
import pytest
from curl_cffi.requests import exceptions

from holehe import core, selftest
from holehe import web as engine
from holehe.mybb import address_taken
from holehe.web import Blocked, NoAnswer, Used, Web, site

pytestmark = pytest.mark.anyio


@pytest.fixture(params=["asyncio", "trio"])
def anyio_backend(request):
    return request.param


def module(answer):
    """A module whose site gives `answer` for me@example.com and says no to everyone else."""

    @site("example.com", "register")
    async def example(email, web):
        if email != "me@example.com":
            return False
        if isinstance(answer, Exception):
            raise answer
        return answer

    return example


async def ask(answer):
    out = []
    await module(answer)("me@example.com", None, out)
    (row,) = out
    return row


async def test_yes_and_no():
    yes, no = await ask(True), await ask(False)
    assert (yes["exists"], yes["error"], yes["rateLimit"], yes["reason"]) == (True, False, False, None)
    assert (no["exists"], no["error"], no["rateLimit"], no["reason"]) == (False, False, False, None)


async def test_details_land_in_the_old_columns():
    row = await ask(Used(phoneNumber="0*******78", emailrecovery="j***@gmail.com", username="jo", avatar=None))
    assert row["exists"] and row["phoneNumber"] == "0*******78" and row["emailrecovery"] == "j***@gmail.com"
    assert row["others"] == {"username": "jo"}


@pytest.mark.parametrize("junk", [None, "yes", 1, {}, NoAnswer("form changed"), KeyError("exists")])
async def test_anything_else_is_no_answer_and_never_a_no(junk):
    row = await ask(junk)
    assert row["error"] and not row["exists"] and row["reason"]


async def test_refusal():
    row = await ask(Blocked("HTTP 429"))
    assert row["rateLimit"] and not row["error"] and row["reason"] == "HTTP 429"


async def test_a_site_that_says_yes_to_everybody_is_not_believed():
    @site("example.com", "register")
    async def example(email, web):
        return True

    row = await example("me@example.com")
    assert row["error"] and not row["exists"]


async def test_the_second_question_shares_the_connection_but_no_cookies():
    seen = []

    @site("example.com", "register")
    async def example(email, web):
        seen.append((web, dict(web.cookies)))
        web.cookies.set("session", "1")
        return email == "me@example.com"

    assert (await example("me@example.com"))["exists"]
    assert seen[0][0] is seen[1][0] and [cookies for _, cookies in seen] == [{}, {}]


async def test_the_second_opinion_failing_keeps_the_yes():
    @site("example.com", "register")
    async def example(email, web):
        if email != "me@example.com":
            raise Blocked("HTTP 429")
        return True

    assert (await example("me@example.com"))["exists"]


async def test_web_raises_on_refusal_unless_allowed(monkeypatch):
    web = Web()
    monkeypatch.setattr(web.session, "request", lambda *a, **k: SimpleNamespace(status_code=403))
    with pytest.raises(Blocked):
        await web.get("https://example.com")
    assert (await web.get("https://example.com", allow=(403,))).status_code == 403


@pytest.mark.parametrize(
    "error, tries, reason",
    [
        (exceptions.ConnectionError("connection reset. See https://curl.se/x"), 2, "connection reset"),
        (exceptions.ConnectTimeout("too slow"), 1, "no reply in 10 seconds"),
        (exceptions.Timeout("too slow"), 1, "no reply in 10 seconds"),
        (exceptions.HTTPError("stream reset"), 1, "stream reset"),
    ],
)
async def test_only_a_dropped_connection_is_tried_again(monkeypatch, error, tries, reason):
    web, calls = Web(), []

    def request(*args, **kwargs):
        calls.append(args)
        raise error

    monkeypatch.setattr(web.session, "request", request)
    with pytest.raises(NoAnswer, match=f"^{reason}$"):
        await web.get("https://example.com")
    assert len(calls) == tries


async def test_a_module_can_pass_for_another_browser(monkeypatch):
    browsers = []
    monkeypatch.setattr(engine.requests, "Session", lambda impersonate, **_: browsers.append(impersonate))

    @site("example.com", "register", browser="safari")
    async def example(email, web):
        return True

    await example("me@example.com")
    await module(True)("me@example.com")
    assert browsers == ["safari", "chrome"]


@pytest.mark.parametrize(
    "reply, taken",
    [
        ('"true"', False),
        ('"You have entered an email address that is already in use by another member."', True),
        ('{"errors":["Authorization code mismatch."]}', None),
    ],
)
async def test_mybb_forum(reply, taken):
    async def get(url):
        return SimpleNamespace(text='var my_post_key = "abc123";')

    async def post(url, data, **_):
        assert (url, data["my_post_key"]) == ("https://example.com/forum/xmlhttp.php", "abc123")
        return SimpleNamespace(text=reply)

    assert (
        await address_taken("https://example.com/forum", "me@example.com", SimpleNamespace(get=get, post=post)) is taken
    )


async def test_a_site_that_never_ends_is_cut_off():
    @site("example.com", "register")
    async def example(email, web):
        await anyio.sleep(60)

    row = await example("me@example.com", Web(timeout=0.01))
    assert row["error"] and row["reason"] == "took too long"


async def test_check_email_runs_every_site_and_passes_the_options_on():
    seen = []

    @site("example.com", "register")
    async def example(email, web):
        seen.append(web.options)
        return False

    rows = await core.check_email("me@example.com", timeout=3, proxy="http://p:1", websites=[example] * 5, at_once=2)
    assert len(rows) == 5 and seen == [{"timeout": 3, "proxy": "http://p:1"}] * 5


def test_every_module_is_well_formed():
    modules = core.import_submodules("holehe.modules")
    websites = core.get_functions(modules)
    names = [website.__name__ for website in websites]
    files = [path for path in Path(core.__file__).parent.glob("modules/*/*.py") if path.stem != "__init__"]
    assert len(names) == len(set(names)) == len(files) > 90
    assert all(website.domain and website.method in ("register", "login", "other") for website in websites)


def test_files_left_by_holehe_1_are_ignored(tmp_path, monkeypatch):
    folder = tmp_path / "mixed" / "forum"
    folder.mkdir(parents=True)
    (folder.parent / "__init__.py").touch()
    (folder / "__init__.py").touch()
    (folder / "old.py").write_text("async def old(email, client, out): ...")
    (folder / "broken.py").write_text("import a_package_nobody_has")
    (folder / "new.py").write_text("""from holehe.web import site
@site("new.com", "register")
async def new(email, web): ...""")
    monkeypatch.syspath_prepend(tmp_path)
    assert [f.__name__ for f in core.get_functions(core.import_submodules("mixed"))] == ["new"]


@pytest.mark.parametrize("good", ["a.b+c@example.co.uk", "x_1%y-z@sub.example.com"])
def test_is_email(good):
    assert core.is_email(good)
    assert not core.is_email(good.replace("@", " "))
    assert not core.is_email(good + "/../x")


def test_csv_with_failed_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    row = {"name": "a", "domain": "a.com", "error": True, "exists": False, "reason": "HTTP 500"}
    core.export_csv("me@example.com", [row, {**row, "name": "b", "error": False, "exists": True, "reason": None}])
    (file,) = tmp_path.glob("holehe_*_me@example.com_results.csv")
    assert [line["name"] for line in csv.DictReader(file.open())] == ["a", "b"]


def test_json_output_is_only_json(monkeypatch, capsys):
    monkeypatch.setattr(core, "get_functions", lambda *a: [module(True)])
    monkeypatch.setattr(sys, "argv", ["holehe", "me@example.com", "--json", "--no-clear", "-NP"])
    with pytest.raises(SystemExit) as stop:
        core.main()
    assert not stop.value.code
    assert json.loads(capsys.readouterr().out)["me@example.com"][0]["exists"] is True


NO, YES = {"exists": False, "rateLimit": False, "error": False}, {"exists": True, "rateLimit": False, "error": False}
LIMIT, ERROR = {**NO, "rateLimit": True}, {**NO, "error": True}


@pytest.mark.parametrize(
    "made_up, known, word",
    [
        ([NO, NO], [NO, YES], "works"),
        ([NO, NO], [NO, NO], "no known account"),
        ([NO, YES], [YES, YES], "WRONG"),
        ([LIMIT, NO], [YES, NO], "works"),
        ([LIMIT, LIMIT], [NO, NO], "blocked"),
        ([LIMIT, ERROR], [ERROR, ERROR], "blocked"),
        ([NO, NO], [LIMIT, LIMIT], "blocked"),
        ([ERROR, ERROR], [ERROR, NO], "no answer"),
        ([ERROR, ERROR], [YES, NO], "yes only"),
        ([NO, ERROR], [YES, NO], "works"),
    ],
)
def test_verdict(made_up, known, word):
    assert selftest.verdict(made_up, known) == word
