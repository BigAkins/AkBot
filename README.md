# AkBot 🤖🎵

**AkBot** is a multifunctional Discord bot designed to enhance server interaction with music playback, utility commands, polls, and role management.

AkBot supports both **slash commands (`/`)** and **prefix commands (`!`)**, giving users flexible ways to interact with the bot.

---

# Features

## 🎵 Music System
- Play music directly from YouTube
- Search songs by name (no URL required)
- Queue multiple songs
- Skip, pause, resume, or stop playback
- View upcoming songs in the queue

## 🛠 Server Utilities
- Assign or remove server roles
- Direct message users through the bot
- Quick reply commands

## 📊 Poll System
- Create simple polls
- Retrieve results from the most recent poll

## 💬 Hybrid Commands
All commands work with both formats:

```
!play song name
/play song name
```

---

# Commands

## 🎵 Music Commands

| Command | Description |
|--------|-------------|
| `/join` | Join your current voice channel |
| `/leave` | Leave the voice channel |
| `/play <song>` | Play a song or add it to the queue |
| `/pause` | Pause the current song |
| `/resume` | Resume the paused song |
| `/skip` | Skip the current song |
| `/stop` | Stop playback and clear the queue |
| `/queue` | Show upcoming songs |

---

## 🛠 Utility Commands

| Command | Description |
|--------|-------------|
| `/hello` | Bot greets the user |
| `/reply` | Bot replies to your message |
| `/dm <message>` | Sends you a direct message |

---

## 🏷 Role Commands

| Command | Description |
|--------|-------------|
| `/assign` | Assign yourself the configured role |
| `/remove` | Remove the role from yourself |

---

## 📊 Poll Commands

| Command | Description |
|--------|-------------|
| `/poll <question>` | Create a poll |
| `/poll_results` | Show results from the most recent poll |
