import discord
from discord.ext import commands
from discord import app_commands
import datetime
import os
from dotenv import load_dotenv

# تحميل التوكن من .env
load_dotenv()
TOKEN = os.getenv("TOKEN")

ALLOWED_USER_ID = 1078347385996050454

# ===== لوقات =====
LOGS = {
    "delete": 1489210665947234344,
    "edit": 1489210225381605407,
    "image": 1489211161676087347,
    "join": 1489211325518450749,
    "leave": 1489211483446312970,
    "ban": 1489213662387372173,
    "kick": 1489214097349148763,
    "timeout": 1489213992344883220,
    "role": 1489355700474871808,
    "channel": 1489355818494332958,
    "voice": 1489214526128656414
}

auto_reactions = {}

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.voice_states = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ===== Embed =====
def make_embed(title, color, guild):
    e = discord.Embed(title=title, color=color, timestamp=datetime.datetime.utcnow())
    if guild.icon:
        e.set_footer(text=guild.name, icon_url=guild.icon.url)
    return e

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"🚀 {bot.user}")

# =========================
# 🔥 BOT REACTION COMMANDS
# =========================
reaction_group = app_commands.Group(name="bot-reaction", description="Reaction commands")

@reaction_group.command(name="auto")
@app_commands.describe(channel="الروم", mode="النوع", emoji="الإيموجي")
@app_commands.choices(mode=[
    app_commands.Choice(name="Messages Only", value="messages"),
    app_commands.Choice(name="Media Only", value="media")
])
async def auto_reaction(interaction: discord.Interaction, channel: discord.TextChannel, mode: app_commands.Choice[str], emoji: str):
    
    if interaction.user.id != ALLOWED_USER_ID:
        await interaction.response.send_message("❌ ما عندك صلاحية", ephemeral=True)
        return

    auto_reactions[channel.id] = {
        "mode": mode.value,
        "emoji": emoji
    }

    await interaction.response.send_message(f"✅ تم التفعيل في {channel.mention}")

@reaction_group.command(name="stop")
async def stop_auto(interaction: discord.Interaction, channel: discord.TextChannel):

    if interaction.user.id != ALLOWED_USER_ID:
        await interaction.response.send_message("❌ ما عندك صلاحية", ephemeral=True)
        return

    if channel.id in auto_reactions:
        del auto_reactions[channel.id]
        await interaction.response.send_message(f"🛑 تم الإيقاف في {channel.mention}")
    else:
        await interaction.response.send_message("❌ مو مفعل", ephemeral=True)

bot.tree.add_command(reaction_group)

# =========================
# 🔥 BOT LOG COMMANDS
# =========================
log_group = app_commands.Group(name="bot-log", description="Log commands")

@log_group.command(name="set")
@app_commands.describe(log_type="نوع اللوق", channel="الروم")
@app_commands.choices(log_type=[
    app_commands.Choice(name="Delete", value="delete"),
    app_commands.Choice(name="Edit", value="edit"),
    app_commands.Choice(name="Image", value="image"),
    app_commands.Choice(name="Join", value="join"),
    app_commands.Choice(name="Leave", value="leave"),
    app_commands.Choice(name="Ban", value="ban"),
    app_commands.Choice(name="Kick", value="kick"),
    app_commands.Choice(name="Timeout", value="timeout"),
    app_commands.Choice(name="Role", value="role"),
    app_commands.Choice(name="Channel", value="channel"),
    app_commands.Choice(name="Voice", value="voice"),
])
async def set_log(interaction: discord.Interaction, log_type: app_commands.Choice[str], channel: discord.TextChannel):

    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ لازم ادمن", ephemeral=True)
        return

    LOGS[log_type.value] = channel.id
    await interaction.response.send_message(f"✅ تم التحديد في {channel.mention}")

bot.tree.add_command(log_group)

# =========================
# 🔥 EVENTS
# =========================

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    config = auto_reactions.get(message.channel.id)
    if config:
        try:
            if config["mode"] == "messages" and not message.attachments:
                await message.add_reaction(config["emoji"])
            elif config["mode"] == "media" and message.attachments:
                await message.add_reaction(config["emoji"])
        except:
            pass

    if message.attachments and LOGS["image"]:
        ch = bot.get_channel(LOGS["image"])
        for f in message.attachments:
            if f.content_type and "image" in f.content_type:
                e = make_embed("🖼️ صورة", discord.Color.blue(), message.guild)
                e.set_image(url=f.url)
                await ch.send(embed=e)

    await bot.process_commands(message)

@bot.event
async def on_message_delete(message):
    if message.author.bot or not LOGS["delete"]:
        return
    ch = bot.get_channel(LOGS["delete"])
    e = make_embed("🗑️ حذف", discord.Color.red(), message.guild)
    e.add_field(name="👤", value=message.author.mention)
    await ch.send(embed=e)

# ===== تشغيل البوت =====
bot.run(TOKEN)