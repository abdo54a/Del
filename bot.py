import telebot, requests,time,os,re,emoji,re,uuid,threading
from telebot import types
import os
from telebot import TeleBot, types
from config import API_TOKEN, ADMIN_ID, KT_API_URL
from data_manager import (
    load_data, save_data,
    media_messages_to_delete, auto_clean_settings, kt_toet_go_dad
)

from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton,ChatMemberAdministrator

bot = telebot.TeleBot(API_TOKEN)

def optimize_bot(func):
    def wrapper(*args, **kwargs):
        start_time = time.time()
        try:
            return func(*args, **kwargs)
        except Exception:
            return "An error occurred. Please try again."
        finally:
            execution_time = time.time() - start_time
            if execution_time > 2:
                pass
    return wrapper


@optimize_bot
def is_admin(chat_id, user_id):
    try:
        member = bot.get_chat_member(chat_id, user_id)
        return member.status in ['creator', 'administrator']
    except:
        return False

last_start_messages = {}
last_user_commands = {}

@bot.message_handler(commands=['start'])
def start_handler(message):
    user = message.from_user

    
    if user.id in last_user_commands:
        try:
            bot.delete_message(message.chat.id, last_user_commands[user.id])
        except:
            pass
    last_user_commands[user.id] = message.message_id

    
    if user.id in last_start_messages:
        try:
            bot.delete_message(message.chat.id, last_start_messages[user.id])
        except:
            pass

    
    try:
        with open("id.txt", "r") as f:
            ids = f.read().splitlines()
    except FileNotFoundError:
        ids = []

    if str(user.id) not in ids:
        with open("id.txt", "a") as f:
            f.write(str(user.id) + "\n")

        total = len(ids) + 1

        msg = f"""
• معلومات العضو الجديد .
ـــــــــــــــــــــــــــــــــــــــــــــــــــــــــ
• الاسم : {user.first_name}
• معرف : @{user.username or 'لا يوجد'}
• الايدي : {user.id}
ـــــــــــــــــــــــــــــــــــــــــــــــــــــــــ
• عدد الأعضاء الكليي :  > {total} <
"""
        bot.send_message(ADMIN_ID, msg)

    
    dev_user = bot.get_chat(ADMIN_ID)
    dev_name = f"{dev_user.first_name} {dev_user.last_name or ''}"

    kb = types.InlineKeyboardMarkup()
    kb.row(
        types.InlineKeyboardButton(dev_name, url=f"tg://user?id={ADMIN_ID}"),
        types.InlineKeyboardButton("القناة", url="https://t.me/qxxno/ch")
    )
    kb.add(
        types.InlineKeyboardButton("المزيد", callback_data="info")
    )
    kb.add(
        types.InlineKeyboardButton("+ اضفني لمجموعتك", url=f"https://t.me/{bot.get_me().username}?startgroup=true")
    )

    start_text = (
        ">* • أهلاً بك في بوت تنظيف الوسائط التلقائي\\.*\n"
        "\n"
        ">* • أضفني إلى مجموعتك ثم أرسل* الاوامر *داخل المجموعة\\.*"
    )

    sent_msg = bot.send_message(message.chat.id, start_text, reply_markup=kb, parse_mode="MarkdownV2")
    last_start_messages[user.id] = sent_msg.message_id



@bot.message_handler(func=lambda m: m.text == "تفعيل كت")
@optimize_bot
def cm_enable_kt(m):
    if not is_admin(m.chat.id, m.from_user.id): return
    if kt_toet_go_dad.get(m.chat.id):
        bot.reply_to(m, "تم تفعيل أمر كت سابقًا ")
    else:
        kt_toet_go_dad[m.chat.id] = True
        bot.reply_to(m, " تم تفعيل أمر كت")

@bot.message_handler(func=lambda m: m.text == "تعطيل كت")
@optimize_bot
def cm_disable_kt(m):
    if not is_admin(m.chat.id, m.from_user.id): return
    if not kt_toet_go_dad.get(m.chat.id):
        bot.reply_to(m, "أمر كت معطل مسبقًا")
    else:
        kt_toet_go_dad[m.chat.id] = False
        bot.reply_to(m, " تم تعطيل أمر كت")

@bot.message_handler(func=lambda m: m.text == "كت")
@optimize_bot
def cm_kt(m):
    if not kt_toet_go_dad.get(m.chat.id):
        return bot.reply_to(m, "")
    try:
        r = requests.get(KT_API_URL)
        if r.status_code == 200:
            bot.reply_to(m, f"•{r.text.strip()}")
        else:
            bot.reply_to(m, "حدث خطأ بجلب الكتابة.")
    except:
        bot.reply_to(m, "خطأ داخلي أثناء الاتصال.")





@bot.message_handler(func=lambda m: (
    m.text == "امسح" or
    m.text.startswith("ضع التنظيف") or
    m.text == "تعطيل التنظيف" or
    m.text == "الاوامر"
))
@optimize_bot
def cm_admin_cmds(m):
    cid = m.chat.id
    if not is_admin(cid, m.from_user.id): return

    txt = m.text
    if txt == "امسح":
        lst = media_messages_to_delete.get(cid, [])
        for mid in lst:
            try: bot.delete_message(cid, mid)
            except: pass
        bot.reply_to(m, f"تم حذف {len(lst)} وسائط✔.")
        media_messages_to_delete[cid] = []
        save_data()

    elif txt.startswith("ضع التنظيف"):
        try:
            n = int(txt.split()[2])
            if 1 <= n <= 500:
                auto_clean_settings[cid] = {'enabled': True, 'limit': n}
                save_data()
                bot.reply_to(m, f" تم تعيين عدد المسح {n}")
            else:
                bot.reply_to(m, "العدد يجب أن يكون بين 1–500.")
        except:
            bot.reply_to(m, " صيغة خاطئة. مثال: ضع التنظيف 50")

    elif txt == "تعطيل التنظيف":
        if auto_clean_settings.get(cid, {}).get('enabled'):
            auto_clean_settings[cid]['enabled'] = False
            save_data()
            bot.reply_to(m, "تعطيل التنظيف التلقائي.")
        else:
            bot.reply_to(m, "التنظيف التلقائي موقوف مسبقًا.")
           
    elif txt == "الاوامر":
        help_txt = (
        "•اهـلا بک عزيزي الادمن في قائمه الاوامر\n" 
"•من هنا يمكنك تصفح اوامر البوت \n" 
    )
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton("اوامر الالعاب والتسليه", callback_data="orders_2"),types.InlineKeyboardButton("اوامر المسح", callback_data="orders_1"))
        
        kb.add(types.InlineKeyboardButton(" (◠‿◕) ", callback_data="orders_3"))
        kb.add(types.InlineKeyboardButton("القناة", url="https://t.me/qxxno/ch"))
        kb.add(types.InlineKeyboardButton("أضف البوت لمجموعة", url=f"https://t.me/{bot.get_me().username}?startgroup=true"))
        bot.reply_to(m, help_txt, reply_markup=kb)
    


@bot.message_handler(func=lambda m: m.text in ["المطور", "مطور"])
@optimize_bot
def developer_info(m):
    try:
        
        user = bot.get_chat(ADMIN_ID)
        photos = bot.get_user_profile_photos(ADMIN_ID)
        name_link = f"[{user.first_name} {user.last_name or ''}](tg://user?id={user.id})"

        caption = (
            f"*- 𝖣𝖾𝗏 𝖭𝖺𝗆𝖾 :* {name_link or 'لا يوجد'}\n"
            f"*- 𝖣𝖾𝗏 𝖴𝗌𝖾𝗋 :* @{user.username or 'لا يوجد يوزر'}\n"
            f"*- Dev Bio: *{user.bio or 'لا يوجد بايو'}"
        )

        dev_name = f"{user.first_name} {user.last_name or ''}"
        keyboard = InlineKeyboardMarkup()
        keyboard.add(InlineKeyboardButton(f"{dev_name}", url=f"tg://user?id={user.id}"))

        if photos.total_count > 0:
            file_id = photos.photos[0][0].file_id
            bot.send_photo(m.chat.id, file_id, caption=caption, reply_markup=keyboard, parse_mode="Markdown")
        else:
            bot.send_message(m.chat.id, caption, reply_markup=keyboard, parse_mode="Markdown")
    except Exception as e:
        bot.reply_to(m, f"حدث خطأ: {e}")

        

@bot.message_handler(content_types=[
    'text', 'photo', 'video', 'sticker',
    'document', 'animation', 'video_note',
    'voice', 'audio'
])
@optimize_bot
def cm_store_media(m):
    cid = m.chat.id
    content_type = m.content_type
    if m.chat.type not in ['group', 'supergroup']:
        return

    try:
        bot_member = bot.get_chat_member(cid, bot.get_me().id)
        if not isinstance(bot_member, ChatMemberAdministrator):
            bot.send_message(cid, "•نطيني صلاحيات يله ابقه ")
            bot.leave_chat(cid)
            return
        if not (bot_member.can_delete_messages and bot_member.can_invite_users):
            bot.send_message(cid, "•نطيني صلاحيات يله ابقه ")
            bot.leave_chat(cid)
    except Exception as e:
        print(f"فشل التحقق من صلاحيات البوت: {e}")

    def contains_username_or_link(text):
        return bool(re.search(r'(@[A-Za-z0-9_]+|https?://\S+|t\.me/\S+)', text))

    def has_custom_emoji(message):
        if not hasattr(message, 'entities'):
            return False
        for ent in message.entities:
            if ent.type == "custom_emoji":
                return True
        return False

    should_delete = False

    if content_type == "text":
        if has_custom_emoji(m):
            should_delete = True
        elif contains_username_or_link(m.text):
            should_delete = True

    elif content_type in [
        'sticker', 'photo', 'video', 'document',
        'animation', 'video_note', 'voice', 'audio'
    ]:
        should_delete = True

    if should_delete:
        media_messages_to_delete.setdefault(cid, []).append(m.message_id)
        save_data()

    s = auto_clean_settings.get(cid)
    if s and s.get('enabled') and len(media_messages_to_delete[cid]) >= s['limit']:
        for mid in media_messages_to_delete[cid]:
            try:
                bot.delete_message(cid, mid)
            except:
                pass
        bot.send_message(cid, f"• تم حذف {s['limit']} ✔")
        media_messages_to_delete[cid].clear()
        save_data()
@bot.callback_query_handler(func=lambda call: call.data == "orders_1")
def orders_1(call):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🔙", callback_data="orders_back"))
    info_text = (
    "*•أوامر التنظيف:\\.*\n\n"
    "*• لحذف الوسائط يدويًا \\ ← `امسح`\\ ㅤ*\n"
    "*• لتفعيل الحذف التلقائي\\ ← `ضع التنظيف {العدد}`\\ ㅤ*\n"
    "*•مثال: عند وصول العدد 25\n يتم الحذف تلقائيًا \\ ← `ضع التنظيف 25`\\ ㅤ*\n"
    "\n"
    "*•ملاحظـة:\\.*\n"
    "*• يتم حذف: الصور \\+ الفيديوهات \\+ المتحركات \\+ الملصقات \\+ الملصقات المميزة\\+ الروابط\\+المعرفات\\.*\n"
    "*• إذا كانت الرسالة تحتوي فقط على ملصق مميز فسيتم حذفها أيضًا\\.*"
)
    bot.edit_message_text(info_text, call.message.chat.id, call.message.message_id, reply_markup=kb, parse_mode='MarkdownV2')


@bot.callback_query_handler(func=lambda call: call.data == "orders_2")
def orders_2(call):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🔙", callback_data="orders_back"))

    info_text = (
        "*• أوامر لعبة كت:*\n\n"
        "• لتشغيل اللعبة ← `تفعيل كت`\n"
        "• لإيقاف اللعبة ← `تعطيل كت`\n"
        "• للحصول على سؤال عشوائي ممتع ← `كت`"
    )

    bot.edit_message_text(info_text, call.message.chat.id, call.message.message_id, reply_markup=kb,parse_mode='MarkdownV2')
@bot.callback_query_handler(func=lambda call: call.data == "orders_3")
def orders_3(call):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("🔙", callback_data="orders_back"))
    info_text = (
        "* (◉‿◉)\\.*\n"
    )
    bot.edit_message_text(info_text, call.message.chat.id, call.message.message_id, reply_markup=kb,parse_mode='MarkdownV2')
@bot.callback_query_handler(func=lambda call: call.data == "orders_back")
def orders_back(call):
    kb = types.InlineKeyboardMarkup()
    kb.add(types.InlineKeyboardButton("اوامر الالعاب والتسليه", callback_data="orders_2"),types.InlineKeyboardButton("اوامر المسح", callback_data="orders_1"))
        
    kb.add(types.InlineKeyboardButton(" (◠‿◕) ", callback_data="orders_3"))
    kb.add(types.InlineKeyboardButton("القناة", url="https://t.me/qxxno/ch"))
    kb.add(types.InlineKeyboardButton("أضف البوت لمجموعة", url=f"https://t.me/{bot.get_me().username}?startgroup=true"))
    bot.edit_message_text("•اهـلا بک عزيزي الادمن في قائمه الاوامر\n" 
"•من هنا يمكنك تصفح اوامر البوت \n" , call.message.chat.id, call.message.message_id, reply_markup=kb)


@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    if call.data == "info":
        kb = types.InlineKeyboardMarkup()
        kb.add(types.InlineKeyboardButton("🔙", callback_data="back"))

        info_text = (
        "•: اهلا بك من جديد .._\n\n"
        "•: انت الان في قائمة تعليمات 𝘚𝘊𝘈𝘕 𝘔𝘌𝘋𝘐𝘈 .._\n\n"
        "•: سيتم تفعيل البوت تلقائياً_\n"
        "•: يتم حذف جميع الميديا _\n"
        "•: يعمل على حذف التعديل بدقه_\n"
        "•: حذف جميع الروابط حتى المعرفات_\n"
        "──────────────\n"
        "- اوامر البوت\n"
        "- ضع التنظيف + الرقم\n"
        "- امسح لـ مسح الميديا والروابط والمحتوى الضار .\n"
        "•━━━━━━━━━━━━━━━━━━━━•\n\n"
        "• قسم التسليه،\n"
        "• تفعيل كت  //  تعطيل كت\n"
        "*• ارسل كلمه { كت } لطرح اسئله جميله و مسلية*"
    )
        bot.edit_message_text(info_text, call.message.chat.id, call.message.message_id, reply_markup=kb)
    elif call.data == "back":
        dev_user = bot.get_chat(ADMIN_ID)
        dev_name = f"{dev_user.first_name} {dev_user.last_name or ''}"

        kb = types.InlineKeyboardMarkup()
        kb.row(
            types.InlineKeyboardButton(dev_name, url=f"tg://user?id={ADMIN_ID}"),
            types.InlineKeyboardButton("القناة", url="https://t.me/qxxno/ch")
        )
        kb.add(
            types.InlineKeyboardButton("المزيد", callback_data="info")
        )
        kb.add(
            types.InlineKeyboardButton("+ اضفني لمجموعتك", url=f"https://t.me/{bot.get_me().username}?startgroup=true")
        )

        start_text = (
            ">* • أهلاً بك في بوت تنظيف الوسائط التلقائي\\.*\n"
            "\n"
            ">* • أضفني إلى مجموعتك ثم أرسل* الاوامر *داخل المجموعة\\.*"
        )
        bot.edit_message_text(start_text, call.message.chat.id, call.message.message_id, reply_markup=kb, parse_mode="MarkdownV2")



GROUPS_FILE = "gr.txt"
def save_group_id(group_id):
    try:
        with open(GROUPS_FILE, "a") as f:
            f.write(str(group_id) + "\n")
    except Exception as e:
        print("فشل في حفظ الآيدي:", e)

def remove_group_id(group_id):
    if not os.path.exists(GROUPS_FILE):
        return
    try:
        with open(GROUPS_FILE, "r") as f:
            lines = f.readlines()
        with open(GROUPS_FILE, "w") as f:
            for line in lines:
                if line.strip() != str(group_id):
                    f.write(line)
    except Exception as e:
        print("فشل في حذف الآيدي:", e)

@bot.message_handler(content_types=['new_chat_members'])
def nm(ms):
    for m in ms.new_chat_members:
        if m.id == bot.get_me().id:
            chat = ms.chat
            user = ms.from_user

            save_group_id(chat.id) 

            try:
                link = bot.export_chat_invite_link(chat.id)
            except:
                link = "لا يوجد"

            try:
                members_count = bot.get_chat_members_count(chat.id)
            except:
                members_count = "؟"

            try:
                admins = bot.get_chat_administrators(chat.id)
                admins_count = len(admins)
            except:
                admins_count = "؟"

            full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
            username_link = f"[{full_name}](tg://user?id={user.id})"

            text = (
                f"• تم تفعيل مجموعة جديدة\n"
                f"• بواسطة: {username_link}\n\n"
                f"• الاسم: {chat.title}\n"
                f"• عدد الأعضاء: {members_count}\n"
                f"• عدد الأدمنية: {admins_count}\n"
            )

            kb = types.InlineKeyboardMarkup()
            if link != "لا يوجد":
                kb.add(types.InlineKeyboardButton("Group link", url=link))

            bot.send_message(ADMIN_ID, text, parse_mode="Markdown", reply_markup=kb)

@bot.my_chat_member_handler()
def lk(ev):
    if ev.new_chat_member.status in ['kicked', 'left']:
        chat = ev.chat

        remove_group_id(chat.id)

        try:
            title = chat.title
        except:
            title = "None"

        text = (
            f"• تم طرد البوت من مجموعة\n"
            f"• اسم المجموعة: {title}\n"
            f"• آيدي المجموعة: `{chat.id}`\n\n"
            f"• تم مسح جميع البيانات المتعلقة بالمجموعة"
        )

        bot.send_message(ADMIN_ID, text, parse_mode="Markdown")

if __name__ == "__main__":
    print(" Bot started.")
    bot.infinity_polling()
