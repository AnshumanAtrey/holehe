from holehe.web import site


@site("insightly.com", "register")
async def insightly(email, web):
    headers = {
        "authority": "accounts.insightly.com",
        "accept": "application/json, text/javascript, */*; q=0.01",
        "x-requested-with": "XMLHttpRequest",
        "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
        "origin": "https://accounts.insightly.com",
        "referer": "https://accounts.insightly.com/?plan=trial",
    }
    payload = {"emailaddress": email}
    response = await web.post("https://accounts.insightly.com/signup/isemailvalid", headers=headers, data=payload)
    if "An account exists for this address." in response.text:
        return True
    elif response.text.strip() == "true":
        return False
