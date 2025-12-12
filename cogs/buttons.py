import discord
import asyncio

class CardButton(discord.ui.Button):
    def __init__(self, game, index: int, row: int):
        super().__init__(style=discord.ButtonStyle.secondary, label="\U00002753", row=row)
        self.game = game
        self.index = index

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.game.owner_id:
            return await interaction.response.send_message("This is not your game!", ephemeral=True)

        async with self.game.lock:
            if self.game.revealed[self.index] or self.index == self.game.first_choice:
                return await interaction.response.defer()
            if self.game.board[self.index] is None:
                return await interaction.response.defer()

            self.label = self.game.board[self.index]
            await interaction.response.edit_message(content=f"**Memory Game - Attempts: {self.game.attempts}**", view=self.view)

            if self.game.first_choice is None:
                self.game.first_choice = self.index
                return

            self.game.second_choice = self.index
            self.game.attempts += 1
            first = self.game.first_choice
            second = self.game.second_choice

            if self.game.board[first] == self.game.board[second]:
                self.game.revealed[first] = True
                self.game.revealed[second] = True
                if all(self.game.revealed):
                    for btn in self.view.children:
                        btn.disabled = True
                    await self.view.end_game(interaction)
                    return
            else:
                await asyncio.sleep(1)
                for btn in self.view.children:
                    if isinstance(btn, CardButton) and btn.index in [first, second]:
                        btn.label = "\U00002753"

            self.game.first_choice = None
            self.game.second_choice = None
            await interaction.edit_original_response(content=f"**Memory Game - Attempts: {self.game.attempts}**", view=self.view)
