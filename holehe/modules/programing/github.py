from holehe.web import NoAnswer, Used, site


@site("github.com", "other")
async def github(email, web):
    """GitHub's sign-up form is closed to scripts. Its search finds people who show their address in public, along with
    others whose address only looks like it, so the address on the profile itself decides."""
    found = await web.get("https://api.github.com/search/users", params={"q": f"{email} in:email"})
    for person in found.json()["items"][:5]:
        profile = (await web.get(person["url"])).json()
        if (profile.get("email") or "").lower() == email.lower():
            return Used(username=profile["login"], FullName=profile.get("name"), profile=profile["html_url"])
    raise NoAnswer("no public profile shows this address, which does not rule out an account")
