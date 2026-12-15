import asyncio
from collections import deque
from dataclasses import dataclass, field

import discord


@dataclass
class Track:
    title: str
    url: str
    requester: str


@dataclass
class GuildState:
    queue: deque = field(default_factory=deque)
    current: Track | None = None
    voice: discord.VoiceClient | None = None
    volume: float = 0.5
    guild: discord.Guild | None = None


class MusicManager:
    def __init__(self, bot):
        self.bot = bot
        self.states = {}

    def get_state(self, guild):
        if guild.id not in self.states:
            self.states[guild.id] = GuildState(guild=guild)
        return self.states[guild.id]

    async def connect(self, member):
        if not member.voice:
            raise ValueError("Entre em uma chamada de voz primeiro.")
        state = self.get_state(member.guild)
        channel = member.voice.channel

        if state.voice and state.voice.is_connected():
            if state.voice.channel != channel:
                await state.voice.move_to(channel)
        else:
            state.voice = await channel.connect()
        return state

    async def add(self, guild, track):
        state = self.get_state(guild)
        state.queue.append(track)
        if state.voice and state.voice.is_connected():
            if not state.voice.is_playing() and not state.voice.is_paused():
                await self.play_next(guild)

    async def play_next(self, guild):
        state = self.get_state(guild)
        if not state.queue or not state.voice or not state.voice.is_connected():
            state.current = None
            return

        track = state.queue.popleft()
        state.current = track
        try:
            audio = discord.FFmpegPCMAudio(
                track.url,
                before_options="-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
                options="-vn",
            )
            source = discord.PCMVolumeTransformer(audio, volume=state.volume)

            def after(error):
                if error:
                    print(f"Erro na reprodução: {error}")
                asyncio.run_coroutine_threadsafe(self.play_next(guild), self.bot.loop)

            state.voice.play(source, after=after)
            print(f"Tocando: {track.title}")
        except Exception as error:
            print(f"Erro ao iniciar áudio: {error}")
            await self.play_next(guild)

    def pause(self, guild):
        state = self.get_state(guild)
        if state.voice and state.voice.is_playing():
            state.voice.pause()
            return True
        return False

    def resume(self, guild):
        state = self.get_state(guild)
        if state.voice and state.voice.is_paused():
            state.voice.resume()
            return True
        return False

    def skip(self, guild):
        state = self.get_state(guild)
        if state.voice and (state.voice.is_playing() or state.voice.is_paused()):
            state.voice.stop()
            return True
        return False

    def stop(self, guild):
        state = self.get_state(guild)
        state.queue.clear()
        state.current = None
        if state.voice and (state.voice.is_playing() or state.voice.is_paused()):
            state.voice.stop()

    def clear_queue(self, guild):
        self.get_state(guild).queue.clear()

    def set_volume(self, guild, volume):
        state = self.get_state(guild)
        state.volume = max(0, min(volume, 100)) / 100
        source = state.voice.source if state.voice else None
        if isinstance(source, discord.PCMVolumeTransformer):
            source.volume = state.volume

    def remove(self, guild, position):
        state = self.get_state(guild)
        if position < 1 or position > len(state.queue):
            return False
        del state.queue[position - 1]
        return True

    async def leave(self, guild):
        state = self.get_state(guild)
        state.queue.clear()
        state.current = None
        if state.voice and state.voice.is_connected():
            await state.voice.disconnect()
        state.voice = None
