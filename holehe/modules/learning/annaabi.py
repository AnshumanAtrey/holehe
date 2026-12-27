from holehe.web import NoAnswer, site


@site("annaabi.ee", "register")
async def annaabi(email, web):
    show_url = "https://annaabi.ee"
    response = await web.get(
        f"{show_url}/register.php",
        params={"go": "1", "emailcheck": email},
        headers={"Referer": f"{show_url}/register.php"},
    )
    if response.headers.get("cf-mitigated") == "challenge":
        raise NoAnswer("Cloudflare challenge, cannot be solved without a browser")
    if response.status_code != 200:
        raise NoAnswer(f"Unexpected response status: {response.status_code}")
    body = response.text
    taken = 'value="2" id="psemail"' in body and "Sellise emailiga kasutaja on juba registreerinud" in body
    available = 'value="1" id="psemail"' in body and "See email on vaba" in body
    if taken != available:
        return taken
