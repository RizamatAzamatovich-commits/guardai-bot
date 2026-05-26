import os
import google.generativeai as genai
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

BOT_TOKEN = os.environ.get("BOT_TOKEN")
BOSS_ID = int(os.environ.get("BOSS_ID"))
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-1.5-flash")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    photo = update.message.photo[-1]
    file = await context.bot.get_file(photo.file_id)
    file_bytes = await file.download_as_bytearray()

    prompt = """Bu rasmda ishchi nima qilyapti? 
    Agar quyidagilardan biri bo'lsa SHUBHALI de:
    - Uxlayapti
    - Telefon o'ynayapti
    - Ishlamayapti
    - Ruxsatsiz joyda
    - Boshqa g'ayritabiiy holat
    Javobni qisqa qil: SHUBHALI yoki NORMAL, keyin izoh."""

    import PIL.Image
    import io
    image = PIL.Image.open(io.BytesIO(file_bytes))
    response = model.generate_content([prompt, image])
    result = response.text

    await update.message.reply_text(f"✅ Tahlil: {result}")

    if "SHUBHALI" in result.upper():
        caption = f"⚠️ SHUBHALI ISHCHI!\n👤 {user.full_name} (@{user.username})\n📊 {result}"
        await context.bot.send_photo(chat_id=BOSS_ID, photo=photo.file_id, caption=caption)

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
print("Bot starting...")
app.run_polling()
