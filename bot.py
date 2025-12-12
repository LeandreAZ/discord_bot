import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
from background_tasks import BackgroundTasks
import asyncio

load_dotenv()
intents = discord.Intents.all()
memora_bot = commands.Bot(command_prefix="!", intents=intents)

@memora_bot.event
async def on_ready():
    await memora_bot.tree.sync()
    # Loading background tasks (updating bans, mutes and alerts in the database)
    BackgroundTasks(memora_bot)
    print(f"{memora_bot.user} is connected.")

async def load_all_cogs():
    extension_names = [
        "cogs.moderation",
        "cogs.alerts",
        "cogs.help",
        "cogs.memory"
    ]
    
    # I load all the extensions, if an extension crashes, 
    # I move on to the next one without crashing the bot
    for extension in extension_names:
        try:
            await memora_bot.load_extension(extension)
            print(f"Loaded cog: {extension}")
        except discord.errors.ExtensionAlreadyLoaded:
            print(f"{extension} already loaded.")
        except Exception as load_error:
            print(f"Impossible to load {extension}: {load_error}")

async def main():
    async with memora_bot:
        await load_all_cogs()
        discord_token = os.getenv("DISCORD_TOKEN")
        if not discord_token:
            raise ValueError("Failed to load bot token.")
        try:
            await memora_bot.start(discord_token)
        except Exception as error:
            print(f"Failed to start bot: {error}")

if __name__ == "__main__":
    asyncio.run(main())
