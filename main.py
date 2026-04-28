import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters

# မင်းရဲ့ Bot Token
TOKEN = '8636855916:AAFWW_N3R0GuPKyZWGSlHRL2u9Em_UUf3NA'

# မင်းပေးထားတဲ့ Group ID ၄ ခု
GROUP_ID_LIST = [
    -1003781448715,
    -1003759086885,
    -1003989133641,
    -1003795305870,
    -1003052263755
]

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def auto_forward(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Bot ဆီကို တစ်ခုခု ပို့လိုက်ရင် (သို့) Forward လိုက်ရင်
    if not update.message:
        return

    print(f"Post received! Sending to {len(GROUP_ID_LIST)} groups...")

    for group_id in GROUP_ID_LIST:
        try:
            # message ကို ကျန်တဲ့ group တွေထဲ copy ကူးပြီး ဖြန့်ပို့ပေးတာ
            await context.bot.copy_message(
                chat_id=group_id,
                from_chat_id=update.message.chat_id,
                message_id=update.message.message_id
            )
            print(f"✅ Sent to {group_id} successfully!")
        except Exception as e:
            # Admin မခန့်ထားရင် ဒါမှမဟုတ် ID မှားနေရင် error တက်ပါလိမ့်မယ်
            print(f"❌ Failed to send to {group_id}: {e}")

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()
    
    # စာ၊ ပုံ၊ ဗီဒီယို၊ ဖိုင် အကုန်လက်ခံမယ်
    handler = MessageHandler(filters.ALL & (~filters.COMMAND), auto_forward)
    application.add_handler(handler)
    
    print("---------------------------------------")
    print("Bot is LIVE! Admin ခန့်ထားဖို့ မမေ့နဲ့နော်။")
    print("---------------------------------------")
    application.run_polling()
  
