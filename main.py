import os
import time
from datetime import timedelta
import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="", intents=intents)

# تتبع الرسائل لكشف التكرار: {user_id: [timestamps]}
user_messages = {}
SPAM_LIMIT = 4
SPAM_WINDOW = 5.0
WARNED_USERS = set()


def is_staff(member: discord.Member) -> bool:
    if not isinstance(member, discord.Member):
        return False
    perms = member.guild_permissions
    return perms.manage_channels or perms.moderate_members or perms.administrator


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_message(message: discord.Message):
    if message.author.bot or not message.guild:
        return

    content = message.content.strip()
    lower = content.lower()
    author = message.author

    # 1) أوامر قفل وفتح الشات للمشرفين/الإدارة
    if lower == "lk":
        if is_staff(author):
            overwrite = message.channel.overwrites_for(message.guild.default_role)
            overwrite.send_messages = False
            await message.channel.set_permissions(message.guild.default_role, overwrite=overwrite)
            await message.channel.send("🔒 تم قفل الشات.")
        return

    if lower == "un":
        if is_staff(author):
            overwrite = message.channel.overwrites_for(message.guild.default_role)
            overwrite.send_messages = None
            await message.channel.set_permissions(message.guild.default_role, overwrite=overwrite)
            await message.channel.send("🔓 تم فتح الشات.")
        return

    # 2) نظام منع التكرار (تحذير أول مرة، ثم تايم أوت 30 دقيقة)
    now = time.monotonic()
    timestamps = user_messages.get(author.id, [])
    timestamps = [t for t in timestamps if now - t <= SPAM_WINDOW]
    timestamps.append(now)
    user_messages[author.id] = timestamps

    if len(timestamps) >= SPAM_LIMIT:
        user_messages[author.id] = []
        if author.id not in WARNED_USERS:
            WARNED_USERS.add(author.id)
            await message.channel.send(f"{author.mention} لا تكرر لا احط التايم بحلقك")
            return
        else:
            if isinstance(author, discord.Member) and not author.guild_permissions.administrator:
                try:
                    await author.timeout(timedelta(minutes=30), reason="تكرار الرسائل")
                except discord.Forbidden:
                    pass
            await message.channel.send(f"{author.mention} أكلت تايم أوت 30 دقيقة بسبب التكرار.")
            return

    # 3) الردود التلقائية على الكلمات والعبارات
    if "ترف" in content:
        await message.channel.send("هلا بتاج راسي ترف 👑")
        return

    if "ذبانه" in content or "ذبابة" in content:
        await message.channel.send("🪰")
        return

    if "أبوسعد" in content or "ابوسعد" in content or "محمد" in content:
        await message.channel.send("قناة أبوسعد على كيك: https://kick.com/abs")
        return

    if "ابي ادمن" in content or "ابي مود" in content:
        await message.channel.send("تخسي ماتستاهل")
        return

    greetings = [
        "السلام عليكم",
        "السلام عليكم ورحمة الله",
        "السلام عليكم ورحمة الله وبركاته",
        "السلام عليكم ورحمه الله",
        "السلام عليكم ورحمه الله وبركاته",
    ]
    if any(g in content for g in greetings):
        await message.channel.send("وعليكم السلام ورحمه الله وبركاته")
        return

    if "سيرفركم نايم" in content or "سيرفركم نايمين" in content:
        await message.channel.send("سد حلقك لا ابلعك باند")
        return


token = os.getenv("DISCORD_TOKEN")
if not token:
    raise RuntimeError("DISCORD_TOKEN environment variable is not set.")

bot.run(token)
