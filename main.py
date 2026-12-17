import discord, requests, asyncio, os

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
TWITCH_CLIENT_ID = os.getenv("TWITCH_CLIENT_ID")
TWITCH_SECRET = os.getenv("TWITCH_SECRET")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))

STREAMERS = ["satoru"]

intents = discord.Intents.default()
client = discord.Client(intents=intents)
live_already = set()

def get_twitch_token():
    r = requests.post("https://id.twitch.tv/oauth2/token", params={
        "client_id": TWITCH_CLIENT_ID,
        "client_secret": TWITCH_SECRET,
        "grant_type": "client_credentials"
    })
    return r.json()["access_token"]

async def check_live():
    await client.wait_until_ready()
    channel = client.get_channel(CHANNEL_ID)
    while True:
        try:
            token = get_twitch_token()
            headers = {"Client-ID": TWITCH_CLIENT_ID, "Authorization": f"Bearer {token}"}
            for name in STREAMERS:
                r = requests.get(f"https://api.twitch.tv/helix/streams?user_login={name}", headers=headers).json()
                is_live = len(r.get("data", [])) > 0
                if is_live and name not in live_already:
                    live_already.add(name)
                    data = r["data"][0]
                    embed = discord.Embed(title=f"🔴 {name} ist jetzt LIVE!", url=f"https://twitch.tv/{name}", color=0x9146FF)
                    embed.add_field(name="Titel", value=data["title"], inline=False)
                    embed.add_field(name="Spiel", value=data["game_name"], inline=True)
                    await channel.send(embed=embed)
                if not is_live and name in live_already:
                    live_already.remove(name)
        except Exception as e:
            print(e)
        await asyncio.sleep(60)

@client.event
async def on_ready():
    print(f"Eingeloggt als {client.user}")
    client.loop.create_task(check_live())

client.run(DISCORD_TOKEN)
