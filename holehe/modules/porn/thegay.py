from holehe.web import site


@site("thegay.com", "register")
async def thegay(email, web):
    """An empty sign-up. The site lists what is wrong with each field, the address included."""
    response = await web.post(
        "https://thegay.com/api/signup.php",
        data={"act": "signup", "usr": "", "eml": email, "pwd": ""},
        headers={"Origin": "https://thegay.com", "X-Requested-With": "XMLHttpRequest"},
    )
    codes = {error["code"] for error in response.json()["errors"]}
    if "eml_occupied" in codes:
        return True
    if "pwd_required" in codes and not any(code.startswith("eml") for code in codes):
        return False
