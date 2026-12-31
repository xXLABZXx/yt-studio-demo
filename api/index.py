#!/usr/bin/env python3
"""yt-studio-larp-dynamo clone - live demo backend.

Frontend (shell + hashed JS/CSS bundle) is byte-identical to the original site
and is fetched from it at request time. GET /api/youtube/channel mirrors the
original endpoint: the original backend is proxied first, and if it is
unreachable the canned responses captured on Dec 30, 2026 are served so the
demo keeps working. No keys, nothing to sign in to.
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request

from flask import Flask, Response, request

app = Flask(__name__, static_folder=None)

UPSTREAM = "https://yt-studio-larp-dynamo.ai.studio"
SHELL = '<!doctype html>\n<html lang="en" dir="ltr" color-version="v2_0" unified="">\n  <head>\n    <meta charset="UTF-8" />\n    <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n    <title>Channel dashboard - YouTube Studio</title>\n    <meta\n      name="description"\n      content="1:1 interactive YouTube Studio dashboard and creator suite with full inline editing, verification badge toggle, revenue customization, and real YouTube channel import."\n    />\n    <meta property="og:title" content="YouTube Studio" />\n    <meta\n      property="og:description"\n      content="1:1 interactive YouTube Studio dashboard and creator suite with full inline editing, verification badge toggle, revenue customization, and real YouTube channel import."\n    />\n    <meta property="og:type" content="website" />\n    <meta name="twitter:card" content="summary_large_image" />\n    <link rel="preconnect" href="https://fonts.googleapis.com" />\n    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n    <link\n      href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;700&family=Plus+Jakarta+Sans:wght@600;700&display=swap"\n      rel="stylesheet"\n    />\n    <script type="module" crossorigin src="/assets/index-C9NqrSg6.js"></script>\n    <link rel="stylesheet" crossorigin href="/assets/index-B2oVo7zJ.css">\n  </head>\n  <body>\n    <div id="root"></div>\n  </body>\n</html>\n'
CANNED = {'mrbeast': {'channelId': 'UCX6OQ3DkcsbYNE6H8uQQuVA', 'name': 'MrBeast', 'handle': '@MrBeast', 'description': "SUBSCRIBE FOR A COOKIE!\nNew MrBeast or MrBeast Gaming video every single Saturday at noon eastern time!\nAccomplishments:\n- Raised $20,000,000 To Plant 20,000,000 Trees\n- Removed 30,000,000 pounds of trash from the ocean\n- Helped 2,000 people walk again\n- Helped 1,000 blind people see\n- Helped 1,000 deaf people hear\n- Built wells in Africa\n- Built and gave away 100 houses\n- Adopted every dog in a shelter (twice)\n- Given millions to charity\n- Started my own snack company Feastables\n- Started my own software company Viewstats\n- Gave away a private island (twice)\n- Gave away 1 million meals\n- I counted to 100k\n- Ran a marathon in the world's largest shoes\n- Survived 50 hours in Antarctica\n- Recreated Squid Game in real life\n- Created the largest competition show with 1000 people (Beast Games)\n- Gave $5,000,000 to one person\n- Raised $40,000,000 To Bring Clean Water To Millions Of People\n- Granted 100+ Dream Wishes for Kids Fighting Cancer\n- Gave Away Another $5,000,000 On Beast Games S2\n", 'avatar': 'https://yt3.googleusercontent.com/nxYrc_1_2f77DoBadyxMTmv7ZpRZapHR5jbuYe7PlPd5cIRJxtNNEYyOC0ZsxaDyJJzXrnJiuDE=s900-c-k-c0x00ffffff-no-rj', 'banner': '', 'subscribers': 0, 'subscribersText': '0 subscribers', 'videoCount': 12, 'verified': True, 'videos': [{'id': 'Cpu37OcZkDs', 'title': 'Rock Paper Scissors Trapdoors', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/Cpu37OcZkDs/mqdefault.jpg', 'views': 111460029, 'duration': '0:00', 'publishedText': 'Dec 26, 2026', 'isShort': False}, {'id': '_ZUqEla8nko', 'title': 'Guess The Flag', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/_ZUqEla8nko/mqdefault.jpg', 'views': 276966517, 'duration': '0:00', 'publishedText': 'Dec 19, 2026', 'isShort': False}, {'id': 'eWpr7qU8hJs', 'title': 'Beast Games: Season 3', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/eWpr7qU8hJs/mqdefault.jpg', 'views': 6465225, 'duration': '0:00', 'publishedText': 'Dec 17, 2026', 'isShort': False}, {'id': 'hUYP14z7zOQ', 'title': 'I Recreated Video Games in Real Life', 'description': 'Beast Games Season 3: World Champions Out Now! 👇\nhttps://linktr.ee/beastgames\n\nPlay Fortnite First Person Battle Royale - an all-new limited time zero build mode. Grab your squad, drop into Flaming Fields and play free now. FortnitePartner\nhttps://fn.gg/fps\n\nSpecial thanks to Blue Shock Race & Shockt for helping make our Mario Kart dreams a reality! https://blueshockrace.com BlueShockPartner\n\nSpe', 'thumbnail': 'https://i.ytimg.com/vi/hUYP14z7zOQ/mqdefault.jpg', 'views': 81105114, 'duration': '0:00', 'publishedText': 'Dec 16, 2026', 'isShort': False}, {'id': 'pFWvGjPg9Us', 'title': 'Can You Cut It Perfectly in Half?', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/pFWvGjPg9Us/mqdefault.jpg', 'views': 84809840, 'duration': '0:00', 'publishedText': 'Dec 12, 2026', 'isShort': False}, {'id': '34zsuyQn_W0', 'title': 'Angry Birds in Real Life', 'description': 'GET YOUR TICKETS NOW. MOVIE IN THEATERS DECEMBER 23RD', 'thumbnail': 'https://i.ytimg.com/vi/34zsuyQn_W0/mqdefault.jpg', 'views': 34776563, 'duration': '0:00', 'publishedText': 'Dec 4, 2026', 'isShort': False}, {'id': 'K1hX54cdhA8', 'title': 'Can Arnold Schwarzenegger Guess the Weight?', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/K1hX54cdhA8/mqdefault.jpg', 'views': 116931757, 'duration': '0:00', 'publishedText': 'Nov 30, 2026', 'isShort': False}, {'id': '6C-xmYnZ_Rc', 'title': 'Drive Around Earth In Lamborghini, Keep It!', 'description': 'Want a chance to win this Lambo? Download Whatnot, follow me so you get notified when the 100 car giveaway stream starts. We’re streaming live at 11/29 at 2 PM ET and when we hit 1M viewers we’re giving away the Lambo. So tell your friends and family to join too! https://whatnot.com/invite/mrbeast WhatnotPartner\n\nSpecial thanks to my friends at Starbucks, find your local coffeehouse here 👉 https:', 'thumbnail': 'https://i.ytimg.com/vi/6C-xmYnZ_Rc/mqdefault.jpg', 'views': 155960120, 'duration': '0:00', 'publishedText': 'Nov 28, 2026', 'isShort': False}, {'id': 'MxRpi8BEN4Q', 'title': 'Turning A Kid’s Drawing Into Real Life', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/MxRpi8BEN4Q/mqdefault.jpg', 'views': 195589323, 'duration': '0:00', 'publishedText': 'Nov 24, 2026', 'isShort': False}, {'id': 'dnbLdUyozKM', 'title': 'Closest To 50 Pounds Wins A Car', 'description': 'Download Whatnot now and see you Sunday!\nhttps://whatnot.com/invite/mrbeast\n\nHuge thanks to @Autotrader for helping us make this epic car giveaway possible! Check them out at https://www.autotrader.com', 'thumbnail': 'https://i.ytimg.com/vi/dnbLdUyozKM/mqdefault.jpg', 'views': 48408694, 'duration': '0:00', 'publishedText': 'Nov 22, 2026', 'isShort': False}, {'id': 'WjCH5JUNzao', 'title': 'Can I Beat Magnus Carlsen?', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/WjCH5JUNzao/mqdefault.jpg', 'views': 33053212, 'duration': '0:00', 'publishedText': 'Nov 20, 2026', 'isShort': False}, {'id': 'q6fgVVmdpgY', 'title': '$250,000 Hunger Games In Real Life', 'description': 'I put 12 teams in a real-life Hunger Games arena for $250,000\n\nAnker is a global smart hardware company driven by Ultimate Innovation, and the Anker soundcore AeroClip 2 is the latest example. It holds the Guinness World Records™ title for the World’s Clearest Open-Ear Clip-On Earbuds for Calls. Whether you’re whispering in a quiet room or talking in a noisy place, you’ll be heard clearly, and it’', 'thumbnail': 'https://i.ytimg.com/vi/q6fgVVmdpgY/mqdefault.jpg', 'views': 128508034, 'duration': '0:00', 'publishedText': 'Nov 14, 2026', 'isShort': False}]}, 'mkbhd': {'channelId': 'UCBJycsmduvYEL83R_U4JriQ', 'name': 'Marques Brownlee', 'handle': '@mkbhd', 'description': 'MKBHD: Quality Tech Videos | YouTuber | Geek | Consumer Electronics | Tech Head | Internet Personality!\n\nbusiness@MKBHD.com\n\nNYC', 'avatar': 'https://yt3.googleusercontent.com/qu4TmIaYUlS41-dJ9gZ7DUR3nilvmB5_11i6OKSdvNnBNiyOusZP1bMN6ICnuxtjFBb6ioKgRQ=s900-c-k-c0x00ffffff-no-rj', 'banner': 'https://yt3.googleusercontent.com/zi_48HwHU4s0Hnb6tZuvRzTfCPHrLEnrtIMDLzMauDEyDmURh9JZ4wrNd3lKr7m9uVnT4YjYKw=w2560-fcrop64=1,00005a57ffffa5a8-k-c0xffffffff-no-nd-rj', 'subscribers': 0, 'subscribersText': '0 subscribers', 'videoCount': 0, 'verified': True, 'videos': []}, 'markrober': {'channelId': 'UCY1kMZp36IQSyNx_9h4mpCg', 'name': 'Mark Rober', 'handle': '@MarkRober', 'description': "Former NASA engineer. Current CrunchLabs founder and friend of science.\n\nAnswers to some common questions:\n\n1) I make a monthly toy we build together on a video, that gets delivered to your house that teaches you to think like an engineer.  Check it out at- https://crunchlabs.com\n2) I studied Mechanical Engineering in School.  I did my undergrad at BYU and Masters at USC.\n3) I worked for NASA JPL for 9 years, 7 of which were working on the Curiosity Rover (I made a video about it you should def totes watch cause it's probably my favorite of all my videos).  Then I made some Halloween costumes.  Then I worked for Apple in their Special Projects Group doing Product Design as a Mechanical Engineer for 5 years. Then in 2022 I created CrunchLabs to deliver monthly toys that teach you to think like an engineer.\n", 'avatar': 'https://yt3.googleusercontent.com/ytc/AIdro_ksXY2REjZ6gYKSgnWT5jC_zT9mX900vyFtVinR8KbHww=s900-c-k-c0x00ffffff-no-rj', 'banner': 'https://yt3.googleusercontent.com/MpHjfKLT09ZFt2efg6wW9r6qiKJpPhP8TWV15NJXD6ZYsekvY2dFlTR11ydf-psl7AjX4M_ikw=w2560-fcrop64=1,00005a57ffffa5a8-k-c0xffffffff-no-nd-rj', 'subscribers': 0, 'subscribersText': '0 subscribers', 'videoCount': 12, 'verified': True, 'videos': [{'id': 'Vd0ZKnoib7A', 'title': 'I Finally Have My Dream Job', 'description': 'Schooled! my new Netflix series premieres January 1 https://Netflix.com/Schooled\n\nWelcome to CrunchLabs Academy where I’m your Principal. 14 students compete to win a half a million dollars for college and an apprenticeship at CrunchLabs.\n\n\nThanks to these folks for providing some of the music in the video:\nPonder-  \u202a@Pondermusic \nBlue Wednesday -   @BlueWednesday', 'thumbnail': 'https://i.ytimg.com/vi/Vd0ZKnoib7A/mqdefault.jpg', 'views': 10391937, 'duration': '0:00', 'publishedText': 'Dec 25, 2026', 'isShort': False}, {'id': 'C57hGV_qovw', 'title': 'The SECRET to Super Smell', 'description': 'Test your super popcorn senses and watch Avengers: Doomsday coming to theaters December 18. #MarvelPartner @marvel', 'thumbnail': 'https://i.ytimg.com/vi/C57hGV_qovw/mqdefault.jpg', 'views': 1352724, 'duration': '0:00', 'publishedText': 'Dec 16, 2026', 'isShort': False}, {'id': 'P2sZ6mdVERE', 'title': 'My Genius Invention #markrober #invention', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/P2sZ6mdVERE/mqdefault.jpg', 'views': 41262111, 'duration': '0:00', 'publishedText': 'Dec 11, 2026', 'isShort': False}, {'id': 's2k5dpgfy48', 'title': 'How To Win Tic-Tac-Toe Every Time', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/s2k5dpgfy48/mqdefault.jpg', 'views': 7069196, 'duration': '0:00', 'publishedText': 'Dec 11, 2026', 'isShort': False}, {'id': 'mFfHRcFRvqk', 'title': 'I Caught Lightning in a Bottle', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/mFfHRcFRvqk/mqdefault.jpg', 'views': 3842720, 'duration': '0:00', 'publishedText': 'Dec 9, 2026', 'isShort': False}, {'id': 'JqVtNEQJQaY', 'title': 'I Played Tug-of-War with a Shark... for Science', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/JqVtNEQJQaY/mqdefault.jpg', 'views': 1393017, 'duration': '0:00', 'publishedText': 'Dec 4, 2026', 'isShort': False}, {'id': 'UuqDTnb53hY', 'title': 'Extreme Gift Delivery', 'description': 'Gifts in as fast as 30 minutes? Thanks @Walmart Express Delivery for being the holiday hero we didn’t know we needed. Please leave the extreme experiments to us. Do not attempt at home #WalmartPartner', 'thumbnail': 'https://i.ytimg.com/vi/UuqDTnb53hY/mqdefault.jpg', 'views': 17334646, 'duration': '0:00', 'publishedText': 'Dec 3, 2026', 'isShort': False}, {'id': 'cmGMlzXlbUQ', 'title': 'I Cooked Steak with Lightning', 'description': 'By the power of Grayskull, I have the power! Brace yourself for a ton of fun as you learn to think like an engineer: https://crunchlabs.com/LIGHTNING\n\nThanks to our friends @Rivian  for providing all vehicles and letting us charge one with actual lightning. Highly recommend not trying this at home. #RivianPartner.\n\nHuge thanks to the incredible people and organizations who helped make this video p', 'thumbnail': 'https://i.ytimg.com/vi/cmGMlzXlbUQ/mqdefault.jpg', 'views': 33348442, 'duration': '0:00', 'publishedText': 'Nov 27, 2026', 'isShort': False}, {'id': 'AzNj9WTq_aY', 'title': 'First To 3 Wins!', 'description': 'Get your own Hover Ring Blaster at select Walmart stores nationwide.', 'thumbnail': 'https://i.ytimg.com/vi/AzNj9WTq_aY/mqdefault.jpg', 'views': 1260914, 'duration': '0:00', 'publishedText': 'Nov 24, 2026', 'isShort': False}, {'id': 'gicEOsFtMxw', 'title': "I Tested The World's Most Dangerous Animals", 'description': 'Cast iron skillets have no natural predators. Brace yourself for a ton of fun as you learn to think like an engineer: https://crunchlabs.com/SHARKBITE\n\nHuge thanks to the incredible people and organizations who helped make this video possible!\n\nFootage Provided By: Adobe Stock, Alamy, BBC via Getty Images, Getty Images, iStock, Launch Pad Entertainment, NASA, Pond5, Satori Factory, Shutterstock, S', 'thumbnail': 'https://i.ytimg.com/vi/gicEOsFtMxw/mqdefault.jpg', 'views': 42114477, 'duration': '0:00', 'publishedText': 'Nov 21, 2026', 'isShort': False}, {'id': 'aJv3QJrFp_Q', 'title': 'How Big Is a Shooting Star?', 'description': 'How Big Is a Shooting Star? #RivianPartner', 'thumbnail': 'https://i.ytimg.com/vi/aJv3QJrFp_Q/mqdefault.jpg', 'views': 3860702, 'duration': '0:00', 'publishedText': 'Nov 13, 2026', 'isShort': False}, {'id': 'BhNkTnqwlys', 'title': 'Beat Me, Win $100', 'description': '', 'thumbnail': 'https://i.ytimg.com/vi/BhNkTnqwlys/mqdefault.jpg', 'views': 1491260, 'duration': '0:00', 'publishedText': 'Oct 30, 2026', 'isShort': False}]}, 'alex': {'error': 'YouTube returned status 404 for that channel.'}}
INVALID_Q = {"error": "Enter a valid YouTube @handle, channel URL, channel ID, or video URL."}
NOT_FOUND = {"error": "Could not load YouTube channel."}

_asset_cache = {}
_MIME = {".js": "text/javascript; charset=utf-8", ".css": "text/css"}


def _fetch(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; yt-studio-demo/1.0)"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def _asset(path):
    hit = _asset_cache.get(path)
    if hit is not None and time.time() - hit[0] < 3600:
        return hit[1]
    data = _fetch(UPSTREAM + "/" + path)
    hit = (time.time(), data)
    _asset_cache[path] = hit
    return data


def _channel(q):
    try:
        data = _fetch(UPSTREAM + "/api/youtube/channel?q=" + urllib.parse.quote(q), timeout=20)
        return data, 200
    except Exception:
        key = q.lower().lstrip("@")
        hit = CANNED.get(key)
        if hit is not None:
            if "error" in hit:
                return json.dumps(hit).encode(), 502
            return json.dumps(hit).encode(), 200
        return json.dumps(NOT_FOUND).encode(), 502


@app.route("/", defaults={"path": ""}, methods=["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"])
@app.route("/<path:path>", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"])
def route_all(path):
    if request.method == "GET" and path.startswith("assets/"):
        ext = "." + path.rsplit(".", 1)[-1].lower()
        try:
            data = _asset(path)
        except Exception:
            return Response('{"error": "Could not load the asset from the source site."}', status=502, mimetype="application/json")
        return Response(data, mimetype=_MIME.get(ext, "application/octet-stream"),
                        headers={"Cache-Control": "public, max-age=3600"})

    if path == "api/youtube/channel":
        if request.method != "GET":
            return Response('{"error": "Not found."}', status=404, mimetype="application/json")
        q = (request.args.get("q") or "").strip()
        if not q:
            return Response('{"error": "Missing q."}', status=400, mimetype="application/json")
        if not (q.startswith("@") and len(q) <= 31 and all(c.isalnum() or c in "._-" for c in q[1:])):
            return Response(json.dumps(INVALID_Q), status=502, mimetype="application/json")
        data, status = _channel(q)
        return Response(data, status=status, mimetype="application/json")

    # everything else mirrors the original catch-all: the SPA shell
    return Response(SHELL, mimetype="text/html; charset=utf-8")


if __name__ == "__main__":
    import os
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 8080)))
