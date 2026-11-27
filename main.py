import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, LabeledPrice
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, PreCheckoutQueryHandler, MessageHandler, filters, ContextTypes

TOKEN = "9293952301:AAGHVJ3dwlZoWpnVNRy_64N903ztB96kbyo"

PRODUCTS = {
    "ai": {"title": "VERTEX AI TOOL", "desc": "Premium AI Tool - Lifetime Access", "stars": 150},
    "card": {"title": "VERTEX METAL CARD", "desc": "Premium Metal Card - TADBAN TADBAN", "stars": 150},
    "combo": {"title": "VERTEX COMBO", "desc": "AI Tool + Metal Card - Best Deal", "stars": 250},
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🤖 AI TOOL - 150 Stars", callback_data="buy_ai")],
        [InlineKeyboardButton("💳 METAL CARD - 150 Stars", callback_data="buy_card")],
        [InlineKeyboardButton("🔥 COMBO - 250 Stars (BEST)", callback_data="buy_combo")],
    ]
    text = "Welcome to VERTEX 🦁\n\nTADBAN TADBAN\n\nKya Order Karna Hai? Neeche se select karo:"
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard))

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    key = query.data.replace("buy_", "")
    p = PRODUCTS[key]
    prices = [LabeledPrice(p["title"], p["stars"])]
    await context.bot.send_invoice(chat_id=query.message.chat_id, title=p["title"], description=p["desc"], payload=f"vertex_{key}", provider_token="", currency="XTR", prices=prices, start_parameter=f"vertex_{key}")

async def precheckout(update: Update, context: ContextTypes.DEFAULT_TYPE):
        q = update.pre_checkout_query
    prod = q.invoice_payload.replace("order_", "").replace("buy_", "")
    expected = PRODUCTS.get(prod, {}).get("stars", 0)
    if q.total_amount != expected:
        await q.answer(ok=False, error_message="Galat Payment! Sahi Stars se hi buy hoga.")
        return
    await q.answer(ok=True)

async def success(update: Update
