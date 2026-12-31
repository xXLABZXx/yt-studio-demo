# yt-studio-larp-dynamo clone (live demo)

Owner-authorized live demo of the "Channel dashboard - YouTube Studio" LARP
site (yt-studio-larp-dynamo.ai.studio), taken Dec 30, 2026.

The frontend (shell + hashed JS/CSS bundle) is byte-identical to the original
and is fetched from the original site at request time. The YouTube importer
mirrors the original endpoint; when the original backend is unreachable it
falls back to canned responses captured on Dec 30 (@MrBeast, @MKBHD,
@MarkRober). No keys, no sign-ins.

Run locally: pip install flask && python3 api/index.py
