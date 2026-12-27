from holehe.web import site


@site("office365.com", "other")
async def office365(email, web):
    """Outlook answers 200 for its own mailboxes and sends every other address to that address's domain."""
    response = await web.get(
        f"https://outlook.office365.com/autodiscover/autodiscover.json/v1.0/{email}",
        params={"Protocol": "Autodiscoverv1"},
        headers={"User-Agent": "Microsoft Office/16.0 (Windows NT 10.0; Microsoft Outlook 16.0.12026; Pro)"},
        allow_redirects=False,
    )
    return {200: True, 302: False}.get(response.status_code)
