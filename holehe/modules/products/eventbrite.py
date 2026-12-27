from holehe.web import NoAnswer, Used, site


@site("eventbrite.com", "login")
async def eventbrite(email, web):
    home_url = "https://www.eventbrite.com/"
    signin_url = "https://www.eventbrite.com/signin/"
    headers = {}
    landing = await web.get(home_url, headers=headers)
    csrf_token = landing.cookies.get("csrftoken") or web.cookies.get("csrftoken")
    if not csrf_token:
        raise NoAnswer("CSRF token not found")
    api_headers = {
        **headers,
        "Referer": signin_url,
        "Content-Type": "application/json",
        "X-Requested-With": "XMLHttpRequest",
        "Origin": "https://www.eventbrite.com",
        "X-CSRFToken": csrf_token,
    }
    response = await web.post(
        "https://www.eventbrite.com/api/v3/users/lookup/", headers=api_headers, json={"email": email}
    )
    if response.status_code == 200:
        data = response.json()
        if data.get("exists") is True:
            extra: dict[str, object] = {}
            if data.get("user_id"):
                extra["user_id"] = str(data["user_id"])
            if data.get("is_email_verified") is not None:
                extra["email_verified"] = bool(data["is_email_verified"])
            methods = data.get("sign_in_methods")
            if isinstance(methods, list) and methods:
                extra["sign_in_methods"] = ", ".join((str(m) for m in methods))
            return Used(**extra)
        if data.get("exists") is False:
            return False
