import time
import discord
from discord.ext import tasks
from mysql_utils import get_connection

class BackgroundTasks:
    def __init__(self, bot):
        self.bot = bot
        self.check_mutes.start()
        self.check_bans.start()
        self.check_alerts.start()

    def fetchall(self, table: str):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        try:
            # Table name is controlled, not user input
            cursor.execute(f"SELECT * FROM {table}")
            rows = cursor.fetchall()
            return conn, cursor, rows
        except Exception:
            cursor.close()
            conn.close()
            raise
    
    def close_connection(self, conn, cursor):
        conn.commit()
        cursor.close()
        conn.close()

    @tasks.loop(seconds=60)
    async def check_mutes(self):
        conn, cursor, mutes = self.fetchall("mutes")
        current_time = int(time.time())

        for mute in mutes:
            mute_end = mute["mute_date"] + mute["duration"]
            if current_time >= mute_end:
                guild = self.bot.get_guild(mute["guild_id"])
                if guild:
                    member = guild.get_member(mute["user_id"])
                    if member:
                        mute_role = discord.utils.get(guild.roles, name="Muted")
                        if mute_role and mute_role in member.roles:
                            await member.remove_roles(mute_role)
                cursor.execute(
                    "DELETE FROM mutes WHERE guild_id=%s AND user_id=%s",
                    (mute["guild_id"], mute["user_id"]))
        self.close_connection(conn, cursor)

    @tasks.loop(seconds=60)
    async def check_bans(self):
        conn, cursor, bans = self.fetchall("bans")
        current_time = int(time.time())

        for ban in bans:
            ban_end = ban["ban_date"] + ban["duration"]
            if current_time >= ban_end:
                guild = self.bot.get_guild(ban["guild_id"])
                if guild:
                    user = await self.bot.fetch_user(ban["user_id"])
                    await guild.unban(user)
                cursor.execute(
                    "DELETE FROM bans WHERE guild_id=%s AND user_id=%s",
                    (ban["guild_id"], ban["user_id"])
                )
        self.close_connection(conn, cursor)

    @tasks.loop(seconds=20)
    async def check_alerts(self):
        conn, cursor, alerts = self.fetchall("alerts")
        current_time = int(time.time())

        for alert in alerts:
            alert_end = alert["date"] + alert["duration"]
            if current_time >= alert_end:
                user = await self.bot.fetch_user(alert["user_id"])
                await user.send(f"{user.mention} Alert triggered!")
                cursor.execute(
                    "DELETE FROM alerts WHERE alert_id=%s",
                    (alert["alert_id"],))
        self.close_connection(conn, cursor)