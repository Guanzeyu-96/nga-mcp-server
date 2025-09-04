import asyncio
from server import list_latest_topics, list_hot_today, list_sections, get_topic_details

async def main():
    print("== list_latest_topics page=1 ==")
    latest = await list_latest_topics(page=1)
    print({"count": len(latest.get("topics", []))})
    if latest.get("topics"):
        print({"first": latest["topics"][0]})

    print("
== list_hot_today ==")
    hot = await list_hot_today()
    print({"count": len(hot.get("topics", []))})
    if hot.get("topics"):
        print({"first": hot["topics"][0]})

    print("
== list_sections ==")
    sections = await list_sections()
    print({"count": len(sections.get("sections", []))})
    if sections.get("sections"):
        print({"first": sections["sections"][0]})

    if latest.get("topics"):
        tid = latest["topics"][0]["tid"]
        print(f"
== get_topic_details tid={tid} ==")
        details = await get_topic_details(topic_id=tid)
        print({k: details.get(k) for k in ("title", "first_post_text")})

asyncio.run(main())
