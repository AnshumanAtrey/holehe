from holehe.web import NoAnswer, site


@site("tindie.com", "register")
async def tindie(email, web):
    signup_url = "https://www.tindie.com/accounts/signup/"
    check_url = "https://www.tindie.com/accounts/check_email/"
    landing = await web.get(signup_url)
    if landing.status_code != 200:
        raise NoAnswer(f"Unexpected signup status: {landing.status_code}")
    token = landing.cookies.get("csrftoken")
    if not token:
        raise NoAnswer("CSRF token not found")
    response = await web.post(check_url, data={"email": email}, headers={"Referer": signup_url, "X-CSRFToken": token})
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected check status: {response.status_code}")
    data = response.json()
    match data:
        case {"valid": False, "errors": ["Email already registered!"]}:
            return True
        case {"valid": True, "errors": [], "message": "Email available!"}:
            return False
        case {"errors": [error, *_]}:
            raise NoAnswer(str(error))
        case _:
            raise NoAnswer("Unexpected email response")
