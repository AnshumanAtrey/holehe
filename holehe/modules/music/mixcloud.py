from holehe.web import site


@site("mixcloud.com", "register")
async def mixcloud(email, web):
    register_url = "https://app.mixcloud.com/authentication/email-register/"
    headers = {
        "Accept": "application/json, text/plain, */*",
        "x-requested-with": "XMLHttpRequest",
        "x-mixcloud-platform": "www",
        "origin": "https://www.mixcloud.com",
        "referer": "https://www.mixcloud.com/",
    }
    payload = {"email": email, "username": "you_ar3_al0n3_fight", "password": "", "ch": "y"}
    response = await web.post(register_url, data=payload, headers=headers)
    status = response.status_code
    if status == 200:
        data = response.json()
        errors = data.get("data", {}).get("$errors", {})
        email_errors = errors.get("email", [])
        if any(("already in use" in err for err in email_errors)):
            return True
        if errors and not email_errors:
            return False
