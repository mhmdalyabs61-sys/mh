import os
import discord

TOKEN = os.getenv("token") or os.getenv("TOKEN") or os.getenv("DISCORD_TOKEN")
YOUR_USER_ID = 1441084070259068928
LOG_CHANNEL_ID = 1574064706564395070


class DirectMentionNotifier(discord.Client):
    def __init__(self, **options):
        super().__init__(**options)
        self.pending_mentions = []

    async def flush_mentions(self):
        if not self.pending_mentions:
            return
        channel = self.get_channel(LOG_CHANNEL_ID)
        if not channel:
            print("تعذر العثور على الروم، تأكد من LOG_CHANNEL_ID ومن وجود الحساب في السيرفر.")
            return

        lines = list(self.pending_mentions)
        self.pending_mentions.clear()

        header = "لقد تلقيت رسائل من :\n"
        current_msg = header

        for line in lines:
            if len(current_msg) + len(line) + 1 > 1950:
                await channel.send(current_msg)
                current_msg = header + line + "\n"
            else:
                current_msg += line + "\n"

        if current_msg.strip() != header.strip():
            await channel.send(current_msg.rstrip())

    async def on_ready(self):
        print(f"Connected as {self.user}")
        await self.flush_mentions()

    async def on_message(self, message: discord.Message):
        if message.author.id == self.user.id:
            await self.flush_mentions()
            return

        if not message.guild:
            return

        if message.mention_everyone:
            return

        if any(user.id == YOUR_USER_ID for user in message.mentions):
            self.pending_mentions.append(
                f"• <@{message.author.id}> — [موقع الرسالة]({message.jump_url})"
            )


if not TOKEN:
    raise RuntimeError("متغير البيئة token غير مضبوط.")

client = DirectMentionNotifier()
client.run(TOKEN)
