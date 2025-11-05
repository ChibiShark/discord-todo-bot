<<<<<<< HEAD
import os
import discord
from discord.ext import commands
from discord.ui import View, Button
from pymongo import MongoClient
from bson.objectid import ObjectId

# -----------------------
# CONFIGURATION
# -----------------------
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# MongoDB via variables d'environnement
MONGO_URI = os.environ.get("MONGO_URI")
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
            disabled = task['done']  # si faite, bouton non cliquable
            self.add_item(TodoButton(label, str(task['_id']), disabled=disabled))
        if tasks:
            self.add_item(ClearButton())
        if any(t['done'] for t in tasks):
            self.add_item(UncheckButton())

class TodoButton(Button):
    def __init__(self, label, task_id, disabled=False):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, disabled=disabled)
        self.task_id = task_id

    async def callback(self, interaction: discord.Interaction):
        task = collection.find_one({'_id': ObjectId(self.task_id)})
        if task:
            collection.update_one({'_id': ObjectId(self.task_id)}, {'$set': {'done': not task['done']}})
        await interaction.response.edit_message(content="📝 **To-Do List :**", view=TodoView())

class ClearButton(Button):
    def __init__(self):
        super().__init__(label="🗑️ Tout effacer", style=discord.ButtonStyle.danger)

    async def callback(self, interaction: discord.Interaction):
        collection.delete_many({})
        await interaction.response.edit_message(content="📭 **Aucune tâche pour le moment.**", view=None)
        await interaction.followup.send("🗑️ Liste vidée !", ephemeral=True)

class UncheckButton(Button):
    def __init__(self):
        super().__init__(label="↩️ Annuler les tâches faites", style=discord.ButtonStyle.primary)

    async def callback(self, interaction: discord.Interaction):
        collection.update_many({'done': True}, {'$set': {'done': False}})
        await interaction.response.edit_message(content="📝 **To-Do List :**", view=TodoView())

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
bot.run(os.environ['DISCORD_TOKEN'])

=======
import os
import discord
from discord.ext import commands
from discord.ui import View, Button
from pymongo import MongoClient
from bson.objectid import ObjectId

# -----------------------
# CONFIGURATION
# -----------------------
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# MongoDB via variables d'environnement
MONGO_URI = os.environ.get("MONGO_URI")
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
            disabled = task['done']  # si faite, bouton non cliquable
            self.add_item(TodoButton(label, str(task['_id']), disabled=disabled))
        if tasks:
            self.add_item(ClearButton())
        if any(t['done'] for t in tasks):
            self.add_item(UncheckButton())

class TodoButton(Button):
    def __init__(self, label, task_id, disabled=False):
        super().__init__(label=label, style=discord.ButtonStyle.secondary, disabled=disabled)
        self.task_id = task_id

    async def callback(self, interaction: discord.Interaction):
        task = collection.find_one({'_id': ObjectId(self.task_id)})
        if task:
            collection.update_one({'_id': ObjectId(self.task_id)}, {'$set': {'done': not task['done']}})
        await interaction.response.edit_message(content="📝 **To-Do List :**", view=TodoView())

class ClearButton(Button):
    def __init__(self):
        super().__init__(label="🗑️ Tout effacer", style=discord.ButtonStyle.danger)

    async def callback(self, interaction: discord.Interaction):
        collection.delete_many({})
        await interaction.response.edit_message(content="📭 **Aucune tâche pour le moment.**", view=None)
        await interaction.followup.send("🗑️ Liste vidée !", ephemeral=True)

class UncheckButton(Button):
    def __init__(self):
        super().__init__(label="↩️ Annuler les tâches faites", style=discord.ButtonStyle.primary)

    async def callback(self, interaction: discord.Interaction):
        collection.update_many({'done': True}, {'$set': {'done': False}})
        await interaction.response.edit_message(content="📝 **To-Do List :**", view=TodoView())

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
bot.run(os.environ['DISCORD_TOKEN'])

>>>>>>> 2544c07160471319eda3c0e3bd1e8abe4c0d1dcb
