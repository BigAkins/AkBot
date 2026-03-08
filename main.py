import logging
import os

import discord
import yt_dlp
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

if TOKEN is None:
    raise ValueError(
        "DISCORD_TOKEN was not found. Add a .env file with DISCORD_TOKEN=your_token_here"
    )

handler = logging.FileHandler(filename="discord.log", encoding="utf-8", mode="w")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

GOY_ROLE = "Goy"
FFMPEG_OPTIONS = {
    "before_options": "-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5",
    "options": "-vn",
}
YTDL_OPTIONS = {
    "format": "bestaudio/best",
    "noplaylist": True,
    "quiet": True,
    "default_search": "ytsearch",
}
SONG_QUEUE = []

bot = commands.Bot(command_prefix="!", intents=intents, tree_cls=app_commands.CommandTree)


async def get_song_info(query):
    with yt_dlp.YoutubeDL(YTDL_OPTIONS) as ytdl:
        info = ytdl.extract_info(query, download=False)

        if "entries" in info:
            if not info["entries"]:
                return None
            info = info["entries"][0]

        return {
            "audio_url": info["url"],
            "title": info.get("title", "Unknown title"),
            "webpage_url": info.get("webpage_url", query),
        }


async def play_song(ctx, song_info):
    voice_client = ctx.voice_client
    if voice_client is None:
        return

    audio_source = discord.FFmpegPCMAudio(song_info["audio_url"], **FFMPEG_OPTIONS)

    def after_playing(error):
        if error:
            print(f"Player error: {error}")
        bot.loop.call_soon_threadsafe(lambda: bot.loop.create_task(play_next(ctx)))

    voice_client.play(audio_source, after=after_playing)
    await ctx.send(f"Now playing: {song_info['title']}\n{song_info['webpage_url']}")


async def play_next(ctx):
    if not SONG_QUEUE:
        await ctx.send("Queue is empty.")
        return

    next_song = SONG_QUEUE.pop(0)
    await play_song(ctx, next_song)


@bot.event
async def on_ready():
    synced = await bot.tree.sync()
    print(f"Synced {len(synced)} application commands.")
    print(f"{bot.user.name} is online, AkTalkToEm!!!")


@bot.event
async def on_member_join(member):
    await member.send(f"Welcome to the Hot Box 💨 {member.name}!")


@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    await bot.process_commands(message)


@bot.hybrid_command(name="hello", description="Say hello to the bot.")
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}!")


@bot.hybrid_command(name="assign", description=f"Assign yourself the {GOY_ROLE} role.")
async def assign(ctx):
    role = discord.utils.get(ctx.guild.roles, name=GOY_ROLE)
    if role:
        await ctx.author.add_roles(role)
        await ctx.send(f"{ctx.author.mention} has been assigned the {GOY_ROLE} role!")
    else:
        await ctx.send("The role does not exist!")


@bot.hybrid_command(name="remove", description=f"Remove the {GOY_ROLE} role from yourself.")
async def remove(ctx):
    role = discord.utils.get(ctx.guild.roles, name=GOY_ROLE)
    if role:
        await ctx.author.remove_roles(role)
        await ctx.send(f"{ctx.author.mention} has been removed from the {GOY_ROLE} role!")
    else:
        await ctx.send("The role does not exist!")


@app_commands.describe(msg="The message to send to your DMs.")
@bot.hybrid_command(name="dm", description="Send yourself a direct message from the bot.")
async def dm(ctx, *, msg):
    await ctx.author.send(f"{ctx.author.mention} said {msg}")


@bot.hybrid_command(name="reply", description="Make the bot reply to your message.")
async def reply(ctx):
    await ctx.reply("AkTalkToEm")


@bot.hybrid_command(name="join", description="Join your current voice channel.")
async def join(ctx):
    if ctx.interaction is not None:
        await ctx.defer()

    if ctx.author.voice is None or ctx.author.voice.channel is None:
        await ctx.send("Join a voice channel first.")
        return

    channel = ctx.author.voice.channel

    try:
        if ctx.voice_client is not None:
            await ctx.voice_client.move_to(channel)
            await ctx.send(f"Moved to {channel.name}.")
            return

        await channel.connect(timeout=10.0, reconnect=True)
        await ctx.send(f"Joined {channel.name}.")
    except Exception as error:
        await ctx.send(f"I couldn't join the voice channel: {error}")


@bot.hybrid_command(name="leave", description="Leave the current voice channel.")
async def leave(ctx):
    if ctx.interaction is not None:
        await ctx.defer()
    if ctx.voice_client is None:
        await ctx.send("I'm not in a voice channel.")
        return

    await ctx.voice_client.disconnect()
    await ctx.send("Left the voice channel.")


@app_commands.describe(query="A song name or URL to play.")
@bot.hybrid_command(name="play", description="Play a song now or add it to the queue.")
async def play(ctx, *, query):
    if ctx.interaction is not None:
        await ctx.defer()
    if ctx.author.voice is None or ctx.author.voice.channel is None:
        await ctx.send("Join a voice channel first.")
        return

    if ctx.voice_client is None:
        await ctx.author.voice.channel.connect()

    voice_client = ctx.voice_client
    await ctx.send(f"Loading audio for: {query}")

    try:
        song_info = await get_song_info(query)
        if song_info is None:
            await ctx.send("I couldn't find any results for that search.")
            return

        if voice_client.is_playing() or voice_client.is_paused():
            SONG_QUEUE.append(song_info)
            await ctx.send(f"Added to queue: {song_info['title']}")
            return

        await play_song(ctx, song_info)
    except Exception as error:
        await ctx.send(f"Could not play that audio: {error}")


@bot.hybrid_command(name="pause", description="Pause the current song.")
async def pause(ctx):
    if ctx.voice_client is None or not ctx.voice_client.is_playing():
        await ctx.send("Nothing is playing right now.")
        return

    ctx.voice_client.pause()
    await ctx.send("Paused the audio.")


@bot.hybrid_command(name="resume", description="Resume the paused song.")
async def resume(ctx):
    if ctx.voice_client is None or not ctx.voice_client.is_paused():
        await ctx.send("Nothing is paused right now.")
        return

    ctx.voice_client.resume()
    await ctx.send("Resumed the audio.")


@bot.hybrid_command(name="stop", description="Stop playback and clear the queue.")
async def stop(ctx):
    if ctx.voice_client is None:
        await ctx.send("I'm not in a voice channel.")
        return

    if not ctx.voice_client.is_playing() and not ctx.voice_client.is_paused() and not SONG_QUEUE:
        await ctx.send("Nothing is playing right now.")
        return

    SONG_QUEUE.clear()

    if ctx.voice_client.is_playing() or ctx.voice_client.is_paused():
        ctx.voice_client.stop()

    await ctx.send("Stopped the audio and cleared the queue.")


@bot.hybrid_command(name="skip", description="Skip the current song.")
async def skip(ctx):
    if ctx.voice_client is None or not (ctx.voice_client.is_playing() or ctx.voice_client.is_paused()):
        await ctx.send("Nothing is playing right now.")
        return

    ctx.voice_client.stop()
    await ctx.send("Skipped the current song.")


@bot.hybrid_command(name="queue", description="Show the upcoming songs in the queue.")
async def show_queue(ctx):
    if not SONG_QUEUE:
        await ctx.send("The queue is empty.")
        return

    lines = []
    for index, song in enumerate(SONG_QUEUE, start=1):
        lines.append(f"{index}. {song['title']}")

    await ctx.send("Upcoming songs:\n" + "\n".join(lines))


@app_commands.describe(question="The poll question to ask.")
@bot.hybrid_command(name="poll", description="Create a simple thumbs-up or thumbs-down poll.")
async def poll(ctx, *, question):
    embed = discord.Embed(title="New Poll", description=question)
    poll_message = await ctx.send(embed=embed)
    await poll_message.add_reaction("👍")
    await poll_message.add_reaction("👎")


@bot.hybrid_command(name="poll_results", description="Show results from the most recent bot poll.")
async def poll_results(ctx):
    if ctx.interaction is not None:
        await ctx.defer()
    async for message in ctx.channel.history(limit=10):
        if message.author == bot.user and message.embeds:
            results = [f"{reaction.emoji}: {reaction.count}" for reaction in message.reactions]
            await ctx.send("Poll results: " + ", ".join(results))
            return

    await ctx.send("No recent poll found.")


bot.run(TOKEN, log_handler=handler, log_level=logging.DEBUG)