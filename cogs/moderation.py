import discord
from discord import app_commands
from discord.ext import commands
import time
from mysql_utils import get_connection

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def get_connection(self):
        conn = get_connection()
        cursor = conn.cursor()
        return conn, cursor
    
    def close(self, conn, cursor):
        conn.commit()
        nb_rows = cursor.rowcount
        cursor.close()
        conn.close()
        return nb_rows

    @app_commands.command(name="tempban", description="Temporarily bans a member.")
    @app_commands.checks.has_permissions(ban_members=True)
    async def tempban(self, interaction: discord.Interaction, member: discord.Member, duration: int, *, reason: str = "None"):
        if interaction.user == interaction.guild.owner:
            pass
        else:
            if member.top_role >= interaction.user.top_role:
                await interaction.response.send_message("You can't ban this member.", ephemeral=True)
                return
        # I set the timestamp in seconds for today's date
        today = int(time.time())
        conn, cursor = self.get_connection()
        cursor.execute(
            "INSERT INTO bans (guild_id, user_id, ban_date, duration, reason) VALUES (%s, %s, %s, %s, %s)",
            (interaction.guild.id, member.id, today, duration, reason))
        
        self.close(conn, cursor)
        
        await interaction.guild.ban(member, reason=reason)
        await interaction.response.send_message(f"{member} has been temporarily banned.", ephemeral=True)

    @app_commands.command(name="unban", description="Unbans a member.")
    @app_commands.checks.has_permissions(ban_members=True)
    async def unban(self, interaction: discord.Interaction, member: discord.User):
        if interaction.user == interaction.guild.owner:
            pass
        else:
            if member.top_role >= interaction.user.top_role:
                await interaction.response.send_message("You can't ban this member.", ephemeral=True)
                return
        try:
            await interaction.guild.unban(member)
        except discord.NotFound:
            await interaction.response.send_message("This member is not banned.", ephemeral=True)
            return
        except Exception as error:
            await interaction.response.send_message(f"An error has occurred: {error}", ephemeral=True)
            return

        conn, cursor = self.get_connection()
        cursor.execute(
            "DELETE FROM bans WHERE guild_id = %s AND user_id = %s",
            (interaction.guild.id, member.id))
        self.close(conn, cursor)

        await interaction.response.send_message(f"{member} has been unbanned.", ephemeral=True)

    @app_commands.command(name="tempmute", description="Temporarily mutes a member.")
    @app_commands.checks.has_permissions(mute_members=True)
    async def tempmute(self, interaction: discord.Interaction, member: discord.Member, duration: int, *, reason: str = "None"):
        if interaction.user == interaction.guild.owner:
            pass
        else:
            if member.top_role >= interaction.user.top_role:
                await interaction.response.send_message("You can't ban this member.", ephemeral=True)
                return
        # Check if the role Muted exists and if the user owns it
        muted_role = discord.utils.get(interaction.guild.roles, name="Muted")
        if muted_role is None:
            await interaction.response.send_message("The Muted role does not exist.", ephemeral=True)
            return

        today = int(time.time())
        conn, cursor = self.get_connection()
        cursor.execute(
            "INSERT INTO mutes (guild_id, user_id, mute_date, duration, reason) VALUES (%s, %s, %s, %s, %s)",
            (interaction.guild.id, member.id, today, duration, reason))
        self.close(conn, cursor)

        await member.add_roles(muted_role)
        await interaction.response.send_message(f"{member} has been temporarily muted.", ephemeral=True)

    @app_commands.command(name="unmute", description="Unmutes a member.")
    @app_commands.checks.has_permissions(mute_members=True)
    async def unmute(self, interaction: discord.Interaction, member: discord.Member):
        if interaction.user == interaction.guild.owner:
            pass
        else:
            if member.top_role >= interaction.user.top_role:
                await interaction.response.send_message("You can't ban this member.", ephemeral=True)
                return
        # Check if the role Muted exists and if the user owns it
        muted_role = discord.utils.get(interaction.guild.roles, name="Muted")
        if muted_role is None:
            await interaction.response.send_message("The Muted role does not exist.", ephemeral=True)
            return

        if muted_role not in member.roles:
            await interaction.response.send_message("This member is not muted.", ephemeral=True)
            return

        try:
            await member.remove_roles(muted_role)
        except Exception as error:
            await interaction.response.send_message(f"Failed to remove role: {error}", ephemeral=True)
            return

        conn, cursor = self.get_connection()
        cursor.execute(
            "DELETE FROM mutes WHERE guild_id = %s AND user_id = %s",
            (interaction.guild.id, member.id))
        deleted = self.close(conn, cursor)

        if deleted:
            await interaction.response.send_message(f"{member} has been unmuted.", ephemeral=True)
        else:
            await interaction.response.send_message(f"{member} has been unmuted.", ephemeral=True)

    @app_commands.command(name="clear", description="Clear a number of messages.")
    @app_commands.checks.has_permissions(manage_messages=True)
    async def clear(self, interaction: discord.Interaction, amount: int = 100):
        await interaction.response.defer(ephemeral=True)
        deleted = await interaction.channel.purge(limit=amount)
        await interaction.followup.send(f"{len(deleted)} messages deleted.", ephemeral=True)

async def setup(bot):
    await bot.add_cog(Moderation(bot))