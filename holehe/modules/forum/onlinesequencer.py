from holehe.mybb import address_taken
from holehe.web import site


@site("onlinesequencer.net", "register")
async def onlinesequencer(email, web):
    return await address_taken("https://onlinesequencer.net/forum", email, web)
