from holehe.web import site


@site("diigo.com", "register")
async def diigo(email, web):
    response = await web.get(
        "https://www.diigo.com/user_mana2/check_email",
        params={"email": email},
        headers={"Referer": "https://www.diigo.com/sign-up?plan=free", "X-Requested-With": "XMLHttpRequest"},
    )
    return {"0": True, "1": False}.get(response.text.strip())
