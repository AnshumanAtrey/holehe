from holehe.web import site


@site("lastpass.com", "register")
async def lastpass(email, web):
    response = await web.get(
        "https://lastpass.com/create_account.php",
        params={"check": "avail", "skipcontent": "1", "mistype": "1", "username": email},
        headers={"Referer": "https://lastpass.com/", "X-Requested-With": "XMLHttpRequest"},
    )
    return {"no": True, "ok": False}.get(response.text.strip())
