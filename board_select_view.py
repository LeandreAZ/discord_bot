import discord
from cogs.game import MemoryGame
from cogs.memory_view import MemoryView

class BoardSelectView(discord.ui.View):
    def __init__(self, user_id: int, bot, guild_id: int):
        super().__init__(timeout=None)
        self.user_id = user_id
        self.bot = bot
        self.guild_id = guild_id

    @discord.ui.button(label="4x4", style=discord.ButtonStyle.primary)
    async def board1(self, interaction, button):
        await self.start_game(interaction, 4, 4)

    @discord.ui.button(label="5x4", style=discord.ButtonStyle.success)
    async def board2(self, interaction, button):
        await self.start_game(interaction, 5, 4)

    @discord.ui.button(label="5x5", style=discord.ButtonStyle.danger)
    async def board3(self, interaction, button):
        await self.start_game(interaction, 5, 5)

    async def start_game(self, interaction, rows, cols):
        if interaction.user.id != self.user_id:
            return await interaction.response.send_message("Not your menu!", ephemeral=True)

        memory = self.bot.get_cog("Memory")
        key = (interaction.guild.id, self.user_id)
        if key in memory.games:
            return await interaction.response.send_message("You already have an active game!", ephemeral=True)

        for child in self.children:
            child.disabled = True
        await interaction.response.edit_message(view=self)

        game = MemoryGame(owner_id=self.user_id, rows=rows, cols=cols)
        memory.games[key] = game
        view = MemoryView(game, bot=self.bot, guild_id=interaction.guild.id)
        await interaction.followup.send(content=f"**Memory Game - Attempts: {game.attempts}**", view=view)
