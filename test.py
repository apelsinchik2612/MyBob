import os
import random
from time import sleep
import json
import vk_api
from vk_api.keyboard import VkKeyboard, VkKeyboardColor
from dotenv import load_dotenv
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType
from vkapi.modules import stats

load_dotenv()
payload_data = None
TOKEN = os.getenv("VK_TOKEN")
GROUP_ID = int(os.getenv("VK_GROUP_ID"))

def send_mess(vk, peer_id, text, keyboard=None):
    params = {
        "peer_id": peer_id,
        "message": text,
        "random_id": random.randint(1, 2_147_483_647)
    }
    if keyboard:

        if isinstance(keyboard, str):
            params["keyboard"] = keyboard

        else:
            params["keyboard"] = keyboard.get_keyboard()

    vk.messages.send(**params)

def fight_kb(stats):
    kb = VkKeyboard(one_time=True, inline=False)
    kb.add_button(f"Атака [{stats['player_attack_count']}]", color=VkKeyboardColor.PRIMARY, payload={"command": "attack"})
    kb.add_line()
    kb.add_button(f"Хилка [{stats['player_heal_count']}]", color=VkKeyboardColor.SECONDARY, payload={"command": "heal"})
    kb.add_button(f"Ульта [{stats['player_superattack_count']}]", color=VkKeyboardColor.SECONDARY, payload={"command": "superattack"})
    kb.add_button(f"Парирование [{stats['player_parri_count']}]", color=VkKeyboardColor.SECONDARY, payload={"command": "parri"})
    return kb
user_stats = {}
game_sessions = {}

attack = 20
heal = 40

def rand(a, b):
    return random.randint(a, b)

def main():
    if not TOKEN or not GROUP_ID:
        raise RuntimeError("Токен и айди группы не заполнены в файле '.env'!")

    vk_session = vk_api.VkApi(token=TOKEN)
    vk = vk_session.get_api()
    longpoll = VkBotLongPoll(vk_session, GROUP_ID)

    print("Ботяра работает!")

    for event in longpoll.listen():
        if event.type != VkBotEventType.MESSAGE_NEW:
            continue

        message = event.object.message
        text = message.get("text", "").strip().lower()
        peer_id = message["peer_id"]
        user_id = message.get("from_id")

        stats = game_sessions.get(peer_id)

        if user_id not in user_stats:
            user_stats[user_id] = {"wins": 0, "Def": 0}

        ##
        ##
        ##Клавиатуры! начало.
        ##
        ##

        Pystaia_keyboard = VkKeyboard.get_empty_keyboard()

        Start_onetime_keyboard = VkKeyboard(one_time=True, inline=False)
        Start_onetime_keyboard.add_button("Играть🎮", color=VkKeyboardColor.PRIMARY)
        Start_onetime_keyboard.add_line()
        Start_onetime_keyboard.add_button("Профиль📇", color=VkKeyboardColor.SECONDARY)
        Start_onetime_keyboard.add_button("Помощь❓", color=VkKeyboardColor.SECONDARY)

        Play_Inline_keyboard_choise = VkKeyboard(one_time=False, inline=True)
        Play_Inline_keyboard_choise.add_button("1v1 файт с ботом⚔️", color=VkKeyboardColor.PRIMARY)
        Play_Inline_keyboard_choise.add_line()
        Play_Inline_keyboard_choise.add_button("Назад❌", color=VkKeyboardColor.SECONDARY, )

        ##
        ##
        ##Клавиатуры! конец.
        ##
        ##

##
## Игра! Начало
##

        payload_data = None
        if "payload" in message:
            try:
                payload_data = json.loads(message["payload"])
            except json.JSONDecodeError:
                pass

        if payload_data is not None:
            stats = game_sessions.get(peer_id)
            if not stats or not stats.get("in_game"):
                continue
            if not stats.get("your_step"):
                send_mess(vk, peer_id, "⏳ Не твой ход!")
                continue

            command = payload_data.get("command")

            # Игрог:
            if command == "attack":
                if stats["player_attack_count"] > 0:
                    stats["player_attack_count"] -= 1
                    attack = 20
                    if stats["bot_parri"]:
                        attack //= 2
                        stats["bot_parri"] = False
                    stats["bot_health"] -= attack
                    Say_fight = f"💥 Ты нанёс {attack} урона. HP бота: {stats['bot_health']}"
                else:
                    Say_fight = "❌ Нет атак!"
            elif command == "superattack":
                if stats["player_superattack_count"] > 0:
                    stats["player_superattack_count"] -= 1
                    attack = 40
                    if stats["bot_parri"]:
                        attack //= 2
                        stats["bot_parri"] = False
                    stats["bot_health"] = stats["bot_health"] - attack
                    Say_fight = f"🔥 Ты нанёс {attack} урона. HP бота: {stats['bot_health']}"
                else:
                    Say_fight = "❌ Нет супер атак!"
            elif command == "heal":
                if stats["player_heal_count"] > 0:
                    stats["player_heal_count"] -= 1
                    stats["player_health"] = stats["player_health"] + 40
                    if stats["player_health"] > 100:
                        stats["player_health"] = 100
                    Say_fight = f"➕ Ты восстановил 40 хп. HP: {stats['player_health']}"
                else:
                    Say_fight = "❌ Нет хилок!"
            elif command == "parri":
                if stats["player_parri_count"] > 0:
                    stats["player_parri_count"] -= 1
                    stats["player_parri"] = True
                    Say_fight = "🛡️ Ты встал в защиту."
                else:
                    Say_fight = "❌ Нет парирований!"
            else:
                continue
            send_mess(vk, peer_id, Say_fight)
            if stats["bot_health"] <= 0:
                user_stats[user_id]["wins"] += 1
                send_mess(vk, peer_id, "🎉 Ты победил!", keyboard=Start_onetime_keyboard)
                stats["in_game"] = False
                game_sessions[peer_id] = stats
                continue

                #
                # Ход бота!!!
                #

            bot_choise = random.choice(["attack", "attack", "attack", "superattack", "heal", "heal", "parri", "superattack", "superattack", "heal", "heal", "heal"])
            if bot_choise == "attack" and stats["bot_attack_count"] > 0:
                stats["bot_attack_count"] -= 1
                attack = 20
                if stats["player_parri"]:
                    attack //= 2
                    stats["player_parri"] = False
                stats["player_health"] -= attack
                sleep(1)
                bot_say_fight = f"🔥 Нанесено урона игроку: -{attack} хп. Здоровье у тебя: {stats['player_health']}."
            elif bot_choise == "superattack" and stats["bot_superattack_count"] > 0:
                stats["bot_superattack_count"] -= 1
                attack = 40
                if stats["player_parri"]:
                    attack //= 2
                    stats["player_parri"] = False
                stats["player_health"] -= attack
                sleep(1)
                bot_say_fight = f"🔥 Нанесено урона игроку: -{attack} хп. Здоровье у тебя: {stats['player_health']}."
            elif bot_choise == "heal" and stats["bot_heal_count"] > 0 and stats["bot_health"] < 60:
                stats["bot_heal_count"] -= 1
                stats["bot_health"] =  stats["bot_health"] + 40
                if stats["bot_health"] > 100:
                    stats["bot_health"] = 100
                bot_say_fight = f"➕ Бот вылечился на 40. HP бота: {stats['bot_health']}"

                if stats["bot_attack_count"] > 0:
                    stats["bot_attack_count"] -= 1
                    attack = 20
                    if stats["player_parri"]:
                        attack //= 2
                        stats["player_parri"] = False
                    stats["player_health"] = stats["player_health"] - attack
                    bot_say_fight += f"\n🔥 И сразу ударил на {attack}. Твоё HP: {stats['player_health']}"
                else:
                    bot_say_fight = "🤖 Бот пропустил ход."
            elif bot_choise == "heal" and stats["bot_heal_count"] > 0 and stats["bot_health"] < 80:

                stats["bot_heal_count"] -= 1
                stats["bot_health"] = stats["bot_health"] + 40
                bot_say_fight = f"➕ Бот вылечился на 40. HP бота: {stats['bot_health']}"
            elif bot_choise == "parri" and stats["bot_parri_count"] > 0 and stats["bot_health"] < 30:
                stats["bot_parri_count"] -= 1
                stats["bot_parri"] = True
                bot_say_fight = f"➕ Бот включил парирование! Твой урон меньше в 2 раза на 1 ход."
            else:
                bot_say_fight = f"Ой ой ой! Мне капес.😔"
            send_mess(vk, peer_id, bot_say_fight)
            if stats["player_health"] <= 0:
                user_stats[user_id]["Def"] += 1
                send_mess(vk, peer_id, "💀 Ты проиграл.", keyboard=Start_onetime_keyboard)
                stats["in_game"] = False
                game_sessions[peer_id] = stats
                continue
            stats["your_step"] = True
            game_sessions[peer_id] = stats
            send_mess(vk, peer_id, f"💩 Ты: {stats['player_health']} | 💻 Бот: {stats['bot_health']}", keyboard=fight_kb(stats))
##
## Игра! Конец
##


#
# текстОвые командЫ
#
        if text in ("начать", "start"):
            try:
                user_info = vk.users.get(user_ids=user_id)[0]
                user_name = user_info["first_name"]
                start_text = f"Привет, {user_name}! я тестовый бот для игры по приколу!"
            except Exception:
                start_text = f"Привет! я тестовый бот для игры по приколу!"
            send_mess(vk, peer_id, start_text, keyboard=Start_onetime_keyboard)
        elif "помощь" in text or "help" in text:
            send_mess(vk, peer_id,
                                   f"Чтобы запустить бота напиши ''начать'' или ''start''!\n"
                                   f"Чтобы играть надо нажать ''играть'' или ''play''(ничесе да?).\n"
                                   f"Oстальное думаю предельно понятно.", keyboard=Start_onetime_keyboard)
        elif text in ("play", "играть🎮"):
            send_mess(vk, peer_id, f"Окей, давай поиграем в игру!\n" f"Выбери игру в которую мы будем играть:", keyboard=Play_Inline_keyboard_choise)
        elif text in ("профиль📇", "profile"):
            send_mess(vk, peer_id, f"Побед: {user_stats[user_id]["wins"]}📈, поражений: {user_stats[user_id]["Def"]}📉", keyboard=Start_onetime_keyboard)
        elif text in ("назад❌", "back"):
            send_mess(vk, peer_id, text="Окей", keyboard=Start_onetime_keyboard)
        elif text == "1v1 файт с ботом⚔️":

            game_sessions[peer_id] = {
                "player_health": 100,
                "player_heal_count": 2,
                "player_attack_count": 7,
                "player_superattack_count": 2,
                "player_parri_count": 1,
                "player_parri": False,

                "bot_health": 100,
                "bot_heal_count": 3,
                "bot_attack_count": 9999999,
                "bot_superattack_count": 1,
                "bot_parri_count": 1,
                "bot_parri": False,
                "in_game": True,
                "your_step": False
            }
            stats = game_sessions[peer_id]
            stats["your_step"] = True

            send_mess(vk, peer_id, "Окей, давай начнем!")
            send_mess(vk, peer_id, "⚔️ Ходишь ТЫ!!", keyboard=fight_kb(stats))


if __name__ == "__main__":
    main()