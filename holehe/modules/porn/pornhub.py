import re

from holehe.web import NoAnswer, site

BASE_URL = "https://www.pornhub.com"
CHECK_API = f"{BASE_URL}/api/v1/user/create_account_check"
TOKEN_RE = re.compile("create_account_check\\?token=([A-Za-z0-9_.\\-]+)")
PROBE_TAG = "+phck"
HEADERS = {
    "x-requested-with": "XMLHttpRequest",
    "origin": BASE_URL,
    "referer": BASE_URL + "/",
    "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
}


@site("pornhub.com", "register")
async def pornhub(email, web):
    """Asked about an address as typed, Pornhub no longer says, and may write to its owner. Asked about name+tag@ it
    drops the tag and answers for name@, without writing to anybody."""
    local, _, domain = email.rpartition("@")
    if not local or not domain:
        raise NoAnswer("Not a valid email address")
    if "+" in local:
        raise NoAnswer("Address is already sub-addressed; Pornhub cannot be probed for it")
    landing = await web.get(BASE_URL + "/")
    token_match = TOKEN_RE.search(landing.text)
    if not token_match:
        raise NoAnswer("Failed to extract dynamic token from HTML")
    response = await web.post(
        CHECK_API,
        params={"token": token_match.group(1)},
        headers=HEADERS,
        data={"check_what": "email", "email": f"{local}{PROBE_TAG}@{domain}"},
    )
    if response.status_code != 200:
        raise NoAnswer(f"HTTP Error: {response.status_code}")
    data = response.json()
    status = data.get("email")
    error_msg = data.get("error_message", "")
    if status == "create_account_passed":
        return False
    if "has been taken" in error_msg:
        return True
    if "delivery issues" in error_msg:
        raise NoAnswer("no answer")
    if "is not allowed" in error_msg:
        raise NoAnswer("no answer")
    if "invalid or cannot be used" in error_msg:
        raise NoAnswer("no answer")
