import os
import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
from urllib.parse import urlparse

from music import MusicManager, Track
from panel import MusicPanel
from spotify import search_music, get_playlist

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.voice_states = True

bot = commands.Bot(command_prefix="!", intents=intents)
music = MusicManager(bot)


@bot.event
async def on_ready():
    print(f"Bot conectado: {bot.user}")
    try:
        await bot.tree.sync()
        print("Comandos sincronizados!")
    except Exception as error:
        print(f"Erro ao sincronizar comandos: {error}")


def valid_audio_url(url: str) -> bool:
    parsed = urlparse(url)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


@bot.tree.command(name="play", description="Adiciona um link direto de áudio à fila.")
@app_commands.describe(link="URL direta de um arquivo ou stream de áudio autorizado")
async def play(interaction: discord.Interaction, link: str):
    if interaction.guild is None:
        return await interaction.response.send_message(
            "Este comando só funciona em um servidor.", ephemeral=True
        )
    if not interaction.user.voice:
        return await interaction.response.send_message(
            "Entre em uma chamada de voz primeiro.", ephemeral=True
        )
    if not valid_audio_url(link):
        return await interaction.response.send_message(
            "Informe um link HTTP ou HTTPS válido.", ephemeral=True
        )

    await interaction.response.defer()
    try:
        state = await music.connect(interaction.user)
        track = Track(
            title=link.rsplit("/", 1)[-1][:100] or "Áudio",
            url=link,
            requester=interaction.user.display_name,
        )
        await music.add(interaction.guild, track)
        await interaction.followup.send(f"🎵 Adicionado à fila: {track.title}")
    except Exception as error:
        await interaction.followup.send(f"Não foi possível adicionar o áudio: {error}")


@bot.tree.command(name="pause", description="Pausa a música.")
async def pause(interaction: discord.Interaction):
    ok = music.pause(interaction.guild)
    await interaction.response.send_message(
        "⏸️ Música pausada." if ok else "Não há música tocando.", ephemeral=True
    )


@bot.tree.command(name="resume", description="Retoma a música.")
async def resume(interaction: discord.Interaction):
    ok = music.resume(interaction.guild)
    await interaction.response.send_message(
        "▶️ Música retomada." if ok else "Não há música pausada.", ephemeral=True
    )


@bot.tree.command(name="skip", description="Pula para a próxima música.")
async def skip(interaction: discord.Interaction):
    ok = music.skip(interaction.guild)
    await interaction.response.send_message(
        "⏭️ Pulando música." if ok else "Não há música tocando.", ephemeral=True
    )


@bot.tree.command(name="stop", description="Para a música e limpa a fila.")
async def stop(interaction: discord.Interaction):
    music.stop(interaction.guild)
    await interaction.response.send_message("⏹️ Reprodução parada e fila limpa.")


@bot.tree.command(name="queue", description="Mostra a fila.")
async def queue(interaction: discord.Interaction):
    state = music.get_state(interaction.guild)
    if not state.queue:
        return await interaction.response.send_message("A fila está vazia.")
    lines = [f"**{i}.** {track.title}" for i, track in enumerate(state.queue, 1)]
    embed = discord.Embed(
        title="🎵 Fila de reprodução",
        description="\n".join(lines[:25]),
        color=discord.Color.blurple(),
    )
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="volume", description="Altera o volume (0 a 100).")
@app_commands.describe(valor="Volume entre 0 e 100")
async def volume(interaction: discord.Interaction, valor: app_commands.Range[int, 0, 100]):
    music.set_volume(interaction.guild, valor)
    await interaction.response.send_message(f"🔊 Volume definido para {valor}%.")


@bot.tree.command(name="remove", description="Remove uma música da fila.")
@app_commands.describe(posicao="Posição da música na fila, começando em 1")
async def remove(interaction: discord.Interaction, posicao: app_commands.Range[int, 1, 100]):
    ok = music.remove(interaction.guild, posicao)
    await interaction.response.send_message(
        "Música removida." if ok else "Essa posição não existe na fila.", ephemeral=True
    )


@bot.tree.command(name="clear", description="Limpa a fila.")
async def clear(interaction: discord.Interaction):
    music.clear_queue(interaction.guild)
    await interaction.response.send_message("🗑️ Fila limpa.")


@bot.tree.command(name="leave", description="Desconecta o bot da chamada.")
async def leave(interaction: discord.Interaction):
    await music.leave(interaction.guild)
    await interaction.response.send_message("👋 Desconectado da chamada.")


@bot.tree.command(name="panel", description="Mostra o painel de controle.")
async def panel(interaction: discord.Interaction):
    state = music.get_state(interaction.guild)
    embed = discord.Embed(
        title="🎵 MUSIC PLAYER",
        description="Use os botões para controlar a reprodução.",
        color=discord.Color.blurple(),
    )
    embed.add_field(
        name="Tocando agora",
        value=state.current.title if state.current else "Nenhuma música.",
        inline=False,
    )
    embed.add_field(name="Na fila", value=str(len(state.queue)), inline=True)
    embed.add_field(name="Volume", value=f"{int(state.volume * 100)}%", inline=True)
    await interaction.response.send_message(embed=embed, view=MusicPanel(music))


@bot.tree.command(name="spotify", description="Pesquisa músicas no Spotify.")
@app_commands.describe(nome="Nome da música ou artista")
async def spotify(interaction: discord.Interaction, nome: str):
    await interaction.response.defer()
    try:
        tracks = search_music(nome)
        if not tracks:
            return await interaction.followup.send("Nenhuma música encontrada.")
        embed = discord.Embed(title="🎧 Pesquisa Spotify", color=discord.Color.green())
        for i, track in enumerate(tracks, 1):
            embed.add_field(
                name=f"{i}. {track['name']}",
                value=f"Artista: {track['artist']}\n[Abrir no Spotify]({track['url']})",
                inline=False,
            )
        await interaction.followup.send(embed=embed)
    except Exception as error:
        await interaction.followup.send(f"Erro no Spotify: {error}")


@bot.tree.command(name="spotify_playlist", description="Consulta uma playlist pública do Spotify.")
@app_commands.describe(link="Link da playlist do Spotify")
async def spotify_playlist(interaction: discord.Interaction, link: str):
    await interaction.response.defer()
    try:
        name, tracks = get_playlist(link)
        embed = discord.Embed(title=f"🎵 Playlist: {name}", color=discord.Color.green())
        for i, track in enumerate(tracks[:20], 1):
            embed.add_field(
                name=f"{i}. {track['name']}",
                value=f"Artista: {track['artist']}\n[Abrir no Spotify]({track['url']})",
                inline=False,
            )
        await interaction.followup.send(
            content=f"Encontradas {len(tracks)} faixas (máximo de 20 exibidas).",
            embed=embed,
        )
    except Exception as error:
        await interaction.followup.send(f"Erro ao consultar playlist: {error}")


if __name__ == "__main__":
    if not TOKEN:
        raise RuntimeError("Configure DISCORD_TOKEN no arquivo .env.")
    bot.run(TOKEN)
