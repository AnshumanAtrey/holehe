from holehe.web import site


@site("fapfolder.club", "register")
async def fapfolder(email, web):
    url = "https://fapfolder.club/includes/ajax/core/signup.php"
    payload = {
        "username": "l0v3_d0n0t_3xist",
        "email": email,
        "email2": email,
        "password": "1",
        "field1": "",
        "privacy_agree": "on",
    }
    headers = {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "x-requested-with": "XMLHttpRequest",
        "origin": "https://fapfolder.club",
        "referer": "https://fapfolder.club/signup",
    }
    response = await web.post(url, data=payload, headers=headers)
    data = response.json()
    message = data.get("message", "")
    if "belongs to an existing account" in message:
        return True
    if "password must be at least" in message:
        return False
