from holehe.mybb import address_taken
from holehe.web import site


@site("bios-mods.com", "register")
async def biosmods(email, web):
    return await address_taken("https://bios-mods.com/forum", email, web)
