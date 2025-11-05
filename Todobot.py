import os
import discord
from discord.ext import commands
from discord.ui import View, Button
from pymongo import MongoClient

# -----------------------
# CONFIGURATION
# -----------------------
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ⚠️ Remplace <MONGO_PASSWORD> par ton mot de passe dans Render (variable d'environnement)
MONGO_URI = "mongodb+srv://botuser:<MONGO_PASSWORD>@cluster0.7zsxfxq.mongodb.net/?appName=Cluster0"
client = MongoClient(MONGO_URI)
db = client['todo_bot']
collection = db['tasks']

# -----------------------
# VUE INTERACTIVE
# -----------------------
class TodoView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.refresh_buttons()

    def refresh_buttons(self):
        self.clear_items()
        tasks = list(collection.find())
        for task in tasks:
            label = f"{'✅' if task['done'] else '⬜'} {task['name']}"
            self.add_item(TodoButton(label, task['_id']))
        if tasks:
            self.add_item(ClearButton())

class TodoButton(Button):
    def __init__(self, label, task_id):
        super().__init__(label=label, style=discord.ButtonStyle.secondary)
        self.task_id = task_id

    async def callback(self, interaction: discord.Interaction):
        task = collection.find_one({'_id': self.task_id})
        if task:
            collection.update_one({'_id': self.task_id}, {'$set': {'done': not task['done']}})
        await interaction.response.edit_message(content="📝 **To-Do List :**", view=TodoView())

class ClearButton(Button):
    def __init__(self):
        super().__init__(label="🗑️ Tout effacer", style=discord.ButtonStyle.danger)

    async def callback(self, interaction: discord.Interaction):
        collection.delete_many({})
        await interaction.response.edit_message(content="📭 **Aucune tâche pour le moment.**", view=None)
        await interaction.followup.send("🗑️ Liste vidée !", ephemeral=True)

# -----------------------
# COMMANDES
# -----------------------
@bot.event
async def on_ready():
    print(f"{bot.user} est en ligne ✅")

@bot.command()
async def todo(ctx, *, task_name: str = None):
    """Ajoute une nouvelle tâche"""
    if not task_name:
        await ctx.send("📝 Utilisation : `!todo <nom de la tâche>`")
        return
    collection.insert_one({'name': task_name, 'done': False})
    await ctx.send(f"✅ Tâche ajoutée : **{task_name}**")

@bot.command()
async def list(ctx):
    """Affiche la liste sous forme de boutons cliquables"""
    if collection.count_documents({}) == 0:
        await ctx.send("📭 **Aucune tâche pour le moment.**")
    else:
        await ctx.send("📝 **To-Do List :**", view=TodoView())

@bot.command()
async def clear(ctx):
    """Vide la to-do list"""
    collection.delete_many({})
    await ctx.send("🗑️ Liste vidée !")

# -----------------------
# LANCEMENT DU BOT
# -----------------------
# ⚠️ Remplace <DISCORD_BOT_TOKEN> par ton token dans Render (variable d'environnement)
DISCORD_BOT_TOKEN = "<DISCORD_BOT_TOKEN>"
bot.run(DISCORD_BOT_TOKEN)
