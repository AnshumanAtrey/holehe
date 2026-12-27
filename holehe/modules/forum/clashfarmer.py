from holehe.mybb import address_taken
from holehe.web import site


@site("clashfarmer.com", "register")
async def clashfarmer(email, web):
    return await address_taken("https://www.clashfarmer.com/forum", email, web)
