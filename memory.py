import discord
from discord.ext import commands
from discord import app_commands
from typing import Tuple
from cogs.board_select_view import BoardSelectView
from cogs.games_view import MemoryGamesView
from mysql_utils import get_connection

class Memory(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.games = {}

    def get_connection(self, dictionary = False):
        conn = get_connection()
        cursor = conn.cursor(dictionary = dictionary)
        return conn, cursor
    
    def close(self, conn, cursor):
        conn.commit()
        cursor.close()
        conn.close()

    def fetchall(self, conn, cursor):
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows

    @app_commands.command(name="memory_start", description="Starts a Memory game.")
    async def memory_start(self, interaction: discord.Interaction):
        key: Tuple[int, int] = (interaction.guild.id, interaction.user.id)
        if key in self.games:
            await interaction.response.send_message("Game already active!", ephemeral=True)
            return
        view: BoardSelectView = BoardSelectView(interaction.user.id, self.bot, interaction.guild.id)
        await interaction.response.send_message("**\U0001F9E9 Choose your board size:**", view=view)

    @app_commands.command(name="memory_stop", description="Stops your current Memory game.")
    async def memory_stop(self, interaction: discord.Interaction):
        key: Tuple[int, int] = (interaction.guild.id, interaction.user.id)
        if key not in self.games:
            await interaction.response.send_message("No game running!", ephemeral=True)
            return
        self.games.pop(key)
        await interaction.response.send_message("Game stopped.", ephemeral=True)

    async def save_score(
        self, guild_id: int, user_id: int, attempts: int, duration: int, board_type: int
    ):
        conn, cursor = self.get_connection()
        cursor.execute(
            "INSERT INTO scores (guild_id,user_id,attempts,duration,board_type) VALUES (%s,%s,%s,%s,%s)",
            (guild_id, user_id, attempts, duration, board_type)
        )
        self.close(conn, cursor)

    @app_commands.command(name="leaderboard", description="Shows the top players of the day on the server.")
    @app_commands.describe(board_type="Board type: 1=4x4, 2=5x4, 3=5x5")
    async def leaderboard(self, interaction: discord.Interaction, board_type: int = 1):
        conn, cursor = self.get_connection(dictionary=True)
        cursor.execute("""
            SELECT user_id, attempts, duration
            FROM scores
            WHERE guild_id = %s
            AND board_type = %s
            AND DATE(date_played) = CURRENT_DATE()
            AND attempts = (
                SELECT MIN(attempts)
                FROM scores
                WHERE guild_id = %s
                    AND board_type = %s
                    AND DATE(date_played) = CURRENT_DATE()
                    AND user_id = scores.user_id
            )
            ORDER BY attempts, duration
        """, (interaction.guild.id, board_type, interaction.guild.id, board_type))
        scores = self.fetchall(conn, cursor)

        if not scores:
            await interaction.response.send_message("No scores yet.", ephemeral=True)
            return

        embed = discord.Embed(title=f"\U0001F3C6 Memory Leaderboard - Board {board_type}", color=discord.Color.gold())
        for index, score in enumerate(scores[:10], 1):
            user = interaction.guild.get_member(score["user_id"])
            name = ""
            if user:
                name = user.display_name 
            else:
                name = "Unknown"
            embed.add_field(
                name=f"{index}. {name}",
                value=f"Attempts: **{score['attempts']}**\nTime: **{score['duration']}s**",
                inline=False
            )
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="memory_games", description="Show your games.")
    async def memory_games(self, interaction: discord.Interaction):
        conn, cursor = self.get_connection(dictionary=True)
        cursor.execute(
            "SELECT attempts, duration, date_played, board_type "
            "FROM scores WHERE guild_id=%s AND user_id=%s ORDER BY date_played DESC",
            (interaction.guild.id, interaction.user.id)
        )
        games = self.fetchall(conn, cursor)

        if not games:
            await interaction.response.send_message("No games yet.", ephemeral=True)
            return
        view = MemoryGamesView(interaction, games)
        await interaction.response.send_message(embed=view.get_embed(), view=view)

async def setup(bot: commands.Bot):
    await bot.add_cog(Memory(bot))
