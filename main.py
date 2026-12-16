import discord, json
from discord.ext import commands

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

def load_config():
    try:
        with open("config.json") as f: return json.load(f)
    except: return {}

def load_levels():
    try:
        with open("levels.json") as f: return json.load(f)
    except: return {}

levels = load_levels()
def save_levels():
    with open("levels.json","w") as f: json.dump(levels,f)

@bot.event
async def on_ready():
    print(f"SPARK ONLINE ✅ {bot.user}")

@bot.event
async def on_member_join(member):
    role = discord.utils.get(member.guild.roles, name="مميز")
    if role:
        try: await member.add_roles(role)
        except: pass
    ch = discord.utils.get(member.guild.text_channels, name="chat")
    if ch:
        e = discord.Embed(title=f"نورت {member.guild.name} يا {member.name} 🔥", description=f"انت العضو رقم {member.guild.member_count} 👑", color=0xff5500)
        e.set_thumbnail(url=member.display_avatar.url); e.set_image(url=member.display_avatar.url)
        await ch.send(f"{member.mention}", embed=e)

@bot.event
async def on_message(message):
    if message.author.bot: return
    uid = str(message.author.id)
    if uid not in levels: levels[uid] = {"xp":0,"level":1}
    levels[uid]["xp"] += 1
    need = levels[uid]["level"] * 200
    if levels[uid]["xp"] >= need:
        levels[uid]["level"] += 1; levels[uid]["xp"] = 0
        await message.channel.send(f"{message.author.mention} عاش وصلت للفل {levels[uid]['level']} 🔥")
    save_levels()

    # الردود من الموقع بس - مفيش حاجة في الكود
    config = load_config()
    site_replies = config.get(str(message.guild.id), {}).get("auto_replies", {})
    for word, reply in site_replies.items():
        if word.lower() in message.content.lower() and not message.content.startswith("!"):
            await message.channel.send(reply)
            break

    await bot.process_commands(message)

@bot.command()
async def rank(ctx):
    d = levels.get(str(ctx.author.id), {"xp":0,"level":1})
    await ctx.send(f"ليفل: {d['level']} 🔥 | XP: {d['xp']} / {d['level']*200}")

@bot.command(name="تقديم")
async def apply(ctx):
    await ctx.send("**تقديم لادارة خادم**\nانسخ الفورم من الموقع واملاه في التيكت")

bot.run("TOKEN")
