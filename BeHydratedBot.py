import telebot
from telebot import types
import threading
import math

token = 'ВСТАВЬТЕ_СВОЙ_ТОКЕН'
bot = telebot.TeleBot(token)

reminders = {}
reminders_lock = threading.Lock()

drank_water = 0
water_goal = 0
water_left = 0

def remind_water(chat_id, seconds, stop):
    while not stop.wait(seconds):
        try:
            bot.send_message(chat_id, "Time to drink some water!")
        except Exception as error:
            print("Reminder error:", error)
            stop.set()

@bot.message_handler(commands = ['start'])
def welcome_message(message):
    bot.send_message(message.chat.id, "Hi! I am BeHydrated bot and i'm gonna help you to stay hydrated during the day by reminding you to drink water regularly!\n" \
    " Call /help command to read instructions for this bot")

@bot.message_handler(commands = ['help'])
def help_message(message):
    bot.send_message(message.chat.id, "Call these commands:\n" \
    "/setreminder (write a number of hours) -- to set reminder to every ? hours\n" \
    "/drank (write an amount) -- to send bot how many ml you drank\n" \
    "/status -- to see how many ml are left today\n" \
    "/setgoal (write an amount) -- to set a daily goal(for example, 2500(ml))\n"
    "/stopreminder -- to stop reminders")

@bot.message_handler(commands = ['setgoal'])
def goal_message(message):
    global water_goal
    try:
        water_goal = int(message.text.split()[1])
        bot.reply_to(message, f"Perfect! Let's start from today, i know it is not a big deal for you, huh?")
    except (ValueError, IndexError):
        bot.reply_to(message, 'Please write like this: /setgoal 2500 (2,5 litres)')
    except Exception as e:
        bot.reply_to(message, e)

@bot.message_handler(commands = ['drank'])
def drank(message):
    global drank_water
    try:
        drank_water += int(message.text.split()[1])
        bot.reply_to(message, 'Hey, nice job, keep going, you got this!')
    except (ValueError, IndexError):
        bot.reply_to(message, 'Please write like this: /drank 300')
    except Exception as e:
        bot.reply_to(message, e)

@bot.message_handler(commands = ['status'])
def show_status(message):
    global water_left
    try:
        water_left = int(water_goal - drank_water)
        bot.reply_to(message, f'You drank {drank_water} ml today! There are {water_left} ml left you need to drink')
    except (ValueError, IndexError):
        bot.reply_to(message, 'Please use this command: /status')
    except Exception as e:
        bot.reply_to(message, e)

@bot.message_handler(commands = ['setreminder'])
def set_reminder(message):
    parts = message.text.split()
    try:
        if len(parts) != 2:
            raise ValueError
        hours = float(parts[1].replace(',','.'))
        if not math.isfinite(hours) or not (0 < hours <= 24):
            raise ValueError
    except (ValueError, IndexError):
        bot.reply_to(message, "Use: /setreminder 2 (0 < hours <= 24)")
        return

    chat_id = message.chat.id
    stop = threading.Event()
    with reminders_lock:
        old_stop = reminders.get(chat_id)
        if old_stop is not None:
            old_stop.set()
        reminders[chat_id] = stop
        threading.Thread(
            target = remind_water,
            args = (chat_id, hours*3600, stop),
            daemon = True
        ).start()

    bot.reply_to(message, f"Reminder set: every {hours:g} hour(s).")

@bot.message_handler(commands = ['stopreminder'])
def stop_reminder(message):
    with reminders_lock:
        stop = reminders.pop(message.chat.id, None)
        if stop is not None:
            stop.set()
    text = "Reminders stopped." if stop else "No active reminder."
    bot.reply_to(message, text)
        
if __name__=='__main__':
    bot.polling()
