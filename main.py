import os, asyncio, aiohttp, discord
from discord.ext import tasks, commands

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
TWITCH_CHANNELS = ["squeasyfnr"]
CHANNEL_NAME = "twitch"

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

already_live = set()
enabled = True

async def is_live(channel):
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"https://decapi.me/twitch/uptime/{channel}") as r:
                text = await r.text()
                return "offline" not in text.lower()
    except:
        return False

@tasks.loop(seconds=60)
async def check_live():
    if not enabled:
        return
    for ch in TWITCH_CHANNELS:
        live = await is_live(ch)
        if live and ch not in already_live:
            already_live.add(ch)
            for guild in bot.guilds:
                for dc in guild.text_channels:
                    if dc.name == CHANNEL_NAME:
                        embed = discord.Embed(
                            title=f"{ch} ist jetzt LIVE auf Twitch!",
                            description=f"Schaut rein: https://www.twitch.tv/{ch}",
                            color=0x9146FF
                        )
                        await dc.send(embed=embed)
        if not live and ch in already_live:
            already_live.remove(ch)

@bot.command()
async def test(ctx):
    await ctx.send("Test funktioniert! Bot kann hier schreiben ✅ Und Live-Check: squeasyfnr ist live = " + str(await is_live("squeasyfnr")))

@bot.command()
async def on(ctx):
    global enabled
    enabled = True
    await ctx.send("Bot ist AN ✅")

@bot.command()
async def off(ctx):
    global enabled
    enabled = False
    await ctx.send("Bot ist AUS ❌")

@bot.event
async def on_ready():
    print(f"Eingeloggt als {bot.user}")
    check_live.start()

bot.run(DISCORD_TOKEN)
