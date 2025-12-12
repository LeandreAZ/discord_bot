import discord
import time

class MemoryGamesView(discord.ui.View):
    def __init__(self, interaction, games: list):
        super().__init__(timeout=None)
        self.interaction = interaction
        self.all_games = games
        self.filtered_games = games.copy()

        self.board_filter = 0
        self.board_labels = ["All board", "4x4", "5x4", "5x5"]
        self.sort_attempts_state = None
        self.sort_time_state = None
        self.show_today_only = False
        self.current_page = 0
        self.per_page = 10

        self.update_pages()

    def update_pages(self):
        filtered_games = []
        today_str = time.strftime("%Y-%m-%d")
        for game in self.all_games:
            if self.board_filter != 0 and game["board_type"] != self.board_filter:
                continue
            if self.show_today_only and str(game["date_played"])[:10] != today_str:
                continue
            filtered_games.append(game)

        for game in filtered_games:
            if self.sort_attempts_state == "asc":
                game["sort_attempts"] = game["attempts"]
            elif self.sort_attempts_state == "desc":
                game["sort_attempts"] = -game["attempts"]
            else:
                game["sort_attempts"] = 0

            if self.sort_time_state == "asc":
                game["sort_time"] = game["duration"]
            elif self.sort_time_state == "desc":
                game["sort_time"] = -game["duration"]
            else:
                game["sort_time"] = 0

        filtered_games.sort(key=lambda game: (game["sort_attempts"], game["sort_time"]))

        self.pages = []
        i = 0
        while i < len(filtered_games):
            chunk = filtered_games[i:i+self.per_page]
            text = ""
            j = 1
            for game in chunk:
                date_str = str(game["date_played"])[:10]
                text += f"{i + j}. **Board {game['board_type']}** - " + date_str + "\n"
                text += f"   Attempts: **{game['attempts']}** - Time: **{game['duration']}s**\n"
                j += 1
            self.pages.append(text)
            i += self.per_page

        self.total_pages = len(self.pages)
        if self.total_pages == 0:
            self.total_pages = 1
        if self.current_page >= self.total_pages:
            self.current_page = self.total_pages - 1

        for game in filtered_games:
            del game["sort_attempts"]
            del game["sort_time"]

        self.filtered_games = filtered_games

    def get_embed(self):
        if self.pages:
            page_content = self.pages[self.current_page]
        else:
            page_content = "No games."

        return discord.Embed(
            title=f"**Your Games - Page {self.current_page+1}/{self.total_pages}**",
            description=page_content,
            color=discord.Color.blue()
        )

    async def refresh(self, interaction):
        self.update_pages()
        await interaction.response.edit_message(embed=self.get_embed(), view=self)

    @discord.ui.button(label="All board", style=discord.ButtonStyle.secondary, row=0)
    async def cycle_board(self, interaction, button):
        self.board_filter = (self.board_filter + 1) % 4
        button.label = self.board_labels[self.board_filter]
        await self.refresh(interaction)

    @discord.ui.button(label="Attempts", style=discord.ButtonStyle.secondary, row=0)
    async def sort_attempts(self, interaction, button):
        if self.sort_attempts_state is None:
            self.sort_attempts_state = "asc"
            button.label = "Attempts \u2191"
        elif self.sort_attempts_state == "asc":
            self.sort_attempts_state = "desc"
            button.label = "Attempts \u2193"
        else:
            self.sort_attempts_state = None
            button.label = "Attempts"
        await self.refresh(interaction)

    @discord.ui.button(label="Time", style=discord.ButtonStyle.secondary, row=0)
    async def sort_time(self, interaction, button):
        if self.sort_time_state is None:
            self.sort_time_state = "asc"
            button.label = "Time \u2191"
        elif self.sort_time_state == "asc":
            self.sort_time_state = "desc"
            button.label = "Time \u2193"
        else:
            self.sort_time_state = None
            button.label = "Time"
        await self.refresh(interaction)

    @discord.ui.button(label="All date", style=discord.ButtonStyle.secondary, row=0)
    async def toggle_today(self, interaction, button):
        self.show_today_only = not self.show_today_only
        if self.show_today_only:
            button.label = "Today"
        else:
            button.label = "All date"
        await self.refresh(interaction)

    @discord.ui.button(label="\u25C0", style=discord.ButtonStyle.secondary, row=2)
    async def prev_page(self, interaction, button):
        if self.current_page > 0:
            self.current_page -= 1
        await self.refresh(interaction)

    @discord.ui.button(label="\u25B6", style=discord.ButtonStyle.secondary, row=2)
    async def next_page(self, interaction, button):
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
        await self.refresh(interaction)
