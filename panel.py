import discord


class MusicPanel(discord.ui.View):
    def __init__(self, manager):
        super().__init__(timeout=1800)
        self.manager = manager

    @discord.ui.button(label="Play", emoji="▶️", style=discord.ButtonStyle.success)
    async def play_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        ok = self.manager.resume(interaction.guild)
        await interaction.response.send_message(
            "Música retomada." if ok else "Não há música pausada.",
            ephemeral=True,
        )

    @discord.ui.button(label="Pause", emoji="⏸️", style=discord.ButtonStyle.secondary)
    async def pause_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        ok = self.manager.pause(interaction.guild)
        await interaction.response.send_message(
            "Música pausada." if ok else "Não há música tocando.",
            ephemeral=True,
        )

    @discord.ui.button(label="Pular", emoji="⏭️", style=discord.ButtonStyle.primary)
    async def skip_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        ok = self.manager.skip(interaction.guild)
        await interaction.response.send_message(
            "Pulando para a próxima música." if ok else "Não há música tocando.",
            ephemeral=True,
        )

    @discord.ui.button(label="Stop", emoji="⏹️", style=discord.ButtonStyle.danger)
    async def stop_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.manager.stop(interaction.guild)
        await interaction.response.send_message("Reprodução parada e fila limpa.", ephemeral=True)

    @discord.ui.button(label="Fila", emoji="📜", style=discord.ButtonStyle.secondary)
    async def queue_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        state = self.manager.get_state(interaction.guild)
        if not state.queue:
            message = "A fila está vazia."
        else:
            message = "\n".join(
                f"{i}. {track.title}" for i, track in enumerate(state.queue, 1)
            )
        await interaction.response.send_message(message[:1900], ephemeral=True)

    @discord.ui.button(label="Sair", emoji="👋", style=discord.ButtonStyle.danger)
    async def leave_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await self.manager.leave(interaction.guild)
        await interaction.response.send_message("Bot desconectado da chamada.", ephemeral=True)
