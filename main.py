import logging
import asyncio
from telegram import Update, ReplyKeyboardRemove
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, filters

TOKEN = '8636855916:AAFWW_N3R0GuPKyZWGSlHRL2u9Em_UUf3NA'
ADMIN_IDS = {7311138952} 

GROUP_IDS = {
    -1002447954930, 
    -1003781448715, 
    -1003759086885, 
    -1003989133641, 
    -1003052263755,
    -1003726195194,
    -1003795305870,
    -1002317028511,
    -1003639388011
}

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# --- Album ဖြစ်စေဖို့ Message တွေကို စုစည်းပေးမယ့် စနစ် ---
async def handle_album_forward(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or update.effective_chat.type != 'private':
        return

    # forward_message ကို သုံးရင် Telegram က သူ့ဘာသာ Album ဖြစ်အောင် စုပေးပါတယ်
    # ဒါပေမဲ့ message တွေကြားထဲမှာ ပို့တဲ့အချိန် အရမ်းမမြန်ဖို့ လိုပါတယ်
    for group_id in list(GROUP_IDS):
        try:
            await context.bot.forward_message(
                chat_id=group_id,
                from_chat_id=update.message.chat_id,
                message_id=update.message.message_id
            )
        except Exception as e:
            logging.error(f"Error: {e}")

async def clean_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS: return
    await update.message.reply_text("🧹 Cleaning menus...")
    for group_id in list(GROUP_IDS):
        try:
            msg = await context.bot.send_message(chat_id=group_id, text="🔄 Cleaning...", reply_markup=ReplyKeyboardRemove())
            await asyncio.sleep(2)
            await context.bot.delete_message(chat_id=group_id, message_id=msg.message_id)
        except: pass
    await update.message.reply_text("✅ Done!")

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("clean", clean_cmd))
    # filters.ALL ကို သုံးပြီး အကုန်လုံးကို forward လုပ်မယ်
    application.add_handler(MessageHandler(filters.ALL & filters.ChatType.PRIVATE, handle_album_forward))
    
    print("Bot is LIVE! Album Forward Mode Enabled.")
    application.run_polling()
