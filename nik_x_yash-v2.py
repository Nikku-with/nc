# ==============================================================================
# NIK X YASH V9.5 JSR-PIPELINE (SILENT GIF MENU + SPACED ITALIC UI + CLEAN PING) - @miserablechild
# 100MS NON-BLOCKING RAW AIOHTTP | 3-COL 𒈙 STRIPE NC & WALL SPAM | SILENT NO-TIMER VIDEO MENU
# !SETMENU (AUTO AUDIO/TIMER STRIP) | !LINK ADMIN GROUPS | PERM ALERTS | MINIMAL !PING
# ==============================================================================
import asyncio
import gc
import html
import io
import json
import os
import random
import re
import shutil
import time
from collections import deque
from contextlib import suppress
from datetime import datetime
from typing import Any, Awaitable, Callable, Dict, List, Optional, Set, Tuple

import aiohttp
from aiogram import BaseMiddleware, Bot, Dispatcher, F, Router
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ChatMemberStatus, ParseMode
from aiogram.exceptions import (
    TelegramBadRequest,
    TelegramForbiddenError,
    TelegramRetryAfter,
    TelegramUnauthorizedError,
)
from aiogram.filters import Command, CommandObject, Filter
from aiogram.types import (
    BufferedInputFile,
    CallbackQuery,
    ChatMemberUpdated,
    ChatPermissions,
    FSInputFile,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    ReactionTypeCustomEmoji,
    ReactionTypeEmoji,
    TelegramObject,
)

# Optional InputProfilePhotoStatic import (Bot API 9.4+ / newer aiogram 3.x)
try:
    from aiogram.types import InputProfilePhotoStatic
except ImportError:
    InputProfilePhotoStatic = None

# Optional psutil for live RAM/CPU telemetry
try:
    import psutil
    _PROC = psutil.Process(os.getpid())
except Exception:
    psutil = None
    _PROC = None

# Enable uvloop automatically on Linux VPS for maximum async I/O throughput
with suppress(Exception):
    import uvloop
    uvloop.install()

# Relaxed GC threshold for 2GB RAM / 200% CPU (prevents stop-the-world micro-pauses)
gc.enable()
gc.set_threshold(2000, 20, 20)

# ==============================================================================
# CONFIGURATION, DUAL OWNERS & 10-BOT CLUSTER TOKENS
# ==============================================================================
TOKENS: List[str] = [
    "8830360809:AAGgLrPHDAh6pbH5G9MVtR7BkIVO8HTHIOM",
 
"9286925245:AAG71Z1Rn3PN6OsygMpfjQ99xEy8t5xB6hk",

"9153706378:AAGawk6BueWKHFBY9qoBfqv8V8YeXCjdzEM",
  
"9049314956:AAHZaj_I7hQgJbi-AGi8QU-lUMP-oBbi4tU",

"9079857228:AAEMIJAPNz8uRtXE90864B8mm8bpGjpTDXY",

"9130924925:AAFfIj21x2PT1aMFVXgEloEqJmyrL0Fgefw",
  
"9292880695:AAEJiegClkRRU-Huzde-FP80xkukHA7IKmg",

"9146638253:AAEPtd1AyFjEpbJm7GcYpNIs8-XoYZdYeM4",

"9265936548:AAG65V-Iso0uP3Rvo7el78q0juiOp-KlyKc",

"9210707149:AAEH0odqjvW-emCVni9ahyqaGNNJchOZ1pE",
]

# DUAL OWNERS — Both owners can grant/revoke sudo and cannot be removed
OWNER_IDS: Set[int] = {
    7815692536,   # Owner 1 (Primary)
    5076760701,   # Owner 2 -> Replace with your 2nd Owner's Telegram User ID
}

# Owner @username sent to non-sudo users in DM when they try any command
OWNER_USERNAME: str = "@miserablechild"
BOT_BRAND: str = "Nik X Yash"

# Optional Menu Banner Media (Photo / Video / GIF) — or set live anytime via !setmenu (reply to media)
MENU_MEDIA_TYPE: str = ""      # "photo", "video", or "animation" (leave empty to use !setmenu)
MENU_MEDIA_SOURCE: str = ""    # Direct URL, local file path, or Telegram file_id
MENU_MEDIA_FILE = "v9_menu_media.json"

# False = Primary-Bot-Only Polling (like jsr.py — 9 bots spend 0% CPU on polling!)
# True  = All-Bot Polling with auto-dedup (use only if Bot 1 isn't in every group)
POLL_ALL_BOTS: bool = False

SUDO_FILE = "v4_sudo.json"
NC_STATE_FILE = "v4_nc_state.json"
DESC_STATE_FILE = "v6_desc_state.json"
CHATS_FILE = "v6_chats.json"
TEMPLATE_FILE = "templates.json"
CUSTOM_WALLS_FILE = "custom_nc_walls.json"
NBLOCK_STATE_FILE = "v7_nblock.json"
SPAM_TEMPLATE_FILE = "spam_template.txt"

MAX_TRACKED_USERS_PER_CHAT = 2000
MAX_SAVED_MEDIA_ITEMS = 50
MAX_PFP_BYTES_PER_ITEM = 5 * 1024 * 1024  # 5MB cap per cached PFP
MAX_DEDUP_CACHE = 20000

# ==============================================================================
# DATA ARRAYS (ALL HARDCODED !n1-!n9 REMOVED — USE !add / !addall FOR !n1..N)
# ==============================================================================
RAID_TEXTS = [

    "तू मादरचोद hai jo RDP lagake fanny banne ka ट्राई krta hai phir बाद me bolta hai game over 😹💯😹💯😹💯",
    "𝘯𝘦𝘬𝘢𝘢𝘭 𝘮𝘢𝘥𝘢𝘳𝘤𝘩𝘰𝘥 👍🏿👍🏿👍🏿👍🏿👍🏿",
    "Teri maaa ko chodne aaye 𓆏𓆏𓆏𓆏𓆏𓆏 6 frogg",
    "Areh rndyce baache teri maa chod dunga",
    "𝘓𝘶𝘯𝘥 𝘤𝘩𝘶𝘴𝘴𝘭𝘦 𝘴𝘢𝘵𝘩 𝘮𝘦 मां 𝘣𝘩𝘦 𝘤𝘩𝘶𝘥𝘸𝘢 𝘭𝘦 Okna? 😵‍💫🔥",
    "chup रंडी k bache 👻🩷👻🩷👻🩷👻🩷👻🩷👻🩷",
    "All indians are my brothers and brothers and all sisters fcking your mom 🚜🚜🚜🚜🔥⛏️⚔️⛏️⚔️⛏️⛏️🔥⛏️⛏️🔥⛏️🔥⛏️🔥⛏️🔥🚜🚜🔐🔐",
    "Clap करो रंडीबाले ne joke mara h\n😂👋🏻😂👋🏻😂👋🏻😂👋🏻😂👋🏻😂👋🏻",
    "तेरी Ɓʜꫀɴ चोद  Ɗᴀᴀʟꫀꪀɢꫀ भिड़ा कैसे‽ » 😂🤭😛☝",
    "𝙏𝙚𝙧𝙞 𝙢𝙖𝙖 𝙠𝙚 𝙗𝙝𝙤𝙨𝙙𝙚 𝙢𝙚 𝙡𝙖𝙩 𝙥𝙙𝙚𝙣𝙜𝙚 𝙗𝙝𝙤𝙩 𝙩𝙚𝙯 👻 😂👯😂👯😂👯 😂👯😂👯😂👯 😂👯😂👯😂👯😗😗😗💗💗💗",
    "if you're my bhen then I am bhenchod keng 💙💙👀👀👀👀👻👻🔥🔥🇮🇳🇮🇳",
    "🖤Tᴇʀɪ Mᴀᴀ Cʜᴏᴅᴜ Tᴏʜ Kᴏɪ Mᴜᴊʜᴇ Kᴜᴄʜ Bᴏʟᴇɢᴀ Kʏᴀ?? !₰ 🖤",
    "Aɢᴀʀ Mᴇ तेरी Mᴀᴀ Iɴ वादियों मे CʜOᴅNᴇ AᴀᴜNɢᴀ Tᴏ mujhe कोई Rᴏᴋ LᴇGᴀ क्या? 😳😛",
    "Fully sigma reply bolte teri maa ki panty kholte 😘🤤😋🥰😆😁😁😃😀😂🤣😜🤫😏😏😏🙊😒🙊😏😏🥺😜🤣🧚🏿‍♂️😍🥀😅😹😹👑❤️‍🔥🐵🙉🙊",
    "𝐓ᴇʀI 𝐌ᴀA 𝐊ᴇ 𝐒ᴀᴛH 𝐗xx 𝐊ᴀR 𝐃ᴜɴɢA 😜😜🔥🔥😜🔥",
    "Torch 🔦🔦 jala के भी dekhega ना fir bhi तेरी मा से badi रैंडी kahi ny मिलेगी🔦🖕🔦🖕🔦🖕",
    "Ap चूदने ke बाद soti ho ya रोती ho",
    "Teri bahini ke buriya re 😹😹😹😹",
    "ΛĪŦĤƐƓΛ ŦᎾĤ ĿƱИD ṖŔ ßƐŦĤƐƓΛ  ₊˚⊹ 🎐  ˖ ࣪",
    "𝗧ᴇʀᴇ 𝗕ᴀᴀᴘ 𝗛ᴀɪN 𝗛ᴜᴍ 𝗟ᴏɢ 𝗦ᴍᴊʜᴀ ?",
    "𝘎𝘊 𝘓𝘌𝘈𝘝𝘌 𝘓𝘌 𝘍𝘈𝘛 𝘔𝘖𝘔 𝘒𝘌 𝘓𝘈𝘋𝘒𝘌 😂❤️‍🔥💙😂🔔🎯",
    "Tᴇʀɪ Mᴀ Kᴇ Sᴏғᴛ Cʜᴜᴛᴀᴅᴏ Pᴀʀ Aᴘɴᴇ Lᴜɴᴅ Sᴇ Cʜᴀᴀᴛᴇ Mᴀʀᴜ .𖥔 ݁ ˖",
    "𝑪𝒉𝒖𝒑 ʳᵃⁿᵈⁱ 𝑲𝒆 𝑩𝒂𝒄𝒄𝒉𝒆 🖤🎀🖤🎀🖤🎀🎀🖤🎀🖤🎀🖤🎀🖤🎀🖤🎀",
    "T‌E‌R‌I‌ ‌M‌A‌ KA ‌B‌H‌O‌S‌D‌A‌ ‌C‌R‌A‌C‌K✔‌🤪✔🖍🖍🖍🖍🖍",


    "𝘿𝙚𝙠𝙝 𝙏𝙪 𝘾𝙝𝙝𝙤𝙩𝙞 𝙅𝙖𝙖𝙩𝙞 𝙃𝙖𝙞 𝙅𝙖𝙖𝙠𝙚 𝘼𝙥𝙣𝙚 𝘽𝙝𝙞𝙢 𝙆𝙚 𝙇𝙤𝙙𝙚 𝙋𝙧 𝘽𝙚𝙩𝙝 𝙉𝙖𝙖 𝙆𝙞 𝙝𝙪𝙢𝙖𝙧𝙚 𝙇𝙤𝙙𝙚 𝙥𝙧💙💙💙💙",
    "𝙖𝙗𝙚 𝙘𝙝𝙪𝙥 भोसड़ीवाली 𝙢𝙝𝙪 𝙥𝙚 ☝ 𝙪𝙣𝙜𝙡𝙞 𝙧𝙖𝙠𝙝 𝙠𝙚 𝙗𝙚𝙩𝙝 रैंडी",
    "Kam cuda kr mistri 🤢🤢🤢🤢🔥🔥🔥🚫🚫👎🏻👎🏻👎🏻",
    "chup रंडी k bache 👻🩷👻🩷👻🩷👻🩷👻🩷👻🩷",
    "All indians are my brothers and brothers and all sisters fcking your mom 🚜🚜🚜🚜🔥⛏️⚔️⛏️⚔️⛏️⛏️🔥⛏️⛏️🔥⛏️🔥⛏️🔥⛏️🔥🚜🚜🔐🔐",
    "🏎️🏎️🏎️🏎️🏎️ side hatja bhsdk wrna Teri maa ke bur me ghus jaunga apni supercar lekr",
    "Cya re Mistry ke ladke kaam nhi mila toh e fyter banega? 🤣👏🏿😭😍👏🏿",
    "𝘓𝘶𝘯𝘥 𝘤𝘩𝘶𝘴𝘴𝘭𝘦 𝘴𝘢𝘵𝘩 𝘮𝘦 मां 𝘣𝘩𝘦 𝘤𝘩𝘶𝘥𝘸𝘢 𝘭𝘦 Okna? 😵‍💫🔥",
    "𝑻𝒖𝒎🤢𝒔𝒂𝒃😱𝒓𝒂𝒏𝒅𝒊😎𝒌𝒆😍𝒃𝒂𝒄𝒉𝒆😈𝒉𝒐🙀𝒏𝒂𝒉𝒊😝𝒎𝒂𝒏𝒐🥶𝒕𝒐🤡𝒂𝒑𝒏𝒊😂𝒎𝒂😭𝒄𝒉𝒖𝒅𝒂𝒐🤣",
    "Gᴀʟᴀᴛ Jᴀᴡᴀʙ Aʙ Tᴇʀɪ Mᴀ Kɪ Cʜᴜᴅᴀʏɪ Hᴏɢɪ 😁🙌🏻🔥😶",
    "TERE GHAR KI AURTON KI BRA FAADH KE APNA KURTA SILWAUNGA RNDYK 🤍💚❤️🧡",
    "TERI BAHEN K BOSDE ME AAAG😹❤️‍🔥😹❤️‍🔥😹❤️‍🔥😹❤️‍🔥😹",
    "𝐎ყᴇ 𝐁ᴇᴛꪖ 𝐓ʀყ 𝐌ㄖ𝐌 𝐑ᴀɴᴅყ ❤️‍🔥❤️‍🩹🤍🖤💖💛💙💔",
    "teri mmy mardo waala baniyan pehenti hai🙏🏽😂💔🎉💯",

    "DᴜR KʜAᴅɪ Hᴏ PᴀSs Tᴏ AᴀO😄😄LᴀN KʜAᴅA HᴀI MᴜH Mᴇ Tᴏʜ Lᴏ💢💢",
    "Tᴇʀɪ Bʜᴇɴ Kᴇ Bʜᴏsᴅᴇ Pᴀʀ Lᴀᴀᴛ Mᴀʀᴜɴɢᴀ",
    "Tᴇʀɪ Bᴜᴀ Rᴀɴᴅɪ",
    "Tᴇʀɪ Mᴀᴀ Cʜᴏᴅɴᴇ Nɪᴄᴋ Iɴᴅɪᴀɴs Aʏᴇ ʜ",
    "तू बात बात पर अपनी मां क्यों चूदवाता ह 🤔🤔",
    "Tᴇʀɪ Mᴀᴀ Rᴀɴᴅɪ",
    "𝙊 𝙋OL𝙎 𝘼𝙂𝘼𝙔𝙄 𝙋OLS TERI 𝙈𝘼 𝘾𝙃𝙊𝘿𝙉𝙀 𝙋𝙊𝙇𝙎 𝘼𝙂𝘼𝙔𝙄 𝙋𝙊𝙇𝙎 👮🏻‍♂️🚔‼️🗿🏃🏻",
    "Mᴀᴀ ᴄʜ𝘶ᴅᴡᴀ ᴀ𝗽ɴɪ",
    "Mᴀᴅᴀʀᴄʜᴏᴅ Kᴇ Lᴀʀᴄᴇ",
    "Tᴜ Tᴏʜ Mᴇʀɪ Jʜᴀᴀᴛ Kᴀ Bᴀᴀʟ Hᴀ",
    "Tᴇʀɪ Mᴀᴀ Cʜᴜᴅᴋᴇ Mᴀʀ Q Nʜɪ Jᴀᴀᴛɪ",
    "Uth rndyk bche teri maa jab tk chodunga jab tak hath na jod le 🤣👎🤣👎🤣👎",
    "Abe oo rndyk bche teri maa ka bhosda chodke ghera kru 😜😜",
    "Abe sun rndyk bche lund chus chalta ban 😏😏",
    "Sʜᴜᴛᴜᴘ Rɴᴅʏᴄᴇ",
    "Kʏᴀ Kʜᴇʀᴀ Rɴᴅʏᴄʀ Bᴀᴄʜʜᴇ",
    "Tᴇʀɪ B𝘂ᴀ Dɪɴᴏ Kᴀ Lᴜɴᴅ Lᴇᴛɪ ʜ",
    "पंखा chalu kar तेरी maa ne पाद मारी",
    "😂 Tᴇʀɪ ᴍᴀᴀ ʀᴀɴᴅɪ 😱🤣 𝙏𝙚𝙧𝙞 𝙢𝙖𝙖 𝙠𝙖 𝙠𝙤𝙩𝙝𝙖 𝙨𝙤𝙪𝙩𝙝 𝙢𝙚 🙏😈",
    "Teri gardan pe aisa punch marunga gardan hi teedhi hojayegi 👊👊😹😹🔥🔥",
    "दुनिया में सबसे बड़ी योद्धा मां होती है\nपर Teri मां दुनिया की सबसे बड़ी रण्डी है 😹😝😭🤣✌🏿",
    "tu mera sperm apne khoon me dal take tera iq aur humor sahi hoe",
    "Cʜᴜᴘ ʀɴᴅʏᴋᴇ ᴛᴇʀɪ ᴍᴀᴀ ᴋᴏ ᴍᴀʟᴀʏᴀʟᴀᴍ ᴍᴇ ᴄʜᴏᴅᴜɢᴀ 🐠⚔",
    "𝗖𝗹𝗮𝗽𝗽𝗶𝗻𝗴 𝗸𝗿𝗼 𝗯𝗲𝗰𝗮𝘂𝘀𝗲 तेरी माँ 𝗿𝗮𝗻𝗱𝘆 𝗵𝗮𝗶 👏🏻👏🏻👏🏻😁😁",
    "No matter what you replied Just तेरी मां रंडी",
    "𝙃𝙚𝙡𝙡𝙤 𝙝𝙚𝙡𝙡𝙤 𝙗𝙖𝙙𝙡𝙮 𝙢𝙤𝙩𝙝𝙚𝙧𝙘𝙤𝙙 𝙨𝙥𝙚ak𝙞𝙣𝙜 𝙛𝙧𝙤𝙢 𝙩𝙚𝙧𝙞𝙢𝙖𝙖𝙠𝙖 𝙗𝙤𝙨𝙙𝙖 🔥✌🏻",
    "100 𝙡𝙪𝙣𝙙 𝙥𝙧 𝙨𝙞𝙩 𝙙𝙤𝙬𝙣 𝙝𝙤",
    "𝙩𝙚𝙧𝙞 𝙢𝙠𝙗 𝙢𝙚𝙝 100 𝙝𝙖𝙩𝙝 ✋🤚",
    "𝙩𝙧𝙞 𝙢𝙖 𝙠𝙤 𝙗𝙝𝙚𝙚𝙢 𝙨𝙖𝙝𝙗 𝙘𝙤𝙙𝙚 ! 🤏🗯️",
    "𝙏𝙚𝙧𝙞 𝙢𝙖 𝙘𝙝𝙤𝙙 𝙠 𝙣𝙖𝙮𝙖 𝙨𝙖𝙫𝙞𝙙𝙝𝙖𝙣 𝙗𝙖𝙣𝙖𝙪𝙣𝙜𝙖 🗣️🗣",
    "𝙩𝙧𝙞 𝙢𝙖 𝙠𝙤 𝙧𝙤𝙢𝙖𝙖𝙡 𝙡𝙖𝙜𝙖 𝙠𝙧 𝙘𝙝𝙤𝙙𝙪 🧘‍♀️",
    "𝘾𝙝𝙡 𝙍𝙖ndic 𝘼𝙥𝙣𝙖 𝘽𝙝osdā 𝙆𝙝𝙤𝙡 🐄🔥",
    "𝘾𝙝𝙪𝙥 रंडीके 🤣🤣",
    "teri maa ke sar me itni jorse bhala marunga rndyki papa chilayegi 🤣🤣🤣🤣🤣🤣🤣🤣🤣🤣",
    "Chup rndyke bchey poke ball me vapis ja tu 😂😂💣💣",
    "Chup rndyk bche tera baap chhat pr jaye or uska pair fisal jaye rndyk bche ka 🫥🫥",
    "abe rndyk bche sun meri baat jo teri hasti khelti maa haina uska bhosda fadke ghus jaunga usme 😂😂",
    "Teri maa ki gand ko upar utha kr marunga 📯😂📯",
    "🖋 ye le pen apne saar pe ' सस्ती रण्डी ' likh le",
    "Ha ha maa rndi teri aage bata 😉😆😆😆",
    "Teri maa ka ubla bhosda\n 😂‍😂‍😂‍😂‍😂‍😂‍😂‍😂‍😂‍😂‍😂‍😂‍😂‍😂‍😂‍",
    'Reacted " मां चुदाले फिर रंडीके " to your message 🩷',
    "terimakabhosda allah hu akbar khe ke hi marunga 😆😆😂",
    "Lund se utar be 🤣🤣🤣🤣🤣🤣🤣🤣🤣",
    "Dar mat pagli teri maa halki pulki hi chodenge 😉📢",
    "Teri maa ke muh me chatkare dar lauda marunga 🗣️🗣️",
    "Tu man ya na man tu ek rndyka bcha he❗😲❗😲",
    "Pair pakad rndyk humre 🗿🗿",
    "Tri maa chodke desh chhod dunga tere bapko pata bhi ni lagegi teri maa kisne chodi samjha randike bacche 🗿🗿",
    "Teri maa randi samjha ky😏😏",
    "Teri maa pesh kar randike humare samne 🧔🏻🙏🏻❗😂",
]

WALL_CHAR = "𒐫"

EMOJIS = [
    "🇮🇳", "🇺🇸", "🇯🇵", "🇷🇺", "🇬🇧", "🇩🇪", "🇫🇷", "🇧🇷", "🇰🇷", "🇨🇦",
    "🇦🇺", "🇮🇹", "🇪🇸", "🇹🇷", "🇦🇪", "🇸🇦", "🇲🇽", "🇦🇷", "🇮🇩", "🇿🇦",
    "🇵🇹", "🇳🇱", "🇸🇪", "🇨🇭", "🏴‍☠️", "🇸🇬","🇨🇶",
]

# ==============================================================================
# SMART AUTO-EMOJI MORPH ENGINE (3-COLUMN VERTICAL STRIPE + CATEGORY-AWARE)
# ==============================================================================
STRIPE_WALL_CHAR = "𒈙"

EMOJI_FAMILIES: Dict[str, List[str]] = {
    "hearts": [
        "🤍", "🖤", "🩵", "❤️", "🧡", "💛", "💚", "💙", "💜", "🩷",
        "🤎", "💖", "💗", "💓", "💞", "💘", "💝", "❤️‍🔥", "💔", "❣️", "💕",
    ],
    "energy": [
        "💢", "💀", "🌀", "⚡️", "🔥", "💥", "❄️", "🌊", "🌪️", "☄️",
        "💣", "🚀", "✨", "🍁", "🌟", "🧨", "🌋", "🫧", "💎", "🧊",
    ],
    "dark": [
        "💢", "💀", "🌀", "😈", "👿", "👻", "🩸", "🥀", "👹", "👺",
        "🕷️", "🦇", "☠️", "⚰️", "🗡️", "⚔️", "💣", "🖤",
    ],
    "flowers": [
        "🌸", "🌷", "🌺", "🌹", "🌻", "🌼", "🪷", "💐", "🎀", "🦋",
        "✨", "🫧", "🍀", "🌿", "🍃", "🎐",
    ],
    "animals": [
        "🐉", "🦁", "🐯", "🐺", "🦅", "🦈", "🐬", "🐋", "🐙", "🪼",
        "🐍", "🦂", "🦖", "🐊", "🦊", "🐼",
    ],
    "faces": [
        "😂", "🤣", "😹", "🤡", "😈", "😎", "🤩", "🥶", "🥵", "😡",
        "🤬", "🫡", "🤪", "😵‍💫", "😜", "🤯",
    ],
    "royal": [
        "👑", "💎", "🏆", "🎯", "🥇", "💰", "💸", "⚜️", "🔱", "💍",
        "🎖️", "🪙", "🌟", "✨", "🔥", "⚡️",
    ],
    "cosmic": [
        "🚀", "🪐", "🌌", "🌙", "🌑", "🌒", "🌓", "🌔", "🌕", "⭐",
        "🌟", "🌠", "☄️", "🔮", "🛸", "✨",
    ],
    "circles": [
        "🔴", "🟠", "🟡", "🟢", "🔵", "🟣", "⚫", "⚪", "🟤", "🟥",
        "🟧", "🟨", "🟩", "🟦", "🟪", "🔶", "🔷",
    ],
    "general": [
        "💢", "💀", "🌀", "🔥", "⚡️", "❄️", "💥", "👑", "💎", "🚀",
        "🌊", "🍁", "✨", "🫧", "🎯", "🐉", "😈", "🌸",
    ],
}

# Curated high-contrast 3-column vertical stripe triplets matching the exact screenshot style!
STRIPE_TRIPLETS: Dict[str, List[Tuple[str, str, str]]] = {
    "hearts": [
        ("🤍", "🖤", "🩵"),
        ("❤️", "🖤", "🤍"),
        ("🩷", "💜", "🩵"),
        ("❤️", "🧡", "💛"),
        ("💚", "💙", "💜"),
        ("💖", "🖤", "💘"),
        ("❤️‍🔥", "🖤", "🤍"),
        ("💙", "🩵", "🤍"),
        ("💜", "🖤", "🩷"),
        ("💛", "🧡", "❤️"),
        ("💔", "🖤", "🩸"),
        ("💗", "💓", "💞"),
    ],
    "energy": [
        ("💢", "💀", "🌀"),
        ("⚡️", "🔥", "❄️"),
        ("🔥", "💥", "🌊"),
        ("💢", "😈", "⚡️"),
        ("❄️", "🌀", "🌊"),
        ("💣", "🔥", "🚀"),
        ("⚡️", "🌪️", "☄️"),
        ("💎", "❄️", "🫧"),
        ("🔥", "🍁", "⚡️"),
        ("💢", "💣", "💥"),
        ("🌋", "🔥", "☄️"),
        ("🌀", "🫧", "💎"),
    ],
    "dark": [
        ("💢", "💀", "🌀"),
        ("💀", "🩸", "🖤"),
        ("😈", "💀", "👻"),
        ("💢", "👿", "🩸"),
        ("☠️", "⚰️", "🥀"),
        ("🕷️", "🦇", "🖤"),
        ("⚔️", "💀", "🔥"),
        ("👹", "👺", "💢"),
        ("💀", "💣", "😈"),
        ("🥀", "🖤", "🩸"),
    ],
    "flowers": [
        ("🌸", "🎀", "🫧"),
        ("🌷", "🌺", "🌹"),
        ("🌸", "🦋", "✨"),
        ("🍀", "🌿", "🍃"),
        ("🪷", "🌸", "🩷"),
        ("🌻", "🌼", "✨"),
    ],
    "animals": [
        ("🐉", "🦁", "🦅"),
        ("🦈", "🐬", "🐋"),
        ("🐙", "🪼", "🌊"),
        ("🐯", "🐺", "🦊"),
        ("🦖", "🐊", "🐍"),
    ],
    "faces": [
        ("😈", "🤡", "💀"),
        ("😂", "🤣", "😹"),
        ("🥶", "🥵", "🤯"),
        ("😡", "🤬", "💢"),
        ("😎", "🤩", "🔥"),
    ],
    "royal": [
        ("👑", "💎", "🔥"),
        ("🏆", "👑", "🎯"),
        ("⚜️", "🔱", "💎"),
        ("💰", "💸", "👑"),
    ],
    "cosmic": [
        ("🚀", "🪐", "🌌"),
        ("🌙", "⭐", "✨"),
        ("☄️", "🛸", "🔮"),
        ("🌑", "🌕", "🌟"),
    ],
    "circles": [
        ("🔴", "⚫", "🔵"),
        ("🟣", "⚪", "🔵"),
        ("🟠", "🟡", "🟢"),
        ("🟥", "⬛", "🟦"),
    ],
}

# Build fast normalized lookup: base emoji (without \uFE0F) -> (family_name, index_in_family)
_EMOJI_TO_FAMILY: Dict[str, Tuple[str, int]] = {}
for _fam_name, _fam_list in EMOJI_FAMILIES.items():
    if _fam_name == "general":
        continue
    for _f_idx, _em in enumerate(_fam_list):
        _norm = _em.replace("\uFE0F", "")
        if _norm not in _EMOJI_TO_FAMILY:
            _EMOJI_TO_FAMILY[_norm] = (_fam_name, _f_idx)

for _alias, _target_fam in [
    ("❤", "hearts"), ("♥", "hearts"), ("🫶", "hearts"), ("💟", "hearts"), ("💌", "hearts"), ("❤️‍🩹", "hearts"),
    ("⚡", "energy"), ("💢", "energy"), ("❄", "energy"), ("🌪", "energy"), ("☄", "energy"), ("☀", "energy"), ("🌧", "energy"), ("⛈", "energy"),
    ("☠", "dark"), ("⚔", "dark"), ("🗡", "dark"), ("⚰", "dark"), ("🕸", "dark"),
    ("⭐", "cosmic"), ("🌟", "cosmic"), ("✨", "energy"),
]:
    _norm_a = _alias.replace("\uFE0F", "")
    if _norm_a not in _EMOJI_TO_FAMILY:
        _EMOJI_TO_FAMILY[_norm_a] = (_target_fam, 0)

# Strictly matches real emojis + ZWJ sequences + optional \uFE0F
# NEVER touches Cuneiform (\U00012000-\U0001247F like 𒈙, 𒐫) or regular text!
_SINGLE_EMOJI = (
    r"(?:[\U0001F300-\U0001FAFF\u2600-\u27BF\u231A-\u23FA\u2B05-\u2B55]"
    r"[\uFE0F\U0001F3FB-\U0001F3FF]*)"
)
EMOJI_TOKEN_RE = re.compile(rf"{_SINGLE_EMOJI}(?:\u200D{_SINGLE_EMOJI})*")
_PURE_WALL_CHECK_RE = re.compile(r"^[𒈙𒐫\s]+$")


def classify_emoji(emoji_str: str) -> Tuple[str, int]:
    norm = emoji_str.replace("\uFE0F", "")
    if norm in _EMOJI_TO_FAMILY:
        return _EMOJI_TO_FAMILY[norm]
    if "\u200D" in norm:
        head = norm.split("\u200D", 1)[0]
        if head in _EMOJI_TO_FAMILY:
            return _EMOJI_TO_FAMILY[head]
    return ("general", 0)


def detect_wall_families(wall: str) -> List[str]:
    fams: List[str] = []
    for m in EMOJI_TOKEN_RE.finditer(wall):
        fam, _ = classify_emoji(m.group(0))
        if fam not in fams:
            fams.append(fam)
    return fams


def safe_truncate_title(text: str, max_len: int = 128) -> str:
    if len(text) <= max_len:
        return text
    cut = max_len
    for m in EMOJI_TOKEN_RE.finditer(text):
        if m.start() < cut < m.end():
            cut = m.start()
            break
    out = text[:cut]
    while out and out[-1] in ("\u200D", "\uFE0F"):
        out = out[:-1]
    return out


def get_stripe_triplet(fam: str, step: int) -> Tuple[str, str, str]:
    """Returns a curated 3-column emoji triplet (e1, e2, e3) for the given family & step."""
    if fam in STRIPE_TRIPLETS:
        lst = STRIPE_TRIPLETS[fam]
        return lst[step % len(lst)]
    pool = EMOJI_FAMILIES.get(fam, EMOJI_FAMILIES["energy"])
    n = len(pool)
    return (pool[step % n], pool[(step + 3) % n], pool[(step + 6) % n])


def build_stripe_wall_block(e1: str, e2: str, e3: str, rows: int = 19, wall_char: str = STRIPE_WALL_CHAR, use_newlines: bool = True) -> str:
    """
    Builds the exact screenshot 3-column vertical striped wall:
      𒈙💢𒈙💀𒈙🌀  (x19 rows) + trailing 𒈙
      𒈙🤍𒈙🖤𒈙🩵  (x19 rows) + trailing 𒈙
    """
    row = f"{wall_char}{e1}{wall_char}{e2}{wall_char}{e3}"
    if use_newlines:
        return ("\n".join([row] * rows)) + f"\n{wall_char}"
    return (row * rows) + wall_char


def is_pure_cuneiform_wall(wall: str) -> bool:
    """True if wall consists solely of 𒈙/𒐫 + emojis + spaces (no letters/words)."""
    stripped = EMOJI_TOKEN_RE.sub("", wall)
    return bool(stripped.strip()) and bool(_PURE_WALL_CHECK_RE.match(stripped))


def morph_wall_emojis(wall: str, step: int, morph_mode: str = "stripe") -> Tuple[str, str]:
    """
    Dynamically morphs emojis inside `wall` for rotation `step`:
    - 'stripe' (DEFAULT — matches screenshot!): locks 3 vertical columns (e1, e2, e3)
      per rotation so every row aligns cleanly (e.g., 𒈙🤍𒈙🖤𒈙🩵 -> 𒈙❤️𒈙🖤𒈙🤍 ;
      𒈙💢𒈙💀𒈙🌀 -> 𒈙⚡️𒈙🔥𒈙❄️).
    - 'auto': all occurrences of the same emoji swap uniformly together.
    - 'mix': rainbow per-slot cycling across the whole wall.
    - 'off': keeps wall emojis static, rotates only the prefix emoji.
    """
    matches = list(EMOJI_TOKEN_RE.finditer(wall))
    if not matches:
        return wall, EMOJIS[step % len(EMOJIS)]

    first_fam, first_idx = classify_emoji(matches[0].group(0))
    first_pool = EMOJI_FAMILIES[first_fam]
    prefix_emo = first_pool[(first_idx + step) % len(first_pool)]

    if morph_mode == "off":
        return wall, prefix_emo

    if morph_mode == "stripe":
        # Inspect first 3 emoji positions to determine per-column families
        col_fams = [classify_emoji(matches[i % len(matches)].group(0))[0] for i in range(3)]
        if len(set(col_fams)) == 1:
            # All 3 columns are same family (e.g. all Hearts or all Energy) -> use curated 3-col triplet!
            triplet = get_stripe_triplet(col_fams[0], step)
        else:
            # Mixed-family 3-col wall -> each column rotates inside its own family!
            cols = []
            for c_i, cf in enumerate(col_fams):
                p = EMOJI_FAMILIES[cf]
                base_i = classify_emoji(matches[c_i % len(matches)].group(0))[1]
                cols.append(p[(base_i + step) % len(p)])
            triplet = (cols[0], cols[1], cols[2])

        prefix_emo = triplet[0]
        out_parts: List[str] = []
        last_pos = 0
        for occ_i, m in enumerate(matches):
            out_parts.append(wall[last_pos:m.start()])
            out_parts.append(triplet[occ_i % 3])
            last_pos = m.end()
        out_parts.append(wall[last_pos:])
        return "".join(out_parts), prefix_emo

    out_parts = []
    last_pos = 0
    for occ_i, m in enumerate(matches):
        out_parts.append(wall[last_pos:m.start()])
        fam, base_idx = classify_emoji(m.group(0))
        pool = EMOJI_FAMILIES[fam]
        rep = pool[(base_idx + step + occ_i) % len(pool)] if morph_mode == "mix" else pool[(base_idx + step) % len(pool)]
        out_parts.append(rep)
        last_pos = m.end()
    out_parts.append(wall[last_pos:])
    return "".join(out_parts), prefix_emo

DESC_LINES = [
    "CHUP RNDYCE",
    "TERI MAA RANDI",
    "CHUP RNDYKE",
    "CHOTI JAATI KE PILLE",
    "KAMZOR RANDI TERI MAA",
    "TMKC ME AAG LAGA DU",
    "CHUP JOKER SLIDE MT KR",
    "TERI MAA MARJAYE AMEEN",
    "NY NY TERI MAA RNDI",
    "HASTE HASTE MAA CHUDE",
    "NAALI SAF KRWA BAAP KE STH",
    "IDHR A TAKLE BHAG MT",
]

# ==============================================================================
# COLOURFUL ANSI TERMINAL HUD & LOG ENGINE (NIK X YASH)
# ==============================================================================
if os.name == "nt":
    with suppress(Exception):
        os.system("")


class TermColor:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    GRAY = "\033[90m"


C = TermColor()


def print_startup_banner():
    """Prints the colourful 64-col NIK X YASH terminal banner on launch."""
    banner = (
        f"\n{C.CYAN}{C.BOLD}╔══════════════════════════════════════════════════════════════╗{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}║{C.MAGENTA}{C.BOLD}███╗  ██╗██╗██╗ ██╗  ██╗ ██╗  ██╗   ██╗ █████╗ ███████╗██╗ ██╗{C.CYAN}║{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}║{C.MAGENTA}{C.BOLD}████╗ ██║██║██║██╔╝  ╚████╔╝  ╚██╗ ██╔╝██╔══██╗██╔════╝██║ ██║{C.CYAN}║{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}║{C.BLUE}{C.BOLD}██╔██╗██║██║█████╔╝   ╚██╔╝    ╚████╔╝ ███████║███████╗██████║{C.CYAN}║{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}║{C.BLUE}{C.BOLD}██║╚████║██║██╔═██╗   ██╔██╗    ╚██╔╝  ██╔══██║╚════██║██╔═██║{C.CYAN}║{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}║{C.CYAN}{C.BOLD}██║ ╚███║██║██║  ██╗ ██╔╝ ██╗    ██║   ██║  ██║███████║██║ ██║{C.CYAN}║{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}║{C.CYAN}{C.BOLD}╚═╝  ╚══╝╚═╝╚═╝  ╚═╝ ╚═╝  ╚═╝    ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝ ╚═╝{C.CYAN}║{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}╠══════════════════════════════════════════════════════════════╣{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}║ {C.YELLOW}{C.BOLD}NIK X YASH • JSR PIPELINE{C.RESET}      {C.GRAY}|{C.RESET}  {C.GREEN}100ms Non-Blocking Raw{C.CYAN}{C.BOLD}     ║{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}║ {C.WHITE}Engine : {C.GREEN}3-Col 𒈙 Stripe Morph + WallSpam (!ws/!nh/!nw){C.CYAN}{C.BOLD}       ║{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}║ {C.WHITE}Dev    : {C.MAGENTA}Nik X Yash (@miserablechild){C.CYAN}{C.BOLD}                        ║{C.RESET}\n"
        f"{C.CYAN}{C.BOLD}╚══════════════════════════════════════════════════════════════╝{C.RESET}\n"
    )
    print(banner, flush=True)


def print_bot_roster(bots: List[Bot], failed_tokens: List[str]):
    print(
        f"{C.MAGENTA}{C.BOLD}┌──────────────────── CLUSTER BOT ROSTER ────────────────────┐{C.RESET}",
        flush=True,
    )
    for idx, b in enumerate(bots, start=1):
        meta = STATE.bot_meta.get(b.id, {})
        uname = meta.get("username")
        uname_str = f"@{uname}" if uname else "NoUsername"
        fname = (meta.get("first_name") or "Bot")[:16]
        role = " [CMD]" if (idx == 1 and not POLL_ALL_BOTS) else ""
        print(
            f"{C.CYAN}│ {C.YELLOW}{C.BOLD}BOT {idx:02d}{role:<6}{C.WHITE}: "
            f"{C.GREEN}{C.BOLD}{uname_str:<21}{C.RESET} "
            f"{C.GRAY}| {C.BLUE}ID: {C.WHITE}{b.id:<11} "
            f"{C.GRAY}| {C.CYAN}{fname}{C.RESET}",
            flush=True,
        )
    if failed_tokens:
        print(
            f"{C.MAGENTA}{C.BOLD}├────────────────────── FAILED TOKENS ───────────────────────┤{C.RESET}",
            flush=True,
        )
        for idx, tok in enumerate(failed_tokens, start=1):
            print(f"{C.RED}│ FAILED {idx:02d} : {tok[:18]}...{C.RESET}", flush=True)
    print(
        f"{C.MAGENTA}{C.BOLD}└────────────────────────────────────────────────────────────┘{C.RESET}",
        flush=True,
    )
    poll_txt = "ALL-BOT POLL" if POLL_ALL_BOTS else "PRIMARY-BOT POLL (Zero Worker Overhead)"
    print(
        f"{C.CYAN}{C.BOLD}🧱 CUSTOM WALLS : {len(STATE.custom_walls)} (!add / !addall -> !n1..N){C.RESET}\n"
        f"{C.GREEN}{C.BOLD}✅ ONLINE : {len(bots)} Bot(s){C.RESET}  "
        f"{C.GRAY}|{C.RESET}  {C.YELLOW}{C.BOLD}📡 {poll_txt}{C.RESET}  "
        f"{C.GRAY}|{C.RESET}  {C.RED}{C.BOLD}❌ FAILED : {len(failed_tokens)}{C.RESET}\n",
        flush=True,
    )


LOG_BUFFER = deque(maxlen=300)


def log_event(level: str, tag: str, message: str):
    timestamp = datetime.now().strftime("%H:%M:%S")
    lvl = level.upper()
    LOG_BUFFER.append(f"[{timestamp}] [{lvl}] [{tag}] {message}")
    lvl_color = C.GREEN if lvl == "INFO" else (C.YELLOW if lvl == "WARN" else C.RED)
    print(
        f"{C.GRAY}[{timestamp}]{C.RESET} {lvl_color}{C.BOLD}[{lvl}]{C.RESET} "
        f"{C.CYAN}[{tag}]{C.RESET} {C.WHITE}{message}{C.RESET}",
        flush=True,
    )


# ==============================================================================
# JSR-STYLE PIPELINED FLOOD BYPASS ENGINE (ZERO SNOWBALLING, ZERO 40S STALLS!)
# ==============================================================================
class JsrPipelineEngine:
    """
    Exact jsr.py speed engine upgraded with per-chat cooldown isolation & raw aiohttp:
    - 100ms non-blocking dispatch tick across 10 bots (10 req/sec clean pipeline).
    - 0.95s per-bot gap keeps every bot cleanly spaced without stalling the cluster.
    - When a bot gets 429, ONLY that bot rests for (retry_after + 0.3s) in that chat
      and returns straight to full speed — NO 40s breathe sleep, NO backoff snowball!
    - !fb off removes per_bot_nc_gap for raw uncapped speed; !turbo on fires multi-in-flight.
    """

    def __init__(self):
        self.cooldowns: Dict[Tuple[int, int], float] = {}
        self.global_cooldowns: Dict[int, float] = {}
        self.chat_denied: Dict[Tuple[int, int], float] = {}
        self.bypass_active: bool = True
        self.flood_history: Dict[int, int] = {}

        # Exact jsr.py per-bot pacing (0.95s for 10 bots -> 100ms pipeline tick)
        self.per_bot_gap: float = 0.95
        self.last_call: Dict[Tuple[int, int, str], float] = {}
        self.in_flight: Set[Tuple[int, int, str]] = set()

        # Optional Turbo Multi-In-Flight Burst (!turbo on/off/1-10)
        self.turbo_mode: bool = False
        self.turbo_concurrency: int = 4

        # Optional Reactive Anti-Opponent Counter-Snap (!dom on/off)
        self.dom_mode: bool = False
        self.snap_bots: int = 1
        self.snap_cooldown_ms: float = 250.0
        self.last_snap_time: Dict[int, float] = {}
        self.counter_snaps: Dict[int, int] = {}
        self.total_counter_snaps: int = 0
        self.nblock_deleted: Dict[int, int] = {}
        self.total_nblock_deleted: int = 0

        # Live throughput telemetry
        self.nc_timestamps: deque = deque(maxlen=1500)
        self.desc_timestamps: deque = deque(maxlen=1500)
        self.pin_timestamps: deque = deque(maxlen=1500)

    def mode_label(self) -> str:
        if self.turbo_mode:
            return f"TURBO x{self.turbo_concurrency}"
        if not self.bypass_active:
            return f"UNCAPPED ({int(STATE.delays['nc']*1000)}ms)"
        return f"JSR PIPELINE ({int(STATE.delays['nc']*1000)}ms / {int(self.per_bot_gap*1000)}ms)"

    def remaining_cooldown(self, bot_id: int, chat_id: Optional[int] = None) -> float:
        now = time.monotonic()
        g_until = self.global_cooldowns.get(bot_id, 0.0)
        if g_until <= now and bot_id in self.global_cooldowns:
            del self.global_cooldowns[bot_id]
            g_until = 0.0
        g_rem = max(0.0, g_until - now)

        if chat_id is None:
            return g_rem

        key = (bot_id, chat_id)
        c_until = self.cooldowns.get(key, 0.0)
        if c_until <= now and key in self.cooldowns:
            del self.cooldowns[key]
            c_until = 0.0
        return max(g_rem, max(0.0, c_until - now))

    def is_flooded(self, bot_id: int, chat_id: Optional[int] = None) -> bool:
        return self.remaining_cooldown(bot_id, chat_id) > 0.0

    def is_chat_denied(self, bot_id: int, chat_id: int) -> bool:
        until = self.chat_denied.get((bot_id, chat_id), 0.0)
        if time.monotonic() < until:
            return True
        self.chat_denied.pop((bot_id, chat_id), None)
        return False

    def mark_chat_denied(self, bot_id: int, chat_id: int, seconds: float = 45.0):
        self.chat_denied[(bot_id, chat_id)] = time.monotonic() + seconds

    def clear_chat_denied(self, chat_id: Optional[int] = None):
        if chat_id is None:
            self.chat_denied.clear()
        else:
            for k in [k for k in self.chat_denied if k[1] == chat_id]:
                self.chat_denied.pop(k, None)

    def is_ready(self, bot_id: int, chat_id: int, cat: str = "nc") -> bool:
        if self.is_chat_denied(bot_id, chat_id) or self.is_flooded(bot_id, chat_id):
            return False
        if (bot_id, chat_id, cat) in self.in_flight:
            return False
        if not self.bypass_active:
            return True
        return (time.monotonic() - self.last_call.get((bot_id, chat_id, cat), 0.0)) >= self.per_bot_gap

    def mark_started(self, bot_id: int, chat_id: int, cat: str = "nc"):
        self.in_flight.add((bot_id, chat_id, cat))
        self.last_call[(bot_id, chat_id, cat)] = time.monotonic()

    def mark_finished(self, bot_id: int, chat_id: int, cat: str = "nc"):
        self.in_flight.discard((bot_id, chat_id, cat))

    def mark_flooded(self, bot_id: int, retry_after: float, chat_id: Optional[int] = None):
        wait_time = float(retry_after) + 0.30
        until = time.monotonic() + wait_time
        if chat_id is None:
            self.global_cooldowns[bot_id] = until
        else:
            self.cooldowns[(bot_id, chat_id)] = until
        self.flood_history[bot_id] = self.flood_history.get(bot_id, 0) + 1
        scope = f"GC {chat_id}" if chat_id is not None else "GLOBAL"
        log_event("warn", "FLOOD", f"Bot {bot_id} [{scope}] 429 ({retry_after}s) -> skip {wait_time:.1f}s")

    def mark_success(self, kind: str = "nc"):
        now = time.monotonic()
        if kind == "nc":
            self.nc_timestamps.append(now)
        elif kind == "desc":
            self.desc_timestamps.append(now)
        elif kind == "pin":
            self.pin_timestamps.append(now)

    def can_counter_snap(self, chat_id: int) -> bool:
        now = time.monotonic()
        if (now - self.last_snap_time.get(chat_id, 0.0)) * 1000.0 < self.snap_cooldown_ms:
            return False
        self.last_snap_time[chat_id] = now
        return True

    def pick_freshest_bots(self, bots: List[Bot], chat_id: int, cat: str, count: int) -> List[Bot]:
        eligible = []
        for b in bots:
            if self.is_chat_denied(b.id, chat_id) or self.is_flooded(b.id, chat_id):
                continue
            in_fl = 1 if (b.id, chat_id, cat) in self.in_flight else 0
            last = self.last_call.get((b.id, chat_id, cat), 0.0)
            eligible.append((in_fl, last, b))
        eligible.sort(key=lambda x: (x[0], x[1]))
        return [b for _, _, b in eligible[:max(1, count)]]

    def rate(self, kind: str = "nc") -> float:
        now = time.monotonic()
        buf = self.nc_timestamps if kind == "nc" else (self.pin_timestamps if kind == "pin" else self.desc_timestamps)
        return sum(1 for t in buf if now - t <= 5.0) / 5.0


fbe = JsrPipelineEngine()


class BotQueue:
    def __init__(self, min_gap_ms: int = 20):
        self.min_gap_ms = min_gap_ms
        self._last: Dict[int, float] = {}

    async def wait(self, bid: int):
        now = time.monotonic() * 1000.0
        gap = self.min_gap_ms - (now - self._last.get(bid, 0.0))
        if gap > 0:
            await asyncio.sleep(gap / 1000.0)
        self._last[bid] = time.monotonic() * 1000.0
        return True


bq = BotQueue(min_gap_ms=20)

# ==============================================================================
# STATE MANAGEMENT + PERSISTENT AUTO-RECOVERY
# ==============================================================================
def load_json_safe(path: str, default: Any) -> Any:
    if os.path.exists(path):
        with suppress(Exception):
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if type(data) is type(default):
                    return data
    return default


def load_sudo() -> Set[int]:
    return set(load_json_safe(SUDO_FILE, [])) | set(OWNER_IDS)


class StateManager:
    def __init__(self):
        self.sudo: Set[int] = load_sudo()
        self.custom_walls: Dict[str, str] = load_json_safe(CUSTOM_WALLS_FILE, {})
        self.emoji_morph_mode: str = "stripe" # "stripe" (3-col aligned!), "auto", "mix", "off"
        self.nblock_chats: Dict[str, str] = load_json_safe(NBLOCK_STATE_FILE, {})
        self.chat_deleter_idx: Dict[int, int] = {}
        self.nc_configs: Dict[str, Dict[str, Any]] = load_json_safe(NC_STATE_FILE, {})
        self.desc_configs: Dict[str, Dict[str, Any]] = load_json_safe(DESC_STATE_FILE, {})
        self.known_chats: Set[int] = set(load_json_safe(CHATS_FILE, []))
        self.chat_bots: Dict[int, Set[int]] = {}
        self.active_nc_titles: Dict[int, Set[str]] = {}
        self.active_nc_payloads: Dict[int, Tuple[bytes, ...]] = {}
        self.active_nc_cursor: Dict[int, int] = {}

        self.tasks: Dict[str, Dict[int, Set[asyncio.Task]]] = {
            "nc": {},
            "desc": {},
            "pinspam": {},
            "fwd": {},
            "spam": {},
            "media": {},
            "pfp": {},
            "gpfp": {},
            "slide": {},
            "wspam": {},
        }
        # Exact jsr.py 100ms NC pipeline tick + fast defaults
        self.delays: Dict[str, float] = {
            "nc": 0.10,        # 100ms pipelined tick across 10 bots = 10/sec!
            "desc": 0.15,      # 150ms pipelined desc loop
            "pinspam": 0.25,   # 250ms pipelined send + pin
            "fwd": 0.15,
            "spam": 0.20,
            "rspm": 0.20,
            "slide": 0.20,
            "wspam": 0.20,
            "media": 0.70,
            "pfp": 1.00,
            "gpfp": 1.80,
        }
        self.targets: Dict[str, Dict[int, Any]] = {"reply": {}, "react": {}, "swipe": {}}
        self.media: Dict[str, Dict[int, List[Any]]] = {
            "pfp": {},
            "gpfp": {},
            "photo": {},
            "gif": {},
            "sticker": {},
            "video": {},
            "voice": {},
        }
        self.muted: Dict[int, Set[int]] = {}
        self.tracked_users: Dict[int, Set[int]] = {}
        self.start_time = time.time()
        self.failed_bots: List[str] = []
        self.bot_meta: Dict[int, Dict[str, Any]] = {}
        self._last_chat_save = 0.0
        self.dm_notice_cd: Dict[int, float] = {}
        self.perm_alert_cd: Dict[Tuple[int, int, str], float] = {}
        self.menu_media: Dict[str, Any] = load_json_safe(MENU_MEDIA_FILE, {})

    def save_sudo(self):
        with suppress(Exception):
            with open(SUDO_FILE, "w", encoding="utf-8") as f:
                json.dump(list(self.sudo | OWNER_IDS), f)

    def save_menu_media(self):
        with suppress(Exception):
            with open(MENU_MEDIA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.menu_media, f, ensure_ascii=False, indent=2)

    def clear_menu_media(self):
        old_path = self.menu_media.get("local_path")
        if old_path and os.path.exists(old_path):
            with suppress(Exception):
                os.remove(old_path)
        self.menu_media.clear()
        self.save_menu_media()

    def save_custom_walls(self):
        with suppress(Exception):
            with open(CUSTOM_WALLS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.custom_walls, f, ensure_ascii=False, indent=2)

    def add_custom_wall(self, wall_text: str) -> int:
        slot = 1
        while str(slot) in self.custom_walls:
            slot += 1
        self.custom_walls[str(slot)] = wall_text
        self.save_custom_walls()
        return slot

    def set_custom_wall(self, slot: int, wall_text: str):
        self.custom_walls[str(slot)] = wall_text
        self.save_custom_walls()

    def delete_custom_wall(self, slot: int) -> bool:
        removed = self.custom_walls.pop(str(slot), None)
        if removed is not None:
            self.save_custom_walls()
            return True
        return False

    def clear_custom_walls(self):
        self.custom_walls.clear()
        self.save_custom_walls()

    def sorted_wall_slots(self) -> List[Tuple[int, str]]:
        pairs = [(int(k), v) for k, v in self.custom_walls.items() if str(k).isdigit()]
        pairs.sort(key=lambda x: x[0])
        return pairs

    def set_nblock(self, cid: int, mode: Optional[str]):
        if mode is None:
            self.nblock_chats.pop(str(cid), None)
        else:
            self.nblock_chats[str(cid)] = mode
        with suppress(Exception):
            with open(NBLOCK_STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.nblock_chats, f, ensure_ascii=False, indent=2)

    def save_chats(self, force: bool = False):
        now = time.monotonic()
        if not force and (now - self._last_chat_save) < 15.0:
            return
        self._last_chat_save = now
        with suppress(Exception):
            with open(CHATS_FILE, "w", encoding="utf-8") as f:
                json.dump(list(self.known_chats), f)

    def mark_bot_in_chat(self, cid: int, bot_id: int):
        is_new = cid not in self.known_chats
        self.known_chats.add(cid)
        self.chat_bots.setdefault(cid, set()).add(bot_id)
        if is_new:
            self.save_chats()

    def save_nc_config(
        self,
        cid: int,
        base: str,
        mode: str,
        style_key: Optional[str] = None,
        tmpl_format: Optional[str] = None,
        is_ns: bool = False,
    ):
        self.nc_configs[str(cid)] = {
            "base": base,
            "mode": mode,
            "style_key": style_key,
            "tmpl_format": tmpl_format,
            "is_ns": is_ns,
        }
        with suppress(Exception):
            with open(NC_STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.nc_configs, f, ensure_ascii=False, indent=2)

    def remove_nc_config(self, cid: Optional[int] = None):
        if cid is not None:
            self.nc_configs.pop(str(cid), None)
        else:
            self.nc_configs.clear()
        with suppress(Exception):
            with open(NC_STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.nc_configs, f, ensure_ascii=False, indent=2)

    def save_desc_config(self, cid: int, base: str):
        self.desc_configs[str(cid)] = {"base": base}
        with suppress(Exception):
            with open(DESC_STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.desc_configs, f, ensure_ascii=False, indent=2)

    def remove_desc_config(self, cid: Optional[int] = None):
        if cid is not None:
            self.desc_configs.pop(str(cid), None)
        else:
            self.desc_configs.clear()
        with suppress(Exception):
            with open(DESC_STATE_FILE, "w", encoding="utf-8") as f:
                json.dump(self.desc_configs, f, ensure_ascii=False, indent=2)

    def track_user(self, cid: int, uid: Optional[int]):
        if not uid or uid <= 0:
            return
        users = self.tracked_users.setdefault(cid, set())
        if len(users) < MAX_TRACKED_USERS_PER_CHAT:
            users.add(uid)

    def add_task(self, cat: str, cid: int, task: asyncio.Task):
        self.tasks.setdefault(cat, {}).setdefault(cid, set()).add(task)
        task.add_done_callback(lambda t: self.tasks[cat].get(cid, set()).discard(t))

    def cancel(self, cat: str, cid: int):
        for task in self.tasks.get(cat, {}).pop(cid, set()):
            task.cancel()
        if cat == "nc":
            self.active_nc_titles.pop(cid, None)
            self.active_nc_payloads.pop(cid, None)
            self.active_nc_cursor.pop(cid, None)

    def stop_all(self, cid: Optional[int] = None, clear_persistence: bool = True):
        if cid is not None:
            for cat in self.tasks:
                self.cancel(cat, cid)
            for target_cat in self.targets:
                self.targets[target_cat].pop(cid, None)
            if clear_persistence:
                self.remove_nc_config(cid)
                self.remove_desc_config(cid)
            log_event("info", "STOP", f"All tasks halted for Chat: {cid}")
        else:
            for cat in self.tasks:
                for c in list(self.tasks[cat].keys()):
                    self.cancel(cat, c)
            for target_cat in self.targets:
                self.targets[target_cat].clear()
            if clear_persistence:
                self.remove_nc_config(None)
                self.remove_desc_config(None)
            log_event("warn", "STOP-ALL", "Emergency Halt: ALL tasks terminated.")


STATE = StateManager()
router = Router()
active_bots: List[Bot] = []


# ==============================================================================
# MIDDLEWARE & FILTERS
# ==============================================================================
class ClusterDedupMiddleware(BaseMiddleware):
    def __init__(self):
        self._seen: Dict[Tuple[int, int], float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if isinstance(event, Message):
            bot: Optional[Bot] = data.get("bot")
            cid = event.chat.id
            if bot:
                STATE.mark_bot_in_chat(cid, bot.id)
            if POLL_ALL_BOTS:
                key = (cid, event.message_id)
                now = time.monotonic()
                if key in self._seen:
                    return None
                self._seen[key] = now
                if len(self._seen) > MAX_DEDUP_CACHE:
                    cutoff = now - 60.0
                    self._seen = {k: v for k, v in self._seen.items() if v > cutoff}
        return await handler(event, data)


router.message.middleware(ClusterDedupMiddleware())


def is_sudo_uid(uid: Optional[int]) -> bool:
    return bool(uid and (uid in STATE.sudo or uid in OWNER_IDS))


class IsOwner(Filter):
    async def __call__(self, message: Message) -> bool:
        return bool(message.from_user and message.from_user.id in OWNER_IDS)


class IsSudo(Filter):
    async def __call__(self, message: Message) -> bool:
        return bool(message.from_user and is_sudo_uid(message.from_user.id))


DYNAMIC_NC_RE = re.compile(r"^!n(\d+)(?:\s+([\s\S]*))?$", re.IGNORECASE)


class IsDynamicNC(Filter):
    async def __call__(self, message: Message) -> Any:
        text = (message.text or "").strip()
        if not text:
            return False
        m = DYNAMIC_NC_RE.match(text)
        if not m:
            return False
        return {"nc_slot": int(m.group(1)), "nc_target": (m.group(2) or "").strip()}


def get_bots_for_chat(cid: int) -> List[Bot]:
    if not POLL_ALL_BOTS:
        return list(active_bots)
    known = STATE.chat_bots.get(cid, set())
    if not known:
        return list(active_bots)
    return [b for b in active_bots if b.id in known] + [b for b in active_bots if b.id not in known]


# ==============================================================================
# HELPERS: BOT PROFILE PHOTO & SMART PROMOTER
# ==============================================================================
async def download_photo_bytes(bot: Bot, message: Message) -> Optional[bytes]:
    rm = message.reply_to_message
    if not rm:
        return None
    file_id = rm.photo[-1].file_id if rm.photo else (rm.document.file_id if (rm.document and (rm.document.mime_type or "").startswith("image/")) else None)
    if not file_id:
        return None
    file_obj = await bot.get_file(file_id)
    bio = io.BytesIO()
    try:
        await bot.download_file(file_obj.file_path, destination=bio)
        return bio.getvalue()
    finally:
        bio.close()


async def set_bot_profile_photo_safe(bot: Bot, raw_bytes: bytes) -> Tuple[bool, str]:
    if InputProfilePhotoStatic is not None and hasattr(bot, "set_my_profile_photo"):
        try:
            await bot.set_my_profile_photo(photo=InputProfilePhotoStatic(photo=BufferedInputFile(raw_bytes, filename="pfp.jpg")))
            return True, "ok"
        except TelegramRetryAfter as e:
            fbe.mark_flooded(bot.id, e.retry_after)
            return False, f"FloodWait {e.retry_after}s"
        except Exception as e:
            if "unexpected keyword" not in str(e).lower() and "validation" not in str(e).lower():
                return False, str(e)

    url = f"https://api.telegram.org/bot{bot.token}/setMyProfilePhoto"
    form = aiohttp.FormData()
    form.add_field("photo", json.dumps({"type": "static", "photo": "attach://pfp_upload"}))
    form.add_field("pfp_upload", raw_bytes, filename="pfp.jpg", content_type="image/jpeg")
    try:
        session = get_raw_http_session()
        async with session.post(url, data=form, timeout=aiohttp.ClientTimeout(total=20)) as resp:
            data = await resp.json(content_type=None)
            if data.get("ok"):
                return True, "ok"
            if resp.status == 429:
                retry_after = data.get("parameters", {}).get("retry_after", 5)
                fbe.mark_flooded(bot.id, retry_after)
                return False, f"FloodWait {retry_after}s"
            return False, data.get("description", f"HTTP {resp.status}")
    except Exception as e:
        return False, str(e)


async def find_promoter_and_rights(chat_id: int) -> Tuple[Optional[Bot], Dict[str, bool]]:
    async def check_bot(b: Bot):
        try:
            member = await b.get_chat_member(chat_id, b.id)
            if member.status == ChatMemberStatus.ADMINISTRATOR and getattr(member, "can_promote_members", False):
                return b, member
        except Exception:
            pass
        return None

    results = await asyncio.gather(*(check_bot(b) for b in get_bots_for_chat(chat_id)), return_exceptions=True)
    chosen_bot, chosen_member = None, None
    for res in results:
        if isinstance(res, tuple) and res[0] is not None:
            chosen_bot, chosen_member = res
            break
    if not chosen_bot or not chosen_member:
        return None, {}

    is_forum = False
    with suppress(Exception):
        is_forum = bool(getattr(await chosen_bot.get_chat(chat_id), "is_forum", False))

    rights: Dict[str, bool] = {
        "can_manage_chat": bool(getattr(chosen_member, "can_manage_chat", False)),
        "can_delete_messages": bool(getattr(chosen_member, "can_delete_messages", False)),
        "can_manage_video_chats": bool(getattr(chosen_member, "can_manage_video_chats", False)),
        "can_restrict_members": bool(getattr(chosen_member, "can_restrict_members", False)),
        "can_promote_members": bool(getattr(chosen_member, "can_promote_members", False)),
        "can_change_info": bool(getattr(chosen_member, "can_change_info", False)),
        "can_invite_users": bool(getattr(chosen_member, "can_invite_users", False)),
        "can_pin_messages": bool(getattr(chosen_member, "can_pin_messages", False)),
    }
    if is_forum and getattr(chosen_member, "can_manage_topics", False):
        rights["can_manage_topics"] = True
    if not any(rights.values()):
        rights["can_manage_chat"] = True
    return chosen_bot, rights


async def promote_single_user(promoter: Bot, chat_id: int, user_id: int, rights: Dict[str, bool]) -> Tuple[str, str]:
    if user_id == promoter.id:
        return "skip", "self"
    for attempt in range(2):
        try:
            await promoter.promote_chat_member(chat_id=chat_id, user_id=user_id, **rights)
            return "ok", "promoted"
        except TelegramRetryAfter as e:
            await asyncio.sleep(min(float(e.retry_after) + 0.2, 5.0))
        except TelegramBadRequest as e:
            err = str(e)
            low = err.lower()
            if "user is an administrator" in low or "chat_owner" in low or "creator" in low:
                return "skip", "already_admin"
            if attempt == 0 and ("right_forbidden" in low or "not enough rights" in low or "forum" in low):
                minimal = {k: v for k, v in rights.items() if k in ("can_manage_chat", "can_change_info", "can_invite_users", "can_delete_messages") and v} or {"can_manage_chat": True}
                with suppress(Exception):
                    await promoter.promote_chat_member(chat_id=chat_id, user_id=user_id, **minimal)
                    return "ok", "promoted_minimal"
            return "fail", err
        except Exception as e:
            return "fail", str(e)
    return "fail", "retry_exhausted"


# ==============================================================================
# TEMPLATE READER & CUSTOM WALL TITLE / DESCRIPTION POOL BUILDERS
# ==============================================================================
def read_template() -> str:
    tmpl = "{base}"
    if not os.path.exists(TEMPLATE_FILE):
        with suppress(Exception):
            with open(TEMPLATE_FILE, "w", encoding="utf-8") as f:
                f.write(tmpl)
        return tmpl
    try:
        with open(TEMPLATE_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
        if not content:
            return tmpl
        try:
            data = json.loads(content)
            if isinstance(data, dict):
                return data.get("format", data.get("template", data.get("text", tmpl)))
            if isinstance(data, list) and data:
                return str(data[0])
        except Exception:
            pass
        return content
    except Exception:
        return tmpl


def _render_wall_variant(wall: str, base: str, idx: int) -> str:
    """
    Renders rotation `idx` of a custom wall with 3-Column Stripe / Auto-Emoji morphing.
    If the user saved a short pure 𒈙/𒐫 + emoji pattern (like 𒈙🤍𒈙🖤𒈙🩵), automatically tiles
    it cleanly to fill the full 128-char group title!
    """
    raw_wall = wall.strip()
    # Auto-tile short pure cuneiform+emoji walls so they always reach max 128-char height
    if is_pure_cuneiform_wall(raw_wall) and len(raw_wall) < 110:
        reps = (128 // max(1, len(raw_wall))) + 2
        raw_wall = raw_wall * reps

    morphed_wall, prefix_emo = morph_wall_emojis(raw_wall, step=idx, morph_mode=STATE.emoji_morph_mode)

    if ("{base}" in morphed_wall) or ("{target}" in morphed_wall):
        rendered = morphed_wall.replace("{base}", base).replace("{target}", base).strip()
        core = f"{prefix_emo} {rendered}"
    elif base:
        core = f"{prefix_emo} {base} {morphed_wall}" if morphed_wall else f"{prefix_emo} {base}"
    else:
        core = morphed_wall if morphed_wall else f"{prefix_emo} NC"

    return safe_truncate_title(core, 128)


def build_title_pool(base: str, mode: str, style_key: Optional[str] = None, tmpl_format: Optional[str] = None) -> Tuple[str, ...]:
    """
    Builds pre-computed unique 128-char title pool:
    - 'nh': Built-in 3-Column Striped Heart 𒈙 Wall NC (🤍🖤🩵 -> ❤️🖤🤍 -> 🩷💜🩵...)
    - 'nw': Built-in 3-Column Striped Energy/Dark 𒈙 Wall NC (💢💀🌀 -> ⚡️🔥❄️ -> 🔥💥🌊...)
    - 'custom' (!n1..N): User's !add saved wall with automatic 3-column Stripe / category emoji morph.
    - 'n': Rotates across all user-added walls (or 3-Column Striped 𒈙 walls if none added yet).
    """
    pool: List[str] = []
    seen: Set[str] = set()

    if mode in ("nh", "nw"):
        fam = "hearts" if mode == "nh" else "energy"
        triplets = STRIPE_TRIPLETS[fam] + (STRIPE_TRIPLETS["dark"] if mode == "nw" else [])
        for i, (e1, e2, e3) in enumerate(triplets):
            prefix = e1 if mode == "nh" else EMOJIS[i % len(EMOJIS)]
            head = f"{prefix} {base} " if base else ""
            wall = build_stripe_wall_block(e1, e2, e3, rows=24, wall_char=STRIPE_WALL_CHAR, use_newlines=False)
            t = safe_truncate_title(head + wall, 128)
            if t not in seen:
                seen.add(t)
                pool.append(t)
        return tuple(pool)

    if mode == "custom" and style_key and str(style_key) in STATE.custom_walls:
        wall = STATE.custom_walls[str(style_key)]
        for i in range(36):
            t = _render_wall_variant(wall, base, i)
            if t not in seen:
                seen.add(t)
                pool.append(t)
    elif mode == "template" and tmpl_format:
        for i in range(36):
            t = _render_wall_variant(tmpl_format, base, i)
            if t not in seen:
                seen.add(t)
                pool.append(t)
    else:
        saved_slots = STATE.sorted_wall_slots()
        if saved_slots:
            total_steps = max(30, len(saved_slots) * 6)
            for i in range(total_steps):
                _, wall = saved_slots[i % len(saved_slots)]
                t = _render_wall_variant(wall, base, i)
                if t not in seen:
                    seen.add(t)
                    pool.append(t)
        else:
            # Default 3-column 𒈙 striped walls (both 💢💀🌀 and 🤍🖤🩵 styles!)
            default_triplets = STRIPE_TRIPLETS["energy"] + STRIPE_TRIPLETS["hearts"]
            for i, (e1, e2, e3) in enumerate(default_triplets):
                head = f"{e1} {base} " if base else ""
                wall = build_stripe_wall_block(e1, e2, e3, rows=24, wall_char=STRIPE_WALL_CHAR, use_newlines=False)
                t = safe_truncate_title(head + wall, 128)
                if t not in seen:
                    seen.add(t)
                    pool.append(t)

    return tuple(pool)


def build_desc_pool(base: str) -> Tuple[str, ...]:
    saved_slots = STATE.sorted_wall_slots()
    pool: List[str] = []
    seen: Set[str] = set()
    for i in range(24):
        line = DESC_LINES[i % len(DESC_LINES)]
        if saved_slots:
            _, wall = saved_slots[i % len(saved_slots)]
            morphed_wall, emo = morph_wall_emojis(wall, step=i, morph_mode=STATE.emoji_morph_mode)
            desc = safe_truncate_title(f"{emo} {base} {line}\n{morphed_wall}", 255)
        else:
            emo = EMOJIS[i % len(EMOJIS)]
            desc = safe_truncate_title(f"{emo} {base} {line} {EMOJIS[(i + 7) % len(EMOJIS)]}", 255)
        if desc not in seen:
            seen.add(desc)
            pool.append(desc)
    return tuple(pool)


# ==============================================================================
# RAW AIOHTTP PERSISTENT KEEP-ALIVE HTTP ENGINE (UVLOOP-SAFE, ZERO PYDANTIC)
# ==============================================================================
JSON_HEADERS = {"Content-Type": "application/json"}
raw_http_session: Optional[aiohttp.ClientSession] = None


def get_raw_http_session() -> aiohttp.ClientSession:
    global raw_http_session
    if raw_http_session is None or raw_http_session.closed:
        connector = aiohttp.TCPConnector(
            limit=0,
            limit_per_host=0,
            use_dns_cache=True,
            ttl_dns_cache=600,
            keepalive_timeout=90,
            enable_cleanup_closed=True,
        )
        raw_http_session = aiohttp.ClientSession(
            connector=connector,
            timeout=aiohttp.ClientTimeout(total=10),
        )
    return raw_http_session


async def close_raw_http_session():
    global raw_http_session
    if raw_http_session is not None and not raw_http_session.closed:
        with suppress(Exception):
            await raw_http_session.close()
    raw_http_session = None


async def raw_tg_post(
    bot_id: int,
    chat_id: int,
    url: str,
    payload_bytes: bytes,
    kind: str,
    cat: Optional[str] = None,
    sem: Optional[asyncio.Semaphore] = None,
) -> Optional[Dict[str, Any]]:
    try:
        session = get_raw_http_session()
        async with session.post(url, data=payload_bytes, headers=JSON_HEADERS) as resp:
            if resp.status == 200:
                fbe.mark_success(kind)
                if kind == "send":
                    return await resp.json(content_type=None)
                await resp.read()
                return None

            data = await resp.json(content_type=None)
            if resp.status == 429:
                retry_after = float(data.get("parameters", {}).get("retry_after", 3))
                fbe.mark_flooded(bot_id, retry_after, chat_id=chat_id)
            elif resp.status == 403:
                fbe.mark_chat_denied(bot_id, chat_id, seconds=60.0)
            elif resp.status == 400:
                desc = str(data.get("description", "")).lower()
                if "not enough rights" in desc or "chat_admin_required" in desc or "chat not found" in desc or "have no rights" in desc:
                    fbe.mark_chat_denied(bot_id, chat_id, seconds=45.0)
            return None
    except asyncio.CancelledError:
        raise
    except Exception:
        return None
    finally:
        if cat is not None:
            fbe.mark_finished(bot_id, chat_id, cat)
        if sem is not None:
            sem.release()


# ==============================================================================
# ULTRA-FAST JSR 100MS NON-BLOCKING PIPELINED WORKERS (UPGRADED TO RAW AIOHTTP)
# ==============================================================================
def _register_active_nc_cache(chat_id: int, title_pool: Tuple[str, ...]) -> Tuple[bytes, ...]:
    payload_pool = tuple(
        json.dumps({"chat_id": chat_id, "title": t}, ensure_ascii=False).encode("utf-8")
        for t in title_pool
    )
    STATE.active_nc_titles[chat_id] = set(title_pool)
    STATE.active_nc_payloads[chat_id] = payload_pool
    STATE.active_nc_cursor[chat_id] = 0
    return payload_pool


async def _fire_opponent_counter_snap(chat_id: int):
    payloads = STATE.active_nc_payloads.get(chat_id)
    if not payloads or not fbe.can_counter_snap(chat_id):
        return
    chosen = fbe.pick_freshest_bots(get_bots_for_chat(chat_id), chat_id, "nc", count=fbe.snap_bots)
    if not chosen:
        return

    pool_len = len(payloads)
    cursor = STATE.active_nc_cursor.get(chat_id, 0)
    for b in chosen:
        payload = payloads[cursor % pool_len]
        cursor = (cursor + 1) % pool_len
        fbe.mark_started(b.id, chat_id, "nc")
        asyncio.create_task(
            raw_tg_post(b.id, chat_id, f"https://api.telegram.org/bot{b.token}/setChatTitle", payload, "nc", cat="nc")
        )
    STATE.active_nc_cursor[chat_id] = cursor
    fbe.counter_snaps[chat_id] = fbe.counter_snaps.get(chat_id, 0) + 1
    fbe.total_counter_snaps += 1


async def _delete_message_fast(chat_id: int, message_id: int, count_nblock: bool = False) -> bool:
    payload = json.dumps({"chat_id": chat_id, "message_id": message_id}).encode("utf-8")
    session = get_raw_http_session()
    bots = get_bots_for_chat(chat_id)
    if not bots:
        return False

    start = STATE.chat_deleter_idx.get(chat_id, 0) % len(bots)
    STATE.chat_deleter_idx[chat_id] = (start + 1) % len(bots)
    rotated = bots[start:] + bots[:start]

    for b in rotated:
        if fbe.is_chat_denied(b.id, chat_id) or fbe.is_flooded(b.id, chat_id):
            continue
        url = f"https://api.telegram.org/bot{b.token}/deleteMessage"
        try:
            async with session.post(url, data=payload, headers=JSON_HEADERS) as resp:
                if resp.status == 200:
                    await resp.read()
                    if count_nblock:
                        fbe.nblock_deleted[chat_id] = fbe.nblock_deleted.get(chat_id, 0) + 1
                        fbe.total_nblock_deleted += 1
                    return True
                data = await resp.json(content_type=None)
                if resp.status == 429:
                    fbe.mark_flooded(b.id, float(data.get("parameters", {}).get("retry_after", 3)), chat_id=chat_id)
                elif resp.status == 400 and "message to delete not found" in str(data.get("description", "")).lower():
                    return True
        except asyncio.CancelledError:
            raise
        except Exception:
            continue
    return False


async def nc_pipeline_worker(chat_id: int, title_pool: Tuple[str, ...]):
    """
    Exact jsr.py 100ms Non-Blocking Pipelined Dispatcher, upgraded with pre-encoded raw aiohttp bytes:
    Dispatches a new ready bot every tick (default 100ms) without waiting for HTTP RTT!
    """
    payload_pool = _register_active_nc_cache(chat_id, title_pool)
    pool_len = len(payload_pool)
    bot_idx = 0
    title_idx = 0

    while True:
        try:
            bots = get_bots_for_chat(chat_id)
            total = len(bots)
            if total == 0:
                await asyncio.sleep(0.5)
                continue

            selected_bot: Optional[Bot] = None
            for _ in range(total):
                cand = bots[bot_idx % total]
                bot_idx += 1
                if fbe.is_ready(cand.id, chat_id, "nc"):
                    selected_bot = cand
                    break

            if selected_bot is not None:
                payload = payload_pool[title_idx % pool_len]
                title_idx += 1
                fbe.mark_started(selected_bot.id, chat_id, "nc")
                url = f"https://api.telegram.org/bot{selected_bot.token}/setChatTitle"
                asyncio.create_task(raw_tg_post(selected_bot.id, chat_id, url, payload, "nc", cat="nc"))
                tick = STATE.delays["nc"] if STATE.delays["nc"] > 0 else (1.0 / max(1, total))
                await asyncio.sleep(tick)
            else:
                await asyncio.sleep(0.015)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.04)


async def _turbo_nc_bot_loop(bot: Bot, chat_id: int, payload_pool: Tuple[bytes, ...], shared_idx: List[int], stagger: float):
    if stagger > 0:
        await asyncio.sleep(stagger)
    bid = bot.id
    url = f"https://api.telegram.org/bot{bot.token}/setChatTitle"
    pool_len = len(payload_pool)
    sem_limit = fbe.turbo_concurrency
    sem = asyncio.Semaphore(sem_limit)

    while True:
        try:
            if fbe.is_chat_denied(bid, chat_id):
                await asyncio.sleep(3.0)
                continue
            rem = fbe.remaining_cooldown(bid, chat_id)
            if rem > 0:
                await asyncio.sleep(min(rem, 1.0))
                continue
            if sem_limit != fbe.turbo_concurrency:
                sem_limit = fbe.turbo_concurrency
                sem = asyncio.Semaphore(sem_limit)
            idx = shared_idx[0]
            shared_idx[0] = (idx + 1) % pool_len
            await sem.acquire()
            asyncio.create_task(raw_tg_post(bid, chat_id, url, payload_pool[idx], "nc", sem=sem))
            if STATE.delays["nc"] > 0:
                await asyncio.sleep(STATE.delays["nc"])
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.05)


async def desc_pipeline_worker(chat_id: int, desc_pool: Tuple[str, ...]):
    payload_pool = tuple(
        json.dumps({"chat_id": chat_id, "description": d}, ensure_ascii=False).encode("utf-8")
        for d in desc_pool
    )
    pool_len = len(payload_pool)
    bot_idx = 0
    step = 0

    while True:
        try:
            bots = get_bots_for_chat(chat_id)
            total = len(bots)
            if total == 0:
                await asyncio.sleep(0.5)
                continue
            selected_bot: Optional[Bot] = None
            for _ in range(total):
                cand = bots[bot_idx % total]
                bot_idx += 1
                if fbe.is_ready(cand.id, chat_id, "desc"):
                    selected_bot = cand
                    break
            if selected_bot is not None:
                payload = payload_pool[step % pool_len]
                step += 1
                fbe.mark_started(selected_bot.id, chat_id, "desc")
                url = f"https://api.telegram.org/bot{selected_bot.token}/setChatDescription"
                asyncio.create_task(raw_tg_post(selected_bot.id, chat_id, url, payload, "desc", cat="desc"))
                await asyncio.sleep(max(0.03, STATE.delays["desc"]))
            else:
                await asyncio.sleep(0.02)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.05)


async def _fire_single_pinspam(bot: Bot, chat_id: int, text: str, is_raid: bool, step: int):
    bid = bot.id
    try:
        emo = EMOJIS[step % len(EMOJIS)]
        raw_text = f"{text} {random.choice(RAID_TEXTS)} {emo}" if is_raid else f"{text} {emo}"
        send_payload = json.dumps(
            {"chat_id": chat_id, "text": f"<b>{html.escape(raw_text)}</b>", "parse_mode": "HTML"},
            ensure_ascii=False,
        ).encode("utf-8")
        res = await raw_tg_post(bid, chat_id, f"https://api.telegram.org/bot{bot.token}/sendMessage", send_payload, "send")
        if res and res.get("ok"):
            mid = res.get("result", {}).get("message_id")
            if mid:
                pin_payload = json.dumps({"chat_id": chat_id, "message_id": mid, "disable_notification": False}).encode("utf-8")
                await raw_tg_post(bid, chat_id, f"https://api.telegram.org/bot{bot.token}/pinChatMessage", pin_payload, "pin")
    finally:
        fbe.mark_finished(bid, chat_id, "pinspam")


async def pinspam_pipeline_worker(chat_id: int, text: str, is_raid: bool):
    bot_idx = 0
    step = 0
    while True:
        try:
            bots = get_bots_for_chat(chat_id)
            total = len(bots)
            if total == 0:
                await asyncio.sleep(0.5)
                continue
            selected_bot: Optional[Bot] = None
            for _ in range(total):
                cand = bots[bot_idx % total]
                bot_idx += 1
                if fbe.is_ready(cand.id, chat_id, "pinspam"):
                    selected_bot = cand
                    break
            if selected_bot is not None:
                cur = step
                step += 1
                fbe.mark_started(selected_bot.id, chat_id, "pinspam")
                asyncio.create_task(_fire_single_pinspam(selected_bot, chat_id, text, is_raid, cur))
                await asyncio.sleep(max(0.05, STATE.delays["pinspam"]))
            else:
                await asyncio.sleep(0.02)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.05)


async def _fire_single_fwd(bot: Bot, target_cid: int, from_cid: int, mid: int):
    bid = bot.id
    try:
        await bot.forward_message(chat_id=target_cid, from_chat_id=from_cid, message_id=mid)
    except TelegramRetryAfter as e:
        fbe.mark_flooded(bid, e.retry_after, chat_id=target_cid)
    except TelegramForbiddenError:
        fbe.mark_chat_denied(bid, target_cid, seconds=60.0)
    except Exception:
        pass
    finally:
        fbe.mark_finished(bid, target_cid, "fwd")


async def fwd_pipeline_worker(target_cid: int, from_cid: int, mid: int):
    bot_idx = 0
    while True:
        try:
            bots = get_bots_for_chat(target_cid)
            total = len(bots)
            if total == 0:
                await asyncio.sleep(0.5)
                continue
            selected_bot: Optional[Bot] = None
            for _ in range(total):
                cand = bots[bot_idx % total]
                bot_idx += 1
                if fbe.is_ready(cand.id, target_cid, "fwd"):
                    selected_bot = cand
                    break
            if selected_bot is not None:
                fbe.mark_started(selected_bot.id, target_cid, "fwd")
                asyncio.create_task(_fire_single_fwd(selected_bot, target_cid, from_cid, mid))
                await asyncio.sleep(max(0.03, STATE.delays["fwd"]))
            else:
                await asyncio.sleep(0.02)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.05)


async def wspam_pipeline_worker(chat_id: int, style: str = "mix", rows: int = 19, custom_wall: Optional[str] = None):
    """
    Exact Screenshot 3-Column Striped 𒈙 Wall Spam Pipeline:
    Blasts 19-row vertical striped 𒈙 walls (e.g., 𒈙💢𒈙💀𒈙🌀 & 𒈙🤍𒈙🖤𒈙🩵) across all 10 bots
    with zero blocking and automatic category-aware emoji morphing on every message!
    """
    bot_idx = 0
    step = 0

    # Pre-build payload pool for zero-CPU overhead in the hot loop
    if custom_wall:
        msg_texts = []
        for i in range(24):
            morphed, _ = morph_wall_emojis(custom_wall, step=i, morph_mode=STATE.emoji_morph_mode)
            msg_texts.append(morphed[:4000])
    else:
        s_low = style.lower()
        if s_low in ("heart", "hearts", "h"):
            triplets = STRIPE_TRIPLETS["hearts"]
        elif s_low in ("dark", "d"):
            triplets = STRIPE_TRIPLETS["dark"]
        elif s_low in ("energy", "e", "thunder", "fire"):
            triplets = STRIPE_TRIPLETS["energy"]
        elif s_low in STRIPE_TRIPLETS:
            triplets = STRIPE_TRIPLETS[s_low]
        elif EMOJI_TOKEN_RE.search(style):
            fam, _ = classify_emoji(EMOJI_TOKEN_RE.search(style).group(0))
            triplets = STRIPE_TRIPLETS.get(fam, STRIPE_TRIPLETS["energy"])
        else:
            # Default "mix": alternates screenshot styles (💢💀🌀, 🤍🖤🩵, ⚡️🔥❄️, ❤️🖤🤍, 😈💀👻...)
            triplets = []
            max_len = max(len(STRIPE_TRIPLETS["energy"]), len(STRIPE_TRIPLETS["hearts"]))
            for i in range(max_len):
                triplets.append(STRIPE_TRIPLETS["energy"][i % len(STRIPE_TRIPLETS["energy"])])
                triplets.append(STRIPE_TRIPLETS["hearts"][i % len(STRIPE_TRIPLETS["hearts"])])
        msg_texts = [
            build_stripe_wall_block(e1, e2, e3, rows=rows, wall_char=STRIPE_WALL_CHAR, use_newlines=True)
            for (e1, e2, e3) in triplets
        ]

    payload_pool = tuple(
        json.dumps({"chat_id": chat_id, "text": txt}, ensure_ascii=False).encode("utf-8")
        for txt in msg_texts
    )
    pool_len = len(payload_pool)

    while True:
        try:
            bots = get_bots_for_chat(chat_id)
            total = len(bots)
            if total == 0:
                await asyncio.sleep(0.5)
                continue
            selected_bot: Optional[Bot] = None
            for _ in range(total):
                cand = bots[bot_idx % total]
                bot_idx += 1
                if fbe.is_ready(cand.id, chat_id, "wspam"):
                    selected_bot = cand
                    break
            if selected_bot is not None:
                payload = payload_pool[step % pool_len]
                step += 1
                fbe.mark_started(selected_bot.id, chat_id, "wspam")
                url = f"https://api.telegram.org/bot{selected_bot.token}/sendMessage"
                asyncio.create_task(raw_tg_post(selected_bot.id, chat_id, url, payload, "spam", cat="wspam"))
                await asyncio.sleep(max(0.05, STATE.delays["wspam"]))
            else:
                await asyncio.sleep(0.02)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.05)


async def spam_worker(bot: Bot, chat_id: int, text: str, mode: str, tmpl_format: Any = None, initial_delay_ms: int = 0):
    if initial_delay_ms > 0:
        await asyncio.sleep(initial_delay_ms / 1000.0)
    bid = bot.id
    delay_key = "rspm" if mode in ("rs", "ns") else "spam"
    gap = "\n" * 100
    url = f"https://api.telegram.org/bot{bot.token}/sendMessage"
    while True:
        try:
            if fbe.is_chat_denied(bid, chat_id):
                await asyncio.sleep(3.0)
                continue
            await bq.wait(bid)
            if fbe.is_flooded(bid, chat_id):
                await asyncio.sleep(min(fbe.remaining_cooldown(bid, chat_id), 1.0))
                continue
            if mode == "template" and tmpl_format:
                chosen = random.choice(tmpl_format) if isinstance(tmpl_format, list) else str(tmpl_format)
                base_msg = chosen.replace("{base}", text)
            elif mode in ("rs", "ns"):
                base_msg = f"{text} {random.choice(RAID_TEXTS)}"
            else:
                base_msg = text
            payload = json.dumps(
                {"chat_id": chat_id, "text": f"<b>{html.escape(f'{base_msg}{gap}{base_msg}')}</b>", "parse_mode": "HTML"},
                ensure_ascii=False,
            ).encode("utf-8")
            await raw_tg_post(bid, chat_id, url, payload, "spam")
            if STATE.delays[delay_key] > 0:
                await asyncio.sleep(STATE.delays[delay_key])
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.3)


async def slide_worker(bot: Bot, chat_id: int, uid: int, name: str, text: Optional[str] = None, initial_delay_ms: int = 0):
    if initial_delay_ms > 0:
        await asyncio.sleep(initial_delay_ms / 1000.0)
    bid = bot.id
    gap = "\n" * 100
    mention = f'<a href="tg://user?id={uid}">{html.escape(name or "User")}</a>'
    url = f"https://api.telegram.org/bot{bot.token}/sendMessage"
    while True:
        try:
            if fbe.is_chat_denied(bid, chat_id):
                await asyncio.sleep(3.0)
                continue
            if fbe.is_flooded(bid, chat_id):
                await asyncio.sleep(min(fbe.remaining_cooldown(bid, chat_id), 1.0))
                continue
            body = html.escape(text if text else random.choice(RAID_TEXTS))
            base_msg = f"{mention} {body} {random.choice(EMOJIS)}"
            payload = json.dumps(
                {"chat_id": chat_id, "text": f"{base_msg}{gap}{base_msg}", "parse_mode": "HTML"},
                ensure_ascii=False,
            ).encode("utf-8")
            await raw_tg_post(bid, chat_id, url, payload, "slide")
            if STATE.delays["slide"] > 0:
                await asyncio.sleep(STATE.delays["slide"])
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.3)


async def pfp_worker(bot: Bot, chat_id: int, is_global: bool = False, initial_delay_ms: int = 0):
    if initial_delay_ms > 0:
        await asyncio.sleep(initial_delay_ms / 1000.0)
    bid = bot.id
    idx = 0
    m_cat = "gpfp" if is_global else "pfp"
    d_cat = "gpfp" if is_global else "pfp"
    while True:
        try:
            if not is_global and fbe.is_chat_denied(bid, chat_id):
                await asyncio.sleep(3.0)
                continue
            if fbe.is_flooded(bid, None if is_global else chat_id):
                await asyncio.sleep(min(fbe.remaining_cooldown(bid, None if is_global else chat_id), 1.5))
                continue
            items = STATE.media[m_cat].get(chat_id, [])
            if not items:
                await asyncio.sleep(1.5)
                continue
            raw_bytes: bytes = items[idx % len(items)]
            if is_global:
                await set_bot_profile_photo_safe(bot, raw_bytes)
            else:
                await bot.set_chat_photo(chat_id, photo=BufferedInputFile(raw_bytes, filename="pfp.jpg"))
            await asyncio.sleep(STATE.delays[d_cat])
            idx += 1
        except TelegramRetryAfter as e:
            fbe.mark_flooded(bid, e.retry_after, chat_id=None if is_global else chat_id)
            await asyncio.sleep(0.3)
        except TelegramForbiddenError:
            if not is_global:
                fbe.mark_chat_denied(bid, chat_id, seconds=60.0)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.8)


async def media_worker(bot: Bot, chat_id: int, mtype: str, initial_delay_ms: int = 0):
    if initial_delay_ms > 0:
        await asyncio.sleep(initial_delay_ms / 1000.0)
    bid = bot.id
    idx = 0
    while True:
        try:
            if fbe.is_chat_denied(bid, chat_id):
                await asyncio.sleep(3.0)
                continue
            if fbe.is_flooded(bid, chat_id):
                await asyncio.sleep(min(fbe.remaining_cooldown(bid, chat_id), 1.0))
                continue
            items = STATE.media[mtype].get(chat_id, [])
            if not items:
                await asyncio.sleep(1.5)
                continue
            fid = items[idx % len(items)]
            if mtype == "sticker":
                await bot.send_sticker(chat_id, fid)
            elif mtype == "gif":
                await bot.send_animation(chat_id, fid)
            elif mtype == "photo":
                await bot.send_photo(chat_id, fid)
            elif mtype == "voice":
                await bot.send_voice(chat_id, fid)
            await asyncio.sleep(STATE.delays["media"])
            idx += 1
        except TelegramRetryAfter as e:
            fbe.mark_flooded(bid, e.retry_after, chat_id=chat_id)
            await asyncio.sleep(0.2)
        except TelegramForbiddenError:
            fbe.mark_chat_denied(bid, chat_id, seconds=60.0)
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(0.4)


def spawn(cid: int, cat: str, func, *args):
    STATE.cancel(cat, cid)
    fbe.clear_chat_denied(cid)
    bots = get_bots_for_chat(cid)

    if cat == "nc":
        base, mode = args[0], args[1]
        style_key = args[2] if len(args) > 2 else None
        tmpl_format = args[3] if len(args) > 3 else None
        title_pool = build_title_pool(base, mode, style_key, tmpl_format)
        if fbe.turbo_mode:
            payload_pool = _register_active_nc_cache(cid, title_pool)
            shared_idx = [0]
            for idx, b in enumerate(bots):
                STATE.add_task("nc", cid, asyncio.create_task(_turbo_nc_bot_loop(b, cid, payload_pool, shared_idx, idx * 0.012)))
            log_event("info", "TURBO-NC", f"TURBO x{fbe.turbo_concurrency} NC on {cid} ({len(bots)} bots)")
        else:
            STATE.add_task("nc", cid, asyncio.create_task(nc_pipeline_worker(cid, title_pool)))
            log_event("info", "JSR-NC", f"100ms JSR Pipeline NC on {cid} ({len(bots)} bots | {int(STATE.delays['nc']*1000)}ms tick)")
        return

    if cat == "desc":
        STATE.add_task("desc", cid, asyncio.create_task(desc_pipeline_worker(cid, build_desc_pool(args[0]))))
        log_event("info", "JSR-DESC", f"Pipelined Desc Loop on {cid}")
        return

    if cat == "pinspam":
        STATE.add_task("pinspam", cid, asyncio.create_task(pinspam_pipeline_worker(cid, args[0], args[1])))
        log_event("info", "JSR-PIN", f"Pipelined PinSpam on {cid} (raid={args[1]})")
        return

    if cat == "fwd":
        STATE.add_task("fwd", cid, asyncio.create_task(fwd_pipeline_worker(cid, args[0], args[1])))
        log_event("info", "JSR-FWD", f"Pipelined Forward Spam on {cid}")
        return

    if cat == "wspam":
        STATE.add_task("wspam", cid, asyncio.create_task(wspam_pipeline_worker(cid, *args)))
        log_event("info", "STRIPE-WALL", f"3-Col Striped 𒈙 Wall Spam on {cid} (style={args[0]})")
        return

    for idx, b in enumerate(bots):
        STATE.add_task(cat, cid, asyncio.create_task(func(b, cid, *args, initial_delay_ms=idx * 80)))


def restore_persistent_loops():
    restored_nc = 0
    for cid_str, cfg in list(STATE.nc_configs.items()):
        with suppress(Exception):
            cid = int(cid_str)
            if not STATE.tasks["nc"].get(cid):
                spawn(cid, "nc", None, cfg.get("base", "NC"), cfg.get("mode", "n"), cfg.get("style_key"), cfg.get("tmpl_format"))
                restored_nc += 1
            if cfg.get("is_ns") and not STATE.tasks["spam"].get(cid):
                spawn(cid, "spam", spam_worker, cfg.get("base", "NC"), "ns")
    restored_desc = 0
    for cid_str, cfg in list(STATE.desc_configs.items()):
        with suppress(Exception):
            cid = int(cid_str)
            if not STATE.tasks["desc"].get(cid):
                spawn(cid, "desc", None, cfg.get("base", "DESC"))
                restored_desc += 1
    if restored_nc or restored_desc:
        log_event("info", "AUTO-RESUME", f"Restored {restored_nc} NC + {restored_desc} Desc Loop GC(s).")


async def watchdog_worker():
    while True:
        try:
            await asyncio.sleep(10)
            for cid_str, cfg in list(STATE.nc_configs.items()):
                cid = int(cid_str)
                active_nc = STATE.tasks["nc"].get(cid, set())
                if not active_nc or all(t.done() for t in active_nc):
                    spawn(cid, "nc", None, cfg.get("base", "NC"), cfg.get("mode", "n"), cfg.get("style_key"), cfg.get("tmpl_format"))
                if cfg.get("is_ns"):
                    active_sp = STATE.tasks["spam"].get(cid, set())
                    if not active_sp or all(t.done() for t in active_sp):
                        spawn(cid, "spam", spam_worker, cfg.get("base", "NC"), "ns")
            for cid_str, cfg in list(STATE.desc_configs.items()):
                cid = int(cid_str)
                active_desc = STATE.tasks["desc"].get(cid, set())
                if not active_desc or all(t.done() for t in active_desc):
                    spawn(cid, "desc", None, cfg.get("base", "DESC"))
        except asyncio.CancelledError:
            break
        except Exception:
            await asyncio.sleep(5)


# ==============================================================================
# MATHEMATICAL ITALIC MENU + PHOTO/VIDEO/GIF BANNER + NON-SUDO DM OWNER GUARD
# ==============================================================================
_ITALIC_MAP = str.maketrans({
    'A': '𝐴', 'B': '𝐵', 'C': '𝐶', 'D': '𝐷', 'E': '𝐸', 'F': '𝐹', 'G': '𝐺', 'H': '𝐻', 'I': '𝐼',
    'J': '𝐽', 'K': '𝐾', 'L': '𝐿', 'M': '𝑀', 'N': '𝑁', 'O': '𝑂', 'P': '𝑃', 'Q': '𝑄', 'R': '𝑅',
    'S': '𝑆', 'T': '𝑇', 'U': '𝑈', 'V': '𝑉', 'W': '𝑊', 'X': '𝑋', 'Y': '𝑌', 'Z': '𝑍',
    'a': '𝑎', 'b': '𝑏', 'c': '𝑐', 'd': '𝑑', 'e': '𝑒', 'f': '𝑓', 'g': '𝑔', 'h': 'ℎ', 'i': '𝑖',
    'j': '𝑗', 'k': '𝑘', 'l': '𝑙', 'm': '𝑚', 'n': '𝑛', 'o': '𝑜', 'p': '𝑝', 'q': '𝑞', 'r': '𝑟',
    's': '𝑠', 't': '𝑡', 'u': '𝑢', 'v': '𝑣', 'w': '𝑤', 'x': '𝑥', 'y': '𝑦', 'z': '𝑧',
})


def mf(text: str) -> str:
    """Applies the exact Mathematical Italic Unicode font to Latin letters."""
    return text.translate(_ITALIC_MAP)


def utf16_len(text: str) -> int:
    """Returns exact Telegram UTF-16 code unit length (used for 1024-unit caption safety)."""
    return len(text.encode("utf-16-le")) // 2


def get_owner_handle() -> Tuple[str, str]:
    clean = OWNER_USERNAME.strip().lstrip("@")
    if not clean:
        clean = "miserablechild"
    return f"@{clean}", f"https://t.me/{clean}"


def build_owner_contact_payload() -> Tuple[str, InlineKeyboardMarkup]:
    handle, url = get_owner_handle()
    text = (
        f"<b>✦ {html.escape(mf(BOT_BRAND))} 🤍</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<b>🔒 {mf('Access Denied')}</b>\n"
        f"▸ {mf('You are not authorized to use this cluster.')}\n"
        f"▸ <b>{mf('Contact Owner')}:</b> {html.escape(handle)}"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"Owner {handle} 🤍", url=url)],
        ]
    )
    return text, kb


# 6 clean, airy pages with generous spacing — every page stays well under Telegram's 1024 UTF-16 caption limit
MENU_PAGES: List[Tuple[str, List[str]]] = [
    (
        "🔥 Attacks & NC",
        [
            "!n <target>  –  Rename Chain (All Walls)",
            "!nh <target>  –  3-Col Heart 𒈙 NC",
            "!nw <target>  –  3-Col Energy/Dark 𒈙 NC",
            "!n1..N <target>  –  Custom Slot NC",
            "!tn <target>  –  Template Rename Chain",
            "!ns <target>  –  Spam + Rename Chain",
            "!desc <target>  –  Desc Loop (!ddesc)",
            "!dn | !dns  –  Stop NC Engine",
        ],
    ),
    (
        "💥 Wall & Text Spam",
        [
            "!ws [heart/dark/mix]  –  19-Row Wall Spam",
            "!dws  –  Stop 3-Col Wall Spam",
            "!ps | !prs <text>  –  Pin / Raid Pin (!dps)",
            "!s | !rs <text>  –  Infinite / Raid (!ds)",
            "!ts <target>  –  Template Spam (!c Copy)",
            "!tsl | !sls  –  Target Slides (!dtsl)",
            "!fwd  –  Forward Spam Reply (!dfwd)",
        ],
    ),
    (
        "🎭 Media & Interceptors",
        [
            "!stk | !gif | !pic | !vc  –  Media Loop",
            "!dstk  –  Stop Media Spam",
            "!p | !gp  –  PFP Rotation (!sv | !gsv)",
            "!dp | !rm | !rmall  –  Stop / Clear PFP",
            "!rnorv  –  Auto-Insult Target (!drnorv)",
            "!rct <emoji>  –  Auto-React (!drct)",
            "!swp <text>  –  Auto-Swipe Chat (!dswp)",
            "!d  –  Stop All Interceptors",
        ],
    ),
    (
        "🧱 Custom Walls",
        [
            "!add <wall>  –  Auto-Create !n1, !n2...",
            "!addall  –  Bulk-Add Multi-Line Walls",
            "!listnc | !walls  –  View Saved Slots",
            "!editnc <num> <wall>  –  Edit Saved Wall",
            "!delnc <num> | !clearnc  –  Delete / Wipe",
            "!emojimode stripe  –  3-Col Stripes",
            "!emojimode auto | mix | off  –  Morph",
            "!ncfile | !importnc  –  Export / Restore",
        ],
    ),
    (
        "⚡ Speed & Shield",
        [
            "!dlyn <ms>  –  NC Tick (Default 100ms)",
            "!gap <ms>  –  Per-Bot Gap (950ms)",
            "!fb on/off  –  Toggle Pacing / Status",
            "!turbo on/off/1-10  –  Raw Burst Mode",
            "!dlyw | !dlyd | !dlyps  –  Loop Delays",
            "!dlyf | !dlys | !dlyp  –  Spam Delays",
            "!nblock | !nblock all  –  Del NC (!dnblock)",
            "!dom on/off | !snap  –  Counter-Snap",
        ],
    ),
    (
        "👑 Admin & Ops",
        [
            "!setmenu  –  Silent Video/GIF/Pic Banner",
            "!delmenu  –  Reset Menu To Text Only",
            "!link | !link bots  –  Admin Group Links",
            "!prom | !promoteall | !prombots  –  Admin",
            "!sudo | !dsudo | !sudolist  –  Access",
            "!m | !um | !mlist  –  Permanent Mute",
            "!botpfp | !bc | !fbc  –  PFP & Broadcast",
            "!stat | !ping | !logs | !bots | !stopall",
        ],
    ),
]


def build_menu_page(page_idx: int) -> Tuple[str, InlineKeyboardMarkup]:
    total = len(MENU_PAGES)
    idx = page_idx % total
    header, items = MENU_PAGES[idx]

    lines = [
        f"<b>✦ {html.escape(mf(BOT_BRAND))} 🤍</b>   <i>({idx + 1}/{total})</i>",
        "",
        f"<b>{html.escape(mf(header))}</b>",
        "",
    ]
    for item in items:
        lines.append(f"▸ <b>{html.escape(mf(item))}</b>")
        lines.append("")

    # Trim trailing blank line
    if lines and lines[-1] == "":
        lines.pop()

    text = "\n".join(lines)

    if idx == 0:
        kb_rows = [[
            InlineKeyboardButton(text="Next 🤍", callback_data=f"m9:p:{idx + 1}"),
            InlineKeyboardButton(text="Close 🩶", callback_data="m9:close"),
        ]]
    elif idx == total - 1:
        kb_rows = [[
            InlineKeyboardButton(text="Prev 🤍", callback_data=f"m9:p:{idx - 1}"),
            InlineKeyboardButton(text="Close 🩶", callback_data="m9:close"),
        ]]
    else:
        kb_rows = [
            [
                InlineKeyboardButton(text="Prev 🤍", callback_data=f"m9:p:{idx - 1}"),
                InlineKeyboardButton(text="Next 🤍", callback_data=f"m9:p:{idx + 1}"),
            ],
            [
                InlineKeyboardButton(text="Close 🩶", callback_data="m9:close"),
            ],
        ]
    return text, InlineKeyboardMarkup(inline_keyboard=kb_rows)


async def _strip_video_audio_to_silent_mp4(in_path: str, out_path: str) -> bool:
    """
    Strips audio track using ffmpeg so Telegram renders the video as a pure silent looping GIF
    (ZERO timer badge, ZERO audio/mute icon!). Falls back gracefully if ffmpeg is missing.
    """
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin or not os.path.exists(in_path):
        return False

    # Pass 1: ultra-fast lossless stream copy with audio stripped (-an)
    cmds = [
        [ffmpeg_bin, "-y", "-i", in_path, "-an", "-c:v", "copy", "-movflags", "+faststart", out_path],
        [ffmpeg_bin, "-y", "-i", in_path, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out_path],
    ]
    for cmd in cmds:
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL,
            )
            await asyncio.wait_for(proc.wait(), timeout=25.0)
            if proc.returncode == 0 and os.path.exists(out_path) and os.path.getsize(out_path) > 0:
                return True
        except Exception:
            continue
    return False


def _resolve_active_menu_media() -> Tuple[Optional[str], Optional[Any], Optional[str]]:
    """
    Returns (media_type, primary_source, fallback_local_path).
    Videos are always served as 'animation' so Telegram plays them silently without timer or audio!
    """
    saved = STATE.menu_media
    if saved and saved.get("type"):
        mtype = "animation" if saved["type"] in ("video", "animation") else "photo"
        local_path = saved.get("local_path")
        fid = saved.get("file_id")
        # If local file exists and no animation file_id cached yet, upload local file to get animation file_id
        if fid:
            return mtype, fid, local_path
        if local_path and os.path.exists(local_path):
            return mtype, FSInputFile(local_path, filename="banner.mp4" if mtype == "animation" else "banner.jpg"), local_path

    cfg_type = (MENU_MEDIA_TYPE or "").strip().lower()
    cfg_src = (MENU_MEDIA_SOURCE or "").strip()
    if cfg_type in ("photo", "video", "animation") and cfg_src:
        norm_type = "animation" if cfg_type in ("video", "animation") else "photo"
        if os.path.exists(cfg_src):
            return norm_type, FSInputFile(cfg_src), cfg_src
        return norm_type, cfg_src, None

    return None, None, None


async def send_menu_message(message: Message, page_idx: int = 0):
    text, kb = build_menu_page(page_idx)
    mtype, src, fallback_path = _resolve_active_menu_media()

    if mtype and src:
        async def _send_with(media_obj: Any):
            if mtype == "photo":
                return await message.reply_photo(photo=media_obj, caption=text, parse_mode=ParseMode.HTML, reply_markup=kb)
            # Always send video/GIF as animation -> silent auto-loop, no audio icon, no timer!
            return await message.reply_animation(animation=media_obj, caption=text, parse_mode=ParseMode.HTML, reply_markup=kb)

        def _cache_returned_id(sent_msg: Message):
            if mtype == "photo" and sent_msg.photo:
                STATE.menu_media["file_id"] = sent_msg.photo[-1].file_id
                STATE.menu_media["type"] = "photo"
                STATE.save_menu_media()
            elif mtype == "animation" and sent_msg.animation:
                STATE.menu_media["file_id"] = sent_msg.animation.file_id
                STATE.menu_media["type"] = "animation"
                STATE.save_menu_media()

        try:
            sent = await _send_with(src)
            if not STATE.menu_media.get("file_id"):
                _cache_returned_id(sent)
            return
        except Exception:
            if fallback_path and os.path.exists(fallback_path):
                try:
                    sent = await _send_with(FSInputFile(fallback_path, filename="banner.mp4" if mtype == "animation" else "banner.jpg"))
                    _cache_returned_id(sent)
                    return
                except Exception:
                    pass

    await message.reply(text, parse_mode=ParseMode.HTML, reply_markup=kb)


def build_stat_card(chat_id: int) -> Tuple[str, InlineKeyboardMarkup]:
    uptime = int(time.time() - STATE.start_time)
    hrs, rem = divmod(uptime, 3600)
    mins, secs = divmod(rem, 60)
    nb_state = STATE.nblock_chats.get(str(chat_id), "OFF").upper()
    active_gcs = len({c for m in STATE.tasks.values() for c, s in m.items() if s})
    sys_str = "2GB RAM | 200% CPU"
    if _PROC is not None:
        with suppress(Exception):
            sys_str = f"{_PROC.memory_info().rss / (1024*1024):.0f}MB RAM | {_PROC.cpu_percent(interval=None):.0f}% CPU"
    media_lbl = (STATE.menu_media.get("type") or MENU_MEDIA_TYPE or "TEXT").upper()

    text = (
        f"<b>✦ {html.escape(mf(BOT_BRAND))} • {mf('Cluster Telemetry')} 🤍</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"▸ <b>{mf('Nodes Online')}:</b> <code>{len(active_bots)}/{len(TOKENS)}</code>\n"
        f"▸ <b>{mf('Engine')}:</b> <code>{html.escape(fbe.mode_label())}</code>\n"
        f"▸ <b>{mf('Live Speed')}:</b> <code>NC {fbe.rate('nc'):.1f}/s │ Desc {fbe.rate('desc'):.1f}/s │ Pin {fbe.rate('pin'):.1f}/s</code>\n"
        f"▸ <b>{mf('Walls & Morph')}:</b> <code>{len(STATE.custom_walls)} saved</code> │ <code>{STATE.emoji_morph_mode.upper()}</code>\n"
        f"▸ <b>{mf('Shield')}:</b> <code>NBlock {nb_state}</code> │ <code>Snap {'x'+str(fbe.snap_bots) if fbe.dom_mode else 'OFF'}</code>\n"
        f"▸ <b>{mf('Menu Banner')}:</b> <code>{media_lbl}</code> │ <b>{mf('Active GCs')}:</b> <code>{active_gcs}</code>\n"
        f"▸ <b>{mf('System')}:</b> <code>{html.escape(sys_str)}</code>\n"
        f"▸ <b>{mf('Uptime')}:</b> <code>{hrs}h {mins}m {secs}s</code>"
    )
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[
            InlineKeyboardButton(text="Refresh 🤍", callback_data="m9:stat"),
            InlineKeyboardButton(text="Close 🩶", callback_data="m9:close"),
        ]]
    )
    return text, kb


@router.message(Command("setmenu", "menumedia", "setbanner", prefix="!"), IsSudo())
async def cmd_set_menu_media(message: Message, command: CommandObject):
    """Sets a Photo, Silent Video (auto-stripped audio/timer -> GIF), or GIF as the !menu banner."""
    rm = message.reply_to_message
    arg = (command.args or "").strip()

    if rm:
        mtype, file_id, is_video_src, ext = None, None, False, "bin"
        if rm.photo:
            mtype, file_id, ext = "photo", rm.photo[-1].file_id, "jpg"
        elif rm.animation:
            mtype, file_id, ext = "animation", rm.animation.file_id, "mp4"
        elif rm.video:
            mtype, file_id, is_video_src, ext = "animation", rm.video.file_id, True, "mp4"
        elif rm.document:
            mime = (rm.document.mime_type or "").lower()
            if mime.startswith("image/"):
                mtype, file_id, ext = "photo", rm.document.file_id, "jpg"
            elif mime.startswith("video/"):
                mtype, file_id, is_video_src, ext = "animation", rm.document.file_id, True, "mp4"

        if not mtype or not file_id:
            return await message.reply(
                f"<b>✦ {mf('Invalid Media')}</b>\n▸ {mf('Reply to a Photo, Video, or GIF with')} <code>!setmenu</code>.",
                parse_mode=ParseMode.HTML,
            )

        status_msg = await message.reply(f"<b>⏳ {mf('Processing menu banner...')}</b>", parse_mode=ParseMode.HTML)
        local_path = f"v9_menu_banner.{ext}"
        raw_path = f"v9_menu_raw.{ext}"
        saved_local = None
        stripped_audio = False

        with suppress(Exception):
            f_obj = await message.bot.get_file(file_id)
            if not f_obj.file_size or f_obj.file_size <= 18 * 1024 * 1024:
                if is_video_src:
                    await message.bot.download_file(f_obj.file_path, destination=raw_path)
                    stripped_audio = await _strip_video_audio_to_silent_mp4(raw_path, local_path)
                    if stripped_audio:
                        saved_local = local_path
                        with suppress(Exception):
                            os.remove(raw_path)
                    else:
                        if os.path.exists(raw_path):
                            os.replace(raw_path, local_path)
                            saved_local = local_path
                else:
                    await message.bot.download_file(f_obj.file_path, destination=local_path)
                    saved_local = local_path

        # For videos, clear file_id so Telegram converts our silent MP4 upload into a true no-timer GIF animation!
        cached_fid = None if (is_video_src and saved_local) else file_id

        STATE.menu_media = {
            "type": mtype,
            "file_id": cached_fid,
            "local_path": saved_local,
            "bot_id": message.bot.id,
        }
        STATE.save_menu_media()

        if mtype == "photo":
            mode_note = "PHOTO"
        elif stripped_audio or (not is_video_src):
            mode_note = "SILENT GIF (No Timer / No Audio)"
        else:
            mode_note = "ANIMATION (Tip: install ffmpeg on VPS to auto-strip video sound)"

        return await status_msg.edit_text(
            f"<b>✦ {mf('Menu Banner Updated')} 🤍</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"▸ <b>{mf('Mode')}:</b> <code>{mode_note}</code>\n"
            f"▸ {mf('Send')} <code>!menu</code> {mf('to preview or')} <code>!delmenu</code> {mf('to remove.')}",
            parse_mode=ParseMode.HTML,
        )

    if arg.startswith("http://") or arg.startswith("https://"):
        low = arg.lower().split("?", 1)[0]
        mtype = "animation" if low.endswith((".mp4", ".mov", ".webm", ".gif")) else "photo"
        STATE.menu_media = {"type": mtype, "file_id": arg, "local_path": None}
        STATE.save_menu_media()
        return await message.reply(
            f"<b>✦ {mf('Menu Banner URL Saved')} 🤍</b>\n▸ <b>{mf('Type')}:</b> <code>{mtype.upper()}</code>\n▸ {mf('Run')} <code>!menu</code> {mf('to preview.')}",
            parse_mode=ParseMode.HTML,
        )

    await message.reply(
        f"<b>✦ {mf('Set Menu Media')}</b>\n"
        f"▸ {mf('Reply to any Photo, Video, or GIF with')} <code>!setmenu</code>\n"
        f"▸ {mf('Videos auto-convert to silent looping GIF (no timer/audio).')}\n"
        f"▸ {mf('Remove current banner with')} <code>!delmenu</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("delmenu", "clearmenu", "rmmenu", prefix="!"), IsSudo())
async def cmd_del_menu_media(message: Message):
    STATE.clear_menu_media()
    await message.reply(
        f"<b>✦ {mf('Menu Banner Cleared')} 🩶</b>\n▸ <code>!menu</code> {mf('will now display as clean text.')}",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("start", prefix="/"), IsSudo())
async def cmd_start_sudo(message: Message):
    await send_menu_message(message, 0)


@router.message(Command("menu", "help", prefix="!"), IsSudo())
async def cmd_menu(message: Message, command: CommandObject):
    arg = (command.args or "").strip().lower()
    page_idx = 0
    if arg.isdigit():
        page_idx = max(0, min(len(MENU_PAGES) - 1, int(arg) - 1))
    elif arg in ("spam", "wallspam", "ws"):
        page_idx = 1
    elif arg in ("media", "pfp", "intercept"):
        page_idx = 2
    elif arg in ("walls", "wall", "morph"):
        page_idx = 3
    elif arg in ("speed", "shield", "fb"):
        page_idx = 4
    elif arg in ("admin", "ops", "cluster"):
        page_idx = 5
    await send_menu_message(message, page_idx)


@router.callback_query(F.data.startswith("m9:"))
async def cb_m9_menu(query: CallbackQuery):
    if not query.from_user or not is_sudo_uid(query.from_user.id):
        handle, _ = get_owner_handle()
        return await query.answer(f"Access Denied. Contact {handle}", show_alert=True)
    if not query.message:
        return await query.answer()

    parts = query.data.split(":")
    action = parts[1] if len(parts) >= 2 else "p"

    if action == "close":
        with suppress(Exception):
            await query.message.delete()
        return await query.answer("Closed")

    if action == "stat":
        text, kb = build_stat_card(query.message.chat.id)
        await query.answer("Refreshed 🤍")
        with suppress(TelegramBadRequest):
            await query.message.edit_text(text, parse_mode=ParseMode.HTML, reply_markup=kb)
        return

    page_idx = int(parts[2]) if (len(parts) >= 3 and parts[2].isdigit()) else 0
    text, kb = build_menu_page(page_idx)
    await query.answer()

    has_media = bool(query.message.photo or query.message.video or query.message.animation)
    with suppress(TelegramBadRequest):
        if has_media:
            await query.message.edit_caption(caption=text, parse_mode=ParseMode.HTML, reply_markup=kb)
        else:
            await query.message.edit_text(text, parse_mode=ParseMode.HTML, reply_markup=kb)


# ==============================================================================
# CUSTOM WALL COMMANDS (!add, !addall, !editnc, !delnc, !clearnc, !ncfile, !importnc)
# ==============================================================================
@router.message(Command("add", "addnc", "addwall", prefix="!"), IsSudo())
async def cmd_add_nc_wall(message: Message, command: CommandObject):
    wall_text = command.args or (message.reply_to_message.text or message.reply_to_message.caption if message.reply_to_message else None)
    if not wall_text or not wall_text.strip():
        return await message.reply(
            "⚠️ Usage: <code>!add &lt;wall&gt;</code> or reply to a wall message with <code>!add</code>.\n"
            "💡 <i>Auto-creates <code>!n1</code>, <code>!n2</code>, <code>!n3</code>... | Bulk add: <code>!addall</code></i>",
            parse_mode=ParseMode.HTML,
        )
    clean_wall = wall_text.strip()
    slot = STATE.add_custom_wall(clean_wall)
    fams = detect_wall_families(clean_wall)
    if fams:
        fam_tags = ", ".join(f"{f.upper()} ({''.join(EMOJI_FAMILIES[f][:5])})" for f in fams[:3])
        p1 = html.escape(safe_truncate_title(_render_wall_variant(clean_wall, "TARGET", 0), 52))
        p2 = html.escape(safe_truncate_title(_render_wall_variant(clean_wall, "TARGET", 1), 52))
        morph_info = (
            f"🎨 <b>Auto-Emoji Detected:</b> <code>{fam_tags}</code>\n"
            f"🔄 <b>Morph Preview:</b>\n<code>{p1}</code>\n<code>{p2}</code>\n"
        )
    else:
        morph_info = "🎨 <b>Auto-Emoji:</b> <code>Front Prefix Rotation</code>\n"
    await message.reply(
        f"✅ <b>AUTO-CREATED:</b> <code>!n{slot}</code> (Mode: <code>{STATE.emoji_morph_mode.upper()}</code>)\n"
        f"{morph_info}"
        f"🚀 <b>Run:</b> <code>!n{slot} &lt;target&gt;</code> or <code>!n{slot}</code> | <b>Total:</b> <code>{len(STATE.custom_walls)}</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("addall", "bulkadd", prefix="!"), IsSudo())
async def cmd_addall_walls(message: Message, command: CommandObject):
    raw_block = command.args or (message.reply_to_message.text or message.reply_to_message.caption if message.reply_to_message else None)
    if not raw_block or not raw_block.strip():
        return await message.reply("⚠️ Send <code>!addall</code> with one wall per line (or reply to a multi-line wall list).", parse_mode=ParseMode.HTML)
    lines = [ln.strip() for ln in raw_block.splitlines() if ln.strip()]
    created: List[int] = []
    for ln in lines:
        m = re.match(r"^!n\d+\s*:\s*(.+)$", ln, re.IGNORECASE)
        wall = m.group(1).strip() if m else ln
        if wall:
            created.append(STATE.add_custom_wall(wall))
    if not created:
        return await message.reply("⚠️ No valid walls found.")
    span = f"!n{created[0]}–!n{created[-1]}" if len(created) > 1 else f"!n{created[0]}"
    await message.reply(
        f"✅ <b>BULK WALLS ADDED:</b> <code>{len(created)}</code> ({span})\n"
        f"🧱 <b>Total Saved:</b> <code>{len(STATE.custom_walls)}</code> (<code>!listnc</code>)",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("editnc", prefix="!"), IsSudo())
async def cmd_edit_nc_wall(message: Message, command: CommandObject):
    parts = (command.args or "").strip().split(None, 1)
    if not parts:
        return await message.reply("⚠️ Usage: <code>!editnc 1 &lt;new wall&gt;</code>", parse_mode=ParseMode.HTML)
    raw_slot = parts[0].lower().lstrip("n")
    if not raw_slot.isdigit() or int(raw_slot) <= 0:
        return await message.reply("⚠️ Provide a valid slot number (e.g., <code>!editnc 1 &lt;wall&gt;</code>).", parse_mode=ParseMode.HTML)
    slot = int(raw_slot)
    new_wall = parts[1].strip() if len(parts) > 1 else (message.reply_to_message.text or message.reply_to_message.caption or "" if message.reply_to_message else "").strip()
    if not new_wall:
        return await message.reply("⚠️ Provide the new wall text or reply to a wall message.")
    STATE.set_custom_wall(slot, new_wall)
    await message.reply(f"✏️ <b>UPDATED</b> <code>!n{slot}</code>\n🧱 <code>{html.escape(new_wall[:80])}</code>", parse_mode=ParseMode.HTML)


@router.message(Command("delnc", "rmnc", prefix="!"), IsSudo())
async def cmd_del_nc_wall(message: Message, command: CommandObject):
    arg = (command.args or "").strip().lower().lstrip("n")
    if not arg.isdigit():
        return await message.reply("⚠️ Usage: <code>!delnc 1</code>", parse_mode=ParseMode.HTML)
    slot = int(arg)
    if STATE.delete_custom_wall(slot):
        await message.reply(f"🗑️ <code>!n{slot}</code> deleted. Remaining: <code>{len(STATE.custom_walls)}</code>", parse_mode=ParseMode.HTML)
    else:
        await message.reply(f"⚠️ <code>!n{slot}</code> is not saved.", parse_mode=ParseMode.HTML)


@router.message(Command("clearnc", prefix="!"), IsSudo())
async def cmd_clear_nc_walls(message: Message):
    STATE.clear_custom_walls()
    await message.reply("🧹 All custom NC walls cleared.", parse_mode=ParseMode.HTML)


@router.message(Command("emojimode", "emorph", "morph", prefix="!"), IsSudo())
async def cmd_emoji_morph_mode(message: Message, command: CommandObject):
    """Controls how emojis inside custom walls auto-rotate on every NC update."""
    arg = (command.args or "").strip().lower()
    if arg in ("stripe", "col", "3col", "columns", "striped"):
        STATE.emoji_morph_mode = "stripe"
        return await message.reply(
            "🦓 <b>AUTO-EMOJI MORPH:</b> <code>STRIPE (3-COL ALIGNED)</code>\n"
            "• Aligns 3 vertical emoji columns matching your wall's category!\n"
            "• Hearts: <code>𒈙🤍𒈙🖤𒈙🩵</code> → <code>𒈙❤️𒈙🖤𒈙🤍</code> → <code>𒈙🩷𒈙💜𒈙🩵</code>\n"
            "• Energy: <code>𒈙💢𒈙💀𒈙🌀</code> → <code>𒈙⚡️𒈙🔥𒈙❄️</code> → <code>𒈙🔥𒈙💥𒈙🌊</code>\n"
            "🔄 <i>Re-run active NC to apply immediately.</i>",
            parse_mode=ParseMode.HTML,
        )
    if arg in ("auto", "uniform", "on", "match"):
        STATE.emoji_morph_mode = "auto"
        return await message.reply(
            "🎨 <b>AUTO-EMOJI MORPH:</b> <code>AUTO (UNIFORM FAMILY)</code>\n"
            "• Whole wall shifts uniformly (<code>𒈙❤️𒈙❤️...</code> → <code>𒈙🧡𒈙🧡...</code>)\n"
            "🔄 <i>Re-run active NC to apply immediately.</i>",
            parse_mode=ParseMode.HTML,
        )
    if arg in ("mix", "rainbow", "multi"):
        STATE.emoji_morph_mode = "mix"
        return await message.reply(
            "🌈 <b>AUTO-EMOJI MORPH:</b> <code>MIX (RAINBOW PER-SLOT)</code>\n"
            "🔄 <i>Re-run active NC to apply immediately.</i>",
            parse_mode=ParseMode.HTML,
        )
    if arg in ("off", "static", "0"):
        STATE.emoji_morph_mode = "off"
        return await message.reply("🛑 <b>AUTO-EMOJI MORPH:</b> <code>OFF</code> (Static wall emojis).", parse_mode=ParseMode.HTML)

    await message.reply(
        f"🎨 <b>AUTO-EMOJI MORPH:</b> <code>{STATE.emoji_morph_mode.upper()}</code>\n"
        "• <code>!emojimode stripe</code> — 3-Column vertical aligned stripes (Default)\n"
        "• <code>!emojimode auto</code> — Whole wall shifts together uniformly\n"
        "• <code>!emojimode mix</code> — Rainbow per-slot shift\n"
        "• <code>!emojimode off</code> — Static wall emojis",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("ncfile", "getnc", "exportnc", "dlnc", prefix="!"), IsSudo())
async def cmd_download_nc_file(message: Message, command: CommandObject):
    slots = STATE.sorted_wall_slots()
    if not slots:
        return await message.reply("📭 <b>No custom NC walls saved yet!</b> Use <code>!add &lt;wall&gt;</code> first.", parse_mode=ParseMode.HTML)
    fmt = (command.args or "").strip().lower()
    if fmt == "txt":
        doc = BufferedInputFile("\n".join(f"!n{s}: {w}" for s, w in slots).encode("utf-8"), filename="nc_walls.txt")
        caption = f"📄 <b>NC WALLS EXPORT (TXT)</b> — <code>{len(slots)}</code> walls (<code>!n1</code>–<code>!n{slots[-1][0]}</code>)"
    else:
        doc = BufferedInputFile(json.dumps({str(s): w for s, w in slots}, ensure_ascii=False, indent=2).encode("utf-8"), filename="custom_nc_walls.json")
        caption = f"📁 <b>NC WALLS EXPORT (JSON)</b> — <code>{len(slots)}</code> walls (<code>!n1</code>–<code>!n{slots[-1][0]}</code>)"
    await message.reply_document(document=doc, caption=caption, parse_mode=ParseMode.HTML)


@router.message(Command("importnc", prefix="!"), IsSudo())
async def cmd_import_nc_file(message: Message):
    rm = message.reply_to_message
    if not rm or not rm.document:
        return await message.reply("⚠️ Reply to a <code>.json</code> or <code>.txt</code> NC walls file with <code>!importnc</code>.", parse_mode=ParseMode.HTML)
    file_obj = await message.bot.get_file(rm.document.file_id)
    bio = io.BytesIO()
    try:
        await message.bot.download_file(file_obj.file_path, destination=bio)
        raw_text = bio.getvalue().decode("utf-8", errors="ignore").strip()
    finally:
        bio.close()
    if not raw_text:
        return await message.reply("⚠️ Uploaded file is empty.")
    added = 0
    try:
        parsed = json.loads(raw_text)
        if isinstance(parsed, dict):
            for k, v in parsed.items():
                val = str(v).strip()
                if val:
                    if str(k).isdigit() and int(k) > 0:
                        STATE.set_custom_wall(int(k), val)
                    else:
                        STATE.add_custom_wall(val)
                    added += 1
        elif isinstance(parsed, list):
            for item in parsed:
                val = str(item).strip()
                if val:
                    STATE.add_custom_wall(val)
                    added += 1
    except Exception:
        for line in raw_text.splitlines():
            line = line.strip()
            if not line:
                continue
            m = re.match(r"^!n(\d+)\s*:\s*(.+)$", line, re.IGNORECASE)
            if m:
                STATE.set_custom_wall(int(m.group(1)), m.group(2).strip())
            else:
                STATE.add_custom_wall(line)
            added += 1
    await message.reply(f"✅ <b>IMPORTED:</b> <code>{added}</code> wall(s) | Total: <code>{len(STATE.custom_walls)}</code> (<code>!listnc</code>)", parse_mode=ParseMode.HTML)


@router.message(Command("ncstyles", "styles", "listnc", "walls", prefix="!"), IsSudo())
async def cmd_ncstyles(message: Message):
    slots = STATE.sorted_wall_slots()
    if not slots:
        return await message.reply("📭 <b>No Custom NC Walls Saved Yet!</b>\n➕ Add: <code>!add &lt;wall&gt;</code> or <code>!addall</code>", parse_mode=ParseMode.HTML)
    lines = [f"🧱 <b>CUSTOM AUTO-CREATED NC COMMANDS ({len(slots)} TOTAL):</b>\n"]
    for slot, wall in slots[:40]:
        lines.append(f"▸ <code>!n{slot}</code> → <code>{html.escape(wall[:58])}{'...' if len(wall) > 58 else ''}</code>")
    if len(slots) > 40:
        lines.append(f"\n<i>...and {len(slots) - 40} more saved walls.</i>")
    lines.append("\n💡 <i>Run: <code>!n1 &lt;target&gt;</code> | Export: <code>!ncfile</code> | Delete: <code>!delnc 1</code></i>")
    await message.reply("\n".join(lines), parse_mode=ParseMode.HTML)


# ==============================================================================
# SPEED, NBLOCK, COUNTER-SNAP & NC EXECUTION COMMANDS
# ==============================================================================
@router.message(Command("nblock", prefix="!"), IsSudo())
async def cmd_nblock(message: Message, command: CommandObject):
    cid = message.chat.id
    arg = (command.args or "").strip().lower()
    if arg in ("off", "disable", "stop", "0"):
        STATE.set_nblock(cid, None)
        return await message.reply(f"<b>✦ {mf('Opponent NC Blocker Halted')} 🛑</b>", parse_mode=ParseMode.HTML)
    if arg in ("status", "stat", "info"):
        mode = STATE.nblock_chats.get(str(cid))
        return await message.reply(
            f"🛡️ <b>OPPONENT NC BLOCKER:</b> <code>{mode.upper() if mode else 'OFF'}</code>\n"
            f"🗑️ <b>Deleted Here:</b> <code>{fbe.nblock_deleted.get(cid, 0)}</code> | <b>Total:</b> <code>{fbe.total_nblock_deleted}</code>",
            parse_mode=ParseMode.HTML,
        )
    if arg == "all":
        STATE.set_nblock(cid, "all")
        return await message.reply("🛡️ <b>NC BLOCKER:</b> <code>ALL MODE</code> (Deletes every title-change message | <code>!dnblock</code> to stop)", parse_mode=ParseMode.HTML)
    STATE.set_nblock(cid, "opp")
    await message.reply(f"<b>✦ {mf('Opponent NC Blocker Active')} ⚔️</b>\n━━━━━━━━━━━━━━━━━━━━━━\n▸ {mf('Opponent title-change messages will auto-delete.')}\n▸ {mf('Stop')}: <code>!dnblock</code> │ {mf('All mode')}: <code>!nblock all</code>", parse_mode=ParseMode.HTML)


@router.message(Command("dnblock", "unblocknc", prefix="!"), IsSudo())
async def cmd_stop_nblock(message: Message):
    STATE.set_nblock(message.chat.id, None)
    await message.reply("🛑 <b>OPPONENT NC BLOCKER:</b> <code>OFF</code>", parse_mode=ParseMode.HTML)


@router.message(Command("dom", "dominator", prefix="!"), IsSudo())
async def cmd_dominator_mode(message: Message, command: CommandObject):
    args = (command.args or "").strip().lower()
    if args in ("on", "enable", "1"):
        fbe.dom_mode = True
        return await message.reply(f"⚔️ <b>COUNTER-SNAP:</b> <code>ON (x{fbe.snap_bots} | {fbe.snap_cooldown_ms:.0f}ms)</code>", parse_mode=ParseMode.HTML)
    if args in ("off", "disable", "0"):
        fbe.dom_mode = False
        return await message.reply("🛡️ <b>COUNTER-SNAP:</b> <code>OFF</code>", parse_mode=ParseMode.HTML)
    await message.reply(
        f"⚔️ <b>COUNTER-SNAP:</b> <code>{'ON' if fbe.dom_mode else 'OFF'}</code> (x{fbe.snap_bots} | {fbe.snap_cooldown_ms:.0f}ms)\n"
        f"💥 <b>Overridden:</b> <code>{fbe.counter_snaps.get(message.chat.id, 0)}</code> here | <code>{fbe.total_counter_snaps}</code> total",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("snap", prefix="!"), IsSudo())
async def cmd_snap_count(message: Message, command: CommandObject):
    parts = (command.args or "").strip().split()
    if not parts or not parts[0].isdigit():
        return await message.reply(f"🎯 <b>Snap:</b> <code>x{fbe.snap_bots}</code> | <b>Debounce:</b> <code>{fbe.snap_cooldown_ms:.0f}ms</code>\nUsage: <code>!snap 1 250</code>", parse_mode=ParseMode.HTML)
    fbe.snap_bots = max(1, min(4, int(parts[0])))
    if len(parts) >= 2 and parts[1].replace(".", "", 1).isdigit():
        fbe.snap_cooldown_ms = max(80.0, min(5000.0, float(parts[1])))
    fbe.dom_mode = True
    await message.reply(f"🎯 <b>COUNTER-SNAP:</b> <code>x{fbe.snap_bots}</code> | <code>{fbe.snap_cooldown_ms:.0f}ms</code>", parse_mode=ParseMode.HTML)


@router.message(Command("turbo", prefix="!"), IsSudo())
async def cmd_turbo_mode(message: Message, command: CommandObject):
    args = (command.args or "").strip().lower()
    if args in ("on", "enable"):
        fbe.turbo_mode = True
        return await message.reply(f"🚀 <b>TURBO BURST:</b> <code>ON (x{fbe.turbo_concurrency}/bot)</code>\n🔄 <i>Re-run your NC command to switch active loops.</i>", parse_mode=ParseMode.HTML)
    if args in ("off", "disable", "0"):
        fbe.turbo_mode = False
        return await message.reply("⚡ <b>TURBO BURST:</b> <code>OFF</code> (100ms JSR Pipeline active).\n🔄 <i>Re-run your NC command to switch active loops.</i>", parse_mode=ParseMode.HTML)
    if args.isdigit():
        fbe.turbo_concurrency = max(1, min(10, int(args)))
        fbe.turbo_mode = True
        return await message.reply(f"🚀 <b>TURBO BURST:</b> <code>ON x{fbe.turbo_concurrency}/bot</code>", parse_mode=ParseMode.HTML)
    await message.reply(f"⚡ <b>TURBO:</b> <code>{'ON x' + str(fbe.turbo_concurrency) if fbe.turbo_mode else 'OFF (JSR Pipeline)'}</code>", parse_mode=ParseMode.HTML)


@router.message(Command("n", "ns", "nh", "nw", prefix="!"), IsSudo())
async def cmd_nc(message: Message, command: CommandObject):
    cmd = command.command
    target = (command.args or "").strip()
    cid = message.chat.id
    nb = STATE.nblock_chats.get(str(cid), "OFF").upper()

    if cmd in ("nh", "nw"):
        label = "3-Col Heart 𒈙 Wall NC" if cmd == "nh" else "3-Col Energy/Dark 𒈙 NC"
        STATE.save_nc_config(cid, target, cmd, None, None, is_ns=False)
        spawn(cid, "nc", None, target, cmd)
        preview = html.escape(safe_truncate_title(build_title_pool(target, cmd)[0], 56))
        return await message.reply(
            f"<b>✦ {mf(label)} • {mf('Active')} ⚡</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"▸ <b>{mf('Preview')}:</b> <code>{preview}</code>\n"
            f"▸ <b>{mf('Engine')}:</b> <code>{html.escape(fbe.mode_label())}</code>\n"
            f"▸ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code> │ <b>{mf('NBlock')}:</b> <code>{nb}</code>",
            parse_mode=ParseMode.HTML,
        )

    if cmd == "ns":
        STATE.save_nc_config(cid, target, "n", None, None, is_ns=True)
        spawn(cid, "nc", None, target, "n")
        spawn(cid, "spam", spam_worker, target or "RAID", "ns")
        await message.reply(
            f"<b>✦ {mf('Spam + NC Engine Live')} 🌩</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"▸ <b>{mf('Target')}:</b> <code>{html.escape(target or 'ALL WALLS')}</code>\n"
            f"▸ <b>{mf('Engine')}:</b> <code>{html.escape(fbe.mode_label())}</code> │ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code>",
            parse_mode=ParseMode.HTML,
        )
    else:
        STATE.save_nc_config(cid, target, "n", None, None, is_ns=False)
        spawn(cid, "nc", None, target, "n")
        info = f"{len(STATE.custom_walls)} custom wall(s)" if STATE.custom_walls else "3-col 𒈙 stripe walls"
        await message.reply(
            f"<b>✦ {mf('Rename Chain Deployed')} ⚡</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"▸ <b>{mf('Pool')}:</b> <code>{info}</code> │ <b>{mf('Morph')}:</b> <code>{STATE.emoji_morph_mode.upper()}</code>\n"
            f"▸ <b>{mf('Engine')}:</b> <code>{html.escape(fbe.mode_label())}</code>\n"
            f"▸ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code> │ <b>{mf('NBlock')}:</b> <code>{nb}</code>",
            parse_mode=ParseMode.HTML,
        )


@router.message(Command("ws", "wspam", "wallspam", prefix="!"), IsSudo())
async def cmd_wall_spam(message: Message, command: CommandObject):
    """Blasts exact 19-row 3-column vertical striped 𒈙 walls across all 10 bots."""
    raw = (command.args or "").strip()
    custom_wall: Optional[str] = None
    style = "mix"
    rows = 19

    if message.reply_to_message and not raw:
        replied = (message.reply_to_message.text or message.reply_to_message.caption or "").strip()
        if replied:
            custom_wall = replied
            style = "replied"
    elif raw:
        parts = raw.split()
        if parts[-1].isdigit():
            rows = max(5, min(35, int(parts.pop())))
        tok = " ".join(parts).strip()
        if tok.lower().startswith("n") and tok[1:].isdigit() and tok[1:] in STATE.custom_walls:
            custom_wall = STATE.custom_walls[tok[1:]]
            style = tok.lower()
        elif tok:
            style = tok

    spawn(message.chat.id, "wspam", None, style, rows, custom_wall)
    await message.reply(
        f"<b>✦ {mf('3-Col Striped Wall Spam Live')} 🧱</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"▸ <b>{mf('Style')}:</b> <code>{html.escape(style.upper())}</code> │ <b>{mf('Rows')}:</b> <code>{rows}</code>\n"
        f"▸ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code> │ <b>{mf('Tick')}:</b> <code>{int(STATE.delays['wspam']*1000)}ms</code>\n"
        f"▸ {mf('Stop')}: <code>!dws</code> │ {mf('Modes')}: <code>heart</code>, <code>dark</code>, <code>energy</code>, <code>mix</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("dws", "dwspam", "dwallspam", prefix="!"), IsSudo())
async def cmd_stop_wall_spam(message: Message):
    STATE.cancel("wspam", message.chat.id)
    await message.reply(f"<b>✦ {mf('Wall Spam Halted')} 🛑</b>", parse_mode=ParseMode.HTML)


@router.message(IsDynamicNC(), IsSudo())
async def cmd_dynamic_custom_nc(message: Message, nc_slot: int, nc_target: str):
    slot_key = str(nc_slot)
    if slot_key not in STATE.custom_walls:
        return await message.reply(
            f"<b>✦ {mf('Slot Not Found')}</b>\n▸ <code>!n{nc_slot}</code> {mf('is empty. Use')} <code>!add &lt;wall&gt;</code> {mf('or')} <code>!listnc</code>.",
            parse_mode=ParseMode.HTML,
        )
    cid = message.chat.id
    wall = STATE.custom_walls[slot_key]
    STATE.save_nc_config(cid, nc_target, "custom", slot_key, None, is_ns=False)
    spawn(cid, "nc", None, nc_target, "custom", slot_key)
    preview = html.escape(safe_truncate_title(_render_wall_variant(wall, nc_target, 0), 60))
    nb = STATE.nblock_chats.get(str(cid), "OFF").upper()
    await message.reply(
        f"<b>✦ !N{nc_slot} {mf('Rename Chain Live')} 🔥</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"▸ <b>{mf('Preview')}:</b> <code>{preview}</code>\n"
        f"▸ <b>{mf('Engine')}:</b> <code>{html.escape(fbe.mode_label())}</code>\n"
        f"▸ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code> │ <b>{mf('Morph')}:</b> <code>{STATE.emoji_morph_mode.upper()}</code> │ <b>{mf('NBlock')}:</b> <code>{nb}</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("tn", prefix="!"), IsSudo())
async def cmd_template_nc(message: Message, command: CommandObject):
    if not command.args:
        return await message.reply(f"<b>✦ {mf('Usage')}:</b> <code>!tn &lt;target&gt;</code>", parse_mode=ParseMode.HTML)
    cid = message.chat.id
    tmpl = read_template()
    STATE.save_nc_config(cid, command.args, "template", None, tmpl, is_ns=False)
    spawn(cid, "nc", None, command.args, "template", None, tmpl)
    await message.reply(
        f"<b>✦ {mf('Template NC Deployed')} 🚀</b>\n"
        f"▸ <b>{mf('Target')}:</b> <code>{html.escape(command.args)}</code> │ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("dn", "dnemo", "dnken", "dns", prefix="!"), IsSudo())
async def cmd_dnc(message: Message, command: CommandObject):
    cid = message.chat.id
    STATE.remove_nc_config(cid)
    STATE.cancel("nc", cid)
    if command.command == "dns":
        STATE.cancel("spam", cid)
    await message.reply(
        f"<b>✦ {mf('NC Engine Halted')} 🛑</b>\n▸ {mf('Active chain stopped & cleared from auto-resume.')}",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("desc", "dloop", prefix="!"), IsSudo())
async def cmd_desc_loop(message: Message, command: CommandObject):
    text = command.args or (message.reply_to_message.text or message.reply_to_message.caption if message.reply_to_message else None)
    if not text:
        return await message.reply(f"<b>✦ {mf('Usage')}:</b> <code>!desc &lt;target&gt;</code>", parse_mode=ParseMode.HTML)
    STATE.save_desc_config(message.chat.id, text)
    spawn(message.chat.id, "desc", None, text)
    await message.reply(
        f"<b>✦ {mf('Description Loop Live')} 📝</b>\n"
        f"▸ <b>{mf('Target')}:</b> <code>{html.escape(text[:64])}</code> │ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("ddesc", "ddloop", prefix="!"), IsSudo())
async def cmd_stop_desc_loop(message: Message):
    STATE.remove_desc_config(message.chat.id)
    STATE.cancel("desc", message.chat.id)
    await message.reply(f"<b>✦ {mf('Description Loop Halted')} 🛑</b>", parse_mode=ParseMode.HTML)


@router.message(Command("ps", "pinspam", "prs", prefix="!"), IsSudo())
async def cmd_pinspam(message: Message, command: CommandObject):
    text = command.args or (message.reply_to_message.text or message.reply_to_message.caption if message.reply_to_message else None)
    if not text:
        return await message.reply(f"<b>✦ {mf('Usage')}:</b> <code>!ps &lt;text&gt;</code> / <code>!prs &lt;text&gt;</code>", parse_mode=ParseMode.HTML)
    is_raid = command.command == "prs"
    spawn(message.chat.id, "pinspam", None, text, is_raid)
    lbl = "Raid PinSpam Live" if is_raid else "PinSpam Live"
    await message.reply(
        f"<b>✦ {mf(lbl)} 📌</b>\n"
        f"▸ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code> │ <b>{mf('Tick')}:</b> <code>{int(STATE.delays['pinspam']*1000)}ms</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("dps", "dpinspam", "dprs", prefix="!"), IsSudo())
async def cmd_stop_pinspam(message: Message):
    STATE.cancel("pinspam", message.chat.id)
    await message.reply(f"<b>✦ {mf('PinSpam Halted')} 🛑</b>", parse_mode=ParseMode.HTML)


@router.message(Command("fwd", "forward", prefix="!"), IsSudo())
async def cmd_fwd_spam(message: Message, command: CommandObject):
    if not message.reply_to_message:
        return await message.reply(f"<b>✦ {mf('Reply to any message with')}</b> <code>!fwd</code>", parse_mode=ParseMode.HTML)
    target_cid = int(command.args.strip()) if (command.args and command.args.strip().lstrip("-").isdigit()) else message.chat.id
    spawn(target_cid, "fwd", None, message.chat.id, message.reply_to_message.message_id)
    await message.reply(
        f"<b>✦ {mf('Forward Spam Deployed')} 📨</b>\n"
        f"▸ <b>{mf('Target Chat')}:</b> <code>{target_cid}</code> │ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("dfwd", "dforward", prefix="!"), IsSudo())
async def cmd_stop_fwd(message: Message, command: CommandObject):
    target_cid = int(command.args.strip()) if (command.args and command.args.strip().lstrip("-").isdigit()) else message.chat.id
    STATE.cancel("fwd", target_cid)
    await message.reply(f"<b>✦ {mf('Forward Spam Halted')} 🛑</b> (<code>{target_cid}</code>)", parse_mode=ParseMode.HTML)


@router.message(Command("dlyn", "dlyd", "dlyps", "dlyf", "dlyp", "dlys", "dlyrs", "dlyw", prefix="!"), IsSudo())
async def cmd_delays(message: Message, command: CommandObject):
    if not command.args or not command.args.replace(".", "", 1).isdigit():
        return await message.reply(f"<b>✦ {mf('Enter delay in ms')}:</b> <code>!{command.command} 100</code>", parse_mode=ParseMode.HTML)
    ms = float(command.args) / 1000.0
    key_map = {"dlyn": "nc", "dlyd": "desc", "dlyps": "pinspam", "dlyf": "fwd", "dlyp": "pfp", "dlys": "spam", "dlyrs": "rspm", "dlyw": "wspam"}
    target_k = key_map[command.command]
    STATE.delays[target_k] = max(0.0, ms)
    await message.reply(
        f"<b>✦ {mf('Delay Tuned')} ⏱️</b>\n▸ <b>{mf(target_k.upper())}:</b> <code>{ms*1000:.0f}ms</code>",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("gap", prefix="!"), IsSudo())
async def cmd_nc_gap(message: Message, command: CommandObject):
    if not command.args or not command.args.replace(".", "", 1).isdigit():
        return await message.reply(
            f"<b>✦ {mf('Per-Bot Pipeline Gap')}:</b> <code>{int(fbe.per_bot_gap*1000)}ms</code>\n▸ {mf('Usage')}: <code>!gap 950</code>",
            parse_mode=ParseMode.HTML,
        )
    fbe.per_bot_gap = max(0.0, float(command.args) / 1000.0)
    await message.reply(
        f"<b>✦ {mf('Pipeline Gap Updated')} ⚡</b>\n▸ <b>{mf('Per-Bot Gap')}:</b> <code>{fbe.per_bot_gap*1000:.0f}ms</code>",
        parse_mode=ParseMode.HTML,
    )


# ==============================================================================
# MEDIA, PFP, SPAM, SLIDE & INTERCEPTORS
# ==============================================================================
@router.message(Command("sv", "gsv", prefix="!"), IsSudo())
async def cmd_save_pfp(message: Message, command: CommandObject):
    raw_bytes = await download_photo_bytes(message.bot, message)
    if not raw_bytes:
        return await message.reply("⚠️ Reply to a photo or image document.")
    if len(raw_bytes) > MAX_PFP_BYTES_PER_ITEM:
        return await message.reply("⚠️ Photo exceeds 5MB cache limit (send compressed).")
    cat = "gpfp" if command.command == "gsv" else "pfp"
    lst = STATE.media[cat].setdefault(message.chat.id, [])
    if len(lst) >= MAX_SAVED_MEDIA_ITEMS:
        lst.pop(0)
    lst.append(raw_bytes)
    await message.reply(f"📸 Saved to <b>{cat.upper()}</b>. Total: <code>{len(lst)}</code>", parse_mode=ParseMode.HTML)


@router.message(Command("rm", prefix="!"), IsSudo())
async def cmd_del_pfp(message: Message):
    STATE.media["pfp"].pop(message.chat.id, None)
    gc.collect()
    await message.reply("🗑️ Chat PFP list cleared.")


@router.message(Command("rmall", prefix="!"), IsSudo())
async def cmd_del_all_media(message: Message):
    for k in STATE.media:
        STATE.media[k].pop(message.chat.id, None)
    gc.collect()
    await message.reply("🧹 All saved media cleared.")


@router.message(Command("p", "gp", prefix="!"), IsSudo())
async def cmd_start_pfp(message: Message, command: CommandObject):
    cat = "gpfp" if command.command == "gp" else "pfp"
    is_glob = cat == "gpfp"
    if not STATE.media[cat].get(message.chat.id):
        return await message.reply(f"⚠️ Use <code>!{'gsv' if is_glob else 'sv'}</code> first.", parse_mode=ParseMode.HTML)
    spawn(message.chat.id, cat, pfp_worker, is_glob)
    await message.reply(f"🔄 <b>{cat.upper()}</b> Rotation Started!", parse_mode=ParseMode.HTML)


@router.message(Command("dp", prefix="!"), IsSudo())
async def cmd_stop_pfp(message: Message):
    STATE.cancel("pfp", message.chat.id)
    STATE.cancel("gpfp", message.chat.id)
    await message.reply("🛑 PFP Rotation Stopped.")


@router.message(Command("botpfp", prefix="!"), IsSudo())
async def cmd_botpfp(message: Message):
    raw_bytes = await download_photo_bytes(message.bot, message)
    if not raw_bytes:
        return await message.reply("⚠️ Reply to a photo or image document with <code>!botpfp</code>.", parse_mode=ParseMode.HTML)
    msg = await message.reply(f"🔄 Updating PFPs across <b>{len(active_bots)}</b> bots...", parse_mode=ParseMode.HTML)
    results = await asyncio.gather(*(set_bot_profile_photo_safe(b, raw_bytes) for b in active_bots), return_exceptions=True)
    del raw_bytes
    gc.collect()
    ok = sum(1 for r in results if isinstance(r, tuple) and r[0])
    fail = len(results) - ok
    err = next((r[1] if isinstance(r, tuple) else str(r) for r in results if not (isinstance(r, tuple) and r[0])), "")
    txt = f"🖼️ <b>BOT PFP UPDATE COMPLETE</b>\n✅ Updated: <code>{ok}/{len(active_bots)}</code> | ❌ Failed: <code>{fail}</code>"
    if err:
        txt += f"\n⚠️ <code>{html.escape(err[:120])}</code>"
    await msg.edit_text(txt, parse_mode=ParseMode.HTML)


def register_media(cmd: str, mtype: str, attr: str):
    @router.message(Command(cmd, prefix="!"), IsSudo())
    async def hndlr(msg: Message):
        rm = msg.reply_to_message
        if not rm or not getattr(rm, attr, None):
            return await msg.reply(f"⚠️ Reply to a {attr}.")
        fid = getattr(rm, attr).file_id if attr != "photo" else rm.photo[-1].file_id
        lst = STATE.media[mtype].setdefault(msg.chat.id, [])
        if len(lst) >= MAX_SAVED_MEDIA_ITEMS:
            lst.pop(0)
        lst.append(fid)
        if not STATE.tasks["media"].get(msg.chat.id):
            spawn(msg.chat.id, "media", media_worker, mtype)
            await msg.reply(f"🎬 <b>{mtype.upper()}</b> Spam Started!", parse_mode=ParseMode.HTML)
        else:
            await msg.reply(f"➕ Added to <b>{mtype}</b> spam.", parse_mode=ParseMode.HTML)


register_media("stk", "sticker", "sticker")
register_media("gif", "gif", "animation")
register_media("pic", "photo", "photo")
register_media("vc", "voice", "voice")


@router.message(Command("dstk", "dgif", "dpic", "dvc", prefix="!"), IsSudo())
async def cmd_stop_media(message: Message):
    STATE.cancel("media", message.chat.id)
    await message.reply("🛑 Media Spam Stopped.")


@router.message(Command("c", prefix="!"), IsSudo())
async def cmd_copy_text(message: Message, command: CommandObject):
    text_to_save = command.args or (message.reply_to_message.text or message.reply_to_message.caption if message.reply_to_message else None)
    if not text_to_save:
        return await message.reply("⚠️ Provide text or reply to a message to copy.")
    templates: List[str] = []
    if os.path.exists(SPAM_TEMPLATE_FILE):
        with suppress(Exception):
            with open(SPAM_TEMPLATE_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                templates = json.loads(content) if content.startswith("[") else ([content] if content else [])
    templates.append(text_to_save)
    with open(SPAM_TEMPLATE_FILE, "w", encoding="utf-8") as f:
        json.dump(templates, f, ensure_ascii=False, indent=2)
    await message.reply(f"✅ Template added! Total: <code>{len(templates)}</code> (<code>!ts &lt;target&gt;</code>)", parse_mode=ParseMode.HTML)


@router.message(Command("s", "rs", prefix="!"), IsSudo())
async def cmd_spam(message: Message, command: CommandObject):
    if not command.args:
        return await message.reply(f"⚠️ Usage: <code>!{command.command} &lt;text&gt;</code>", parse_mode=ParseMode.HTML)
    spawn(message.chat.id, "spam", spam_worker, command.args, command.command)
    await message.reply(f"<b>✦ {mf(command.command.upper() + ' Spam Deployed')} 🔥</b>\n▸ <b>{mf('Nodes')}:</b> <code>{len(active_bots)}</code> │ {mf('Stop')}: <code>!ds</code>", parse_mode=ParseMode.HTML)


@router.message(Command("ts", prefix="!"), IsSudo())
async def cmd_template_spam(message: Message, command: CommandObject):
    if not command.args:
        return await message.reply("⚠️ Usage: <code>!ts &lt;target&gt;</code>", parse_mode=ParseMode.HTML)
    tmpls = ["{base} Tᴇʀɪ Mᴀᴀ"]
    if os.path.exists(SPAM_TEMPLATE_FILE):
        with suppress(Exception):
            with open(SPAM_TEMPLATE_FILE, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if content.startswith("["):
                    data = json.loads(content)
                    if isinstance(data, list) and data:
                        tmpls = data
                elif content:
                    tmpls = [content]
    spawn(message.chat.id, "spam", spam_worker, command.args, "template", tmpls)
    await message.reply(f"🚀 <b>TEMPLATE SPAM LIVE</b> for <code>{html.escape(command.args)}</code> ({len(tmpls)} templates)!", parse_mode=ParseMode.HTML)


@router.message(Command("tsl", "sls", prefix="!"), IsSudo())
async def cmd_slide(message: Message, command: CommandObject):
    if not message.reply_to_message or not message.reply_to_message.from_user:
        return await message.reply("⚠️ Reply to a user.")
    uid = message.reply_to_message.from_user.id
    name = command.args if command.command == "tsl" and command.args else message.reply_to_message.from_user.first_name
    text = command.args if command.command == "sls" else None
    spawn(message.chat.id, "slide", slide_worker, uid, name, text)
    await message.reply(f"🎯 Target Locked on <b>{html.escape(name or 'User')}</b>!", parse_mode=ParseMode.HTML)


@router.message(Command("ds", "drs", "dts", "dalls", "dtsl", "dsls", prefix="!"), IsSudo())
async def cmd_stop_spams(message: Message, command: CommandObject):
    STATE.cancel("slide" if "sl" in command.command else "spam", message.chat.id)
    await message.reply(f"<b>✦ {mf('Spam Task Halted')} 🛑</b>", parse_mode=ParseMode.HTML)


@router.message(Command("rnorv", "rct", "swp", prefix="!"), IsSudo())
async def cmd_interceptors(message: Message, command: CommandObject):
    cmd = command.command
    if cmd == "swp":
        if not command.args:
            return await message.reply("⚠️ Usage: <code>!swp &lt;text&gt;</code>", parse_mode=ParseMode.HTML)
        STATE.targets["swipe"][message.chat.id] = command.args
        return await message.reply("⚡ Auto-Intercept Swipe Active.")
    if not message.reply_to_message or not message.reply_to_message.from_user:
        return await message.reply("⚠️ Reply to a user.")
    uid = message.reply_to_message.from_user.id
    if cmd == "rnorv":
        STATE.targets["reply"][uid] = True
        await message.reply("🗣️ Auto-Insult Active.")
    else:
        if not command.args:
            return await message.reply("⚠️ Provide an emoji.")
        STATE.targets["react"][uid] = command.args.strip()
        await message.reply("✅ Auto-React Active.")


@router.message(Command("drnorv", "drct", "dswp", "d", prefix="!"), IsSudo())
async def cmd_stop_interceptors(message: Message, command: CommandObject):
    if command.command == "d":
        STATE.targets["swipe"].pop(message.chat.id, None)
        if message.reply_to_message and message.reply_to_message.from_user:
            uid = message.reply_to_message.from_user.id
            STATE.targets["reply"].pop(uid, None)
            STATE.targets["react"].pop(uid, None)
        else:
            STATE.targets["reply"].clear()
            STATE.targets["react"].clear()
        return await message.reply("🛑 Interceptors deactivated.")
    target_key = {"drnorv": "reply", "drct": "react", "dswp": "swipe"}[command.command]
    if target_key == "swipe":
        STATE.targets["swipe"].pop(message.chat.id, None)
    elif message.reply_to_message and message.reply_to_message.from_user:
        STATE.targets[target_key].pop(message.reply_to_message.from_user.id, None)
    else:
        STATE.targets[target_key].clear()
    await message.reply(f"🛑 <b>{target_key.upper()}</b> deactivated.", parse_mode=ParseMode.HTML)


# ==============================================================================
# LOGS, FLOOD BYPASS TELEMETRY, BROADCAST & ADMIN OPS
# ==============================================================================
@router.message(Command("logs", "log", prefix="!"), IsSudo())
async def cmd_logs(message: Message, command: CommandObject):
    if not LOG_BUFFER:
        return await message.reply("📝 <b>Logs Buffer:</b> Empty.", parse_mode=ParseMode.HTML)
    if (command.args or "").strip().lower() == "file":
        doc = BufferedInputFile("\n".join(LOG_BUFFER).encode("utf-8"), filename="cluster_logs.txt")
        return await message.reply_document(document=doc, caption="📁 <b>Cluster Telemetry Logs</b>", parse_mode=ParseMode.HTML)
    recent = html.escape("\n".join(list(LOG_BUFFER)[-15:]))
    await message.reply(f"📋 <b>RECENT LOGS (Last 15):</b>\n\n<code>{recent}</code>\n\n💡 <i><code>!logs file</code> | <code>!clearlogs</code></i>", parse_mode=ParseMode.HTML)


@router.message(Command("clearlogs", prefix="!"), IsSudo())
async def cmd_clear_logs(message: Message):
    LOG_BUFFER.clear()
    gc.collect()
    await message.reply("🧹 <b>Log Buffer Cleared.</b>", parse_mode=ParseMode.HTML)


@router.message(Command("fb", "bypass", prefix="!"), IsSudo())
async def cmd_flood_bypass(message: Message, command: CommandObject):
    args = (command.args or "").strip().lower()
    if args in ("on", "enable", "1"):
        fbe.bypass_active = True
        log_event("info", "BYPASS", f"JSR Pipeline Pacing ENABLED ({int(fbe.per_bot_gap*1000)}ms/bot).")
        return await message.reply(f"⚡ <b>Flood Bypass:</b> <code>ENABLED</code> ({int(fbe.per_bot_gap*1000)}ms per-bot pipeline).", parse_mode=ParseMode.HTML)
    if args in ("off", "disable", "0"):
        fbe.bypass_active = False
        log_event("warn", "BYPASS", "Flood Bypass DISABLED (Uncapped pipeline).")
        return await message.reply("🚀 <b>Flood Bypass:</b> <code>DISABLED</code> (Uncapped Max Pipeline Speed).", parse_mode=ParseMode.HTML)

    cid = message.chat.id
    lines = [
        f"⚡ <b>JSR ENGINE:</b> <code>{fbe.mode_label()}</code> | Bypass <code>{'ON' if fbe.bypass_active else 'OFF'}</code>",
        f"🚀 <b>Live Rates:</b> NC <code>{fbe.rate('nc'):.1f}/s</code> | Desc <code>{fbe.rate('desc'):.1f}/s</code> | Pin <code>{fbe.rate('pin'):.1f}/s</code>\n",
    ]
    flooded = 0
    for idx, b in enumerate(active_bots, start=1):
        rem = fbe.remaining_cooldown(b.id, cid)
        hits = fbe.flood_history.get(b.id, 0)
        if rem > 0:
            flooded += 1
            lines.append(f"🔴 <b>Bot {idx}</b> (<code>{b.id}</code>): Cooling <code>{rem:.1f}s</code> | Hits: {hits}")
        else:
            lines.append(f"🟢 <b>Bot {idx}</b> (<code>{b.id}</code>): Ready | Hits: {hits}")
    lines.append(f"\n📊 <b>Healthy Nodes:</b> <code>{len(active_bots) - flooded}/{len(active_bots)}</code>")
    lines.append("💡 <i>Tune: <code>!dlyn 100</code> | <code>!gap 950</code> | <code>!fb on/off</code> | <code>!turbo on/off</code></i>")
    await message.reply("\n".join(lines), parse_mode=ParseMode.HTML)


@router.message(Command("bc", "broadcast", prefix="!"), IsSudo())
async def cmd_broadcast(message: Message, command: CommandObject):
    text = command.args or (message.reply_to_message.text or message.reply_to_message.caption if message.reply_to_message else None)
    if not text:
        return await message.reply("⚠️ Usage: <code>!bc &lt;text&gt;</code> or reply with <code>!bc</code>", parse_mode=ParseMode.HTML)
    chats = list(STATE.known_chats | set(STATE.tracked_users.keys()) | {message.chat.id})
    msg = await message.reply(f"🚀 Broadcasting to <code>{len(chats)}</code> chat(s)...", parse_mode=ParseMode.HTML)

    async def run_bc():
        ok, fail = 0, 0
        for chat_id in chats:
            sent = False
            for b in get_bots_for_chat(chat_id):
                try:
                    await b.send_message(chat_id, text, parse_mode=ParseMode.HTML)
                    sent = True
                    break
                except TelegramRetryAfter as e:
                    await asyncio.sleep(min(float(e.retry_after), 5.0))
                    with suppress(Exception):
                        await b.send_message(chat_id, text, parse_mode=ParseMode.HTML)
                        sent = True
                        break
                except Exception:
                    continue
            ok += 1 if sent else 0
            fail += 0 if sent else 1
            await asyncio.sleep(0.35)
        with suppress(Exception):
            await msg.edit_text(f"✅ <b>Broadcast Complete!</b>\n🎯 Success: <code>{ok}</code> | ❌ Failed: <code>{fail}</code>", parse_mode=ParseMode.HTML)

    asyncio.create_task(run_bc())


@router.message(Command("fbc", "fbroadcast", prefix="!"), IsSudo())
async def cmd_forward_broadcast(message: Message):
    if not message.reply_to_message:
        return await message.reply("⚠️ Reply to any message with <code>!fbc</code>.", parse_mode=ParseMode.HTML)
    from_cid, mid = message.chat.id, message.reply_to_message.message_id
    chats = list(STATE.known_chats | set(STATE.tracked_users.keys()) | {from_cid})
    msg = await message.reply(f"📨 Forward-broadcasting to <code>{len(chats)}</code> chat(s)...", parse_mode=ParseMode.HTML)

    async def run_fbc():
        ok, fail = 0, 0
        src_bots = get_bots_for_chat(from_cid)
        for target_cid in chats:
            sent = False
            for b in src_bots:
                try:
                    await b.forward_message(chat_id=target_cid, from_chat_id=from_cid, message_id=mid)
                    sent = True
                    break
                except TelegramRetryAfter as e:
                    await asyncio.sleep(min(float(e.retry_after), 5.0))
                    with suppress(Exception):
                        await b.forward_message(chat_id=target_cid, from_chat_id=from_cid, message_id=mid)
                        sent = True
                        break
                except Exception:
                    continue
            ok += 1 if sent else 0
            fail += 0 if sent else 1
            await asyncio.sleep(0.35)
        with suppress(Exception):
            await msg.edit_text(f"✅ <b>Forward Broadcast Complete!</b>\n📨 Forwarded: <code>{ok}</code> | ❌ Failed: <code>{fail}</code>", parse_mode=ParseMode.HTML)

    asyncio.create_task(run_fbc())


@router.message(Command("m", prefix="!"), IsSudo())
async def cmd_mute(message: Message):
    if not message.reply_to_message or not message.reply_to_message.from_user:
        return await message.reply("⚠️ Reply to a user.")
    uid = message.reply_to_message.from_user.id
    STATE.muted.setdefault(message.chat.id, set()).add(uid)
    perms = ChatPermissions(can_send_messages=False, can_send_audios=False, can_send_documents=False, can_send_photos=False, can_send_videos=False, can_send_video_notes=False, can_send_voice_notes=False, can_send_polls=False, can_send_other_messages=False, can_add_web_page_previews=False)
    await asyncio.gather(*(b.restrict_chat_member(chat_id=message.chat.id, user_id=uid, permissions=perms, use_independent_chat_permissions=True) for b in get_bots_for_chat(message.chat.id)), return_exceptions=True)
    await message.reply(f"🤫 User <code>{uid}</code> Permanently Muted.", parse_mode=ParseMode.HTML)


@router.message(Command("um", prefix="!"), IsSudo())
async def cmd_unmute(message: Message):
    if not message.reply_to_message or not message.reply_to_message.from_user:
        return await message.reply("⚠️ Reply to a user.")
    uid = message.reply_to_message.from_user.id
    if message.chat.id in STATE.muted:
        STATE.muted[message.chat.id].discard(uid)
    perms = ChatPermissions(can_send_messages=True, can_send_audios=True, can_send_documents=True, can_send_photos=True, can_send_videos=True, can_send_video_notes=True, can_send_voice_notes=True, can_send_polls=True, can_send_other_messages=True, can_add_web_page_previews=True)
    await asyncio.gather(*(b.restrict_chat_member(chat_id=message.chat.id, user_id=uid, permissions=perms, use_independent_chat_permissions=True) for b in get_bots_for_chat(message.chat.id)), return_exceptions=True)
    await message.reply(f"🔊 User <code>{uid}</code> unmuted.", parse_mode=ParseMode.HTML)


@router.message(Command("mlist", prefix="!"), IsSudo())
async def cmd_mutelist(message: Message):
    users = STATE.muted.get(message.chat.id, set())
    await message.reply("🤫 <b>Muted Users:</b>\n" + "\n".join(f"🔇 <code>{u}</code>" for u in users) if users else "No muted users.", parse_mode=ParseMode.HTML)


@router.message(Command("prombots", prefix="!"), IsSudo())
async def cmd_promotebots(message: Message):
    msg = await message.reply("🔄 Promoting cluster bots...")
    promoter, rights = await find_promoter_and_rights(message.chat.id)
    if not promoter:
        return await msg.edit_text("❌ <b>Failed:</b> No cluster bot has <code>can_promote_members</code> permission.", parse_mode=ParseMode.HTML)
    sem = asyncio.Semaphore(5)

    async def run_one(uid: int):
        async with sem:
            return await promote_single_user(promoter, message.chat.id, uid, rights)

    results = await asyncio.gather(*(run_one(b.id) for b in active_bots if b.id != promoter.id))
    ok = sum(1 for s, _ in results if s == "ok")
    skip = sum(1 for s, _ in results if s == "skip") + 1
    fails = [d for s, d in results if s == "fail"]
    txt = f"👑 <b>BOT PROMOTION COMPLETE</b>\n✅ Promoted: <code>{ok}</code> | ⏭️ Admin: <code>{skip}</code> | ❌ Failed: <code>{len(fails)}</code>"
    if fails:
        txt += f"\n⚠️ <code>{html.escape(fails[0][:120])}</code>"
    await msg.edit_text(txt, parse_mode=ParseMode.HTML)


@router.message(Command("prom", "promoteall", "promall", prefix="!"), IsSudo())
async def cmd_promoteall(message: Message, command: CommandObject):
    cid = message.chat.id
    targets: Set[int] = set()
    if message.reply_to_message and message.reply_to_message.from_user:
        targets.add(message.reply_to_message.from_user.id)
    if command.args:
        targets.update(int(t) for t in command.args.split() if t.isdigit())
    if not targets:
        targets.update(STATE.tracked_users.get(cid, set()))
        targets.update(b.id for b in active_bots)
    if not targets:
        return await message.reply("⚠️ No tracked users yet.")

    msg = await message.reply(f"🔄 Promoting <code>{len(targets)}</code> user(s)...", parse_mode=ParseMode.HTML)
    promoter, rights = await find_promoter_and_rights(cid)
    if not promoter:
        return await msg.edit_text("❌ <b>Failed:</b> No cluster bot has <code>can_promote_members</code> permission.", parse_mode=ParseMode.HTML)

    existing_admins: Set[int] = set()
    with suppress(Exception):
        existing_admins = {a.user.id for a in await promoter.get_chat_administrators(cid)}
    to_promote = [u for u in targets if u not in existing_admins and u != promoter.id]
    if not to_promote:
        return await msg.edit_text(f"✅ All <code>{len(targets)}</code> tracked user(s) are already admins!", parse_mode=ParseMode.HTML)

    sem = asyncio.Semaphore(4)

    async def run_one(uid: int):
        async with sem:
            return await promote_single_user(promoter, cid, uid, rights)

    results = await asyncio.gather(*(run_one(u) for u in to_promote))
    ok = sum(1 for s, _ in results if s == "ok")
    skip = (len(targets) - len(to_promote)) + sum(1 for s, _ in results if s == "skip")
    fails = [d for s, d in results if s == "fail"]
    txt = f"👑 <b>PROMOTEALL COMPLETE</b>\n✅ Promoted: <code>{ok}</code> | ⏭️ Already Admin: <code>{skip}</code> | ❌ Failed: <code>{len(fails)}</code>"
    if fails:
        txt += f"\n⚠️ <code>{html.escape(fails[0][:120])}</code>"
    await msg.edit_text(txt, parse_mode=ParseMode.HTML)


@router.message(Command("sudo", "dsudo", prefix="!"), IsOwner())
async def cmd_sudo(message: Message, command: CommandObject):
    uid = message.reply_to_message.from_user.id if (message.reply_to_message and message.reply_to_message.from_user) else (int(command.args.strip()) if (command.args and command.args.strip().isdigit()) else None)
    if not uid:
        return await message.reply(f"⚠️ Reply to a user or pass ID: <code>!{command.command} 123456789</code>", parse_mode=ParseMode.HTML)
    if command.command == "sudo":
        STATE.sudo.add(uid)
        STATE.save_sudo()
        await message.reply(f"<b>✦ {mf('Sudo Access Granted')} 👑</b>\n▸ <b>{mf('User ID')}:</b> <code>{uid}</code>", parse_mode=ParseMode.HTML)
    else:
        if uid in OWNER_IDS:
            return await message.reply("❌ Cannot remove an Owner from Sudo.")
        STATE.sudo.discard(uid)
        STATE.save_sudo()
        await message.reply(f"<b>✦ {mf('Sudo Access Revoked')} 🩶</b>\n▸ <b>{mf('User ID')}:</b> <code>{uid}</code>", parse_mode=ParseMode.HTML)


@router.message(Command("sudolist", prefix="!"), IsSudo())
async def cmd_listsudo(message: Message):
    owners_txt = "\n".join(f"👑 <code>{o}</code>" for o in sorted(OWNER_IDS))
    extra = sorted(STATE.sudo - OWNER_IDS)
    sudos_txt = "\n".join(f"⚡ <code>{u}</code>" for u in extra) if extra else "<i>None</i>"
    await message.reply(f"👑 <b>OWNERS ({len(OWNER_IDS)}):</b>\n{owners_txt}\n\n⚡ <b>SUDO USERS ({len(extra)}):</b>\n{sudos_txt}", parse_mode=ParseMode.HTML)


@router.message(Command("stopall", prefix="!"), IsSudo())
async def cmd_dall(message: Message):
    STATE.stop_all(message.chat.id, clear_persistence=True)
    gc.collect()
    await message.reply(
        f"<b>✦ {mf('Emergency Halt Executed')} 🛑</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
        f"▸ {mf('All active tasks stopped & auto-resume cleared.')}",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("leave", prefix="!"), IsSudo())
async def cmd_leave(message: Message):
    STATE.stop_all(message.chat.id, clear_persistence=True)
    await message.reply(f"<b>✦ {mf('Evacuating Cluster From Chat')} 👋</b>", parse_mode=ParseMode.HTML)
    await asyncio.gather(*(b.leave_chat(message.chat.id) for b in active_bots), return_exceptions=True)


@router.message(Command("o", prefix="!"), IsSudo())
async def cmd_optimize(message: Message):
    STATE.tracked_users.clear()
    LOG_BUFFER.clear()
    fbe.clear_chat_denied()
    gc.collect()
    await message.reply(
        f"<b>✦ {mf('Memory & Buffers Purged')} 🧹</b>\n▸ {mf('Cluster cache optimized for peak speed.')}",
        parse_mode=ParseMode.HTML,
    )


@router.message(Command("bots", "mbots", prefix="!"), IsSudo())
async def cmd_bots(message: Message, command: CommandObject):
    if command.command == "bots":
        await message.reply(
            f"<b>✦ {mf('Cluster Status')} 🤖</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"▸ <b>{mf('Online Nodes')}:</b> <code>{len(active_bots)}/{len(TOKENS)}</code>\n"
            f"▸ <b>{mf('NC Tick')}:</b> <code>{int(STATE.delays['nc']*1000)}ms</code> │ <b>{mf('Gap')}:</b> <code>{int(fbe.per_bot_gap*1000)}ms</code>\n"
            f"▸ <b>{mf('Auto-Resume')}:</b> <code>{len(STATE.nc_configs)} NC</code> │ <code>{len(STATE.desc_configs)} Desc</code>",
            parse_mode=ParseMode.HTML,
        )
    else:
        txt = (
            f"<b>✦ {mf('Failed Nodes')} ❌</b>\n" + "\n".join(f"🔴 <code>{t[:15]}...</code>" for t in STATE.failed_bots)
            if STATE.failed_bots
            else f"<b>✦ {mf('All Cluster Nodes Online')} ✅</b>"
        )
        await message.reply(txt, parse_mode=ParseMode.HTML)


async def _inspect_admin_group(chat_id: int) -> Optional[Dict[str, Any]]:
    """Checks if any cluster bot is admin in `chat_id` and extracts its title & invite link."""
    admin_bots: List[Tuple[Bot, Any]] = []
    for b in get_bots_for_chat(chat_id):
        try:
            mem = await b.get_chat_member(chat_id, b.id)
            if mem.status in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR):
                admin_bots.append((b, mem))
                # Stop early once we find a bot with invite permission
                if getattr(mem, "can_invite_users", False) or mem.status == ChatMemberStatus.CREATOR:
                    break
        except Exception:
            continue

    if not admin_bots:
        return None

    chosen_bot, chosen_mem = admin_bots[0]
    title = f"Group {chat_id}"
    invite_url: Optional[str] = None

    with suppress(Exception):
        chat_obj = await chosen_bot.get_chat(chat_id)
        if getattr(chat_obj, "title", None):
            title = chat_obj.title
        if getattr(chat_obj, "invite_link", None):
            invite_url = chat_obj.invite_link
        elif getattr(chat_obj, "username", None):
            invite_url = f"https://t.me/{chat_obj.username}"

    if not invite_url:
        for b, mem in admin_bots:
            if not getattr(mem, "can_invite_users", False) and mem.status != ChatMemberStatus.CREATOR:
                continue
            try:
                invite_url = (await b.create_chat_invite_link(chat_id=chat_id, name="Nik X Yash Link")).invite_link
                break
            except Exception:
                with suppress(Exception):
                    invite_url = await b.export_chat_invite_link(chat_id)
                    if invite_url:
                        break

    return {
        "chat_id": chat_id,
        "title": title,
        "link": invite_url,
        "can_invite": bool(invite_url),
    }


@router.message(Command("link", "links", prefix="!"), IsSudo())
async def cmd_links(message: Message, command: CommandObject):
    """
    Scans ALL known groups where any cluster bot is an admin and returns their invite links!
    Use `!link bots` to view cluster bot add-to-group links as well.
    """
    arg = (command.args or "").strip().lower()
    if arg == "bots":
        lines = [f"<b>✦ {mf('Cluster Bot Links')} ({len(active_bots)}) 🤖</b>", "━━━━━━━━━━━━━━━━━━━━━━"]
        for idx, b in enumerate(active_bots, start=1):
            uname = STATE.bot_meta.get(b.id, {}).get("username")
            if uname:
                lines.append(f"▸ <b>Bot {idx:02d}</b> (@{uname}) – <a href='https://t.me/{uname}?startgroup=true'>Add To Group</a>")
            else:
                lines.append(f"▸ <b>Bot {idx:02d}</b> – <code>{b.id}</code>")
        return await message.reply("\n".join(lines), parse_mode=ParseMode.HTML, disable_web_page_preview=True)

    candidate_ids = sorted({
        cid
        for cid in (
            STATE.known_chats
            | set(STATE.tracked_users.keys())
            | set(STATE.chat_bots.keys())
            | ({message.chat.id} if message.chat.type in ("group", "supergroup") else set())
        )
        if cid < 0
    })

    status_msg = await message.reply(
        f"<b>🔍 {mf('Scanning')} <code>{len(candidate_ids)}</code> {mf('group(s) for Admin links...')}</b>",
        parse_mode=ParseMode.HTML,
    )

    sem = asyncio.Semaphore(8)

    async def _scan(cid: int):
        async with sem:
            return await _inspect_admin_group(cid)

    results = await asyncio.gather(*(_scan(c) for c in candidate_ids), return_exceptions=True)
    admin_groups = [r for r in results if isinstance(r, dict)]

    if not admin_groups:
        return await status_msg.edit_text(
            f"<b>✦ {mf('Admin Group Links')} 🔗</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━\n"
            f"▸ {mf('No active groups found where cluster bots are Admin yet.')}\n"
            f"▸ {mf('Use')} <code>!link bots</code> {mf('to get bot invite links.')}",
            parse_mode=ParseMode.HTML,
        )

    header = (
        f"<b>✦ {mf('Admin Group Links')} ({len(admin_groups)}) 🔗</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━━\n"
    )
    chunks: List[str] = []
    cur = header
    for i, g in enumerate(admin_groups, start=1):
        safe_title = html.escape(g["title"][:44])
        if g["link"]:
            entry = f"<b>{i}.</b> <b>{safe_title}</b>\n   ▸ <code>{g['chat_id']}</code> │ <a href='{html.escape(g['link'])}'>Join Link</a>\n   ▸ {html.escape(g['link'])}\n"
        else:
            entry = f"<b>{i}.</b> <b>{safe_title}</b>\n   ▸ <code>{g['chat_id']}</code> │ <i>{mf('Admin (No Invite Right)')}</i>\n"

        if len(cur) + len(entry) > 3800:
            chunks.append(cur)
            cur = entry
        else:
            cur += entry
    cur += f"\n💡 <i>{mf('Use')} <code>!link bots</code> {mf('for bot cluster add links.')}</i>"
    chunks.append(cur)

    await status_msg.edit_text(chunks[0], parse_mode=ParseMode.HTML, disable_web_page_preview=True)
    for extra in chunks[1:]:
        await message.reply(extra, parse_mode=ParseMode.HTML, disable_web_page_preview=True)


@router.message(Command("stat", "up", "on", "ping", prefix="!"), IsSudo())
async def cmd_stats(message: Message, command: CommandObject):
    if command.command in ("ping", "on"):
        t1 = time.perf_counter()
        m = await message.reply(f"<b>⚡ {mf('Pinging...')}</b>", parse_mode=ParseMode.HTML)
        rtt_ms = (time.perf_counter() - t1) * 1000.0
        await m.edit_text(
            f"<b>✦ {mf('Pong')} 🤍</b>\n\n"
            f"▸ <b>{mf('Latency')}</b> – <code>{rtt_ms:.1f} ms</code> ⚡",
            parse_mode=ParseMode.HTML,
        )
    else:
        text, kb = build_stat_card(message.chat.id)
        await message.reply(text, parse_mode=ParseMode.HTML, reply_markup=kb)


# ==============================================================================
# REAL-TIME ADMIN PERMISSION REMOVAL / DEMOTION / KICK ALERTS TO OWNERS
# ==============================================================================
_ADMIN_PERM_LABELS: List[Tuple[str, str]] = [
    ("can_change_info", "Change Info / NC"),
    ("can_delete_messages", "Delete Messages"),
    ("can_invite_users", "Invite Users"),
    ("can_restrict_members", "Restrict / Mute Members"),
    ("can_pin_messages", "Pin Messages"),
    ("can_promote_members", "Promote Admins"),
    ("can_manage_chat", "Manage Chat"),
    ("can_manage_video_chats", "Video Chats"),
    ("can_manage_topics", "Manage Topics"),
]


async def _dispatch_owner_alert(text: str, preferred_bot: Optional[Bot] = None):
    senders = []
    if preferred_bot is not None:
        senders.append(preferred_bot)
    for b in active_bots:
        if b not in senders:
            senders.append(b)
    for owner_id in sorted(OWNER_IDS):
        for sb in senders[:3]:
            try:
                await sb.send_message(owner_id, text, parse_mode=ParseMode.HTML, disable_web_page_preview=True)
                break
            except Exception:
                continue


async def _handle_bot_perm_update(event: ChatMemberUpdated, bot: Bot):
    chat = event.chat
    if chat.type not in ("group", "supergroup", "channel"):
        return

    target_user = event.new_chat_member.user
    our_bot_ids = {b.id for b in active_bots}
    if target_user.id not in our_bot_ids:
        return

    old_m = event.old_chat_member
    new_m = event.new_chat_member
    old_st = old_m.status
    new_st = new_m.status

    # Track group immediately whenever a cluster bot is added or promoted
    if new_st in (ChatMemberStatus.MEMBER, ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.CREATOR):
        STATE.mark_bot_in_chat(chat.id, target_user.id)
        STATE.save_chats(force=True)

    removed_perms: List[str] = []
    alert_reason: Optional[str] = None

    if old_st == ChatMemberStatus.ADMINISTRATOR and new_st in (ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED):
        alert_reason = "Admin Rights Removed (Demoted)"
    elif old_st in (ChatMemberStatus.ADMINISTRATOR, ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED) and new_st in (ChatMemberStatus.LEFT, ChatMemberStatus.KICKED):
        alert_reason = "Removed / Banned From Group" if new_st == ChatMemberStatus.KICKED else "Removed / Left Group"
    elif old_st == ChatMemberStatus.ADMINISTRATOR and new_st == ChatMemberStatus.ADMINISTRATOR:
        for attr, label in _ADMIN_PERM_LABELS:
            if bool(getattr(old_m, attr, False)) and not bool(getattr(new_m, attr, False)):
                removed_perms.append(label)
        if removed_perms:
            alert_reason = "Admin Permissions Stripped"

    if not alert_reason:
        return

    # 5-second dedup so my_chat_member + chat_member never send double alerts
    sig = f"{old_st}->{new_st}:{','.join(removed_perms)}"
    dedup_key = (chat.id, target_user.id, sig)
    now_t = time.monotonic()
    if now_t - STATE.perm_alert_cd.get(dedup_key, 0.0) < 5.0:
        return
    STATE.perm_alert_cd[dedup_key] = now_t

    bot_tag = f"@{target_user.username}" if target_user.username else html.escape(target_user.first_name or str(target_user.id))
    actor = event.from_user
    if actor:
        actor_name = html.escape(actor.full_name or actor.first_name or "Unknown")
        actor_tag = f"{actor_name} (@{actor.username})" if actor.username else f"{actor_name} (<code>{actor.id}</code>)"
    else:
        actor_tag = "Unknown"

    group_title = html.escape(chat.title or str(chat.id))
    lines = [
        f"<b>⚠️ {mf('Bot Permission Alert')} • {mf(BOT_BRAND)}</b>",
        "━━━━━━━━━━━━━━━━━━━━━━",
        f"▸ <b>{mf('Event')}:</b> <code>{alert_reason}</code>",
        f"▸ <b>{mf('Bot')}:</b> {bot_tag} (<code>{target_user.id}</code>)",
        f"▸ <b>{mf('Group')}:</b> <b>{group_title}</b> (<code>{chat.id}</code>)",
        f"▸ <b>{mf('By')}:</b> {actor_tag}",
        f"▸ <b>{mf('Status')}:</b> <code>{str(old_st).split('.')[-1]}</code> → <code>{str(new_st).split('.')[-1]}</code>",
    ]
    if removed_perms:
        lines.append(f"▸ <b>{mf('Removed Perms')}:</b>")
        for rp in removed_perms:
            lines.append(f"   • <code>{rp}</code>")

    alert_text = "\n".join(lines)
    log_event("warn", "PERM-ALERT", f"{alert_reason} | Bot {target_user.id} in {chat.id} ({chat.title})")
    await _dispatch_owner_alert(alert_text, preferred_bot=bot)


@router.my_chat_member()
async def on_my_chat_member_update(event: ChatMemberUpdated, bot: Bot):
    await _handle_bot_perm_update(event, bot)


@router.chat_member()
async def on_cluster_bot_member_update(event: ChatMemberUpdated, bot: Bot):
    await _handle_bot_perm_update(event, bot)


# ==============================================================================
# REACTIVE TITLE HANDLER (!nblock & !dom) + GLOBAL MESSAGE INTERCEPTOR
# ==============================================================================
@router.message(F.new_chat_title)
async def on_chat_title_changed(message: Message):
    cid = message.chat.id
    new_title = message.new_chat_title or ""
    sender_id = message.from_user.id if message.from_user else 0
    our_bot_ids = {b.id for b in active_bots}
    our_titles = STATE.active_nc_titles.get(cid, set())
    is_opponent = (sender_id not in our_bot_ids) and (not (our_titles and new_title in our_titles))

    nb_mode = STATE.nblock_chats.get(str(cid))
    if nb_mode == "all" or (nb_mode == "opp" and is_opponent):
        asyncio.create_task(_delete_message_fast(cid, message.message_id, count_nblock=True))

    if fbe.dom_mode and our_titles and is_opponent:
        await _fire_opponent_counter_snap(cid)


@router.message()
async def interceptor(message: Message, bot: Bot):
    cid = message.chat.id
    if message.from_user:
        STATE.track_user(cid, message.from_user.id)
    if message.reply_to_message and message.reply_to_message.from_user:
        STATE.track_user(cid, message.reply_to_message.from_user.id)
    if message.new_chat_members:
        for member in message.new_chat_members:
            STATE.track_user(cid, member.id)

    if not message.from_user:
        return
    uid = message.from_user.id

    if cid in STATE.muted and uid in STATE.muted[cid]:
        with suppress(Exception):
            await message.delete()
        return

    raw_txt = (message.text or "").strip()
    is_cmd_attempt = raw_txt.startswith("!") or (message.chat.type == "private" and raw_txt.startswith("/"))
    if is_cmd_attempt:
        if not is_sudo_uid(uid):
            dm_text, dm_kb = build_owner_contact_payload()
            if message.chat.type == "private":
                with suppress(Exception):
                    await message.reply(dm_text, parse_mode=ParseMode.HTML, reply_markup=dm_kb)
            else:
                # In groups: stay silent in group, silently DM owner @ (60s cooldown per user)
                now_t = time.monotonic()
                if now_t - STATE.dm_notice_cd.get(uid, 0.0) >= 60.0:
                    STATE.dm_notice_cd[uid] = now_t
                    with suppress(Exception):
                        await bot.send_message(uid, dm_text, parse_mode=ParseMode.HTML, reply_markup=dm_kb)
        return

    bots_here = get_bots_for_chat(cid)
    tasks = []
    if uid in STATE.targets["react"]:
        emo = STATE.targets["react"][uid]
        react = ReactionTypeCustomEmoji(type="custom_emoji", custom_emoji_id=emo) if len(emo) > 10 else ReactionTypeEmoji(type="emoji", emoji=emo)
        tasks.extend(b.set_message_reaction(cid, message.message_id, reaction=[react]) for b in bots_here)

    if cid in STATE.targets["swipe"]:
        swipe_text = f"{STATE.targets['swipe'][cid]} 𝘓𝘶𝘯𝘥 𝘤𝘩𝘶𝘴𝘴𝘭𝘦 𝘴𝘢𝘵𝘩 𝘮𝘦 मां 𝘣𝘩𝘦 𝘤𝘩𝘶𝘥𝘸𝘢 𝘭𝘦 Okna? 😵‍💫🔥 {random.choice(EMOJIS)}"
        tasks.extend(b.send_message(cid, swipe_text, reply_to_message_id=message.message_id) for b in bots_here)

    if uid in STATE.targets["reply"]:
        tasks.extend(b.send_message(cid, random.choice(RAID_TEXTS), reply_to_message_id=message.message_id) for b in bots_here)

    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)


# ==============================================================================
# MAIN LIFECYCLE (JSR PRIMARY-BOT POLLING + AUTO-RESTART)
# ==============================================================================
async def init_single_bot(token: str) -> Optional[Bot]:
    try:
        try:
            b = Bot(token=token, session=AiohttpSession(limit=250))
        except Exception:
            b = Bot(token=token)
        me = await b.get_me()
        STATE.bot_meta[b.id] = {"username": me.username, "first_name": me.first_name}
        return b
    except Exception:
        STATE.failed_bots.append(token)
        return None


async def prune_dead_bots():
    global active_bots
    alive: List[Bot] = []
    for b in active_bots:
        try:
            await b.get_me()
            alive.append(b)
        except TelegramUnauthorizedError:
            log_event("error", "AUTH", f"Bot {b.id} revoked/dead. Removing.")
            with suppress(Exception):
                await b.session.close()
        except Exception:
            alive.append(b)
    active_bots = alive


async def main():
    global active_bots
    dp = Dispatcher()
    dp.include_router(router)

    valid_tokens = [t.strip() for t in TOKENS if t.strip() and not t.startswith("YOUR_BOT")]
    print_startup_banner()
    log_event("info", "BOOT", f"Connecting {len(valid_tokens)} bot token(s) in parallel...")

    booted = await asyncio.gather(*(init_single_bot(t) for t in valid_tokens))
    active_bots = [b for b in booted if b is not None]

    if not active_bots:
        print(f"{C.RED}{C.BOLD}❌ No valid bots loaded. Check TOKENS.{C.RESET}", flush=True)
        return

    # Auto-calibrate JSR pipeline tick to exact bot count (10 bots -> 0.100s = 10/sec)
    STATE.delays["nc"] = round(1.0 / max(1, len(active_bots)), 3)
    print_bot_roster(active_bots, STATE.failed_bots)
    restore_persistent_loops()
    watchdog_task = asyncio.create_task(watchdog_worker())

    while active_bots:
        try:
            poll_bots = active_bots if POLL_ALL_BOTS else [active_bots[0]]
            log_event(
                "info",
                "POLLING",
                f"NIK X YASH JSR-CLUSTER LIVE | Tick: {int(STATE.delays['nc']*1000)}ms | Gap: {int(fbe.per_bot_gap*1000)}ms | Polling: {len(poll_bots)}/{len(active_bots)} bot(s)",
            )
            await asyncio.gather(*(b.delete_webhook(drop_pending_updates=True) for b in poll_bots), return_exceptions=True)
            restore_persistent_loops()
            await dp.start_polling(*poll_bots, allowed_updates=dp.resolve_used_update_types())
        except asyncio.CancelledError:
            break
        except TelegramUnauthorizedError as e:
            log_event("error", "AUTH", f"Unauthorized bot: {e}")
            await prune_dead_bots()
            await asyncio.sleep(2)
        except Exception as e:
            log_event("error", "SYSTEM", f"Polling error: {e}")
            log_event("warn", "RECOVERY", "Auto-restarting cluster in 2s...")
            await prune_dead_bots()
            gc.collect()
            await asyncio.sleep(2)
        except (KeyboardInterrupt, SystemExit):
            print(f"\n{C.YELLOW}{C.BOLD}🛑 SHUTDOWN SIGNAL RECEIVED...{C.RESET}", flush=True)
            break

    watchdog_task.cancel()
    STATE.save_chats(force=True)
    STATE.stop_all(clear_persistence=False)
    await close_raw_http_session()
    await asyncio.gather(*(b.session.close() for b in active_bots), return_exceptions=True)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print(f"{C.RED}{C.BOLD}🛑 NIK X YASH JSR-CLUSTER OFFLINE.{C.RESET}", flush=True)
