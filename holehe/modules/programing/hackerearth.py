import secrets

from holehe.web import site


def _generate_random_name() -> tuple[str, str]:
    first_names = ["Hunan", "Hedge", "Zack", "Dex", "Jace", "Kira", "Cole", "Finn", "Nuter"]
    last_names = ["Fish", "Code", "Byte", "Web", "Null", "Dev", "Node", "Flux", "Jones"]
    return (secrets.choice(first_names), secrets.choice(last_names))


@site("hackerearth.com", "register")
async def hackerearth(email, web):
    url = "https://www.hackerearth.com/api/v1/sparta/auth/signup/"
    show_url = "https://www.hackerearth.com"
    first, last = _generate_random_name()
    headers = {"Content-Type": "application/json", "origin": "https://www.hackerearth.com", "referer": show_url}
    params = {"sxhr": "true", "next": "/community/dashboard/"}
    payload = {
        "first_name": first,
        "last_name": last,
        "email": email,
        "password": "",
        "policy_accepted": True,
        "next": "/community/dashboard/",
    }
    response = await web.post(url, params=params, json=payload, headers=headers)
    data = response.json()
    errors = data.get("errors", {})
    email_error = errors.get("email", "")
    if "already registered" in email_error.lower():
        return True
    if "password" in errors and (not email_error):
        return False
