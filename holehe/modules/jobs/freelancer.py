from holehe.web import site


@site("freelancer.com", "register")
async def freelancer(email, web):
    url = "https://www.freelancer.com/api/users/0.1/users/check?compact=true&new_errors=true"
    payload = {"user": {"email": email}}
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "Origin": "https://www.freelancer.com",
    }
    response = await web.post(url, json=payload, headers=headers)
    if response.status_code == 409 and "EMAIL_ALREADY_IN_USE" in response.text:
        return True
    elif response.status_code == 200:
        return False
