import os
import discord

TOKEN = os.getenv("token")
YOUR_USER_ID = 1441084070259068928


class DirectMentionNotifier(discord.Client):
    def __init__(self, **options):
        super().__init__(**options)
        self.pending_mentions = []

    async def flush_mentions(self):
        if not self.pending_mentions:
            return
        batch = "\n\n".join(self.pending_mentions)
        self.pending_mentions.clear()
        for chunk in [batch[i : i + 1900] for i in range(0, len(batch), 1900)]:
            await self.user.send(f"**منشناتك المباشرة:**\n\n{chunk}")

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

        is_direct_mention = any(user.id == YOUR_USER_ID for user in message.mentions)
        if is_direct_mention:
            ts = int(message.created_at.timestamp())
            self.pending_mentions.append(
                f"• **{message.author}** في **{message.guild.name}** (#{message.channel.name})\n"
                f"  الوقت: <t:{ts}:f> (<t:{ts}:R>)\n"
                f"  الانتقال: [اذهب إلى الرسالة]({message.jump_url})"
            )


if not TOKEN:
    raise RuntimeError("متغير البيئة token غير مضبوط.")

client = DirectMentionNotifier()
client.run(TOKEN)
