import random

from holehe.web import NoAnswer, site


def _generate_unique_username(base_user: str = "scanner_user") -> str:
    return f"{base_user}_{random.randint(1000000, 9999999)}"


@site("besoccer.com", "register")
async def besoccer(email, web):
    url = "https://fast.okcats.com/scripts/api/api.php"
    headers = {"User-Agent": "okhttp/4.12.0"}
    params = {
        "key": "b3fcd6725e03f4e5d588f6624cac5522",
        "format": "json",
        "site": "ResultadosAndroid",
        "appCountry": "",
        "lang": "en-US",
        "req": "register",
        "device": "android",
        "user": _generate_unique_username(),
        "email": email,
        "password": "",
    }
    response = await web.get(url, params=params, headers=headers)
    if response.status_code != 200:
        raise NoAnswer(f"Target API responded with HTTP status {response.status_code}")
    data = response.json()
    errors_list = data.get("errors", [])
    if not isinstance(errors_list, list):
        raise NoAnswer("Unexpected schema structure for 'errors' element")
    error_messages = {item.get("message") for item in errors_list if isinstance(item, dict)}
    if "Email is already in use" in error_messages:
        return True
    if error_messages == {"Username cannot contain more than six digits", "You must introduce a password"}:
        return False
