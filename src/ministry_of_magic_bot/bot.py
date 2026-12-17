import os
import random
import discord
from discord import app_commands
from discord.ext import commands
import aiosqlite
from dotenv import load_dotenv
from . import data_models as dm

class MinistryOfMagicBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True 
        
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # Set up SQLite Database with new columns for categories
        async with aiosqlite.connect("harrypotter.db") as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    points REAL DEFAULT 0,
                    house VARCHAR(255) DEFAULT NULL,
                    patronus VARCHAR(255) DEFAULT NULL
                )
            """)
            await db.commit()
        
        # Sync slash commands globally
        synced = await self.tree.sync()
        print("Synced slash commands:", [command.name for command in synced])

bot = MinistryOfMagicBot()

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} (ID: {bot.user.id})')

# MARK: - HARRY POTTER COMMANDS

@bot.tree.command(name="profile", description="View your student profile.")
async def profile(interaction: discord.Interaction):
    user_id = interaction.user.id
    
    async with aiosqlite.connect("harrypotter.db") as db:
        async with db.execute(
            "INSERT INTO users (user_id) VALUES (?) ON CONFLICT(user_id) DO NOTHING",
            (user_id,),
        ) as cursor:
            is_new = cursor.rowcount == 1

        await db.commit()

        async with db.execute(
            "SELECT points, house, patronus FROM users WHERE user_id = ?",
            (user_id,)
        ) as cursor:
            row = await cursor.fetchone()

    points, house, patronus = row

    embed = discord.Embed(
        title=f"👤 {interaction.user.display_name}'s Profile",
        color=discord.Color.blue()
    )
    
    embed.add_field(name="Points", value=f"**{round(points, 1)}** pts", inline=True)
    embed.add_field(name="House", value=f"**{house}**", inline=True)
    embed.add_field(name="Patronus", value=f"**{patronus}**", inline=True)
    
    if interaction.user.display_avatar:
        embed.set_thumbnail(url=interaction.user.display_avatar.url)

    await interaction.response.send_message(embed=embed)

# TODO: Add XP system for Harry Potter commands
@bot.event
async def on_message(message):
    print(f"{message.author} earns 10xp")

# /sort - assign a Hogwarts house to a user
@bot.tree.command(name="sort", description="Find out your Hogwarts house!")
async def sort(interaction: discord.Interaction):
    user_id = interaction.user.id
    houses = dm.houses

    # check if the user has already been sorted
    for role in interaction.user.roles:
        if role.name in houses:
            await interaction.response.send_message(
                f"{interaction.user.mention} you have already been sorted into **{role.name}**!",
                ephemeral=True
            )
            return

    # get a house and its corresponding role
    your_house = random.choice(houses)
    house_role = discord.utils.get(interaction.guild.roles, name=your_house)

    # assign role to user and send a message
    async with aiosqlite.connect("harrypotter.db") as db:
        async with db.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            
            if row:
                query = f"UPDATE users SET house = ? WHERE user_id = ?"
                await db.execute(query, (your_house, user_id))
            else:
                await interaction.response.send_message(
                    f"Please enroll in the system first by using the `/profile` command.",
                    ephemeral=False
                )
        await db.commit()

    await interaction.user.add_roles(house_role)
    await interaction.response.send_message(
        f"{interaction.user.mention} you have been sorted into **{your_house}**!",
        ephemeral=False
    )



def main():
    load_dotenv()
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise ValueError("DISCORD_TOKEN is missing! Check your .env file.")

    bot.run(token)


if __name__ == "__main__":
    main()