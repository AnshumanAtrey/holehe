"""The question the sign-up form of every MyBB forum asks: is this address taken?"""

import re

from holehe.web import NoAnswer


async def address_taken(forum, email, web):
    page = await web.get(f"{forum}/member.php")
    key = re.search(r'my_post_key = "([^"]+)"', page.text)
    if not key:
        raise NoAnswer("no key on the forum page")
    response = await web.post(
        f"{forum}/xmlhttp.php",
        params={"action": "email_availability"},
        data={"email": email, "my_post_key": key.group(1)},
        headers={"X-Requested-With": "XMLHttpRequest", "Referer": f"{forum}/member.php"},
    )
    if "already in use by another member" in response.text:
        return True
    if response.text.strip('" \n') == "true":
        return False
