import asyncio
import re
import httpx
import time
import json
import os
import traceback
import threading
import random
from datetime import datetime, timedelta
from flask import Flask, jsonify
from flask_cors import CORS
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from telegram import Update, InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton

# ══════════════════════════════════════════════════════════════════
# CONFIG
# ══════════════════════════════════════════════════════════════════
BOT_START_TIME = time.time()
sent_messages  = set()

YOUR_BOT_TOKEN      = "7995235913:AAEV4pApmYSI_GQ7VkGYOOYNBFYXlNqbfZU"
ADMIN_CHAT_IDS      = ["5818856263"]
OWNER_TELEGRAM_LINK = "https://t.me/mrmiabhaichat"
MAIN_CHANNEL_LINK   = "https://t.me/mr_miabhai"
OTP_GROUP_LINK      = "https://t.me/mrmiabhaiotp"
PANEL_LINK          = "https://t.me/mrmiabhai_bot"
BOT_PANEL_LINK      = "https://t.me/mrmiabhai_bot"
OTP_GROUP_ID        = "-1003711835657"
INITIAL_CHAT_IDS    = ["-1003711835657"]
POLLING_INTERVAL    = 5

# Files
STATE_FILE              = "processed_sms_ids.json"
CHAT_IDS_FILE           = "chat_ids.json"
GROUP_LINKS_FILE        = "group_links.json"
USERS_FILE              = "all_users.json"
GRANTED_NUMBERS_FILE    = "granted_chats.json"
NUMBERS_DIR             = "numbers_data"
PROCESSED_API_NUMS_FILE = "processed_api_nums.json"
NUMBERS_GROUP_FILE      = "numbers_group.json"
PENDING_NUMS_FILE       = "pending_numbers.json"
SMS_APIS_FILE           = "sms_apis.json"
NUMBER_APIS_FILE        = "number_apis.json"
GROUPS_FILE             = "otp_groups.json"
CHANNELS_FILE           = "channels.json"
FORCE_JOIN_FILE         = "force_join.json"

VIEWSTATS_URL   = "http://147.135.212.197/crapi/st/viewstats"
VIEWSTATS_TOKEN = "RFdUREJBUzR9T4dVc49ndmFra1NYV5CIhpGVcnaOYmqHhJZXfYGJSQ=="

# MDR API (Second built-in source)
MDR_API_URL   = "http://137.74.1.203/crapi/reseller/mdr.php"
MDR_API_TOKEN = "QVVTREFPfkJHUE9J"



if not os.path.exists(NUMBERS_DIR):
    os.makedirs(NUMBERS_DIR)

# ══════════════════════════════════════════════════════════════════
# 200+ COUNTRY FLAGS
# ══════════════════════════════════════════════════════════════════
COUNTRY_FLAGS = {
    "Afghanistan":"🇦🇫","Albania":"🇦🇱","Algeria":"🇩🇿","Andorra":"🇦🇩","Angola":"🇦🇴",
    "Anguilla":"🇦🇮","Antigua and Barbuda":"🇦🇬","Argentina":"🇦🇷","Armenia":"🇦🇲","Aruba":"🇦🇼",
    "Australia":"🇦🇺","Austria":"🇦🇹","Azerbaijan":"🇦🇿","Bahamas":"🇧🇸","Bahrain":"🇧🇭",
    "Bangladesh":"🇧🇩","Barbados":"🇧🇧","Belarus":"🇧🇾","Belgium":"🇧🇪","Belize":"🇧🇿",
    "Benin":"🇧🇯","Bermuda":"🇧🇲","Bhutan":"🇧🇹","Bolivia":"🇧🇴","Bosnia":"🇧🇦",
    "Botswana":"🇧🇼","Brazil":"🇧🇷","British Indian Ocean":"🇮🇴","British Virgin Islands":"🇻🇬",
    "Brunei":"🇧🇳","Bulgaria":"🇧🇬","Burkina Faso":"🇧🇫","Burundi":"🇧🇮","Cambodia":"🇰🇭",
    "Cameroon":"🇨🇲","Canada":"🇨🇦","Cape Verde":"🇨🇻","Cayman Islands":"🇰🇾",
    "Central African Republic":"🇨🇫","Chad":"🇹🇩","Chile":"🇨🇱","China":"🇨🇳","Colombia":"🇨🇴",
    "Comoros":"🇰🇲","Congo":"🇨🇬","Cook Islands":"🇨🇰","Costa Rica":"🇨🇷","Croatia":"🇭🇷",
    "Cuba":"🇨🇺","Curacao":"🇨🇼","Cyprus":"🇨🇾","Czech Republic":"🇨🇿","Denmark":"🇩🇰",
    "Djibouti":"🇩🇯","Dominica":"🇩🇲","Dominican Republic":"🇩🇴","DR Congo":"🇨🇩",
    "Ecuador":"🇪🇨","Egypt":"🇪🇬","El Salvador":"🇸🇻","Equatorial Guinea":"🇬🇶","Eritrea":"🇪🇷",
    "Estonia":"🇪🇪","Eswatini":"🇸🇿","Ethiopia":"🇪🇹","Falkland Islands":"🇫🇰","Faroe Islands":"🇫🇴",
    "Fiji":"🇫🇯","Finland":"🇫🇮","France":"🇫🇷","French Guiana":"🇬🇫","French Polynesia":"🇵🇫",
    "Gabon":"🇬🇦","Gambia":"🇬🇲","Georgia":"🇬🇪","Germany":"🇩🇪","Ghana":"🇬🇭",
    "Gibraltar":"🇬🇮","Greece":"🇬🇷","Greenland":"🇬🇱","Grenada":"🇬🇩","Guadeloupe":"🇬🇵",
    "Guam":"🇬🇺","Guatemala":"🇬🇹","Guinea":"🇬🇳","Guinea-Bissau":"🇬🇼","Guyana":"🇬🇾",
    "Haiti":"🇭🇹","Honduras":"🇭🇳","Hong Kong":"🇭🇰","Hungary":"🇭🇺","Iceland":"🇮🇸",
    "India":"🇮🇳","Indonesia":"🇮🇩","Iran":"🇮🇷","Iraq":"🇮🇶","Ireland":"🇮🇪",
    "Israel":"💩","Italy":"🇮🇹","Ivory Coast":"🇨🇮","IVORY COAST":"🇨🇮","Jamaica":"🇯🇲",
    "Japan":"🇯🇵","Jordan":"🇯🇴","Kazakhstan":"🇰🇿","Kenya":"🇰🇪","Kiribati":"🇰🇮",
    "Kosovo":"🇽🇰","Kuwait":"🇰🇼","Kyrgyzstan":"🇰🇬","Laos":"🇱🇦","Latvia":"🇱🇻",
    "Lebanon":"🇱🇧","Lesotho":"🇱🇸","Liberia":"🇱🇷","Libya":"🇱🇾","Liechtenstein":"🇱🇮",
    "Lithuania":"🇱🇹","Luxembourg":"🇱🇺","Macau":"🇲🇴","Madagascar":"🇲🇬","Malawi":"🇲🇼",
    "Malaysia":"🇲🇾","Maldives":"🇲🇻","Mali":"🇲🇱","Malta":"🇲🇹","Marshall Islands":"🇲🇭",
    "Martinique":"🇲🇶","Mauritania":"🇲🇷","Mauritius":"🇲🇺","Mexico":"🇲🇽","Micronesia":"🇫🇲",
    "Moldova":"🇲🇩","Monaco":"🇲🇨","Mongolia":"🇲🇳","Montenegro":"🇲🇪","Montserrat":"🇲🇸",
    "Morocco":"🇲🇦","Mozambique":"🇲🇿","Myanmar":"🇲🇲","Namibia":"🇳🇦","Nauru":"🇳🇷",
    "Nepal":"🇳🇵","Netherlands":"🇳🇱","New Caledonia":"🇳🇨","New Zealand":"🇳🇿","Nicaragua":"🇳🇮",
    "Niger":"🇳🇪","Nigeria":"🇳🇬","Niue":"🇳🇺","Norfolk Island":"🇳🇫","North Korea":"🇰🇵",
    "North Macedonia":"🇲🇰","Northern Mariana Islands":"🇲🇵","Norway":"🇳🇴","Oman":"🇴🇲",
    "Pakistan":"🇵🇰","Palau":"🇵🇼","Palestine":"🇵🇸","Panama":"🇵🇦","Papua New Guinea":"🇵🇬",
    "Paraguay":"🇵🇾","Peru":"🇵🇪","Philippines":"🇵🇭","Poland":"🇵🇱","Portugal":"🇵🇹",
    "Qatar":"🇶🇦","Reunion":"🇷🇪","Romania":"🇷🇴","Russia":"🇷🇺","Rwanda":"🇷🇼",
    "Saint Helena":"🇸🇭","Saint Kitts":"🇰🇳","Saint Lucia":"🇱🇨","Saint Pierre":"🇵🇲",
    "Saint Vincent":"🇻🇨","Samoa":"🇼🇸","San Marino":"🇸🇲","Sao Tome":"🇸🇹",
    "Saudi Arabia":"🇸🇦","Senegal":"🇸🇳","Serbia":"🇷🇸","Seychelles":"🇸🇨","Sierra Leone":"🇸🇱",
    "Singapore":"🇸🇬","Slovakia":"🇸🇰","Slovenia":"🇸🇮","Solomon Islands":"🇸🇧","Somalia":"🇸🇴",
    "South Africa":"🇿🇦","South Korea":"🇰🇷","South Sudan":"🇸🇸","Spain":"🇪🇸","Sri Lanka":"🇱🇰",
    "Sudan":"🇸🇩","Suriname":"🇸🇷","Sweden":"🇸🇪","Switzerland":"🇨🇭","Syria":"🇸🇾",
    "Taiwan":"🇹🇼","Tajikistan":"🇹🇯","Tanzania":"🇹🇿","Thailand":"🇹🇭","Timor-Leste":"🇹🇱",
    "Togo":"🇹🇬","TOGO":"🇹🇬","Tokelau":"🇹🇰","Tonga":"🇹🇴","Trinidad and Tobago":"🇹🇹",
    "Tunisia":"🇹🇳","Turkey":"🇹🇷","Turkmenistan":"🇹🇲","Turks and Caicos":"🇹🇨","Tuvalu":"🇹🇻",
    "Uganda":"🇺🇬","Ukraine":"🇺🇦","United Arab Emirates":"🇦🇪","United Kingdom":"🇬🇧",
    "United States":"💩","Uruguay":"🇺🇾","US Virgin Islands":"🇻🇮","Uzbekistan":"🇺🇿",
    "Vanuatu":"🇻🇺","Venezuela":"🇻🇪","Vietnam":"🇻🇳","Yemen":"🇾🇪","Zambia":"🇿🇲",
    "Zimbabwe":"🇿🇼","Unknown Country":"🏴‍☠️","International":"🌐",
}

# ══════════════════════════════════════════════════════════════════
# PHONE PREFIXES (longest first for accuracy)
# ══════════════════════════════════════════════════════════════════
PHONE_PREFIXES = [
    ("1242","Bahamas"),("1246","Barbados"),("1264","Anguilla"),("1268","Antigua and Barbuda"),
    ("1284","British Virgin Islands"),("1340","US Virgin Islands"),("1345","Cayman Islands"),
    ("1441","Bermuda"),("1473","Grenada"),("1649","Turks and Caicos"),("1664","Montserrat"),
    ("1670","Northern Mariana Islands"),("1671","Guam"),("1684","American Samoa"),
    ("1758","Saint Lucia"),("1767","Dominica"),("1784","Saint Vincent"),
    ("1809","Dominican Republic"),("1868","Trinidad and Tobago"),("1869","Saint Kitts"),
    ("1876","Jamaica"),
    ("7700","Kazakhstan"),("7701","Kazakhstan"),("7702","Kazakhstan"),("7705","Kazakhstan"),
    ("7706","Kazakhstan"),("7707","Kazakhstan"),("7708","Kazakhstan"),("7710","Kazakhstan"),
    ("7711","Kazakhstan"),("7712","Kazakhstan"),("7713","Kazakhstan"),("7714","Kazakhstan"),
    ("7715","Kazakhstan"),("7716","Kazakhstan"),("7717","Kazakhstan"),("7718","Kazakhstan"),
    ("7719","Kazakhstan"),("7720","Kazakhstan"),("7721","Kazakhstan"),("7722","Kazakhstan"),
    ("7723","Kazakhstan"),("7724","Kazakhstan"),("7725","Kazakhstan"),("7726","Kazakhstan"),
    ("7727","Kazakhstan"),("7728","Kazakhstan"),("7729","Kazakhstan"),
    ("7730","Kazakhstan"),("7731","Kazakhstan"),("7732","Kazakhstan"),("7733","Kazakhstan"),
    ("7747","Kazakhstan"),("7750","Kazakhstan"),("7751","Kazakhstan"),("7760","Kazakhstan"),
    ("7761","Kazakhstan"),("7762","Kazakhstan"),("7763","Kazakhstan"),("7764","Kazakhstan"),
    ("7765","Kazakhstan"),("7771","Kazakhstan"),("7772","Kazakhstan"),("7775","Kazakhstan"),
    ("7776","Kazakhstan"),("7777","Kazakhstan"),("7778","Kazakhstan"),("7779","Kazakhstan"),
    ("20","Egypt"),("211","South Sudan"),("212","Morocco"),("213","Algeria"),("216","Tunisia"),
    ("218","Libya"),("220","Gambia"),("221","Senegal"),("222","Mauritania"),("223","Mali"),
    ("224","Guinea"),("225","Ivory Coast"),("226","Burkina Faso"),("227","Niger"),("228","Togo"),
    ("229","Benin"),("230","Mauritius"),("231","Liberia"),("232","Sierra Leone"),("233","Ghana"),
    ("234","Nigeria"),("235","Chad"),("236","Central African Republic"),("237","Cameroon"),
    ("238","Cape Verde"),("239","Sao Tome"),("240","Equatorial Guinea"),("241","Gabon"),
    ("242","Congo"),("243","DR Congo"),("244","Angola"),("245","Guinea-Bissau"),
    ("246","British Indian Ocean"),("247","Ascension Island"),("248","Seychelles"),("249","Sudan"),
    ("250","Rwanda"),("251","Ethiopia"),("252","Somalia"),("253","Djibouti"),("254","Kenya"),
    ("255","Tanzania"),("256","Uganda"),("257","Burundi"),("258","Mozambique"),("260","Zambia"),
    ("261","Madagascar"),("262","Reunion"),("263","Zimbabwe"),("264","Namibia"),("265","Malawi"),
    ("266","Lesotho"),("267","Botswana"),("268","Eswatini"),("269","Comoros"),("27","South Africa"),
    ("290","Saint Helena"),("291","Eritrea"),("297","Aruba"),("298","Faroe Islands"),("299","Greenland"),
    ("30","Greece"),("31","Netherlands"),("32","Belgium"),("33","France"),("34","Spain"),
    ("350","Gibraltar"),("351","Portugal"),("352","Luxembourg"),("353","Ireland"),("354","Iceland"),
    ("355","Albania"),("356","Malta"),("357","Cyprus"),("358","Finland"),("359","Bulgaria"),
    ("36","Hungary"),("370","Lithuania"),("371","Latvia"),("372","Estonia"),("373","Moldova"),
    ("374","Armenia"),("375","Belarus"),("376","Andorra"),("377","Monaco"),("378","San Marino"),
    ("380","Ukraine"),("381","Serbia"),("382","Montenegro"),("383","Kosovo"),("385","Croatia"),
    ("386","Slovenia"),("387","Bosnia"),("389","North Macedonia"),("39","Italy"),("40","Romania"),
    ("41","Switzerland"),("420","Czech Republic"),("421","Slovakia"),("423","Liechtenstein"),
    ("43","Austria"),("44","United Kingdom"),("45","Denmark"),("46","Sweden"),("47","Norway"),
    ("48","Poland"),("49","Germany"),
    ("500","Falkland Islands"),("501","Belize"),("502","Guatemala"),("503","El Salvador"),
    ("504","Honduras"),("505","Nicaragua"),("506","Costa Rica"),("507","Panama"),
    ("508","Saint Pierre"),("509","Haiti"),("51","Peru"),("52","Mexico"),("53","Cuba"),
    ("54","Argentina"),("55","Brazil"),("56","Chile"),("57","Colombia"),("58","Venezuela"),
    ("590","Guadeloupe"),("591","Bolivia"),("592","Guyana"),("593","Ecuador"),
    ("594","French Guiana"),("595","Paraguay"),("596","Martinique"),("597","Suriname"),
    ("598","Uruguay"),("599","Curacao"),
    ("60","Malaysia"),("61","Australia"),("62","Indonesia"),("63","Philippines"),
    ("64","New Zealand"),("65","Singapore"),("66","Thailand"),
    ("670","Timor-Leste"),("672","Norfolk Island"),("673","Brunei"),("674","Nauru"),
    ("675","Papua New Guinea"),("676","Tonga"),("677","Solomon Islands"),("678","Vanuatu"),
    ("679","Fiji"),("680","Palau"),("682","Cook Islands"),("683","Niue"),("685","Samoa"),
    ("686","Kiribati"),("687","New Caledonia"),("688","Tuvalu"),("689","French Polynesia"),
    ("690","Tokelau"),("691","Micronesia"),("692","Marshall Islands"),
    ("7","Russia"),
    ("800","International"),
    ("81","Japan"),("82","South Korea"),("84","Vietnam"),("850","North Korea"),
    ("852","Hong Kong"),("853","Macau"),("855","Cambodia"),("856","Laos"),("86","China"),
    ("880","Bangladesh"),("886","Taiwan"),
    ("90","Turkey"),("91","India"),("92","Pakistan"),("93","Afghanistan"),("94","Sri Lanka"),
    ("95","Myanmar"),("960","Maldives"),("961","Lebanon"),("962","Jordan"),("963","Syria"),
    ("964","Iraq"),("965","Kuwait"),("966","Saudi Arabia"),("967","Yemen"),("968","Oman"),
    ("970","Palestine"),("971","United Arab Emirates"),("972","Israel"),("973","Bahrain"),
    ("974","Qatar"),("975","Bhutan"),("976","Mongolia"),("977","Nepal"),("98","Iran"),
    ("992","Tajikistan"),("993","Turkmenistan"),("994","Azerbaijan"),("995","Georgia"),
    ("996","Kyrgyzstan"),("998","Uzbekistan"),
    ("1","United States"),
]

SERVER_COUNTRY_MAP = {
    "lanka":"Sri Lanka","lk":"Sri Lanka","srilanka":"Sri Lanka",
    "india":"India","in":"India","ind":"India",
    "pak":"Pakistan","pk":"Pakistan","pakistan":"Pakistan",
    "nepal":"Nepal","np":"Nepal",
    "bd":"Bangladesh","bang":"Bangladesh","bangladesh":"Bangladesh",
    "ng":"Nigeria","nig":"Nigeria","nigeria":"Nigeria",
    "gh":"Ghana","ghana":"Ghana",
    "ph":"Philippines","phil":"Philippines","philippines":"Philippines",
    "my":"Malaysia","malaysia":"Malaysia",
    "id":"Indonesia","indo":"Indonesia","indonesia":"Indonesia",
    "vn":"Vietnam","viet":"Vietnam","vietnam":"Vietnam",
    "th":"Thailand","thai":"Thailand","thailand":"Thailand",
    "cn":"China","china":"China",
    "ru":"Russia","rus":"Russia","russia":"Russia",
    "ua":"Ukraine","ukr":"Ukraine","ukraine":"Ukraine",
    "tr":"Turkey","tur":"Turkey","turkey":"Turkey",
    "br":"Brazil","bra":"Brazil","brazil":"Brazil",
    "mx":"Mexico","mex":"Mexico","mexico":"Mexico",
    "co":"Colombia","col":"Colombia","colombia":"Colombia",
    "eg":"Egypt","egypt":"Egypt",
    "sa":"Saudi Arabia","ksa":"Saudi Arabia",
    "ae":"United Arab Emirates","uae":"United Arab Emirates","dubai":"United Arab Emirates",
    "ke":"Kenya","kenya":"Kenya",
    "tz":"Tanzania","tanzania":"Tanzania",
    "ug":"Uganda","uganda":"Uganda",
    "et":"Ethiopia","ethiopia":"Ethiopia",
    "za":"South Africa","rsa":"South Africa",
    "zw":"Zimbabwe","zimbabwe":"Zimbabwe",
    "cm":"Cameroon","cameroon":"Cameroon",
    "zm":"Zambia","zambia":"Zambia",
    "ma":"Morocco","morocco":"Morocco",
    "dz":"Algeria","algeria":"Algeria",
    "iq":"Iraq","iraq":"Iraq",
    "ir":"Iran","iran":"Iran",
    "kz":"Kazakhstan","kaz":"Kazakhstan","kazakhstan":"Kazakhstan",
    "uz":"Uzbekistan","uzbekistan":"Uzbekistan",
    "de":"Germany","ger":"Germany","germany":"Germany",
    "gb":"United Kingdom","uk":"United Kingdom","britain":"United Kingdom",
    "fr":"France","france":"France",
    "it":"Italy","italy":"Italy",
    "es":"Spain","spain":"Spain",
    "pl":"Poland","poland":"Poland",
    "jp":"Japan","japan":"Japan",
    "kr":"South Korea","korea":"South Korea",
    "mm":"Myanmar","myanmar":"Myanmar","burma":"Myanmar",
    "kh":"Cambodia","cambodia":"Cambodia",
    "lo":"Laos","laos":"Laos",
    "sn":"Senegal","senegal":"Senegal",
    "ci":"Ivory Coast","ivorycoast":"Ivory Coast",
    "tn":"Tunisia","tunisia":"Tunisia",
    "ly":"Libya","libya":"Libya",
    "sd":"Sudan","sudan":"Sudan",
    "rw":"Rwanda","rwanda":"Rwanda",
    "ao":"Angola","angola":"Angola",
    "mz":"Mozambique","mozambique":"Mozambique",
    "mg":"Madagascar","madagascar":"Madagascar",
    "bf":"Burkina Faso","burkinafaso":"Burkina Faso",
    "ml":"Mali","mali":"Mali",
    "ne":"Niger","niger":"Niger",
    "td":"Chad","chad":"Chad",
    "so":"Somalia","somalia":"Somalia",
    "cd":"DR Congo","drcongo":"DR Congo",
    "cg":"Congo","congo":"Congo",
}

# ══════════════════════════════════════════════════════════════════
# 100+ SERVICES WITH EMOJIS
# ══════════════════════════════════════════════════════════════════
SERVICE_KEYWORDS = {
    "WhatsApp":     ["whatsapp","wa.me","whats app","whatsapp code","whatsapp verification","wax.me"],
    "Telegram":     ["telegram","t.me","telegram code","telegrm"],
    "Facebook":     ["facebook","fb.com","meta","facebook code","fb code"],
    "Instagram":    ["instagram","igme","instagram code","ig code"],
    "Messenger":    ["messenger"],
    "Twitter":      ["twitter","x.com","twitter code"],
    "TikTok":       ["tiktok","tik tok"],
    "Snapchat":     ["snapchat","snap"],
    "YouTube":      ["youtube","yt.be"],
    "LinkedIn":     ["linkedin"],
    "Pinterest":    ["pinterest"],
    "Reddit":       ["reddit"],
    "Tumblr":       ["tumblr"],
    "Quora":        ["quora"],
    "Twitch":       ["twitch"],
    "Discord":      ["discord"],
    "Signal":       ["signal"],
    "Viber":        ["viber"],
    "IMO":          ["imo","imo.im"],
    "Line":         ["line app","line:","line code"],
    "WeChat":       ["wechat","weixin"],
    "VK":           ["vk","vkontakte"],
    "Skype":        ["skype"],
    "Zoom":         ["zoom"],
    "Teams":        ["microsoft teams","msteams"],
    "Google":       ["google","gmail","goog","google code"],
    "Yahoo":        ["yahoo"],
    "Microsoft":    ["microsoft","outlook","live.com","hotmail"],
    "Apple":        ["apple","icloud","itunes","apple id"],
    "Amazon":       ["amazon","aws"],
    "Netflix":      ["netflix"],
    "Spotify":      ["spotify"],
    "Disney":       ["disney","disney+"],
    "Hulu":         ["hulu"],
    "HBO":          ["hbo","max.com"],
    "Paramount":    ["paramount"],
    "Prime":        ["prime video","primevideo","amazon prime"],
    "SoundCloud":   ["soundcloud"],
    "Deezer":       ["deezer"],
    "Tidal":        ["tidal"],
    "Shazam":       ["shazam"],
    "PayPal":       ["paypal"],
    "Stripe":       ["stripe"],
    "Square":       ["square"],
    "Cash App":     ["cash app","cashapp"],
    "Venmo":        ["venmo"],
    "Zelle":        ["zelle"],
    "Wise":         ["wise","transferwise"],
    "Revolut":      ["revolut"],
    "N26":          ["n26"],
    "Monzo":        ["monzo"],
    "Chime":        ["chime"],
    "Robinhood":    ["robinhood"],
    "Binance":      ["binance"],
    "Coinbase":     ["coinbase"],
    "KuCoin":       ["kucoin"],
    "Bybit":        ["bybit"],
    "OKX":          ["okx"],
    "Huobi":        ["huobi"],
    "Kraken":       ["kraken"],
    "MetaMask":     ["metamask"],
    "Trust Wallet": ["trust wallet","trustwallet"],
    "Crypto.com":   ["crypto.com"],
    "Gemini":       ["gemini"],
    "Steam":        ["steam"],
    "Epic Games":   ["epic games","epicgames"],
    "PlayStation":  ["playstation","psn"],
    "Xbox":         ["xbox"],
    "Roblox":       ["roblox"],
    "Fortnite":     ["fortnite"],
    "PUBG":         ["pubg","battlegrounds"],
    "Genshin":      ["genshin"],
    "Clash":        ["clash of","clash royale"],
    "Uber":         ["uber"],
    "Lyft":         ["lyft"],
    "Bolt":         ["bolt"],
    "Grab":         ["grab"],
    "Ola":          ["ola cab","olacabs"],
    "Careem":       ["careem"],
    "inDrive":      ["indrive"],
    "Airbnb":       ["airbnb"],
    "Booking.com":  ["booking.com"],
    "Expedia":      ["expedia"],
    "Hotels.com":   ["hotels.com"],
    "Agoda":        ["agoda"],
    "Swiggy":       ["swiggy"],
    "Zomato":       ["zomato"],
    "Foodpanda":    ["foodpanda"],
    "DoorDash":     ["doordash"],
    "UberEats":     ["ubereats","uber eats"],
    "Rappi":        ["rappi"],
    "Bykea":        ["bykea"],
    "Pathao":       ["pathao"],
    "Shohoz":       ["shohoz"],
    "Daraz":        ["daraz"],
    "Jumia":        ["jumia"],
    "Konga":        ["konga"],
    "Flipkart":     ["flipkart"],
    "Meesho":       ["meesho"],
    "Myntra":       ["myntra"],
    "Alibaba":      ["alibaba"],
    "AliExpress":   ["aliexpress"],
    "JD.com":       ["jd.com","jingdong"],
    "Lazada":       ["lazada"],
    "Shopee":       ["shopee"],
    "Tokopedia":    ["tokopedia"],
    "eBay":         ["ebay"],
    "Etsy":         ["etsy"],
    "Walmart":      ["walmart"],
    "Nike":         ["nike"],
    "Adidas":       ["adidas"],
    "Shein":        ["shein"],
    "Zara":         ["zara"],
    "H&M":          ["h&m","hm.com"],
    "ASOS":         ["asos"],
    "Farfetch":     ["farfetch"],
    "Indeed":       ["indeed"],
    "Upwork":       ["upwork"],
    "Fiverr":       ["fiverr"],
    "Freelancer":   ["freelancer"],
    "Toptal":       ["toptal"],
    "Glassdoor":    ["glassdoor"],
    "Tinder":       ["tinder"],
    "Bumble":       ["bumble"],
    "Hinge":        ["hinge"],
    "Grindr":       ["grindr"],
    "OkCupid":      ["okcupid"],
    "Badoo":        ["badoo"],
    "OnlyFans":     ["onlyfans"],
    "Patreon":      ["patreon"],
    "ProtonMail":   ["protonmail","proton"],
    "Zoho":         ["zoho"],
    "Dropbox":      ["dropbox"],
    "OneDrive":     ["onedrive"],
    "Notion":       ["notion"],
    "Slack":        ["slack"],
    "Asana":        ["asana"],
    "Trello":       ["trello"],
    "Jira":         ["jira"],
    "GitHub":       ["github"],
    "GitLab":       ["gitlab"],
    "Nykaa":        ["nykaa"],
    "BigBasket":    ["bigbasket"],
    "bKash":        ["bkash"],
    "Nagad":        ["nagad"],
    "JazzCash":     ["jazzcash"],
    "Easypaisa":    ["easypaisa"],
    "mPesa":        ["m-pesa","mpesa"],
    "Airtel Money": ["airtel money"],
    "MTN MoMo":     ["momo","mtn money"],
    "ShareChat":    ["sharechat"],
    "Josh":         ["josh"],
    "Chingari":     ["chingari"],
    "Hike":         ["hike"],
    "Truecaller":   ["truecaller"],
    "PhonePe":      ["phonepe"],
    "GPay":         ["gpay","google pay"],
    "Paytm":        ["paytm"],
    "BharatPe":     ["bharatpe"],
    "MoMo":         ["momo"],
    "OPay":         ["opay"],
    "PalmPay":      ["palmpay"],
    "Wave":         ["wave"],
    "Flutterwave":  ["flutterwave"],
    "Paystack":     ["paystack"],
    "GCash":        ["gcash"],
    "Maya":         ["maya","paymaya"],
    "Dana":         ["dana"],
    "OVO":          ["ovo"],
    "LinkAja":      ["linkaja"],
    "GoPay":        ["gopay"],
    "ShopeePay":    ["shopeepay"],
    "Unknown":      [],
}

SERVICE_EMOJIS = {
    "WhatsApp":"🟢","Telegram":"✈️","Facebook":"📘","Instagram":"📸",
    "Messenger":"💬","Twitter":"🐦","TikTok":"🎵","Snapchat":"👻",
    "YouTube":"▶️","LinkedIn":"💼","Pinterest":"📌","Reddit":"👽",
    "Twitch":"📺","Discord":"🗨️","Signal":"🔐","Viber":"📞",
    "IMO":"💬","Line":"💚","WeChat":"💬","VK":"🌐","Skype":"📞",
    "Zoom":"📹","Teams":"🟣","Google":"🔍","Yahoo":"🟣","Microsoft":"🪟",
    "Apple":"🍏","Amazon":"🛒","Netflix":"🎬","Spotify":"🎶","Disney":"🏰",
    "Hulu":"🟩","HBO":"👁️","Paramount":"⭐","Prime":"📦","SoundCloud":"🔶",
    "Deezer":"🟠","Tidal":"🔵","Shazam":"🎵",
    "PayPal":"💰","Stripe":"💳","Square":"⬛","Cash App":"💵","Venmo":"💸",
    "Zelle":"🔵","Wise":"🌐","Revolut":"🔷","N26":"🔲","Monzo":"🔴",
    "Chime":"🟢","Robinhood":"🟢",
    "Binance":"🟡","Coinbase":"🔵","KuCoin":"🟢","Bybit":"📈","OKX":"🟠",
    "Huobi":"🔵","Kraken":"🟣","MetaMask":"🦊","Trust Wallet":"👛",
    "Crypto.com":"🔵","Gemini":"🔷",
    "Steam":"🎮","Epic Games":"🕹️","PlayStation":"🎮","Xbox":"🟢",
    "Roblox":"🟥","Fortnite":"🎯","PUBG":"🎯","Genshin":"⚔️","Clash":"⚔️",
    "Uber":"⬛","Lyft":"🩷","Bolt":"⚡","Grab":"🟢","Ola":"🟡",
    "Careem":"🟢","inDrive":"⚫","Airbnb":"🟥","Booking.com":"🔵",
    "Expedia":"💛","Hotels.com":"🔴","Agoda":"🔴",
    "Swiggy":"🟠","Zomato":"🔴","Foodpanda":"🩷","DoorDash":"🔴","UberEats":"⬛",
    "Rappi":"🔴","Bykea":"🟢","Pathao":"🔴","Shohoz":"🔴",
    "Daraz":"🟠","Jumia":"🟠","Konga":"🟢","Flipkart":"🔵","Meesho":"\U0001f7e3",
    "Myntra":"🩷","Alibaba":"🟠","AliExpress":"🔴","JD.com":"🔴","Lazada":"🟣",
    "Shopee":"🟠","Tokopedia":"🟢","eBay":"🔵","Etsy":"🟠","Walmart":"🔵",
    "Nike":"⚫","Adidas":"⚫","Shein":"⬛","Zara":"⚫","H&M":"🔴",
    "ASOS":"⚫","Farfetch":"⚫",
    "Indeed":"🔵","Upwork":"🟢","Fiverr":"🟢","Freelancer":"🔵",
    "Tinder":"🔥","Bumble":"🐝","Hinge":"🌸","Grindr":"😈",
    "OkCupid":"💙","Badoo":"🔵","OnlyFans":"🔞","Patreon":"🟠",
    "ProtonMail":"🔐","Zoho":"📬","Dropbox":"🔵","OneDrive":"🔵",
    "Notion":"⬛","Slack":"💬","Asana":"🟥","Trello":"🔵","Jira":"🔵","GitHub":"🐙",
    "bKash":"💚","Nagad":"🟠","JazzCash":"💛","Easypaisa":"🟩","mPesa":"🟢",
    "Airtel Money":"🔴","MTN MoMo":"🟡",
    "ShareChat":"🟠","Josh":"🔴","Chingari":"🔴","Hike":"🔵",
    "Truecaller":"🔵","PhonePe":"🟣","GPay":"🔵","Paytm":"🔵","BharatPe":"🔵",
    "OPay":"🟢","PalmPay":"🟢","Wave":"🔵","Flutterwave":"🟠","Paystack":"🔵",
    "GCash":"🔵","Maya":"🟣","Dana":"🔵","OVO":"🟣","LinkAja":"🔴",
    "GoPay":"🟢","ShopeePay":"🟠",
    "Unknown":"❓",
}

# ══════════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════════
def load_json(fp, default):
    if not os.path.exists(fp): return default
    try:
        with open(fp) as f: return json.load(f)
    except: return default

def save_json(fp, data):
    with open(fp, 'w') as f: json.dump(data, f, indent=2)

def detect_country_from_server(raw: str) -> str:
    s = raw.lower().replace("-"," ").replace("_"," ").strip()
    parts = s.split()
    for part in parts:
        if part in SERVER_COUNTRY_MAP:
            return SERVER_COUNTRY_MAP[part]
        for k, v in SERVER_COUNTRY_MAP.items():
            if part.startswith(k) or k.startswith(part): return v
    return ""

def detect_country_from_phone(phone: str) -> str:
    pc = phone.replace("+","").replace(" ","").replace("-","")
    for pfx, cn in sorted(PHONE_PREFIXES, key=lambda x: -len(x[0])):
        if pc.startswith(pfx): return cn
    return "Unknown Country"

def extract_otp(sms: str) -> str:
    """Extract OTP/verification code from SMS. Tries many patterns."""
    s = sms.replace("\n", " ").replace("\r", " ").strip()
    patterns = [
        # WhatsApp dashed format: 916-329
        r'(\d{3}-\d{3})(?:[nN\s]|$)',
        # "code is 123456" / "OTP: 123456" / "PIN: 1234"
        r'(?:verification\s+)?(?:code|otp|pin|password|passcode|token)[^\d]{0,15}(\d{4,8})',
        # "123456 is your" / "123456 is the"
        r'(\d{4,8})\s+is\s+(?:your|the)',
        # "your code: 123456" / "your OTP is 123456"
        r'your\s+(?:verification\s+)?(?:code|otp|pin)[^\d]{0,15}(\d{4,8})',
        # "use 123456" / "enter 123456"
        r'(?:use|enter|input|type)[^\d]{0,10}(\d{4,8})',
        # ": 123456" at end or followed by space/punctuation
        r'[:\-]\s*(\d{4,8})(?:\s|\.|,|$)',
        # "is 123456" standalone
        r'\bis\s+(\d{4,8})\b',
        # Exact 6-digit standalone
        r'\b(\d{6})\b',
        # Any 4-8 digit standalone
        r'\b(\d{4,8})\b',
        # Dashed format fallback
        r'\b(\d{3}-\d{3})\b',
    ]
    for pat in patterns:
        m = re.search(pat, s, re.IGNORECASE)
        if m:
            result = m.group(1).strip()
            if result and result != "0":
                return result
    # Last resort: find any sequence of 4-8 digits
    digits = re.findall(r'\d{4,8}', s)
    if digits:
        # Prefer 6-digit codes
        six = [d for d in digits if len(d) == 6]
        if six: return six[0]
        return digits[0]
    return "N/A"

def mask_number(phone: str) -> str:
    """Mask middle digits of phone number. +234702***6860"""
    p = phone.strip()
    # Remove + for processing
    has_plus = p.startswith("+")
    digits = p.lstrip("+")
    if len(digits) <= 6:
        return phone  # Too short to mask
    # Keep first 4 + last 4, mask middle with ***
    visible_start = 4
    visible_end   = 4
    masked_count  = len(digits) - visible_start - visible_end
    if masked_count <= 0:
        return phone
    masked = digits[:visible_start] + "***" + digits[-visible_end:]
    return ("+" if has_plus else "") + masked

def detect_service(sms: str) -> str:
    low = sms.lower()
    if any(k in low for k in SERVICE_KEYWORDS["WhatsApp"]):
        return "WhatsApp"
    for sn, kws in SERVICE_KEYWORDS.items():
        if sn == "WhatsApp": continue
        if kws and any(k in low for k in kws):
            return sn
    return "Unknown"

def get_all_chats():
    saved    = load_json(CHAT_IDS_FILE, [])
    groups   = load_json(GROUPS_FILE, [])
    channels = load_json(CHANNELS_FILE, [])
    return list(set(INITIAL_CHAT_IDS + saved + groups + channels))

# ══════════════════════════════════════════════════════════════════
# ADMIN KEYBOARD
# ══════════════════════════════════════════════════════════════════
def get_admin_keyboard():
    keyboard = [
        [KeyboardButton("➕ Add Number API"),  KeyboardButton("📋 Number API List")],
        [KeyboardButton("🌐 Add SMS API"),      KeyboardButton("📡 SMS API List")],
        [KeyboardButton("➕ Add Group"),        KeyboardButton("📁 Group List")],
        [KeyboardButton("📣 Add Channel"),      KeyboardButton("📺 Channel List")],
        [KeyboardButton("🔒 Add Force Join"),   KeyboardButton("📋 Force Join List")],
        [KeyboardButton("📄 Number List"),      KeyboardButton("🔗 Set Default Numbers API")],
        [KeyboardButton("📢 Broadcast"),        KeyboardButton("📊 System Status")],
        [KeyboardButton("🗑️ Delete")],
        [KeyboardButton("🌍 Back to Main")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_user_keyboard():
    return ReplyKeyboardMarkup([[KeyboardButton("📱 Available Numbers")]], resize_keyboard=True)

# ══════════════════════════════════════════════════════════════════
# FORCE JOIN CHECK — FIXED
# ══════════════════════════════════════════════════════════════════
# Built-in force join channels (always required)
BUILTIN_FORCE_JOIN = [
    ("📢 Main Channel",  "https://t.me/mr_miabhai",    "mr_miabhai"),
    ("📱 OTP Group",     "https://t.me/mrmiabhaiotp",  "mrmiabhaiotp"),
    ("💬 Support",       "https://t.me/mrmiabhaichat", "mrmiabhaichat"),
]

async def check_force_join(user_id: str, context) -> list:
    """
    Check built-in 3 channels + admin-added channels.
    Returns list of (label, url) tuples the user has NOT joined.
    IMPORTANT: Only block user if we CAN verify (bot must be admin in channel).
    If bot cannot check (not admin), show join button but DON'T block.
    """
    not_joined = []

    for label, url, username in BUILTIN_FORCE_JOIN:
        try:
            member = await context.bot.get_chat_member(
                chat_id=f"@{username}", user_id=int(user_id)
            )
            # Only block if confirmed NOT member
            if member.status in ["left", "kicked", "banned"]:
                not_joined.append((label, url))
            # status "member", "administrator", "creator" → joined ✅
        except Exception as e:
            err = str(e).lower()
            print(f"[ForceJoin] {username}: {e}")
            # Bot not admin in channel OR channel not found → SKIP (don't block user)
            # This prevents false-blocking when bot lacks admin rights
            if "chat not found" in err or "bot is not a member" in err or "forbidden" in err or "administrator" in err:
                pass  # Can't check → assume joined
            else:
                # Unknown error → show button but don't block
                pass

    # Check admin-added channels
    fj = load_json(FORCE_JOIN_FILE, [])
    for link in fj:
        try:
            part = link.rstrip("/").split("/")[-1]
            if part.startswith("+") or "joinchat" in link:
                continue
            cid = part if part.startswith("@") else "@" + part
            member = await context.bot.get_chat_member(chat_id=cid, user_id=int(user_id))
            if member.status in ["left", "kicked", "banned"]:
                not_joined.append((part.replace("@",""), link))
        except Exception as e:
            print(f"[ForceJoin extra] {link}: {e}")
    return not_joined

# ══════════════════════════════════════════════════════════════════
# SCREENSHOT-STYLE NUMBER DISPLAY
# ══════════════════════════════════════════════════════════════════
async def send_number_display(context, chat_id: str, country: str, user_id: str, message_id=None):
    """Show numbers exactly like the screenshot with colored copy buttons."""
    fp = os.path.join(NUMBERS_DIR, f"{country}.txt")
    if not os.path.exists(fp):
        await context.bot.send_message(chat_id=chat_id, text="❌ No numbers available for this country.")
        return

    try:
        with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [l.strip() for l in f if l.strip()]
    except:
        lines = []

    if not lines:
        await context.bot.send_message(chat_id=chat_id, text="📭 No numbers available.")
        return

    nums = random.sample(lines, min(3, len(lines)))
    flag = COUNTRY_FLAGS.get(country, '🌍')

    # Message text — like screenshot
    nums_text = "\n".join(f"📞 `{n}`" for n in nums)
    msg = (
        f"📱 *Your Numbers — {flag} {country}*\n\n"
        f"{nums_text}\n\n"
        f"⏳ *Waiting for OTP...*\n"
        f"🔔 Tap the number below to copy it!\n"
        f"_You will be notified here when OTP arrives._"
    )

    # Colored inline buttons (one per number) + Change Number + Change Country + OTP Group
    # Colors are simulated via emojis — Telegram doesn't support button colors but uses layout
    kb = [
        [InlineKeyboardButton(f"📋  {nums[0]}", callback_data=f"copy_{nums[0]}")],
        [InlineKeyboardButton(f"📋  {nums[1]}", callback_data=f"copy_{nums[1]}")] if len(nums) > 1 else [],
        [InlineKeyboardButton(f"📋  {nums[2]}", callback_data=f"copy_{nums[2]}")] if len(nums) > 2 else [],
        [
            InlineKeyboardButton("🔄 Change Number", callback_data=f"newnum_{country}"),
            InlineKeyboardButton("🌍 Change Country", callback_data="show_numbers_menu"),
        ],
        [InlineKeyboardButton("📱 OTP Group", url=OTP_GROUP_LINK)],
    ]
    # Remove empty rows
    kb = [row for row in kb if row]

    markup = InlineKeyboardMarkup(kb)

    try:
        if message_id:
            await context.bot.edit_message_text(
                chat_id=chat_id, message_id=message_id,
                text=msg, parse_mode='Markdown', reply_markup=markup
            )
        else:
            await context.bot.send_message(
                chat_id=chat_id, text=msg,
                parse_mode='Markdown', reply_markup=markup
            )
    except Exception as e:
        print(f"[send_number_display] {e}")
        await context.bot.send_message(
            chat_id=chat_id, text=msg,
            parse_mode='Markdown', reply_markup=markup
        )

# ══════════════════════════════════════════════════════════════════
# START COMMAND — FIXED FORCE JOIN
# ══════════════════════════════════════════════════════════════════
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user    = update.message.from_user
    user_id = str(user.id)
    chat_id = str(update.effective_chat.id)

    # Save user
    users = load_json(USERS_FILE, {})
    if user_id not in users:
        users[user_id] = user.username or user.first_name
        save_json(USERS_FILE, users)
        for admin in ADMIN_CHAT_IDS:
            try:
                await context.bot.send_message(
                    chat_id=admin,
                    text=f"🚨 *New User!*\n\n👤 {user.first_name}\n🆔 `{user_id}`\n@{user.username or 'None'}",
                    parse_mode='Markdown'
                )
            except: pass

    # Admin bypass force join
    if user_id in ADMIN_CHAT_IDS:
        await update.message.reply_text(
            "👑 *Welcome Admin!*", parse_mode="Markdown",
            reply_markup=get_admin_keyboard()
        )
        return

    # Force join check
    not_joined = await check_force_join(user_id, context)
    if not_joined:
        kb = []
        for label, url in not_joined:
            kb.append([InlineKeyboardButton(f"➡️ {label}", url=url)])
        kb.append([InlineKeyboardButton("✅ I Have Joined All — Verify", callback_data="verify_join")])
        await update.message.reply_text(
            "🔒 *Join these channels to use the bot:*\n\n"
            "Join the channels below, then press the *Verify* button.",
            parse_mode='Markdown',
            reply_markup=InlineKeyboardMarkup(kb)
        )
        return

    # Send user keyboard + numbers menu
    await update.message.reply_text(
        f"👋 *Welcome {user.first_name}!*\n\n📱 Select a country to get numbers:",
        parse_mode='Markdown',
        reply_markup=get_user_keyboard()
    )
    await send_numbers_menu(update, context, chat_id)

# ══════════════════════════════════════════════════════════════════
# NUMBERS MENU (Country list)
# ══════════════════════════════════════════════════════════════════
async def send_numbers_menu(update, context, target_chat_id):
    files = [f for f in os.listdir(NUMBERS_DIR) if f.endswith('.txt')]
    if not files:
        await context.bot.send_message(
            chat_id=target_chat_id,
            text="📭 No numbers available yet.\n\nAsk admin to upload numbers."
        )
        return
    keyboard = []
    row = []
    for i, file in enumerate(sorted(files)):
        country = file.replace('.txt', '')
        flag    = COUNTRY_FLAGS.get(country, '🌍')
        row.append(InlineKeyboardButton(f"{flag} {country}", callback_data=f"getnum_{country}"))
        if len(row) == 2:
            keyboard.append(row); row = []
    if row: keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🔄 Refresh", callback_data="show_numbers_menu")])
    await context.bot.send_message(
        chat_id=target_chat_id,
        text="🌍 *Select Your Country:*",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )

# ══════════════════════════════════════════════════════════════════
# HANDLE BUTTON TEXT
# ══════════════════════════════════════════════════════════════════
async def handle_button_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text    = update.message.text
    user_id = str(update.message.from_user.id)
    chat_id = str(update.message.chat.id)
    is_admin = user_id in ADMIN_CHAT_IDS

    if text == "📱 Available Numbers":
        await send_numbers_menu(update, context, chat_id); return

    if text == "🌍 Back to Main" and is_admin:
        await update.message.reply_text("👑 Admin Panel", reply_markup=get_admin_keyboard()); return

    if text == "➕ Add Number API" and is_admin:
        await update.message.reply_text("📡 Send:\n`/add_number_api <url>`", parse_mode='Markdown'); return

    if text == "📋 Number API List" and is_admin:
        apis = load_json(NUMBER_APIS_FILE, [])
        txt = f"📋 *Number APIs ({len(apis)}):*\n\n"
        if apis:
            for i, a in enumerate(apis, 1): txt += f"{i}. `{a}`\n"
        else:
            txt += "❌ No APIs\n\nAdd: `/add_number_api <url>`"
        await update.message.reply_text(txt, parse_mode='Markdown'); return

    if text == "🌐 Add SMS API" and is_admin:
        await update.message.reply_text("📡 Send:\n`/add_sms_api <url>`", parse_mode='Markdown'); return

    if text == "📡 SMS API List" and is_admin:
        apis = load_json(SMS_APIS_FILE, [])
        txt  = "📡 *SMS APIs:*\n\n🔧 *Built-in:*\n✅ Viewstats\n\n"
        txt += f"🌐 *Custom ({len(apis)}):*\n"
        if apis:
            for i, a in enumerate(apis, 1): txt += f"{i}. ✅ `{a}`\n"
        else:
            txt += "❌ No custom APIs\n\nAdd: `/add_sms_api <url>`"
        await update.message.reply_text(txt, parse_mode='Markdown'); return

    if text == "➕ Add Group" and is_admin:
        await update.message.reply_text("✏️ `/add_group <chat_id>`", parse_mode='Markdown'); return

    if text == "📁 Group List" and is_admin:
        groups = load_json(GROUPS_FILE, [])
        txt = f"📁 *OTP Groups ({len(groups)}):*\n\n"
        if groups:
            for i, g in enumerate(groups, 1): txt += f"{i}. `{g}`\n"
        else: txt += "❌ No groups"
        await update.message.reply_text(txt, parse_mode='Markdown'); return

    if text == "📣 Add Channel" and is_admin:
        await update.message.reply_text("✏️ `/add_channel <chat_id>`", parse_mode='Markdown'); return

    if text == "📺 Channel List" and is_admin:
        channels = load_json(CHANNELS_FILE, [])
        txt = f"📺 *Channels ({len(channels)}):*\n\n"
        if channels:
            for i, c in enumerate(channels, 1): txt += f"{i}. `{c}`\n"
        else: txt += "❌ No channels"
        await update.message.reply_text(txt, parse_mode='Markdown'); return

    if text == "🔒 Add Force Join" and is_admin:
        await update.message.reply_text("✏️ `/add_force_join <link>`", parse_mode='Markdown'); return

    if text == "📋 Force Join List" and is_admin:
        fj = load_json(FORCE_JOIN_FILE, [])
        txt = f"🔒 *Force Join ({len(fj)}):*\n\n"
        if fj:
            for i, f_ in enumerate(fj, 1): txt += f"{i}. {f_}\n"
        else: txt += "❌ No force join channels"
        await update.message.reply_text(txt, parse_mode='Markdown'); return

    if text == "📄 Number List" and is_admin:
        await send_numbers_menu(update, context, chat_id); return

    if text == "🔗 Set Default Numbers API" and is_admin:
        await update.message.reply_text("✏️ `/set_num_chat <chat_id>`", parse_mode='Markdown'); return

    if text == "📢 Broadcast" and is_admin:
        await update.message.reply_text("✏️ `/broadcast Your message`", parse_mode='Markdown'); return

    if text == "📊 System Status" and is_admin:
        uptime   = str(timedelta(seconds=int(time.time() - BOT_START_TIME)))
        users    = len(load_json(USERS_FILE, {}))
        sms      = len(load_json(STATE_FILE, []))
        groups   = load_json(GROUPS_FILE, [])
        channels = load_json(CHANNELS_FILE, [])
        sms_apis = load_json(SMS_APIS_FILE, [])
        num_apis = load_json(NUMBER_APIS_FILE, [])
        chats    = get_all_chats()
        fj       = load_json(FORCE_JOIN_FILE, [])
        files    = [f for f in os.listdir(NUMBERS_DIR) if f.endswith('.txt')]
        await update.message.reply_text(
            f"📊 *System Status*\n\n"
            f"⏱ Uptime: `{uptime}`\n"
            f"👥 Users: `{users}`\n"
            f"📨 SMS Processed: `{sms}`\n"
            f"📡 OTP Chats: `{len(chats)}`\n"
            f"📁 Groups: `{len(groups)}`\n"
            f"📺 Channels: `{len(channels)}`\n"
            f"🌐 SMS APIs: `{len(sms_apis)}`\n"
            f"📋 Number APIs: `{len(num_apis)}`\n"
            f"🔒 Force Join: `{len(fj)}`\n"
            f"🌍 Countries: `{len(files)}`",
            parse_mode='Markdown'
        ); return

    if text == "🗑️ Delete" and is_admin:
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🌐 SMS APIs",        callback_data="dlist_smsapi")],
            [InlineKeyboardButton("📋 Number APIs",     callback_data="dlist_numapi")],
            [InlineKeyboardButton("📁 Groups",          callback_data="dlist_groups")],
            [InlineKeyboardButton("📺 Channels",        callback_data="dlist_channels")],
            [InlineKeyboardButton("🔒 Force Join",      callback_data="dlist_forcejoin")],
            [InlineKeyboardButton("📂 Number Files",    callback_data="dlist_numfiles")],
            [InlineKeyboardButton("⚡ OTP Cache",       callback_data="dlist_otpcache")],
            [InlineKeyboardButton("💣 Delete Everything", callback_data="dlist_everything")],
            [InlineKeyboardButton("❌ Cancel",          callback_data="cancel_action")],
        ])
        await update.message.reply_text(
            "🗑️ *What to Delete?*\n\nSelect a category:",
            parse_mode='Markdown', reply_markup=kb
        ); return

# ══════════════════════════════════════════════════════════════════
# BUTTON CALLBACK — FIXED FORCE JOIN + SCREENSHOT UI
# ══════════════════════════════════════════════════════════════════
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query   = update.callback_query
    user_id = str(query.from_user.id)
    chat_id = str(query.message.chat.id)
    data    = query.data

    # ── Copy number — send as new message with monospace so user can tap-copy ──
    if data.startswith("copy_"):
        num = data[5:].strip()
        try:
            await query.answer("👆 Tap the number below to copy!", show_alert=False)
        except: pass
        try:
            copy_text = "📋 *Copy Number:*\n\n`" + num + "`\n\n👆 _Tap the number above to copy it!_"
            await context.bot.send_message(
                chat_id=chat_id,
                text=copy_text,
                parse_mode="Markdown"
            )
        except Exception as e:
            print(f"[Copy msg] {e}")
        return

    # ── cpn_ = copy number by index (avoids 64-char callback limit) ──
    if data.startswith("cpn_"):
        try:
            parts = data.split("_", 2)   # cpn_COUNTRY_INDEX
            country_key = parts[1]
            idx = int(parts[2])
            nums = context.user_data.get(f"nums_{country_key}", [])
            if idx < len(nums):
                num = nums[idx]
                await query.answer(f"✅ Number copied!", show_alert=False)
                copy_text = "📋 *Tap to Copy:*\n\n`" + num + "`\n\n👆 _Hold/tap number above to copy!_"
                await context.bot.send_message(chat_id=chat_id, text=copy_text, parse_mode="Markdown")
            else:
                await query.answer("❌ Number not found!", show_alert=True)
        except Exception as e:
            print(f"[cpn_] {e}")
            await query.answer("❌ Error!", show_alert=True)
        return

    # All other callbacks — silent answer first
    await query.answer()

    if data == "cancel_action":
        await query.edit_message_text("✅ Cancelled."); return

    # ── FORCE JOIN VERIFY ──
    if data == "verify_join":
        not_joined = await check_force_join(user_id, context)
        if not_joined:
            kb = []
            for label, url in not_joined:
                kb.append([InlineKeyboardButton(f"➡️ {label}", url=url)])
            kb.append([InlineKeyboardButton("✅ Verify Again", callback_data="verify_join")])
            await query.edit_message_text(
                "❌ *You haven't joined yet!*\n\nPlease join all channels then press Verify.",
                parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb)
            )
        else:
            # User passed force join — show numbers
            try:
                await query.edit_message_text(
                    "✅ *Verified! Welcome!*\n\nLoading numbers...",
                    parse_mode='Markdown'
                )
            except: pass
            await context.bot.send_message(
                chat_id=chat_id,
                text="📱 Select a country:",
                reply_markup=get_user_keyboard()
            )
            # Send numbers menu as new message
            files = [f for f in os.listdir(NUMBERS_DIR) if f.endswith('.txt')]
            if files:
                keyboard = []
                row = []
                for i, file in enumerate(sorted(files)):
                    country = file.replace('.txt', '')
                    flag    = COUNTRY_FLAGS.get(country, '🌍')
                    row.append(InlineKeyboardButton(f"{flag} {country}", callback_data=f"getnum_{country}"))
                    if len(row) == 2:
                        keyboard.append(row); row = []
                if row: keyboard.append(row)
                keyboard.append([InlineKeyboardButton("🔄 Refresh", callback_data="show_numbers_menu")])
                await context.bot.send_message(
                    chat_id=chat_id,
                    text="🌍 *Select Your Country:*",
                    reply_markup=InlineKeyboardMarkup(keyboard),
                    parse_mode='Markdown'
                )
            else:
                await context.bot.send_message(chat_id=chat_id, text="📭 No numbers available yet.")
        return

    # ── DELETE LIST ──
    if data == "dlist_smsapi" and user_id in ADMIN_CHAT_IDS:
        apis = load_json(SMS_APIS_FILE, [])
        if not apis:
            await query.edit_message_text("📭 No SMS APIs."); return
        kb = [[InlineKeyboardButton(f"🗑️ {i+1}. {a[:55]}", callback_data=f"del_smsapi_{i}")] for i, a in enumerate(apis)]
        kb.append([InlineKeyboardButton("🗑️ Delete All SMS APIs", callback_data="delall_smsapi")])
        kb.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")])
        await query.edit_message_text("🌐 *Which SMS API to delete?*", parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb)); return

    if data == "dlist_numapi" and user_id in ADMIN_CHAT_IDS:
        apis = load_json(NUMBER_APIS_FILE, [])
        if not apis:
            await query.edit_message_text("📭 No Number APIs."); return
        kb = [[InlineKeyboardButton(f"🗑️ {i+1}. {a[:55]}", callback_data=f"del_numapi_{i}")] for i, a in enumerate(apis)]
        kb.append([InlineKeyboardButton("🗑️ Delete All", callback_data="delall_numapi")])
        kb.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")])
        await query.edit_message_text("📋 *Which Number API?*", parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb)); return

    if data == "dlist_groups" and user_id in ADMIN_CHAT_IDS:
        groups = load_json(GROUPS_FILE, [])
        if not groups:
            await query.edit_message_text("📭 No groups."); return
        kb = [[InlineKeyboardButton(f"🗑️ {i+1}. {g}", callback_data=f"del_group_{i}")] for i, g in enumerate(groups)]
        kb.append([InlineKeyboardButton("🗑️ Delete All", callback_data="delall_groups")])
        kb.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")])
        await query.edit_message_text("📁 *Which Group?*", parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb)); return

    if data == "dlist_channels" and user_id in ADMIN_CHAT_IDS:
        channels = load_json(CHANNELS_FILE, [])
        if not channels:
            await query.edit_message_text("📭 No channels."); return
        kb = [[InlineKeyboardButton(f"🗑️ {i+1}. {c}", callback_data=f"del_channel_{i}")] for i, c in enumerate(channels)]
        kb.append([InlineKeyboardButton("🗑️ Delete All", callback_data="delall_channels")])
        kb.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")])
        await query.edit_message_text("📺 *Which Channel?*", parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb)); return

    if data == "dlist_forcejoin" and user_id in ADMIN_CHAT_IDS:
        fj = load_json(FORCE_JOIN_FILE, [])
        if not fj:
            await query.edit_message_text("📭 No force join."); return
        kb = [[InlineKeyboardButton(f"🗑️ {i+1}. {f_[:55]}", callback_data=f"del_fj_{i}")] for i, f_ in enumerate(fj)]
        kb.append([InlineKeyboardButton("🗑️ Delete All", callback_data="delall_forcejoin")])
        kb.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")])
        await query.edit_message_text("🔒 *Which Force Join?*", parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb)); return

    if data == "dlist_numfiles" and user_id in ADMIN_CHAT_IDS:
        files = [f for f in os.listdir(NUMBERS_DIR) if f.endswith('.txt')] if os.path.exists(NUMBERS_DIR) else []
        if not files:
            await query.edit_message_text("📭 No number files."); return
        kb = [[InlineKeyboardButton(
            f"🗑️ {COUNTRY_FLAGS.get(f.replace('.txt',''),'🌍')} {f.replace('.txt','')}",
            callback_data=f"del_numfile_{f.replace('.txt','')}"
        )] for f in sorted(files)]
        kb.append([InlineKeyboardButton("🗑️ Delete All Files", callback_data="delall_numfiles")])
        kb.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")])
        await query.edit_message_text("📂 *Which file to delete?*", parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb)); return

    if data == "dlist_otpcache" and user_id in ADMIN_CHAT_IDS:
        save_json(STATE_FILE, []); sent_messages.clear()
        await query.edit_message_text("✅ OTP Cache cleared!\n⚡ Only new OTPs will come now."); return

    if data == "dlist_everything" and user_id in ADMIN_CHAT_IDS:
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("💣 Yes, Delete Everything!", callback_data="confirm_del_all")],
            [InlineKeyboardButton("❌ Cancel", callback_data="cancel_action")]
        ])
        await query.edit_message_text("⚠️ *Delete EVERYTHING?\nThis action cannot be undone!*", parse_mode='Markdown', reply_markup=kb); return

    if data == "confirm_del_all" and user_id in ADMIN_CHAT_IDS:
        save_json(SMS_APIS_FILE, []); save_json(NUMBER_APIS_FILE, [])
        save_json(GROUPS_FILE, []); save_json(CHANNELS_FILE, [])
        save_json(FORCE_JOIN_FILE, []); save_json(STATE_FILE, [])
        sent_messages.clear()
        cnt = 0
        if os.path.exists(NUMBERS_DIR):
            for f in os.listdir(NUMBERS_DIR):
                if f.endswith('.txt'): os.remove(os.path.join(NUMBERS_DIR, f)); cnt += 1
        await query.edit_message_text(
            f"💣 *Everything Deleted!*\n\n✅ SMS APIs\n✅ Number APIs\n✅ Groups\n✅ Channels\n✅ Force Join\n✅ OTP Cache\n✅ {cnt} Number Files",
            parse_mode='Markdown'
        ); return

    # ── Individual deletes ──
    if data.startswith("del_smsapi_") and user_id in ADMIN_CHAT_IDS:
        idx = int(data.split("_")[2]); apis = load_json(SMS_APIS_FILE, [])
        if idx < len(apis):
            removed = apis.pop(idx); save_json(SMS_APIS_FILE, apis)
            save_json(STATE_FILE, []); sent_messages.clear()
            await query.edit_message_text(f"✅ Deleted:\n`{removed}`\n⚡ Cache cleared.", parse_mode='Markdown')
        return

    if data.startswith("del_numapi_") and user_id in ADMIN_CHAT_IDS:
        idx = int(data.split("_")[2]); apis = load_json(NUMBER_APIS_FILE, [])
        if idx < len(apis):
            removed = apis.pop(idx); save_json(NUMBER_APIS_FILE, apis)
            await query.edit_message_text(f"✅ Deleted:\n`{removed}`", parse_mode='Markdown')
        return

    if data.startswith("del_group_") and user_id in ADMIN_CHAT_IDS:
        idx = int(data.split("_")[2]); groups = load_json(GROUPS_FILE, [])
        if idx < len(groups):
            removed = groups.pop(idx); save_json(GROUPS_FILE, groups)
            save_json(STATE_FILE, []); sent_messages.clear()
            await query.edit_message_text(f"✅ Deleted:\n`{removed}`", parse_mode='Markdown')
        return

    if data.startswith("del_channel_") and user_id in ADMIN_CHAT_IDS:
        idx = int(data.split("_")[2]); channels = load_json(CHANNELS_FILE, [])
        if idx < len(channels):
            removed = channels.pop(idx); save_json(CHANNELS_FILE, channels)
            save_json(STATE_FILE, []); sent_messages.clear()
            await query.edit_message_text(f"✅ Deleted:\n`{removed}`", parse_mode='Markdown')
        return

    if data.startswith("del_fj_") and user_id in ADMIN_CHAT_IDS:
        idx = int(data.split("_")[2]); fj = load_json(FORCE_JOIN_FILE, [])
        if idx < len(fj):
            removed = fj.pop(idx); save_json(FORCE_JOIN_FILE, fj)
            await query.edit_message_text(f"✅ Deleted:\n{removed}", parse_mode='Markdown')
        return

    if data.startswith("del_numfile_") and user_id in ADMIN_CHAT_IDS:
        country = data[len("del_numfile_"):]
        fp = os.path.join(NUMBERS_DIR, f"{country}.txt")
        if os.path.exists(fp): os.remove(fp)
        await query.edit_message_text(f"✅ {country} numbers deleted!"); return

    if data == "delall_smsapi" and user_id in ADMIN_CHAT_IDS:
        save_json(SMS_APIS_FILE, []); save_json(STATE_FILE, []); sent_messages.clear()
        await query.edit_message_text("✅ All SMS APIs deleted!\n⚡ Cache cleared."); return

    if data == "delall_numapi" and user_id in ADMIN_CHAT_IDS:
        save_json(NUMBER_APIS_FILE, [])
        await query.edit_message_text("✅ All Number APIs deleted!"); return

    if data == "delall_groups" and user_id in ADMIN_CHAT_IDS:
        save_json(GROUPS_FILE, []); save_json(STATE_FILE, []); sent_messages.clear()
        await query.edit_message_text("✅ All Groups deleted!\n⚡ Cache cleared."); return

    if data == "delall_channels" and user_id in ADMIN_CHAT_IDS:
        save_json(CHANNELS_FILE, []); save_json(STATE_FILE, []); sent_messages.clear()
        await query.edit_message_text("✅ All Channels deleted!\n⚡ Cache cleared."); return

    if data == "delall_forcejoin" and user_id in ADMIN_CHAT_IDS:
        save_json(FORCE_JOIN_FILE, [])
        await query.edit_message_text("✅ All Force Join deleted!"); return

    if data == "delall_numfiles" and user_id in ADMIN_CHAT_IDS:
        cnt = 0
        if os.path.exists(NUMBERS_DIR):
            for f in os.listdir(NUMBERS_DIR):
                if f.endswith('.txt'): os.remove(os.path.join(NUMBERS_DIR, f)); cnt += 1
        await query.edit_message_text(f"✅ {cnt} Number Files deleted!"); return

    # ── Country menu ──
    if data == "show_numbers_menu":
        files = [f for f in os.listdir(NUMBERS_DIR) if f.endswith('.txt')]
        if not files:
            await query.answer("📭 No countries available!", show_alert=True); return
        keyboard = []
        row = []
        for i, file in enumerate(sorted(files)):
            country = file.replace('.txt', '')
            flag    = COUNTRY_FLAGS.get(country, '🌍')
            row.append(InlineKeyboardButton(f"{flag} {country}", callback_data=f"getnum_{country}"))
            if len(row) == 2:
                keyboard.append(row); row = []
        if row: keyboard.append(row)
        keyboard.append([InlineKeyboardButton("🔄 Refresh", callback_data="show_numbers_menu")])
        try:
            await query.edit_message_text(
                "🌍 *Select Country:*",
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
        except:
            await query.answer("✅ Refreshed!")
        return

    # ── Get / New numbers (screenshot style) ──
    if data.startswith("getnum_") or data.startswith("newnum_"):
        country = data[7:]
        fp = os.path.join(NUMBERS_DIR, f"{country}.txt")
        if not os.path.exists(fp):
            await query.answer("❌ Not available", show_alert=True); return
        try:
            with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
                lines = [l.strip() for l in f if l.strip()]
        except: lines = []
        if not lines:
            await query.answer("📭 No numbers available", show_alert=True); return

        nums = random.sample(lines, min(3, len(lines)))
        flag = COUNTRY_FLAGS.get(country, '🌍')

        nums_text = "\n".join(f"📞 `{n}`" for n in nums)
        msg = (
            f"📱 *Your Numbers — {flag} {country}*\n\n"
            f"{nums_text}\n\n"
            f"⏳ *Waiting for OTP...*\n"
            f"🔔 Tap a number below to copy it!\n"
            f"_You will be notified here when OTP arrives._"
        )

        # Build copy buttons + navigation
        # Store nums in context for retrieval, use index to avoid 64-char callback limit
        context.user_data[f"nums_{country}"] = nums
        kb = []
        for i, num in enumerate(nums):
            kb.append([InlineKeyboardButton(f"📋  {num}", callback_data=f"cpn_{country}_{i}")])
        kb.append([
            InlineKeyboardButton("🔄 Change Number", callback_data=f"newnum_{country}"),
            InlineKeyboardButton("🌍 Change Country", callback_data="show_numbers_menu"),
        ])
        kb.append([InlineKeyboardButton("📱 OTP Group", url=OTP_GROUP_LINK)])

        try:
            await query.edit_message_text(msg, parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb))
        except:
            await context.bot.send_message(
                chat_id=chat_id, text=msg,
                parse_mode='Markdown', reply_markup=InlineKeyboardMarkup(kb)
            )
        return

    if data.startswith("delnum_") and user_id in ADMIN_CHAT_IDS:
        country = data[7:]
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ Yes Delete", callback_data=f"del_numfile_{country}"),
             InlineKeyboardButton("❌ Cancel", callback_data="show_numbers_menu")]
        ])
        await query.edit_message_text(f"⚠️ Delete *{country}*?", parse_mode='Markdown', reply_markup=kb); return

# ══════════════════════════════════════════════════════════════════
# COMMANDS
# ══════════════════════════════════════════════════════════════════
async def add_sms_api_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args:
        await update.message.reply_text("❌ `/add_sms_api <url>`", parse_mode='Markdown'); return
    url = context.args[0].strip()
    if not url.startswith("http"):
        await update.message.reply_text("❌ Invalid URL! Must start with http."); return
    apis = load_json(SMS_APIS_FILE, [])
    if url in apis:
        await update.message.reply_text("⚠️ Already exists!"); return
    apis.append(url); save_json(SMS_APIS_FILE, apis)
    save_json(STATE_FILE, []); sent_messages.clear()
    await update.message.reply_text(
        f"✅ *SMS API Added!*\n\n`{url}`\n\n⚡ Cache cleared — only NEW OTPs will arrive!",
        parse_mode='Markdown'
    )

async def add_number_api_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args:
        await update.message.reply_text("❌ `/add_number_api <url>`", parse_mode='Markdown'); return
    url = context.args[0].strip()
    if not url.startswith("http"):
        await update.message.reply_text("❌ Invalid URL! Must start with http."); return
    apis = load_json(NUMBER_APIS_FILE, [])
    if url in apis:
        await update.message.reply_text("⚠️ Already exists!"); return
    apis.append(url); save_json(NUMBER_APIS_FILE, apis)
    await update.message.reply_text(f"✅ *Number API Added!*\n\n`{url}`", parse_mode='Markdown')

async def add_group_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args:
        await update.message.reply_text("❌ `/add_group <chat_id>`", parse_mode='Markdown'); return
    gid = context.args[0].strip()
    groups = load_json(GROUPS_FILE, [])
    if gid in groups:
        await update.message.reply_text("⚠️ Already exists!"); return
    groups.append(gid); save_json(GROUPS_FILE, groups)
    save_json(STATE_FILE, []); sent_messages.clear()
    await update.message.reply_text(
        f"✅ *Group Added!*\n\n`{gid}`\n\n📨 OTPs will be sent to this group!\n⚡ Cache cleared.",
        parse_mode='Markdown'
    )

async def add_channel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args:
        await update.message.reply_text("❌ `/add_channel <chat_id>`", parse_mode='Markdown'); return
    cid = context.args[0].strip()
    channels = load_json(CHANNELS_FILE, [])
    if cid in channels:
        await update.message.reply_text("⚠️ Already exists!"); return
    channels.append(cid); save_json(CHANNELS_FILE, channels)
    save_json(STATE_FILE, []); sent_messages.clear()
    await update.message.reply_text(
        f"✅ *Channel Added!*\n\n`{cid}`\n\n📨 OTPs will be sent to this channel!\n⚡ Cache cleared.",
        parse_mode='Markdown'
    )

async def add_force_join_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args:
        await update.message.reply_text("❌ `/add_force_join <link>`", parse_mode='Markdown'); return
    link = context.args[0].strip()
    fj = load_json(FORCE_JOIN_FILE, [])
    if link in fj:
        await update.message.reply_text("⚠️ Already exists!"); return
    fj.append(link); save_json(FORCE_JOIN_FILE, fj)
    await update.message.reply_text(
        f"✅ *Force Join Added!*\n\n{link}\n\n⚠️ Make sure the bot is an admin in that channel to verify membership!",
        parse_mode='Markdown'
    )

async def add_chat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args:
        await update.message.reply_text("❌ `/add_chat <chat_id>`", parse_mode='Markdown'); return
    cid = context.args[0]
    chats = load_json(CHAT_IDS_FILE, list(INITIAL_CHAT_IDS))
    if cid not in chats:
        chats.append(cid); save_json(CHAT_IDS_FILE, chats)
        save_json(STATE_FILE, []); sent_messages.clear()
        await update.message.reply_text(f"✅ Chat `{cid}` added!\n⚡ Cache cleared.", parse_mode='Markdown')
    else:
        await update.message.reply_text("⚠️ Already exists!")

async def remove_chat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args: return
    chats = load_json(CHAT_IDS_FILE, list(INITIAL_CHAT_IDS))
    if context.args[0] in chats:
        chats.remove(context.args[0]); save_json(CHAT_IDS_FILE, chats)
        await update.message.reply_text("✅ Removed!")

async def list_chats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    chats = get_all_chats()
    txt = f"📜 *All OTP Destinations ({len(chats)}):*\n\n"
    for i, c in enumerate(chats, 1): txt += f"{i}. `{c}`\n"
    await update.message.reply_text(txt, parse_mode='Markdown')

async def set_links_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.effective_user.id) not in ADMIN_CHAT_IDS: return
    if len(context.args) < 3: return
    cid = context.args[0]
    links = load_json(GROUP_LINKS_FILE, {})
    links[str(cid)] = {"main": context.args[1], "number": context.args[2]}
    save_json(GROUP_LINKS_FILE, links)
    await update.message.reply_text(f"✅ Links updated for `{cid}`!", parse_mode='Markdown')

async def set_num_chat_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args:
        await update.message.reply_text("❌ `/set_num_chat <chat_id>`", parse_mode='Markdown'); return
    save_json(NUMBERS_GROUP_FILE, {"target_chat": context.args[0]})
    await update.message.reply_text(f"✅ Numbers group set: `{context.args[0]}`", parse_mode='Markdown')

async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    msg = " ".join(context.args)
    if not msg:
        await update.message.reply_text("❌ `/broadcast <message>`", parse_mode='Markdown'); return
    users = load_json(USERS_FILE, {})
    sent, failed = 0, 0
    await update.message.reply_text(f"⏳ Broadcasting to {len(users)} users...")
    for uid in users:
        try:
            await context.bot.send_message(chat_id=str(uid), text=f"📢 *Broadcast Message:*\n\n{msg}", parse_mode='Markdown')
            sent += 1; await asyncio.sleep(0.1)
        except Exception as e:
            print(f"[Broadcast] Failed {uid}: {e}")
            failed += 1
    await update.message.reply_text(f"✅ Sent: *{sent}*\n❌ Failed: *{failed}*\n👥 Total: *{len(users)}*", parse_mode='Markdown')

async def numbers_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_numbers_menu(update, context, str(update.effective_chat.id))

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    doc = update.message.document
    if not doc.file_name.endswith('.txt'): return
    caption = update.message.caption or ""
    if caption.startswith("/upload_numbers") and len(caption.split(" ", 1)) > 1:
        await process_number_file(update, context, doc, caption.split(" ", 1)[1].strip()); return
    await update.message.reply_text("📁 File received!\nReply: `/upload_numbers <CountryName>`", parse_mode='Markdown')

async def upload_numbers_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not update.message.reply_to_message or not update.message.reply_to_message.document:
        await update.message.reply_text("❌ Please reply to a .txt file."); return
    if not context.args:
        await update.message.reply_text("❌ `/upload_numbers <Country>`", parse_mode='Markdown'); return
    await process_number_file(update, context, update.message.reply_to_message.document, " ".join(context.args))

async def process_number_file(update, context, doc, country):
    file = await context.bot.get_file(doc.file_id)
    fp = os.path.join(NUMBERS_DIR, f"{country}.txt")
    await file.download_to_drive(fp)
    try:
        with open(fp, 'r', encoding='utf-8') as f:
            count = len([l for l in f if l.strip()])
        flag = COUNTRY_FLAGS.get(country, '🌍')
        await update.message.reply_text(f"✅ *{count} numbers* saved for *{flag} {country}*!", parse_mode='Markdown')
        users = load_json(USERS_FILE, {})
        sent = 0
        for uid in users:
            if uid not in ADMIN_CHAT_IDS:
                try:
                    await context.bot.send_message(
                        chat_id=uid,
                        text=f"🔔 *New Numbers Available!*\n\n{flag} *{country}* — *{count}* numbers added!\n\nTap below to get numbers:",
                        parse_mode='Markdown',
                        reply_markup=InlineKeyboardMarkup([[
                            InlineKeyboardButton(f"{flag} Get {country} Numbers", callback_data=f"getnum_{country}")
                        ]])
                    )
                    sent += 1; await asyncio.sleep(0.05)
                except: pass
        await update.message.reply_text(f"📢 Notified *{sent}* users!", parse_mode='Markdown')
    except Exception as e:
        await update.message.reply_text(f"⚠️ Error: {e}")

async def grant_numbers_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args: return
    granted = load_json(GRANTED_NUMBERS_FILE, [])
    if context.args[0] not in granted:
        granted.append(context.args[0]); save_json(GRANTED_NUMBERS_FILE, granted)
    await update.message.reply_text(f"✅ Access granted: `{context.args[0]}`", parse_mode='Markdown')

async def revoke_numbers_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if str(update.message.from_user.id) not in ADMIN_CHAT_IDS: return
    if not context.args: return
    granted = load_json(GRANTED_NUMBERS_FILE, [])
    if context.args[0] in granted:
        granted.remove(context.args[0]); save_json(GRANTED_NUMBERS_FILE, granted)
    await update.message.reply_text(f"🚫 Access revoked: `{context.args[0]}`", parse_mode='Markdown')

# ══════════════════════════════════════════════════════════════════
# VIEWSTATS API
# ══════════════════════════════════════════════════════════════════
async def fetch_viewstats_sms():
    msgs = []
    try:
        async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, verify=False) as client:
            res = await client.get(VIEWSTATS_URL, params={"token": VIEWSTATS_TOKEN, "records": ""})
            if res.status_code != 200: return msgs
            items = res.json()
            if not isinstance(items, list): return msgs
            for item in items:
                if not isinstance(item, list) or len(item) < 3: continue
                phone = str(item[1]).strip()
                sms   = str(item[2]).strip().replace("\n", " ")
                dt    = str(item[3]).strip().replace("\\","") if len(item) > 3 else datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
                if not sms or not phone: continue
                uid     = f"vs_{phone}_{sms[:20]}"
                service = detect_service(sms)
                code    = extract_otp(sms)
                country = detect_country_from_phone(phone)
                flag    = COUNTRY_FLAGS.get(country, "🏴‍☠️")
                msgs.append({
                    "id": uid, "time": dt, "number": phone,
                    "country": country, "flag": flag,
                    "service": service, "code": code, "full_sms": sms
                })
    except Exception as e:
        print(f"[Viewstats] Error: {e}")
    return msgs

# ══════════════════════════════════════════════════════════════════
# MDR API FETCH (http://137.74.1.203)
# Format: {"status":"Success","records":N,"data":[{"datetime","number","cli","message"}]}
# ══════════════════════════════════════════════════════════════════
async def fetch_mdr_sms():
    """
    MDR API — http://137.74.1.203/crapi/reseller/mdr.php
    Token: QVVTREFPfkJHUE9J
    Response format: {"status":"Success","records":N,"data":[{"datetime","number","cli","message"}]}
    """
    msgs = []
    try:
        now      = datetime.now()
        fromdate = (now - timedelta(minutes=60)).strftime("%Y-%m-%d %H:%M:%S")
        todate   = now.strftime("%Y-%m-%d %H:%M:%S")
        params   = {
            "token":    MDR_API_TOKEN,
            "fromdate": fromdate,
            "todate":   todate,
            "records":  "200",
        }
        async with httpx.AsyncClient(
            timeout=15.0, follow_redirects=True, verify=False,
            headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
        ) as client:
            res = await client.get(MDR_API_URL, params=params)

        if res.status_code != 200:
            print(f"[MDR] HTTP {res.status_code}")
            return msgs

        # Try to parse JSON — sometimes it's wrapped
        text = res.text.strip()
        try:
            body = res.json()
        except Exception:
            print(f"[MDR] JSON error: {text[:100]}")
            return msgs

        # Handle different response formats
        data_list = []
        if isinstance(body, list):
            data_list = body
        elif isinstance(body, dict):
            # Check success
            status = str(body.get("status", body.get("Status", ""))).lower()
            if "error" in status or "fail" in status:
                print(f"[MDR] Error response: {body}")
                return msgs
            for k in ["data", "Data", "records", "messages", "sms", "list"]:
                if k in body and isinstance(body[k], list):
                    data_list = body[k]; break

        for item in data_list:
            if not isinstance(item, dict): continue
            phone   = str(item.get("number", item.get("phone", ""))).strip()
            sms_txt = str(item.get("message", item.get("sms", item.get("text", "")))).strip()
            cli     = str(item.get("cli", item.get("sender", item.get("from", "")))).strip()
            dt      = str(item.get("datetime", item.get("date", item.get("time", "")))).strip()
            if not phone or not sms_txt or sms_txt.lower() in ("none", "null", ""):
                continue
            if not dt:
                dt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # Clean HTML
            for old, new in [("&lt;","<"),("&gt;",">"),("&amp;","&"),("&quot;",'"'),("&#39;","'"),("<br>"," "),("<br/>"," ")]:
                sms_txt = sms_txt.replace(old, new)
            uid = f"mdr_{phone}_{sms_txt[:20]}_{dt}".replace(" ","_")
            # Detect service — check CLI first
            service = "Unknown"
            if cli and cli.lower() not in ("","null","none","sms","otp","msg","alert","notice","info"):
                cli_low = cli.lower()
                for sn in SERVICE_KEYWORDS:
                    if cli_low == sn.lower(): service = sn; break
                if service == "Unknown":
                    for sn, kws in SERVICE_KEYWORDS.items():
                        if kws and any(k in cli_low for k in kws): service = sn; break
            if service == "Unknown":
                service = detect_service(sms_txt)
            code    = extract_otp(sms_txt)
            country = detect_country_from_phone(phone)
            clean_c = country
            for k in COUNTRY_FLAGS:
                if k.lower() == country.lower(): clean_c = k; break
            flag = COUNTRY_FLAGS.get(clean_c, "🏴\u200d☠️")
            phone_fmt = "+" + phone if not phone.startswith("+") else phone
            msgs.append({"id": uid, "time": dt, "number": phone_fmt,
                         "country": clean_c, "flag": flag,
                         "service": service, "code": code, "full_sms": sms_txt})
        print(f"[MDR] ✅ {len(msgs)} records")
    except Exception as e:
        print(f"[MDR] Error: {e}")
    return msgs


async def fetch_sms_from_apis(client: httpx.AsyncClient):
    custom = load_json(SMS_APIS_FILE, [])
    if not custom: return []

    async def _call(url):
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, verify=False) as hc:
                r = await hc.get(url)
            if r.status_code != 200: return []
            return r.json()
        except Exception as e:
            print(f"[API] Error {url[:50]}: {e}"); return []

    results = await asyncio.gather(*[_call(u) for u in custom], return_exceptions=True)
    all_messages = []

    for data in results:
        if not data or isinstance(data, Exception): continue
        try:
            ml = []
            if isinstance(data, list): ml = data
            elif isinstance(data, dict):
                for k in ["data","messages","sms","items","records","result","list","aaData"]:
                    if k in data and isinstance(data[k], list): ml = data[k]; break
                if not ml:
                    for v in data.values():
                        if isinstance(v, list): ml = v; break
            if not ml: continue

            for item in ml:
                phone = "N/A"; sms_text = ""; country = ""
                dt = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')

                if isinstance(item, list):
                    if len(item) < 3: continue
                    raw0 = str(item[0]).strip()
                    if raw0 in ('0,0,0,0','0','','null'): continue
                    dt         = raw0
                    server_raw = str(item[1]).strip() if len(item) > 1 else ""
                    phone      = str(item[2]).strip() if len(item) > 2 else "N/A"
                    for si in [4, 5, 3, 6]:
                        if len(item) > si:
                            val = str(item[si]).strip()
                            if val and val.lower() not in ('none','null','') \
                               and not re.match(r'^[\$\d\.\s,]+$', val) \
                               and len(val) > 5:
                                sms_text = val; break
                    if not sms_text or phone in ("N/A",""): continue
                    country = detect_country_from_server(server_raw) or detect_country_from_phone(phone)
                    uid = f"api_{phone}_{sms_text[:15]}"

                elif isinstance(item, dict):
                    for k in ['number','phone','phone_number','sender','mobile','msisdn']:
                        if k in item and item[k]: phone = str(item[k]); break
                    for k in ['sms','message','full_sms','text','msg','body','content','otp_text']:
                        if k in item and item[k]: sms_text = str(item[k]); break
                    if not sms_text or sms_text.lower() in ('none','null',''): continue
                    dt = str(item.get('time', item.get('date', item.get('created_at', dt))))
                    cr = str(item.get('country', item.get('country_name', '')))
                    country = detect_country_from_server(cr) or detect_country_from_phone(phone)
                    uid = str(item['id']) if 'id' in item else f"api_{phone}_{sms_text[:15]}"
                else: continue

                if isinstance(item, dict) and item.get('code') and \
                   str(item.get('code','')).strip() not in ('','N/A','None','null'):
                    code = str(item['code']).strip()
                else:
                    code = extract_otp(sms_text)

                service = detect_service(sms_text)

                if not country or country == "Unknown Country":
                    country = detect_country_from_phone(phone)

                clean_c = country
                for k in COUNTRY_FLAGS:
                    if k.lower() == country.lower(): clean_c = k; break

                flag = COUNTRY_FLAGS.get(clean_c, "🏴‍☠️")
                all_messages.append({
                    "id": uid, "time": dt, "number": phone,
                    "country": clean_c, "flag": flag,
                    "service": service, "code": code, "full_sms": sms_text
                })
        except Exception as e:
            print(f"[API] Parse error: {e}"); continue
    return all_messages

# ══════════════════════════════════════════════════════════════════
# SEND OTP MESSAGE — 3 BUTTONS: MAIN CHANNEL, OTP GROUP, DEVELOPER
# ══════════════════════════════════════════════════════════════════
async def send_telegram_message(context: ContextTypes.DEFAULT_TYPE, chat_id: str, msg: dict):
    key = f"{chat_id}_{msg['id']}"
    if key in sent_messages: return False
    sent_messages.add(key)
    if len(sent_messages) > 10000:
        for x in list(sent_messages)[:5000]: sent_messages.discard(x)
    try:
        SERVICE_LOGOS = {
            "WhatsApp":"🟢 *WhatsApp*","Telegram":"✈️ *Telegram*","Facebook":"📘 *Facebook*",
            "Instagram":"📸 *Instagram*","Google":"🔍 *Google*","Gmail":"✉️ *Gmail*",
            "IMO":"💬 *IMO*","Snapchat":"👻 *Snapchat*","TikTok":"🎵 *TikTok*",
            "Twitter":"🐦 *Twitter*","Amazon":"🛒 *Amazon*","Netflix":"🎬 *Netflix*",
            "Spotify":"🎶 *Spotify*","Apple":"🍏 *Apple*","Microsoft":"🪟 *Microsoft*",
            "PayPal":"💰 *PayPal*","Binance":"🟡 *Binance*","Discord":"🗨️ *Discord*",
            "Uber":"⬛ *Uber*","LinkedIn":"💼 *LinkedIn*","YouTube":"▶️ *YouTube*",
            "Signal":"🔐 *Signal*","Viber":"📞 *Viber*","WeChat":"💬 *WeChat*",
            "VK":"🌐 *VK*","Steam":"🎮 *Steam*","Tinder":"🔥 *Tinder*",
            "Bumble":"🐝 *Bumble*","bKash":"💚 *bKash*","JazzCash":"💛 *JazzCash*",
            "Easypaisa":"🟩 *Easypaisa*","mPesa":"🟢 *M-Pesa*","GCash":"🔵 *GCash*",
            "PhonePe":"🟣 *PhonePe*","Paytm":"🔵 *Paytm*","GPay":"🔵 *GPay*",
        }
        emoji        = SERVICE_EMOJIS.get(msg['service'], '✨')
        service_logo = SERVICE_LOGOS.get(msg['service'], f"📱 *{msg['service']}*")
        clean_code   = str(msg['code']).replace(chr(92), '')
        clean_time   = str(msg['time']).replace(chr(92), '')
        clean_sms    = str(msg['full_sms']).replace(chr(92), '')
        clean_num    = mask_number(str(msg['number']).replace(chr(92), ''))
        try:
            parts = clean_time.split(' ')
            clean_time = f"{parts[0]} | {parts[1]}" if len(parts) >= 2 else clean_time
        except: pass

        text = (
            f"🔥 *MR MIA BHAI OTP* 🔥\n"
            f"━━━━━━━━━━━━━━━━━━━━\n\n"
            f"{service_logo} {emoji}\n"
            f"┃\n"
            f"┣ 🔑 *Code*    » `{clean_code}`\n"
            f"┣ 📱 *Number*  » `{clean_num}`\n"
            f"┣ 🌍 *Country* » {msg['country']} {msg['flag']}\n"
            f"┃\n"
            f"📩 {clean_sms}\n\n"
            f"⏰ `{clean_time}`\n"
            f"━━━━━━━━━━━━━━━━━━━━\n"
            f"💎 @mr\_miabhai"
        )

        # 3 buttons: Main Channel | PANEL | Developer
        markup = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("📢 Main Channel", url=MAIN_CHANNEL_LINK),
                InlineKeyboardButton("🚀 PANEL",        url=BOT_PANEL_LINK),
            ],
            [
                InlineKeyboardButton("💎 Developer", url=OWNER_TELEGRAM_LINK),
            ]
        ])

        try:
            await context.bot.send_message(
                chat_id=chat_id, text=text,
                parse_mode="Markdown", reply_markup=markup
            )
        except:
            plain = (
                f"🔥 MR MIA BHAI OTP 🔥\n\n"
                f"{msg['service']} {emoji}\n"
                f"Code: {clean_code}\n"
                f"Number: {clean_num}\n"
                f"Country: {msg['country']} {msg['flag']}\n\n"
                f"{clean_sms}\n\n"
                f"⏰ {clean_time}\n\n"
                f"💎 @mr_miabhai"
            )
            await context.bot.send_message(chat_id=chat_id, text=plain, reply_markup=markup)
        return True
    except Exception as e:
        print(f"❌ Send failed {chat_id}: {e}"); return False

# ══════════════════════════════════════════════════════════════════
# CHECK SMS JOB
# ══════════════════════════════════════════════════════════════════
async def check_sms_job(context: ContextTypes.DEFAULT_TYPE):
    async with httpx.AsyncClient(timeout=20.0, follow_redirects=True) as client:
        try:
            api_msgs, vs_msgs, mdr_msgs = await asyncio.gather(
                fetch_sms_from_apis(client),
                fetch_viewstats_sms(),
                fetch_mdr_sms()
            )
            seen = set(); messages = []
            for m in api_msgs + vs_msgs + mdr_msgs:
                if m["id"] not in seen:
                    seen.add(m["id"]); messages.append(m)
            if not messages: return

            processed_list = load_json(STATE_FILE, [])
            chats = get_all_chats()

            if len(processed_list) == 0:
                all_ids = [m["id"] for m in messages]
                save_json(STATE_FILE, all_ids[-5000:])
                print(f"[SMS] Init: {len(all_ids)} IDs marked. New OTPs will arrive from next cycle.")
                return

            processed = set(processed_list)
            new_processed = processed_list.copy()
            found_new = False
            for msg in reversed(messages):
                if msg["id"] not in processed:
                    found_new = True
                    for cid in chats:
                        await send_telegram_message(context, cid, msg)
                    processed.add(msg["id"])
                    new_processed.append(msg["id"])
            if found_new:
                save_json(STATE_FILE, new_processed[-5000:])
        except Exception as e:
            print(f"[SMS Job] Error: {e}")

# ══════════════════════════════════════════════════════════════════
# FLASK API
# ══════════════════════════════════════════════════════════════════
flask_app = Flask(__name__, static_folder='numbers_data')
CORS(flask_app)

@flask_app.route('/api/countries')
def get_countries():
    try:
        files = sorted([f.replace('.txt','') for f in os.listdir(NUMBERS_DIR) if f.endswith('.txt')])
        return jsonify({"countries": files})
    except Exception as e:
        return jsonify({"countries": [], "error": str(e)})

@flask_app.route('/api/numbers/<country>')
def get_numbers(country):
    try:
        fp = os.path.join(NUMBERS_DIR, f"{country}.txt")
        if not os.path.exists(fp): return jsonify({"numbers": [], "error": "Not found"})
        with open(fp, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [l.strip() for l in f if l.strip()]
        clean = []
        for line in lines:
            n = re.sub(r'^\d+\.\s*', '', line)
            n = re.sub(r'\s*-.*$', '', n).strip()
            if n: clean.append(n)
        random.shuffle(clean)
        return jsonify({"numbers": clean, "country": country, "total": len(clean)})
    except Exception as e:
        return jsonify({"numbers": [], "error": str(e)})

@flask_app.route('/health')
def health(): return jsonify({"status": "ok"})

def run_flask():
    flask_app.run(host='0.0.0.0', port=8080, debug=False, use_reloader=False)

# ══════════════════════════════════════════════════════════════════
# MAIN
# ══════════════════════════════════════════════════════════════════
def main():
    print("🚀 Bot starting...")
    t = threading.Thread(target=run_flask, daemon=True)
    t.start()
    print("🌐 Flask API on port 8080")

    app = Application.builder().token(YOUR_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start",          start_command))
    app.add_handler(CommandHandler("add_sms_api",    add_sms_api_command))
    app.add_handler(CommandHandler("add_number_api", add_number_api_command))
    app.add_handler(CommandHandler("add_group",      add_group_command))
    app.add_handler(CommandHandler("add_channel",    add_channel_command))
    app.add_handler(CommandHandler("add_force_join", add_force_join_command))
    app.add_handler(CommandHandler("add_chat",       add_chat_command))
    app.add_handler(CommandHandler("remove_chat",    remove_chat_command))
    app.add_handler(CommandHandler("list_chats",     list_chats_command))
    app.add_handler(CommandHandler("set_links",      set_links_command))
    app.add_handler(CommandHandler("set_num_chat",   set_num_chat_command))
    app.add_handler(CommandHandler("broadcast",      broadcast_command))
    app.add_handler(CommandHandler("grant_numbers",  grant_numbers_command))
    app.add_handler(CommandHandler("revoke_numbers", revoke_numbers_command))
    app.add_handler(CommandHandler("numbers",        numbers_command))
    app.add_handler(CommandHandler("upload_numbers", upload_numbers_command))

    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_button_text))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(CallbackQueryHandler(button_callback))

    app.job_queue.run_repeating(
        check_sms_job, interval=5, first=2,
        job_kwargs={"max_instances": 1, "misfire_grace_time": 10}
    )

    print("✅ Bot running!")
    app.run_polling()

if __name__ == "__main__":
    main()

