from holehe.mybb import address_taken
from holehe.web import site


@site("forum.kodi.tv", "register")
async def koditv(email, web):
    return await address_taken("https://forum.kodi.tv", email, web)
