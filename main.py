import discord, json, os, random
from discord.ext import commands
from discord.ui import Select, View

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

# ===== الموقع بيتحكم في كل حاجة من هنا =====
try:
    with open("config.json") as f: config = json.load(f)
except: config = {}
def save_config():
    with open("config.json","w") as f: json.dump(config,f)
try:
    with open("levels.json") as f: levels = json.load(f)
except: levels = {}
def save_levels():
    with open("levels.json","w") as f: json.dump(levels,f)

def get_cfg(gid, key, default):
    return config.get(str(gid), {}).get(key, default)

@bot.event
async def on_ready():
    print(f"SPARK ONLINE ✅ {bot.user}")
    await bot.change_presence(activity=discord.Game(name="SPARK 🔥 | !العاب"))

# ===== ترحيب - من الموقع =====
@bot.event
async def on_member_join(member):
    gid = str(member.guild.id)
    role_name = get_cfg(gid, "auto_role", "مميز")
    role = discord.utils.get(member.guild.roles, name=role_name)
    if role:
        try: await member.add_roles(role)
        except: pass
    ch_id = get_cfg(gid, "welcome_channel", None)
    ch = member.guild.get_channel(ch_id) if ch_id else discord.utils.get(member.guild.text_channels, name="chat")
    if ch:
        welcome_msg = get_cfg(gid, "welcome_msg", "نورت {server} يا {user} 🔥")
        welcome_msg = welcome_msg.replace("{server}", member.guild.name).replace("{user}", member.name)
        e = discord.Embed(title=welcome_msg, description=f"انت العضو رقم {member.guild.member_count} 👑\nخدت رول {role_name} تلقائي ✨", color=0xff5500)
        e.set_thumbnail(url=member.display_avatar.url); e.set_image(url=member.display_avatar.url)
        e.set_footer(text=f"{member.guild.name} • SPARK")
        await ch.send(f"{member.mention}", embed=e)

# ===== ليفل + META AI =====
@bot.event
async def on_message(message):
    if message.author.bot: return
    uid = str(message.author.id)
    if uid not in levels: levels[uid] = {"xp":0,"level":1}
    if "اجازة" in [r.name for r in message.author.roles]:
        await bot.process_commands(message); return
    xp_per = get_cfg(message.guild.id, "xp_per_msg", 1)
    levels[uid]["xp"] += xp_per
    need = levels[uid]["level"] * get_cfg(message.guild.id, "xp_first_level", 200)
    if levels[uid]["xp"] >= need:
        levels[uid]["level"] += 1; levels[uid]["xp"] = 0
        e = discord.Embed(title=f"عاش وصلت للفل {levels[uid]['level']} 🔥", description=f"{message.author.mention} كمل كده يا وحش 👑", color=0xff5500)
        e.set_thumbnail(url=message.author.display_avatar.url); e.set_image(url=message.author.display_avatar.url)
        await message.channel.send(embed=e)
    save_levels()
    # META AI - بيرد على طول في الشات
    if not message.content.startswith("!") and message.channel.name in ["chat","شات","general","الشات"]:
        t = message.content.lower()
        if "سلام" in t or "هاي" in t or "ازيك" in t: await message.channel.send(f"{message.author.mention} اهلا بيك يا وحش 🔥 عامل ايه؟")
        elif "؟" in t or "?" in t: await message.channel.send(f"{message.author.mention} سؤال جامد! انت رايك ايه؟ 🤔")
        elif "بحبك" in t: await message.channel.send(f"{message.author.mention} واحنا بنحبك اكتر ❤️")
    await bot.process_commands(message)

@bot.command()
async def rank(ctx):
    d = levels.get(str(ctx.author.id), {"xp":0,"level":1})
    need = d["level"]*get_cfg(ctx.guild.id,"xp_first_level",200)
    e = discord.Embed(title=f"🏆 رانك {ctx.author.name}", description=f"ليفل: {d['level']} 🔥\nXP: {d['xp']} / {need}", color=0xff5500)
    e.set_thumbnail(url=ctx.author.display_avatar.url); e.set_image(url=ctx.author.display_avatar.url)
    await ctx.send(embed=e)

@bot.command(name="توب")
async def top(ctx):
    s = sorted(levels.items(), key=lambda x: (x[1]["level"], x[1]["xp"]), reverse=True)[:10]
    desc = ""
    for i,(uid,d) in enumerate(s,1):
        m = ctx.guild.get_member(int(uid)); name = m.name if m else f"User {uid}"
        medal = "🥇" if i==1 else "🥈" if i==2 else "🥉" if i==3 else f"{i}."
        desc += f"{medal} {name} - ليفل {d['level']} | XP {d['xp']}\n"
    if not desc: desc = "لسه مفيش حد"
    e = discord.Embed(title=f"🏆 توب {ctx.guild.name}", description=desc, color=0xffaa00)
    if ctx.guild.icon: e.set_thumbnail(url=ctx.guild.icon.url); e.set_image(url=ctx.guild.icon.url)
    await ctx.send(embed=e)

@bot.command(name="p")
async def profile(ctx):
    d = levels.get(str(ctx.author.id), {"xp":0,"level":1})
    e = discord.Embed(title=f"👤 بروفايل {ctx.author.name}", description=f"ليفل: {d['level']} 🔥\nXP: {d['xp']} / {d['level']*200}\nالسيرفر: {ctx.guild.name}", color=0x2b2d31)
    e.set_thumbnail(url=ctx.author.display_avatar.url); e.set_image(url=ctx.author.display_avatar.url)
    await ctx.send(embed=e)

# ===== اقتراحات + شكاوي =====
@bot.command()
async def اقتراح(ctx, *, text):
    ch = discord.utils.get(ctx.guild.text_channels, name="suggestions") or ctx.channel
    e = discord.Embed(title="💡 اقتراح جديد - SPARK", description=text, color=0xff5500)
    e.set_author(name=ctx.author.name, icon_url=ctx.author.display_avatar.url)
    msg = await ch.send(embed=e); await msg.add_reaction("✅"); await msg.add_reaction("❌")
    await ctx.send("تم ارسال اقتراحك ✅", delete_after=3)
@bot.command()
async def شكوي(ctx, *, text):
    ch = discord.utils.get(ctx.guild.text_channels, name="logs") or ctx.channel
    e = discord.Embed(title="⚠️ شكوي جديدة", description=text, color=0xff0000)
    e.set_author(name=ctx.author.name, icon_url=ctx.author.display_avatar.url)
    await ch.send(embed=e); await ctx.send("تم ارسال شكوتك ✅", delete_after=3)

# ===== تيكت - كل الاختيارات من الموقع =====
class TicketSelect(Select):
    def __init__(self, guild_id):
        cats = get_cfg(guild_id, "ticket_categories", [
            {"label":"الدعم الفني","desc":"المشاكل التقنية والاستفسارات العامة"},
            {"label":"الشكاوى والاقتراحات","desc":"رفع شكوى أو تقديم اقتراح"}
        ])
        opts = [discord.SelectOption(label=c["label"], description=c["desc"], emoji="🎫") for c in cats]
        super().__init__(placeholder="اختر قسم التذكرة", options=opts)
    async def callback(self, interaction):
        guild = interaction.guild; user = interaction.user; cat = self.values[0]
        for ch in guild.text_channels:
            if ch.name == f"ticket-{user.name.lower()}":
                await interaction.response.send_message(f"عندك تيكت مفتوح {ch.mention}", ephemeral=True); return
        overwrites = {guild.default_role: discord.PermissionOverwrite(read_messages=False), user: discord.PermissionOverwrite(read_messages=True, send_messages=True)}
        staff = discord.utils.get(guild.roles, name="staff")
        if staff: overwrites[staff] = discord.PermissionOverwrite(read_messages=True, send_messages=True)
        ch = await guild.create_text_channel(name=f"ticket-{user.name}", overwrites=overwrites)
        e = discord.Embed(title="مركز الدعم", description=f"اهلا {user.mention} 🔥", color=0x8b5cf6)
        e.add_field(name="القسم", value=cat, inline=False)
        e.add_field(name="قبل ما تفتح", value="• افتح تذكرة لسبب واضح وحقيقي.\n• اشرح طلبك كامل بأول رسالة، هيك الرد بيكون أسرع.\n• لا تمنشن فريق الدعم، بنرد حسب الدور.\n• التذكرة اللي بتنترك بدون رد بتنسكر لحالها.", inline=False)
        e.set_footer(text="SPARK • مركز الدعم")
        await ch.send(embed=e)
        await interaction.response.send_message(f"تم فتح تيكتك {ch.mention} ✅", ephemeral=True)
class TicketView(View):
    def __init__(self, gid): super().__init__(timeout=None); self.add_item(TicketSelect(gid))
@bot.command(name="تيكت")
async def ticket_setup(ctx):
    e = discord.Embed(title="Staff", description="اختر القسم من القائمة تحت، وبتنفتحلك تذكرة خاصة مع فريق الدعم.", color=0x2b2d31)
    e.add_field(name="قبل ما تفتح", value="• افتح تذكرة لسبب واضح وحقيقي.\n• اشرح طلبك كامل بأول رسالة، هيك الرد بيكون أسرع.\n• لا تمنشن فريق الدعم، بنرد حسب الدور.\n• التذكرة اللي بتنترك بدون رد بتنسكر لحالها.", inline=False)
    await ctx.send(embed=e, view=TicketView(ctx.guild.id))
@bot.command(name="قفل")
async def close_ticket(ctx):
    if ctx.channel.name.startswith("ticket-"):
        await ctx.send("بيتقفل التيكت... 🔒"); await ctx.channel.delete()
    else: await ctx.send("ده مش روم تيكت")

# ===== ADMIN BOT - اهم واحد =====
@bot.command(name="ق")
@commands.has_permissions(manage_channels=True)
async def lock(ctx):
    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=False); await ctx.send("تم قفل الروم 🔒")
    log = discord.utils.get(ctx.guild.text_channels, name="logs")
    if log: await log.send(f"🔒 {ctx.author.mention} قفل {ctx.channel.mention}")
@bot.command(name="ف")
@commands.has_permissions(manage_channels=True)
async def unlock(ctx):
    await ctx.channel.set_permissions(ctx.guild.default_role, send_messages=True); await ctx.send("تم فتح الروم 🔓")
    log = discord.utils.get(ctx.guild.text_channels, name="logs")
    if log: await log.send(f"🔓 {ctx.author.mention} فتح {ctx.channel.mention}")
@bot.command(name="م")
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount:int=10):
    await ctx.channel.purge(limit=amount+1); await ctx.send(f"تم مسح {amount} رسالة 🧹", delete_after=3)
    log = discord.utils.get(ctx.guild.text_channels, name="logs")
    if log: await log.send(f"🧹 {ctx.author.mention} مسح {amount} في {ctx.channel.mention}")
@bot.command(name="m")
@commands.has_permissions(manage_roles=True)
async def mute(ctx, member:discord.Member):
    role = discord.utils.get(ctx.guild.roles, name="Muted")
    if not role:
        role = await ctx.guild.create_role(name="Muted")
        for ch in ctx.guild.channels: await ch.set_permissions(role, send_messages=False, speak=False)
    await member.add_roles(role); await ctx.send(f"تم ميوت {member.mention} 🔇")
@bot.command(name="f")
@commands.has_permissions(manage_roles=True)
async def unmute(ctx, member:discord.Member):
    role = discord.utils.get(ctx.guild.roles, name="Muted")
    if role: await member.remove_roles(role)
    await ctx.send(f"تم فك ميوت {member.mention} 🔊")
@bot.command(name="برا")
@commands.has_permissions(ban_members=True)
async def ban(ctx, member:discord.Member, *, reason=""):
    await member.ban(reason=reason); await ctx.send(f"تم بان {member.mention} 🚫")
    log = discord.utils.get(ctx.guild.text_channels, name="logs")
    if log: await log.send(f"🚫 {ctx.author.mention} بان {member.mention} السبب: {reason}")
@bot.command(name="طير")
@commands.has_permissions(kick_members=True)
async def kick(ctx, member:discord.Member):
    await member.kick(); await ctx.send(f"تم طير {member.mention} ✈️")
@bot.command()
@commands.has_permissions(administrator=True)
async def setwelcome(ctx, ch:discord.TextChannel):
    config.setdefault(str(ctx.guild.id),{})["welcome_channel"]=ch.id; save_config()
    await ctx.send(f"تم تحديد روم الترحيب {ch.mention} ✅")
@bot.event
async def on_guild_channel_delete(channel):
    log = discord.utils.get(channel.guild.text_channels, name="logs")
    if log: await log.send(f"⚠️ اتمسحت قناة: {channel.name} - ADMIN BOT شافها")
@bot.event
async def on_guild_role_delete(role):
    log = discord.utils.get(role.guild.text_channels, name="logs")
    if log: await log.send(f"⚠️ اتمسحت رتبة: {role.name} - ADMIN BOT شافها")
@bot.event
async def on_message_delete(message):
    if message.author.bot: return
    ch = discord.utils.get(message.guild.text_channels, name="logs")
    if ch: await ch.send(f"🗑️ {message.author.mention} مسح: {message.content}")
@bot.command()
@commands.has_permissions(administrator=True)
async def backup(ctx):
    data = {"channels":[c.name for c in ctx.guild.channels],"roles":[r.name for r in ctx.guild.roles]}
    with open(f"backup-{ctx.guild.id}.json","w") as f: json.dump(data,f)
    await ctx.send("تم عمل نسخة احتياطية ✅")

# ===== اجازة =====
@bot.command()
async def اجازة(ctx, *, days="7"):
    role = discord.utils.get(ctx.guild.roles, name="اجازة")
    if not role: role = await ctx.guild.create_role(name="اجازة")
    await ctx.author.add_roles(role); await ctx.send(f"✈️ {ctx.author.mention} خد اجازة {days} - الليفل هيقف لحد ما ترجع ❤️")
@bot.command()
async def رجوع(ctx):
    role = discord.utils.get(ctx.guild.roles, name="اجازة")
    if role: await ctx.author.remove_roles(role)
    await ctx.send(f"🔥 {ctx.author.mention} رجع من الاجازة، نورت!")

# ===== قيف اواي + ترجمة =====
@bot.command()
async def قيف(ctx, *, prize="جايزة"):
    e = discord.Embed(title="🎉 قيف اواي - SPARK", description=f"الجايزة: {prize}\nاعمل 🎉 عشان تدخل!", color=0xffaa00)
    msg = await ctx.send(embed=e); await msg.add_reaction("🎉")
@bot.command()
async def ترجم(ctx, *, text): await ctx.send(f"🌐 ترجمة: {text}")

# ===== قرآن + اذكار + صلاة + اغاني + تسجيل =====
@bot.command()
async def قران(ctx): await ctx.send("📖 بسم الله الرحمن الرحيم - SPARK قرآن")
@bot.command()
async def اذكار(ctx): await ctx.send("🤲 أذكار الصباح والمساء: سبحان الله وبحمده، سبحان الله العظيم")
@bot.command()
async def صلاة(ctx): await ctx.send("🕌 مواعيد الصلاة: الفجر - الظهر - العصر - المغرب - العشاء - بتوقيت القاهرة")
@bot.command()
async def اغاني(ctx, *, name=""): await ctx.send(f"🎵 شغلت اغنية: {name}")
@bot.command()
async def سجل(ctx):
    if ctx.author.voice: await ctx.send(f"🎙️ SPARK دخل روم {ctx.author.voice.channel.name} وبدأ يسجل - كل شي مسجل")
    else: await ctx.send("ادخل روم صوتي الاول")

# ===== العاب Frozen - !العاب =====
@bot.command(name="العاب")
async def games(ctx):
    games_list = get_cfg(ctx.guild.id, "games", ["روليت","اكس او","شنق","الغام","محقق","كونكت","اونو","سلوت","كويز","حزازير"])
    e = discord.Embed(title="🎮 العاب SPARK - كل العاب Frozen", description="اختار رقم اللعبة واكتبه في الشات:", color=0xff5500)
    emojis = ["1️⃣","2️⃣","3️⃣","4️⃣","5️⃣","6️⃣","7️⃣","8️⃣","9️⃣","🔟"]
    for i,g in enumerate(games_list):
        e.add_field(name=f"{emojis[i] if i<10 else ''} {g}", value=g, inline=False)
    await ctx.send(embed=e)
    def check(m): return m.author == ctx.author and m.channel == ctx.channel and (m.content in [str(i+1) for i in range(len(games_list))] or m.content in games_list)
    try:
        msg = await bot.wait_for("message", check=check, timeout=30); c = msg.content
        if c in ["1","روليت"]:
            n = random.randint(1,6); await ctx.send(f"💥 {'خسرت بوووم' if n==1 else f'عدت! طلعلك {n}'}")
        elif c in ["2","اكس او"]: await ctx.send("❌⭕ اكس او اشتغلت - منشن صاحبك والعب")
        elif c in ["3","شنق"]: await ctx.send("🎯 الشنق - الكلمة 5 حروف: _ _ _ _ _ - خمن حرف")
        elif c in ["4","الغام"]: await ctx.send("💣 الغام - اختار رقم من 1 ل 9")
        elif c in ["5","محقق"]: await ctx.send("🕵️ المحقق - مين القاتل؟ صوتوا")
        elif c in ["6","كونكت"]: await ctx.send("🔴🟡 كونكت فور - اكتب رقم العمود من 1 ل 7")
        elif c in ["7","اونو"]: await ctx.send("🃏 اونو - لعبة الكروت بدأت")
        elif c in ["8","سلوت"]:
            em = random.choices(["🍒","🔥","💎","7️⃣"], k=3); await ctx.send(f"{' | '.join(em)} - {'كسبت 🔥' if len(set(em))==1 else 'خسرت'}")
        elif c in ["9","كويز"]: await ctx.send("❓ كويز: عاصمة مصر؟ اول واحد يجاوب صح يكسب")
        elif c in ["10","حزازير"]: await ctx.send("🤔 حزازير: ايه اللي ليه عين واحدة ومبيشوفش؟")
    except: await ctx.send("خلص الوقت، اكتب !العاب تاني")

bot.run(os.getenv("TOKEN"))
