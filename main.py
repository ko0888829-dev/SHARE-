import logging
import asyncio
from telegram import Update, InputMediaPhoto, InputMediaVideo, InputMediaAudio, InputMediaDocument
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

TOKEN = '8636855916:AAFWW_N3R0GuPKyZWGSlHRL2u9Em_UUf3NA'
GROUP_IDS = {-1003781448715, -1003759086885, -1003989133641, -1003795305870, -1003052263755}

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Album စုရန် memory
media_group_cache = {}

async def handle_private_messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or update.effective_chat.type != 'private':
        return

    # ၁။ Album (Media Group) အတွက်
    if update.message.media_group_id:
        mg_id = update.message.media_group_id
        if mg_id not in media_group_cache:
            media_group_cache[mg_id] = []
            # ပုံစုံအောင် ၂ စက္ကန့်စောင့်ပြီးမှ စုပို့မည်
            asyncio.create_task(send_media_group(mg_id, context))
        
        # Media အမျိုးအစားအလိုက် InputMedia ထဲထည့်ခြင်း
        message = update.message
        caption = message.caption
        if message.photo:
            media_group_cache[mg_id].append(InputMediaPhoto(message.photo[-1].file_id, caption=caption))
        elif message.video:
            media_group_cache[mg_id].append(InputMediaVideo(message.video.file_id, caption=caption))
        return

    # ၂။ သာမန်စာ သို့မဟုတ် ပုံတစ်ပုံတည်းအတွက်
    for group_id in list(GROUP_IDS):
        try:
            await context.bot.copy_message(
                chat_id=group_id,
                from_chat_id=update.message.chat_id,
                message_id=update.message.message_id
            )
        except Exception as e:
            logging.error(f"Copy Error: {e}")

async def send_media_group(mg_id, context):
    await asyncio.sleep(2.0)
    media_list = media_group_cache.get(mg_id, [])
    if not media_list:
        return

    for group_id in list(GROUP_IDS):
        try:
            # send_media_group က Album ကို တွဲလျက်သား ပို့ပေးပါတယ်
            await context.bot.send_media_group(chat_id=group_id, media=media_list)
        except Exception as e:
            logging.error(f"Media Group Send Error: {e}")
    
    if mg_id in media_group_cache:
        del media_group_cache[mg_id]

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()
    application.add_handler(MessageHandler(filters.ALL & filters.ChatType.PRIVATE, handle_private_messages))
    print("Bot is LIVE! Album Support is Fixed.")
    application.run_polling()
