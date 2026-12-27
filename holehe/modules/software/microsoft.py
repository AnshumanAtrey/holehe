from holehe.web import NoAnswer, Used, site

KIND = {0: "work or school", 5: "personal", 6: "personal and work"}


@site("microsoft.com", "login")
async def microsoft(email, web):
    response = await web.post(
        "https://login.microsoftonline.com/common/GetCredentialType",
        json={"username": email, "isOtherIdpSupported": True},
    )
    data = response.json()
    if data.get("ThrottleStatus"):
        raise NoAnswer("Microsoft is throttling, its answers cannot be trusted")
    found = data.get("IfExistsResult")
    if found in KIND:
        return Used(account=KIND[found])
    if found == 1:
        return False
