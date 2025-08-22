import discord
from discord.ext import commands
import logging
from dotenv import load_dotenv
import os
import asyncio

load_dotenv()
token = os.getenv('DISCORD_TOKEN')

handler = logging.FileHandler(filename='discord.log', encoding='utf-8', mode='w')
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!d', intents=intents)

removed_roles_cache = {}

@bot.event
async def on_ready():
    print(f"Online UWU, {bot.user.name}")


def parse_duration(duration_str: str) -> int | None:
    try:
        unit = duration_str[-1].lower()
        value = int(duration_str[:-1])
        if unit == "d":
            return value * 86400
        elif unit == "h":
            return value * 3600
        elif unit == "m":
            return value * 60
        elif unit == "s":
            return value
        else:
            return None
    except:
        return None


def is_staff():
    async def predicate(ctx):
        staff_role = discord.utils.get(ctx.guild.roles, name="Staff")
        if staff_role in ctx.author.roles:
            return True
        else:
            await ctx.send(f"{ctx.author.mention}, you are not a high enough role to use this command.")
            return False
    return commands.check(predicate)


@bot.command()
@is_staff()
async def h(ctx, duration: str, member: discord.Member):
    hidden_role = discord.utils.get(ctx.guild.roles, name="Hidden")
    if not hidden_role:
        await ctx.send("Error: role Hidden not found")
        return

    seconds = parse_duration(duration)
    if not seconds:
        await ctx.send("Invalid duration, please try again")
        return

    roles_to_remove_names = [
        "DAVID BASZUCKI", "Basement Owner", "basement Admin", "Basement Staff",
        "basement helper", "Basement Dweller", "Basement Partners",
        "Basement Announcements Pings", "Staff", "(lv100) buddy... why the FUCK do you have this role??? take a shower NOW",
        "(LV50) err this sever cant be THAT fun", "(LV25) nice, you can like... try to become a mod.",
        "(lv15) woah u talked more... keep going", "(LV10) so what, you talked a little bit",
        "(LV5) ur not  special."
    ]

    roles_to_restore = [role for role in member.roles if role.name in roles_to_remove_names]

    try:
        await member.remove_roles(*roles_to_restore)
    except discord.Forbidden:
        await ctx.send("you do not meet the requirements to use this command.")
        return

    removed_roles_cache[member.id] = roles_to_restore

    await member.add_roles(hidden_role)
    await ctx.send(f"{member.mention} has been hidden for {duration}.")

    await asyncio.sleep(seconds)
    await member.remove_roles(hidden_role)
    if member.id in removed_roles_cache:
        await member.add_roles(*removed_roles_cache[member.id])
        del removed_roles_cache[member.id]


@bot.command()
@is_staff()
async def rh(ctx, member: discord.Member):
    hidden_role = discord.utils.get(ctx.guild.roles, name="Hidden")
    if not hidden_role:
        await ctx.send("Error: role Hidden not found")
        return

    if hidden_role in member.roles:
        await member.remove_roles(hidden_role)

    if member.id in removed_roles_cache:
        await member.add_roles(*removed_roles_cache[member.id])
        del removed_roles_cache[member.id]


@bot.event
async def on_message(message):
    if message.author.bot and not message.reference:
        return

    staff_role = discord.utils.get(message.guild.roles, name="Staff")
    hidden_role = discord.utils.get(message.guild.roles, name="Hidden")
    david_role = discord.utils.get(message.guild.roles, name="DAVID BASZUCKI")

    if bot.user in message.mentions and message.reference is None:
        if staff_role and staff_role in message.author.roles:
            await message.reply("hi cutie")
        else:
            await message.reply("i hope u stub ur toe you ugly human")

    if message.reference and message.reference.resolved:
        replied_message = message.reference.resolved
        content = message.content.lower().strip()

        if staff_role and staff_role in message.author.roles and replied_message.author == bot.user:
            if content == "clanker":
                await message.reply("what did you say...")
                return
            elif replied_message.content == "what did you say...":
                if content == "you heard me":
                    if hidden_role:
                        await message.author.add_roles(hidden_role)
                        await message.channel.send(f"{message.author.mention} has been hidden for 100 days.")
                        await asyncio.sleep(120)
                        if hidden_role in message.author.roles:
                            await message.author.remove_roles(hidden_role)
                elif content == "im sorry please dont hurt me 🥺":
                    await message.reply("ok sorry~")

        is_david = david_role and david_role in message.author.roles
        if is_david and replied_message.author == bot.user:

            chain_messages = [
                "ur so hot 😍👅",
                "so???",
                "no you, you dumb fuck",
                "no u",
                "ok sorry~",
                "what did you say..."
            ]

            ursohot_triggers = ["err.. im a minor", "no u"]

            if replied_message.content == "ur so hot 😍👅":
                if content in ursohot_triggers:
                    if content == "err.. im a minor":
                        await message.reply("so???")
                    elif content == "no u":
                        await message.reply("no u")
                return

            if replied_message.content == "no u" and content == "no u":
                await message.reply("no you, you dumb fuck")
                return

            if replied_message.content not in chain_messages:
                await message.reply("ur so hot 😍👅")

    await bot.process_commands(message)


bot.run(token, log_handler=handler, log_level=logging.DEBUG)
