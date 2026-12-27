from hashlib import sha256

from holehe.web import Used, site


@site("gravatar.com", "other")
async def gravatar(email, web):
    digest = sha256(email.strip().lower().encode()).hexdigest()
    avatar = f"https://gravatar.com/avatar/{digest}"
    image = await web.get(avatar, params={"d": "404"})
    profile = await web.get(f"https://gravatar.com/{digest}.json")
    if profile.status_code == 200:
        entry = profile.json()["entry"][0]
        name = entry.get("name") or {}
        return Used(
            FullName=name.get("formatted") if isinstance(name, dict) else None,
            username=entry.get("preferredUsername"),
            display_name=entry.get("displayName"),
            location=entry.get("currentLocation"),
            about=entry.get("aboutMe"),
            profile=entry.get("profileUrl"),
            accounts=", ".join(a["url"] for a in entry.get("accounts") or [] if a.get("url")),
            avatar=avatar,
        )
    if image.status_code == 200:
        return Used(avatar=avatar)
    if image.status_code == profile.status_code == 404:
        return False
