import discord
from discord.ext import commands
from discord import app_commands
import time
import datetime
from mysql_utils import get_connection

class Alerts(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def get_connection(self, dictionary = False):
        conn = get_connection()
        cursor = conn.cursor(dictionary = dictionary)
        return conn, cursor
    
    def close(self, conn, cursor, get_last_id = True):
        conn.commit()
        if get_last_id: 
            last_id = cursor.lastrowid
        else:
            last_id = None
        cursor.close()
        conn.close()
        return last_id

    def fetchall(self, conn, cursor):
        rows = cursor.fetchall()
        cursor.close()
        conn.close()
        return rows
    
    def close_without_commit(self, conn, cursor):
        cursor.close()
        conn.close()

    @app_commands.command(name="alert", description="Set an alert with a duration in seconds.")
    async def alert(self, interaction: discord.Interaction, duration: int):
        conn, cursor = self.get_connection()
        today = int(time.time())

        cursor.execute(
            "INSERT INTO alerts (guild_id, user_id, date, duration) VALUES (%s, %s, %s, %s)",
            (interaction.guild.id, interaction.user.id, today, duration))
        alert_id = self.close(conn, cursor, True)

        alert_time = datetime.datetime.fromtimestamp(today + duration)
        await interaction.response.send_message(
            f"Alert {alert_id} set for {alert_time}", ephemeral=True)

    @app_commands.command(name="alerts", description="Show all alerts of the user.")
    async def alerts(self, interaction: discord.Interaction):
        conn, cursor = self.get_connection(dictionary=True)
        cursor.execute(
            "SELECT * FROM alerts WHERE guild_id=%s AND user_id=%s",
            (interaction.guild.id, interaction.user.id))
        user_alerts = self.fetchall(conn, cursor)

        if not user_alerts:
            await interaction.response.send_message("You have no active alerts.", ephemeral=True)
            return

        current_time = int(time.time())
        lines = []
        for alert in user_alerts:
            remaining = (alert["date"] + alert["duration"]) - current_time
            remaining = max(0, remaining)
            lines.append(f"ID {alert['alert_id']} : triggers in {remaining}s")

        await interaction.response.send_message("\n".join(lines), ephemeral=True)

    @app_commands.command(name="removealert", description="Remove a specific alert by ID.")
    async def removealert(self, interaction: discord.Interaction, alert_id: int):
        conn, cursor = self.get_connection(dictionary=True)

        cursor.execute(
            "SELECT * FROM alerts WHERE alert_id=%s AND guild_id=%s AND user_id=%s",
            (alert_id, interaction.guild.id, interaction.user.id))
        alert = cursor.fetchone()

        if not alert:
            await interaction.response.send_message(f"No alert found with ID {alert_id}.", ephemeral=True)
            self.close_without_commit(conn, cursor)
            return

        cursor.execute(
            "DELETE FROM alerts WHERE alert_id=%s AND guild_id=%s AND user_id=%s",
            (alert_id, interaction.guild.id, interaction.user.id))
        self.close(conn, cursor)

        await interaction.response.send_message(
            f"Alert {alert_id} successfully removed.", ephemeral=True)

    @app_commands.command(name="clearalerts", description="Removes all user alerts.")
    async def clearalerts(self, interaction: discord.Interaction):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT COUNT(*) AS count FROM alerts WHERE guild_id=%s AND user_id=%s",
            (interaction.guild.id, interaction.user.id))
        count = cursor.fetchone()["count"]

        if count == 0:
            await interaction.response.send_message(
                "You have no active alerts to clear.", ephemeral=True)
            self.close_without_commit(conn, cursor)
            return

        cursor.execute(
            "DELETE FROM alerts WHERE guild_id=%s AND user_id=%s",
            (interaction.guild.id, interaction.user.id))
        self.close(conn, cursor)

        await interaction.response.send_message(
            f"All your {count} alert(s) have been cleared.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Alerts(bot))