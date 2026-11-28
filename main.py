import os
from telegram import Update, LabeledPrice, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, PreCheckoutQueryHandler, MessageHandler, filters, ContextTypes
from PyPDF2 import PdfReader, PdfWriter
import random, string

TOKEN = os.environ.get("TOKEN")
PDF_FILE = "VERTEX_Customer_Guide.pdf"

PRODUCTS = {
    "ai": {"title": "VERTEX AI TOOL", "desc": "Premium AI Tool - Lifetime", "price": 150},
    "card": {"title": "VERTEX METAL CARD", "desc": "Premium Metal Card", "price": 150},
    "combo": {"title": "VERTEX COMBO", "desc": "AI Tool + Metal Card", "price": 250},
}

def make_locked_pdf(user_id):
    code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    passkey = f"VERTEX-{code}"
    reader = PdfReader(PDF_FILE)
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    writer.encrypt(passkey)
    filename = f"VERTEX_{user_id}.pdf"
    with open(filename, "wb") as f:
        writer.write(f)
    return filename, passkey

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🤖 AI TOOL - 150 Stars", callback_data="buy_ai")],
        [InlineKeyboardButton("💳 METAL CARD - 150 Stars", callback_data="buy_card")],
        [InlineKeyboardButton("🔥 COMBO - 250 Stars", callback_data="buy_combo")],
    ]
    await update.message.reply_text("Welcome to VERTEX 🦁\n\nSelect Product:", reply_markup=InlineKeyboardMarkup(keyboard))

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    key = query.data.replace("buy_", "")
    p = PRODUCTS[key]
    context.user_data["buy"] = key
    await query.message.reply_invoice(title=p["title"], description=p["desc"], payload=key, provider_token="", currency="XTR", prices=[LabeledPrice(p["title"], p["price"])])

async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.pre_checkout_query.answer(ok=True)

async def success(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    filename, passkey = make_locked_pdf(user_id)
    await update.message.reply_text(f"Payment Done ✅\n\nYe rahi tumhari PDF 👇\nPasskey: {passkey}\n\nPDF isi Passkey se khulegi, andar Download Link hai.")
    await update.message.reply_document(document=open(filename, "rb"))

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(button))
app.add_handler(PreCheckoutQueryHandler(precheckout))
app.add_handler(MessageHandler(filters.SUCCESSFUL_PAYMENT, success))
app.run_polling()
