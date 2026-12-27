from holehe.web import NoAnswer, Used, site


@site("zoho.com", "login")
async def zoho(email, web):
    headers = {
        "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
        "Origin": "https://accounts.zoho.com",
        "Referer": "https://accounts.zoho.com/",
    }
    await web.get("https://accounts.zoho.com/signin", headers=headers)
    csrf_cookie = web.cookies.get("iamcsr")
    if not csrf_cookie:
        raise NoAnswer("CSRF cookie not found")
    headers["X-ZCSRF-TOKEN"] = f"iamcsrcoo={csrf_cookie}"
    payload = {
        "mode": "primary",
        "servicename": "ZohoCRM",
        "serviceurl": "https://crm.zoho.com/crm/ShowHomePage.do",
        "service_language": "en",
    }
    response = await web.post(f"https://accounts.zoho.com/signin/v2/lookup/{email}", headers=headers, data=payload)
    if response.status_code == 200:
        data = response.json()
        status = data.get("status_code")
        message = data.get("message", "")
        if status == 201 or message == "User exists":
            return True
        elif message == "User does not exists":
            return False
        elif "User exists in another DC" in message:
            return True
        elif message == "User is marked as spam":
            return Used(account="closed by Zoho")
