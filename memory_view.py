from cogs.buttons import CardButton
import discord
import time

class MemoryView(discord.ui.View):
    def __init__(self, game, bot, guild_id: int):
        super().__init__(timeout=None)
        self.bot = bot
        self.guild_id = guild_id
        self.game = game

        button_index = 0
        for i in range(game.rows):
            for j in range(game.cols):
                btn = CardButton(game, button_index, row=i)
                if game.empty_index is not None and button_index == game.empty_index:
                    btn.disabled = True
                    btn.label = "\u200b"
                self.add_item(btn)
                button_index += 1

    async def end_game(self, interaction: discord.Interaction):
        duration = int(time.time() - self.game.start_time)
        board_type = {
            (4, 4): 1,
            (5, 4): 2,
            (5, 5): 3
        }

        board_dimensions = (self.game.rows, self.game.cols)
        if board_dimensions in board_type:
            board_type = board_type[board_dimensions]
        else:
            board_type = 0

        try:
            await self.bot.get_cog("Memory").save_score(
                guild_id=self.guild_id,
                user_id=self.game.owner_id,
                attempts=self.game.attempts,
                duration=duration,
                board_type=board_type
            )
        except Exception as error:
            print(f"Error saving score: {error}")

        text = f"**\U0001F389 You won!**\nAttempts: **{self.game.attempts}** | Time: **{duration}s**"
        try:
            await interaction.edit_original_response(content=text, view=self)
        except:
            try:
                await interaction.message.edit(content=text, view=self)
            except:
                pass

        key = (self.guild_id, self.game.owner_id)
        self.bot.get_cog("Memory").games.pop(key, None)
