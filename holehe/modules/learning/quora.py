import re

from holehe.web import NoAnswer, Used, site

SHOW_URL = "https://www.quora.com"
QUERY_NAME = "SignupEmailForm_validateEmail_Query"
QUERY_HASH = "1db80096407be846d5581fe1b42b12fd05e0b40a5d3095ed40a0b4bd28f49fe7"


@site("quora.com", "register")
async def quora(email, web):
    page = await web.get(SHOW_URL)
    formkey = re.search('"formkey":\\s*"([a-f0-9]+)"', page.text)
    if page.status_code != 200 or not formkey:
        raise NoAnswer(f"Could not load Quora login page: {page.status_code}")
    response = await web.post(
        f"{SHOW_URL}/graphql/gql_para_POST",
        params={"q": QUERY_NAME},
        headers={"quora-formkey": formkey.group(1)},
        json={"queryName": QUERY_NAME, "variables": {"email": email}, "extensions": {"hash": QUERY_HASH}},
    )
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected Quora response: {response.status_code}")
    state = (response.json().get("data") or {}).get("validateEmail")
    if state in {"IN_USE", "NOT_CONFIRMED"}:
        confirmed = state == "IN_USE"
        return Used(**{"email_confirmed": confirmed})
    if state == "OK":
        return False
