import re

from holehe.web import NoAnswer, site

FORUM = "https://bios-mods.com/forum"


@site("bios-mods.com", "register")
async def biosmods(email, web):
    page = await web.get(f"{FORUM}/member.php")
    key = re.search(r'my_post_key = "([^"]+)"', page.text)
    if not key:
        raise NoAnswer("no key on the forum page")
    response = await web.post(
        f"{FORUM}/xmlhttp.php",
        params={"action": "email_availability"},
        data={"email": email, "my_post_key": key.group(1)},
        headers={"X-Requested-With": "XMLHttpRequest", "Referer": f"{FORUM}/member.php"},
    )
    if "already in use by another member" in response.text:
        return True
    if response.text.strip('" \n') == "true":
        return False
