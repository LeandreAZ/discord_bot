import discord
from discord import app_commands
from discord.ext import commands

class Help(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="help-memora", description="Shows all bot commands.")
    async def help_memora(self, interaction: discord.Interaction):
        help_embed = discord.Embed(title="All Commands", color=discord.Color.blue())

        memora_commands = ""
        # I am going through all the slash commands in my bot because I only have slash commands
        for command in self.bot.tree.walk_commands():
            if not command.description:
                description = "No description."
            else:
                description = command.description
            memora_commands += f"/{command.name} - {description}\n"

        if not memora_commands:
            memora_commands = "No commands available."

        help_embed.description = memora_commands

        await interaction.response.send_message(embed=help_embed, ephemeral=True)

async def setup(bot):
    await bot.add_cog(Help(bot))