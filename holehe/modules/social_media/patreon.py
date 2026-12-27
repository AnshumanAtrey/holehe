import json

from holehe.web import NoAnswer, Used, site

_TAKEN_STEPS = ("password", "sso_required")


@site("patreon.com", "login")
async def patreon(email, web):
    url = "https://www.patreon.com/api/auth"
    params = {
        "include": "user.null",
        "fields[user]": "[]",
        "json-api-version": "1.0",
        "json-api-use-default-includes": "false",
    }
    payload = json.dumps(
        {
            "data": {
                "type": "genericPatreonApi",
                "attributes": {
                    "patreon_auth": {"email": email, "allow_account_creation": False},
                    "auth_context": "auth",
                    "ru": "https://www.patreon.com/home",
                },
                "relationships": {},
            }
        }
    )
    headers = {
        "content-type": "application/vnd.api+json",
        "origin": "https://www.patreon.com",
        "referer": "https://www.patreon.com/login",
    }
    response = await web.post(url, params=params, data=payload, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"Status {response.status_code}")
    data = response.json()
    attributes = (data.get("data") or {}).get("attributes") or {}
    next_step = attributes.get("next_auth_step")
    if next_step in _TAKEN_STEPS:
        providers = attributes.get("supported_sso_providers") or []
        return Used(
            **{
                "login_method": "SSO" if next_step == "sso_required" else "password",
                "sso_providers": ", ".join(providers),
            }
        )
    if next_step == "signup":
        return False
