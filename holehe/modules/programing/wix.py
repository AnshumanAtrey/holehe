from holehe.web import site


@site("wix.com", "login")
async def wix(email, web):
    url = "https://users.wix.com/wix-users/v1/userAccountsByEmail"
    payload = {"email": email}
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "x-wix-client-artifact-id": "login-react-app",
        "origin": "https://users.wix.com",
        "referer": "https://users.wix.com/signin/signup",
    }
    response = await web.post(url, json=payload, headers=headers)
    if response.status_code == 200:
        data = response.json()
        if "accountsData" in data and len(data.get("accountsData", [])) > 0:
            return True
    elif response.status_code == 404:
        return False
