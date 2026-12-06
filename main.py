import os
import discord

TOKEN = os.getenv("token")
YOUR_USER_ID = 1441084070259068928
TARGET_USER_ID = 1471545002550231161


class DirectMentionNotifier(discord.Client):
    def __init__(self, **options):
        super().__init__(**options)
        self.pending_mentions = []

    async def get_target_dm(self):
        user = await self.fetch_user(TARGET_USER_ID)
        return await user.create_dm()

    async def flush_mentions(self):
        if not self.pending_mentions:
            return
        try:
            dm = await self.get_target_dm()
            batch = "\n\n".join(self.pending_mentions)
            self.pending_mentions.clear()
            for chunk in [batch[i : i + 1900] for i in range(0, len(batch), 1900)]:
                await dm.send(f"**منشناتك المباشرة:**\n\n{chunk}")
        except Exception as e:
            print(f"تعذر إرسال الملخص: {e}")

    async def on_ready(self):
        try:
            dm = await self.get_target_dm()
            await dm.send("✅ **الأداة اشتغلت بنجاح وجاهزة ترسل لك المنشنات هنا!**")
            await self.flush_mentions()
        except Exception as e:
            print(f"تعذر فتح الخاص مع الحساب المستهدف: {e}")

    async def on_message(self, message: discord.Message):
        # أول ما ترسل رسالة من حسابك، يرسل لك أي منشنات تجمعت في الخاص
        if message.author.id == self.user.id:
            await self.flush_mentions()
            return

        if not message.guild:
            return

        if message.mention_everyone:
            return

        if any(user.id == YOUR_USER_ID for user in message.mentions):
            ts = int(message.created_at.timestamp())
            self.pending_mentions.append(
                f"• **{message.author}** في **{message.guild.name}** (#{message.channel.name})\n"
                f"  الوقت: <t:{ts}:f> (<t:{ts}:R>)\n"
                f"  الرسالة: [اضغط للانتقال]({message.jump_url})"
            )


if not TOKEN:
    raise RuntimeError("متغير البيئة token غير مضبوط.")

client = DirectMentionNotifier()
client.run(TOKEN)
