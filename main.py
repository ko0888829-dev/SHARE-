import logging
import asyncio
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, ChatMemberHandler, filters

# Bot Token
TOKEN = '8636855916:AAFWW_N3R0GuPKyZWGSlHRL2u9Em_UUf3NA'

# မူလရှိပြီးသား Group ID များ
GROUP_IDS = {-1003781448715, -1003759086885, -1003989133641, -1003795305870, -1003052263755}

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# --- Group အသစ်ထဲ Bot ရောက်သွားရင် ID ကို အလိုအလျောက်မှတ်မည့်အပိုင်း ---
async def track_chats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    result = update.my_chat_member
    chat_id = result.chat.id
    chat_title = result.chat.title
    
    # Bot ကို Group ထဲထည့်လိုက်ရင် ID စာရင်းထဲပေါင်းထည့်မယ်
    if result.new_chat_member.status in ["administrator", "member"]:
        if chat_id not in GROUP_IDS:
            GROUP_IDS.add(chat_id)
            print(f"✅ Added Group: {chat_title} ({chat_id})")
    # Bot ကို Group ထဲကထုတ်လိုက်ရင် စာရင်းထဲကဖြတ်မယ်
    elif result.new_chat_member.status in ["left", "kicked"]:
        if chat_id in GROUP_IDS:
            GROUP_IDS.remove(chat_id)
            print(f"❌ Removed Group: {chat_title}")

# --- Group စာရင်းနဲ့ Admin Status စစ်ဆေးရန် ---
async def check_groups(update: Update, context: ContextTypes.DEFAULT_TYPE):
    status_report = "📊 **လက်ရှိ Bot ချိတ်ဆက်ထားသော Group များ:**\n\n"
    for group_id in list(GROUP_IDS):
        try:
            chat = await context.bot.get_chat(group_id)
            member = await context.bot.get_chat_member(chat_id=group_id, user_id=context.bot.id)
            status = "✅ Admin" if member.status in ['administrator', 'creator'] else "❌ Member သာ"
            status_report += f"🔹 **{chat.title}**: {status}\n"
        except Exception:
            status_report += f"⚠️ **ID: {group_id}**: Bot မရှိတော့ပါ\n"
    await update.message.reply_text(status_report, parse_mode='Markdown')

# --- Post များကို Forward ပုံစံဖြင့် ဖြန့်ဝေပေးမည့်အပိုင်း ---
async def auto_forward(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message: return
    
    # Bot ဆီကို တစ်ိုက်ရိုက်ပို့တဲ့ Message ကိုပဲ အခြား Group တွေဆီ Forward လုပ်ပေးမယ်
    print(f"Forwarding post to {len(GROUP_IDS)} groups...")
    for group_id in list(GROUP_IDS):
        try:
            # forward_message ကိုသုံးထားလို့ Original Channel နာမည်လေး ပါသွားပါလိမ့်မယ်
            await context.bot.forward_message(
                chat_id=group_id,
                from_chat_id=update.message.chat_id,
                message_id=update.message.message_id
            )
            # Spam မဖြစ်အောင် တစ်ခုနဲ့တစ်ခုကြား ခဏစောင့်မယ်
            await asyncio.sleep(0.5) 
        except Exception as e:
            print(f"Error at {group_id}: {e}")

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()
    
    # Group Tracking Handler
    application.add_handler(ChatMemberHandler(track_chats, ChatMemberHandler.MY_CHAT_MEMBER))
    
    # Check Admin Command
    application.add_handler(CommandHandler("check", check_groups))
    
    # Auto Forward Handler (စာ၊ ပုံ၊ ဗီဒီယို အကုန်ရပါတယ်)
    application.add_handler(MessageHandler(filters.ALL & (~filters.COMMAND), auto_forward))
    
    print("---------------------------------------")
    print("Bot is LIVE with AUTO-FORWARD mode!")
    print("---------------------------------------")
    application.run_polling()
