import base64
import re

from holehe.web import NoAnswer, site

SITE_URL = "https://www.troc-velo.com"
SIGNUP_URL = f"{SITE_URL}/fr-fr/creation-de-compte/particulier"
CHECK_URL = "https://api.troc-velo.com/api/users/check_email"
TOKEN_DATA_RE = re.compile(
    '"apiCsrfToken"\\s*:\\s*"([^"]+)".*?"routeIdentifier"\\s*:\\s*"([^"]+)".*?"clientIp"\\s*:\\s*"([^"]+)"'
)


@site("troc-velo.com", "register")
async def trocvelo(email, web):
    page = await web.get(SIGNUP_URL)
    if page.status_code != 200:
        raise NoAnswer(f"Unexpected signup status: {page.status_code}")
    match = TOKEN_DATA_RE.search(page.text.replace('\\"', '"'))
    if not match:
        raise NoAnswer("Registration token not found")
    encoded_token, route_identifier, client_ip = match.groups()
    encoded_token = encoded_token[24:-48]
    token = base64.urlsafe_b64decode(encoded_token + "=" * (-len(encoded_token) % 4)).decode()
    response = await web.post(
        CHECK_URL,
        json={"email": email},
        headers={
            "Accept": "application/json, text/plain, */*",
            "Origin": SITE_URL,
            "Referer": f"{SITE_URL}/",
            "token-signature": token,
            "route-identifier": route_identifier,
            "ip-forward": client_ip,
        },
    )
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected check status: {response.status_code}")
    data = response.json()
    match data:
        case {"exists": True}:
            return True
        case {"exists": False}:
            return False
        case _:
            raise NoAnswer("Email status was missing")
