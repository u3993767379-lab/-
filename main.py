import os, asyncio, aiohttp, discord
from discord.ext import tasks

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID", "0"))

# HIER NUR DEIN TWITCH LINK EINTRAGEN:
TWITCH_CHANNELS = ["squeasyfnr"]

intents = discord.Intents.default()
client = discord.Client(intents=intents)
already_live = set()

async def is_live(channel):
    # Checkt einfach die Twitch-Seite, ohne API / ohne Secret
    url = f"https://www.twitch.tv/{channel}"
    headers = {"User-Agent": "Mozilla/5.0", "Client-Id": "kimne78kx3ncx6brgo4mv6wki5h1ko"}
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as r:
                text = await r.text()
                return '"isLiveBroadcast":true' in text
    except:
        return False

@tasks.loop(seconds=60)
async def check_live():
    for ch in TWITCH_CHANNELS:
        live = await is_live(ch)
        if live and ch not in already_live:
            already_live.add(ch)
            discord_channel = client.get_channel(CHANNEL_ID)
            if discord_channel:
                embed = discord.Embed(
                    title=f"{ch} ist jetzt LIVE auf Twitch!",
                    description=f"Schaut rein: https://www.twitch.tv/{ch}",
                    color=0x9146FF
                )
                await discord_channel.send(embed=embed)
        if not live and ch in already_live:
            already_live.remove(ch)

@client.event
async def on_ready():
    print(f"Eingeloggt als {client.user} - checke nur noch twitch.tv/squeasyfnr")
    check_live.start()

client.run(DISCORD_TOKEN)
