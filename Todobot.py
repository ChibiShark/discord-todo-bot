import os
import discord
from discord.ext import commands
from discord.ui import View, Button

# -----------------------
# CONFIGURATION
# -----------------------
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# -----------------------
# LISTE LOCALE DES TÂCHES
# -----------------------
tasks = []

# -----------------------
# VUE INTERACTIVE
# -----------------------
class TodoView(View):
    def __init__(self):
        super().__init__(timeout=None)
        self.refresh_buttons()

    def refresh_buttons(self):
        self.clear_items()
        for i, task in enumerate(tasks):
            label = f"{'✅' if task['done'] else '⬜'} {task['name']}"
            self.add_item(TodoButton(label, i))
        if tasks:
            self.add_item(ClearButton())
            if any(t['done'] for t in tasks):
                self.add_item(UncheckButton())

class TodoButton(Button):
    def __init__(self, label, task_index):
        super().__init__(label=label, style=discord.ButtonStyle.secondary)
        self.task_index = task_index

    async def callback(self, interaction: discord.Interaction):
        tasks[self.task_index]['done'] = not tasks[self.task_index]['done']
        await interaction.response.edit_message(content="📝 **To-Do List :**", view=TodoView())

class ClearButton(Button):
    def __init__(self):
        super().__init__(label="🗑️ Tout effacer", style=discord.ButtonStyle.danger)

    async def callback(self, interaction: discord.Interaction):
        tasks.clear()
        await interaction.response.edit_message(content="📭 **Aucune tâche pour le moment.**", view=None)
        await interaction.followup.send("🗑️ Liste vidée !", ephemeral=True)

class UncheckButton(Button):
    def __init__(self):
        super().__init__(label="↩️ Annuler les tâches faites", style=discord.ButtonStyle.primary)

    async def callback(self, interaction: discord.Interaction):
        for t in tasks:
            t['done'] = False
        await interaction.response.edit_message(content="📝 **To-Do List :**", view=TodoView())

# -----------------------
# COMMANDES
# -----------------------
@bot.event
async def on_ready():
    print(f"{bot.user} est en ligne ✅")

@bot.command()
async def todo(ctx, *, task_name: str = None):
    if not task_name:
        await ctx.send("📝 Utilisation : `!todo <nom de la tâche>`")
        return
    tasks.append({'name': task_name, 'done': False})
    await ctx.send(f"✅ Tâche ajoutée : **{task_name}**")

@bot.command()
async def list(ctx):
    if not tasks:
        await ctx.send("📭 **Aucune tâche pour le moment.**")
    else:
        await ctx.send("📝 **To-Do List :**", view=TodoView())

@bot.command()
async def clear(ctx):
    tasks.clear()
    await ctx.send("🗑️ Liste vidée !")

# -----------------------
# LANCEMENT DU BOT
# -----------------------
TOKEN = os.environ.get('DISCORD_TOKEN')
if not TOKEN:
    print("⚠️ Veuillez définir la variable d'environnement DISCORD_TOKEN !")
else:
    bot.run(TOKEN)