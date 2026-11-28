#!/usr/bin/env python3
"""
installer_ytm.py - installe (ou met à jour) l'outil « YouTube vers VLC » dans a-Shell.

Dans a-Shell, une seule fois sur un nouvel iPhone :
    pip install yt-dlp mutagen
    python3 installer_ytm.py

Ce fichier contient tout : le script ytm.py y est intégré. Il suffit donc de le
garder en lieu sûr (iCloud Drive, par exemple). Le relancer met ytm.py à jour
et permet de changer la clé Gemini.
"""
import os
import sys
import json
import base64
import getpass
import urllib.request
import urllib.error

BASE = os.path.expanduser("~/Documents")
DOSSIER_MUSIQUE = os.path.join(BASE, "musique")
CHEMIN_YTM = os.path.join(BASE, "ytm.py")
CHEMIN_CLE = os.path.join(BASE, "cle_gemini.txt")

# ytm.py, encodé en base64 (pour éviter tout souci de guillemets)
YTM_B64 = """
IyEvdXNyL2Jpbi9lbnYgcHl0aG9uMwoiIiIKeXRtLnB5IC0gw6AgcGxhY2VyIGRhbnMgbGUgZG9z
c2llciBhLVNoZWxsICh+L0RvY3VtZW50cykKCkRldXggbW9kZXMgOgogIHB5dGhvbjMgeXRtLnB5
IGluZm8gIlVSTCIgICAgICAgICAgICAtPiBhZmZpY2hlIHVuZSBwcm9wb3NpdGlvbiBkZSB0YWdz
IChKU09OKQogIHB5dGhvbjMgeXRtLnB5IGRsICJVUkwiICJCQVNFNjQiICAgICAtPiB0w6lsw6lj
aGFyZ2UgbCdhdWRpbyAoTTRBKSwgw6ljcml0IGxlcyB0YWdzCiAgICAgICAgICAgICAgICAgICAg
ICAgICAgICAgICAgICAgICAgICAgIGRhbnMgfi9Eb2N1bWVudHMvbXVzaXF1ZS9kZXJuaWVyLm00
YQpMZSB0ZXh0ZSBlbmNvZMOpIGVuIGJhc2U2NCBjb250aWVudCA1IGxpZ25lcyA6IHRpdHJlLCBh
cnRpc3RlLCBhbGJ1bSwgYW5uw6llLCBnZW5yZS4KCkNsw6kgR2VtaW5pIDogw6AgbWV0dHJlIGRh
bnMgbGUgZmljaGllciB+L0RvY3VtZW50cy9jbGVfZ2VtaW5pLnR4dAogIChkYW5zIGEtU2hlbGwg
OiAgZWNobyBWT1RSRV9DTEUgPiBjbGVfZ2VtaW5pLnR4dCApCiIiIgppbXBvcnQgc3lzCmltcG9y
dCBvcwppbXBvcnQgcmUKaW1wb3J0IGpzb24KaW1wb3J0IHRpbWUKaW1wb3J0IGJhc2U2NAppbXBv
cnQgdXJsbGliLnJlcXVlc3QKaW1wb3J0IHVybGxpYi5lcnJvcgoKIyBNb2TDqGxlcyBlc3NhecOp
cyBkYW5zIGwnb3JkcmUuIFNpIGwndW4gZXN0IHN1cmNoYXJnw6kgb3UgcmVub21tw6ksIGxlIHN1
aXZhbnQgcHJlbmQgbGUgcmVsYWlzLgpNT0RFTEVTX0dFTUlOSSA9IFsKICAgICJnZW1pbmktZmxh
c2gtbGl0ZS1sYXRlc3QiLAogICAgImdlbWluaS1mbGFzaC1sYXRlc3QiLAogICAgImdlbWluaS0z
LjUtZmxhc2giLApdCkVTU0FJU19QQVJfTU9ERUxFID0gMgpQQVVTRV9FTlRSRV9FU1NBSVMgPSAy
ICAjIHNlY29uZGVzCgpCQVNFID0gb3MucGF0aC5leHBhbmR1c2VyKCJ+L0RvY3VtZW50cyIpCkZJ
Q0hJRVJfQ0xFID0gb3MucGF0aC5qb2luKEJBU0UsICJjbGVfZ2VtaW5pLnR4dCIpCkRPU1NJRVIg
PSBvcy5wYXRoLmpvaW4oQkFTRSwgIm11c2lxdWUiKQpGSUNISUVSID0gb3MucGF0aC5qb2luKERP
U1NJRVIsICJkZXJuaWVyLm00YSIpCkZJQ0hJRVJfTE9HID0gb3MucGF0aC5qb2luKERPU1NJRVIs
ICJnZW1pbmlfZXJyZXVyLnR4dCIpCkNIQU1QUyA9IFsidGl0cmUiLCAiYXJ0aXN0ZSIsICJhbGJ1
bSIsICJhbm5lZSIsICJnZW5yZSJdCgoKZGVmIGVycmV1cihtc2cpOgogICAgcHJpbnQoIkVSUkVV
UjogIiArIG1zZykKICAgIHN5cy5leGl0KDEpCgoKZGVmIGxpcmVfY2xlKCk6CiAgICB0cnk6CiAg
ICAgICAgd2l0aCBvcGVuKEZJQ0hJRVJfQ0xFLCAiciIsIGVuY29kaW5nPSJ1dGYtOCIpIGFzIGY6
CiAgICAgICAgICAgIHJldHVybiBmLnJlYWQoKS5zdHJpcCgpLnN0cmlwKCciJykuc3RyaXAoIici
KQogICAgZXhjZXB0IEV4Y2VwdGlvbjoKICAgICAgICByZXR1cm4gIiIKCgpkZWYgbm90ZXJfbG9n
KHRleHRlKToKICAgICIiIkdhcmRlIGxhIGRlcm5pw6hyZSBlcnJldXIgR2VtaW5pIHBvdXIgcG91
dm9pciBkaWFnbm9zdGlxdWVyLCBzYW5zIHBvbGx1ZXIgbGEgc29ydGllLiIiIgogICAgdHJ5Ogog
ICAgICAgIG9zLm1ha2VkaXJzKERPU1NJRVIsIGV4aXN0X29rPVRydWUpCiAgICAgICAgd2l0aCBv
cGVuKEZJQ0hJRVJfTE9HLCAidyIsIGVuY29kaW5nPSJ1dGYtOCIpIGFzIGY6CiAgICAgICAgICAg
IGYud3JpdGUodGV4dGUpCiAgICBleGNlcHQgRXhjZXB0aW9uOgogICAgICAgIHBhc3MKCgpkZWYg
aW5mb3NfdmlkZW8odXJsKToKICAgIGltcG9ydCB5dF9kbHAKICAgIG9wdHMgPSB7InF1aWV0Ijog
VHJ1ZSwgIm5vX3dhcm5pbmdzIjogVHJ1ZSwgInNraXBfZG93bmxvYWQiOiBUcnVlLCAibm9wbGF5
bGlzdCI6IFRydWV9CiAgICB3aXRoIHl0X2RscC5Zb3V0dWJlREwob3B0cykgYXMgeWRsOgogICAg
ICAgIHJldHVybiB5ZGwuZXh0cmFjdF9pbmZvKHVybCwgZG93bmxvYWQ9RmFsc2UpCgoKZGVmIG1l
dGFkb25uZWVzX2ZpYWJsZXMoaW5mbyk6CiAgICAiIiJDaGFtcHMgZXhwbGljaXRlbWVudCBmb3Vy
bmlzIHBhciBZb3VUdWJlIChtdXNpcXVlIG9mZmljaWVsbGUsICdUb3BpYycsIGV0Yy4pLiIiIgog
ICAgcmV0dXJuIHsKICAgICAgICAidGl0cmUiOiBpbmZvLmdldCgidHJhY2siKSBvciAiIiwKICAg
ICAgICAiYXJ0aXN0ZSI6IGluZm8uZ2V0KCJhcnRpc3QiKSBvciBpbmZvLmdldCgiY3JlYXRvciIp
IG9yICIiLAogICAgICAgICJhbGJ1bSI6IGluZm8uZ2V0KCJhbGJ1bSIpIG9yICIiLAogICAgICAg
ICJhbm5lZSI6IHN0cihpbmZvLmdldCgicmVsZWFzZV95ZWFyIikgb3IgIiIpLAogICAgICAgICJn
ZW5yZSI6ICIiLAogICAgfQoKCmRlZiBkZXZpbmVfbG9jYWxlbWVudChpbmZvKToKICAgICIiIlBs
YW4gQiBzaSBHZW1pbmkgbmUgcsOpcG9uZCBwYXMgOiBkw6ljb3VwZSAnQXJ0aXN0ZSAtIFRpdHJl
Jy4iIiIKICAgIHRpdHJlID0gaW5mby5nZXQoInRpdGxlIikgb3IgIiIKICAgIGFydGlzdGUgPSAi
IgogICAgaWYgIiAtICIgaW4gdGl0cmU6CiAgICAgICAgYXJ0aXN0ZSwgdGl0cmUgPSBbcC5zdHJp
cCgpIGZvciBwIGluIHRpdHJlLnNwbGl0KCIgLSAiLCAxKV0KICAgIGVsc2U6CiAgICAgICAgYXJ0
aXN0ZSA9IHJlLnN1YihyIlxzKi1ccypUb3BpYyQiLCAiIiwgaW5mby5nZXQoInVwbG9hZGVyIikg
b3IgIiIpCiAgICB0aXRyZSA9IHJlLnN1YihyIlxzKltcKFxbXVteXClcXV0qKG9mZmljaWFsfG9m
ZmljaWVsfGx5cmljc3xwYXJvbGVzfGF1ZGlvfGNsaXB8dmlkZW98dmlkw6lvKVteXClcXV0qW1wp
XF1dIiwKICAgICAgICAgICAgICAgICAgICIiLCB0aXRyZSwgZmxhZ3M9cmUuSSkuc3RyaXAoKQog
ICAgcmV0dXJuIHsidGl0cmUiOiB0aXRyZSwgImFydGlzdGUiOiBhcnRpc3RlLCAiYWxidW0iOiAi
IiwgImFubmVlIjogIiIsICJnZW5yZSI6ICIifQoKCmRlZiBhcHBlbF9nZW1pbmkobW9kZWxlLCBj
bGUsIGNvcnBzKToKICAgICIiIlJldG91cm5lICh0ZXh0ZSwgTm9uZSkgc2kgT0ssIG91IChOb25l
LCAoY29kZSwgbWVzc2FnZSkpIHNpIMOpY2hlYy4iIiIKICAgIHVybCA9IGYiaHR0cHM6Ly9nZW5l
cmF0aXZlbGFuZ3VhZ2UuZ29vZ2xlYXBpcy5jb20vdjFiZXRhL21vZGVscy97bW9kZWxlfTpnZW5l
cmF0ZUNvbnRlbnQiCiAgICByZXEgPSB1cmxsaWIucmVxdWVzdC5SZXF1ZXN0KAogICAgICAgIHVy
bCwKICAgICAgICBkYXRhPWpzb24uZHVtcHMoY29ycHMpLmVuY29kZSgidXRmLTgiKSwKICAgICAg
ICBoZWFkZXJzPXsiQ29udGVudC1UeXBlIjogImFwcGxpY2F0aW9uL2pzb24iLCAieC1nb29nLWFw
aS1rZXkiOiBjbGV9LAogICAgKQogICAgdHJ5OgogICAgICAgIHdpdGggdXJsbGliLnJlcXVlc3Qu
dXJsb3BlbihyZXEsIHRpbWVvdXQ9MjApIGFzIHI6CiAgICAgICAgICAgIGRhdGEgPSBqc29uLmxv
YWQocikKICAgICAgICBwYXJ0cyA9IGRhdGFbImNhbmRpZGF0ZXMiXVswXVsiY29udGVudCJdWyJw
YXJ0cyJdCiAgICAgICAgdGV4dGUgPSAiIi5qb2luKHAuZ2V0KCJ0ZXh0IiwgIiIpIGZvciBwIGlu
IHBhcnRzIGlmIG5vdCBwLmdldCgidGhvdWdodCIpKQogICAgICAgIGlmIG5vdCB0ZXh0ZS5zdHJp
cCgpOgogICAgICAgICAgICByZXR1cm4gTm9uZSwgKDAsICJyw6lwb25zZSB2aWRlIikKICAgICAg
ICByZXR1cm4gdGV4dGUsIE5vbmUKICAgIGV4Y2VwdCB1cmxsaWIuZXJyb3IuSFRUUEVycm9yIGFz
IGU6CiAgICAgICAgdHJ5OgogICAgICAgICAgICBkZXRhaWwgPSBlLnJlYWQoKS5kZWNvZGUoInV0
Zi04IiwgInJlcGxhY2UiKVs6MzAwXQogICAgICAgIGV4Y2VwdCBFeGNlcHRpb246CiAgICAgICAg
ICAgIGRldGFpbCA9ICIiCiAgICAgICAgcmV0dXJuIE5vbmUsIChlLmNvZGUsIGRldGFpbCkKICAg
IGV4Y2VwdCBFeGNlcHRpb24gYXMgZToKICAgICAgICByZXR1cm4gTm9uZSwgKDAsIHN0cihlKVs6
MzAwXSkKCgpkZWYgZGVtYW5kZV9nZW1pbmkoaW5mbyk6CiAgICBjbGUgPSBsaXJlX2NsZSgpCiAg
ICBpZiBub3QgY2xlOgogICAgICAgIG5vdGVyX2xvZygiUGFzIGRlIGNsw6kgOiBjcsOpZXogbGUg
ZmljaGllciBjbGVfZ2VtaW5pLnR4dCIpCiAgICAgICAgcmV0dXJuIHt9CiAgICBkZXNjcmlwdGlv
biA9IChpbmZvLmdldCgiZGVzY3JpcHRpb24iKSBvciAiIilbOjgwMF0KICAgIHByb21wdCA9ICgK
ICAgICAgICAiVm9pY2kgbGVzIGluZm9ybWF0aW9ucyBkJ3VuZSB2aWTDqW8gWW91VHViZSBkZSBt
dXNpcXVlLlxuIgogICAgICAgIGYiVGl0cmUgZGUgbGEgdmlkw6lvIDoge2luZm8uZ2V0KCd0aXRs
ZScpfVxuIgogICAgICAgIGYiQ2hhw65uZSA6IHtpbmZvLmdldCgndXBsb2FkZXInKX1cbiIKICAg
ICAgICBmIkRlc2NyaXB0aW9uIDoge2Rlc2NyaXB0aW9ufVxuXG4iCiAgICAgICAgIlByb3Bvc2Ug
bGVzIG3DqXRhZG9ubsOpZXMgZGUgbGEgY2hhbnNvbi4gTGUgdGl0cmUgZGUgbGEgdmlkw6lvIG4n
ZXN0IHBhcyB0b3Vqb3VycyAiCiAgICAgICAgImxlIHRpdHJlIGV4YWN0IGRlIGxhIGNoYW5zb24g
OiByZXRpcmUgbGVzIG1lbnRpb25zIGNvbW1lICdPZmZpY2lhbCBWaWRlbycgb3UgJ0x5cmljcycu
ICIKICAgICAgICAiUsOpcG9uZHMgdW5pcXVlbWVudCBwYXIgdW4gb2JqZXQgSlNPTiBhdmVjIGxl
cyBjbMOpcyA6ICIKICAgICAgICAidGl0cmUsIGFydGlzdGUsIGFsYnVtLCBhbm5lZSwgZ2VucmUu
ICIKICAgICAgICAiU2kgdHUgbidlcyBwYXMgc8O7ciBkJ3VuZSB2YWxldXIsIG1ldHMgdW5lIGNo
YcOubmUgdmlkZSBwbHV0w7R0IHF1ZSBkJ2ludmVudGVyLiIKICAgICkKICAgIGNvcnBzID0gewog
ICAgICAgICJjb250ZW50cyI6IFt7InBhcnRzIjogW3sidGV4dCI6IHByb21wdH1dfV0sCiAgICAg
ICAgImdlbmVyYXRpb25Db25maWciOiB7InJlc3BvbnNlTWltZVR5cGUiOiAiYXBwbGljYXRpb24v
anNvbiIsICJ0ZW1wZXJhdHVyZSI6IDAuMn0sCiAgICB9CiAgICBqb3VybmFsID0gW10KICAgIGZv
ciBtb2RlbGUgaW4gTU9ERUxFU19HRU1JTkk6CiAgICAgICAgZm9yIGVzc2FpIGluIHJhbmdlKEVT
U0FJU19QQVJfTU9ERUxFKToKICAgICAgICAgICAgdGV4dGUsIGVyciA9IGFwcGVsX2dlbWluaSht
b2RlbGUsIGNsZSwgY29ycHMpCiAgICAgICAgICAgIGlmIHRleHRlIGlzIG5vdCBOb25lOgogICAg
ICAgICAgICAgICAgdHJ5OgogICAgICAgICAgICAgICAgICAgIHRleHRlID0gcmUuc3ViKHIiXmBg
YCg/Ompzb24pP3xgYGAkIiwgIiIsIHRleHRlLnN0cmlwKCksIGZsYWdzPXJlLk0pLnN0cmlwKCkK
ICAgICAgICAgICAgICAgICAgICByZXAgPSBqc29uLmxvYWRzKHRleHRlKQogICAgICAgICAgICAg
ICAgICAgIHJldHVybiB7Yzogc3RyKHJlcC5nZXQoYykgb3IgIiIpLnN0cmlwKCkgZm9yIGMgaW4g
Q0hBTVBTfQogICAgICAgICAgICAgICAgZXhjZXB0IEV4Y2VwdGlvbjoKICAgICAgICAgICAgICAg
ICAgICBqb3VybmFsLmFwcGVuZChmInttb2RlbGV9OiBKU09OIGlsbGlzaWJsZSIpCiAgICAgICAg
ICAgICAgICAgICAgYnJlYWsgICMgbW9kw6hsZSBzdWl2YW50CiAgICAgICAgICAgIGNvZGUsIGRl
dGFpbCA9IGVycgogICAgICAgICAgICBqb3VybmFsLmFwcGVuZChmInttb2RlbGV9IChlc3NhaSB7
ZXNzYWkgKyAxfSk6IHtjb2RlfSB7ZGV0YWlsfSIpCiAgICAgICAgICAgIGlmIGNvZGUgaW4gKDQy
OSwgNTAwLCA1MDIsIDUwMywgNTA0LCAwKToKICAgICAgICAgICAgICAgIHRpbWUuc2xlZXAoUEFV
U0VfRU5UUkVfRVNTQUlTKSAgICMgc3VyY2hhcmdlIG91IHBhbm5lIHBhc3NhZ8OocmUgOiBvbiBy
w6llc3NhaWUKICAgICAgICAgICAgICAgIGNvbnRpbnVlCiAgICAgICAgICAgIGlmIGNvZGUgaW4g
KDQwMSwgNDAzKToKICAgICAgICAgICAgICAgIG5vdGVyX2xvZygiQ2zDqSByZWZ1c8OpZVxuIiAr
ICJcbiIuam9pbihqb3VybmFsKSkKICAgICAgICAgICAgICAgIHJldHVybiB7fSAgICAgICAgICAg
ICAgICAgICAgICAgICAjIGludXRpbGUgZCdlc3NheWVyIGxlcyBhdXRyZXMgbW9kw6hsZXMKICAg
ICAgICAgICAgYnJlYWsgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAjIDQwMCAvIDQw
NCA6IG1vZMOobGUgc3VpdmFudAogICAgbm90ZXJfbG9nKCJcbiIuam9pbihqb3VybmFsKSkKICAg
IHJldHVybiB7fQoKCmRlZiBtb2RlX2luZm8odXJsKToKICAgIGZvciBub20gaW4gKCJpbmZvLmpz
b24iLCAidXJsLnR4dCIpOgogICAgICAgIHRyeToKICAgICAgICAgICAgb3MucmVtb3ZlKG9zLnBh
dGguam9pbihET1NTSUVSLCBub20pKQogICAgICAgIGV4Y2VwdCBFeGNlcHRpb246CiAgICAgICAg
ICAgIHBhc3MKICAgIHRyeToKICAgICAgICBpbmZvID0gaW5mb3NfdmlkZW8odXJsKQogICAgZXhj
ZXB0IEV4Y2VwdGlvbiBhcyBlOgogICAgICAgIGVycmV1cigibGVjdHVyZSBkZSBsYSB2aWTDqW8g
aW1wb3NzaWJsZSAoIiArIHN0cihlKVs6MTUwXSArICIpIikKICAgIGZpYWJsZXMgPSBtZXRhZG9u
bmVlc19maWFibGVzKGluZm8pCiAgICBnZW1pbmkgPSBkZW1hbmRlX2dlbWluaShpbmZvKQogICAg
bG9jYWwgPSBkZXZpbmVfbG9jYWxlbWVudChpbmZvKQogICAgcmVzID0ge30KICAgIGZvciBjIGlu
IENIQU1QUzoKICAgICAgICByZXNbY10gPSBmaWFibGVzLmdldChjKSBvciBnZW1pbmkuZ2V0KGMp
IG9yIGxvY2FsLmdldChjKSBvciAiIgogICAgdHJ5OgogICAgICAgIG9zLm1ha2VkaXJzKERPU1NJ
RVIsIGV4aXN0X29rPVRydWUpCiAgICAgICAgd2l0aCBvcGVuKG9zLnBhdGguam9pbihET1NTSUVS
LCAiaW5mby5qc29uIiksICJ3IiwgZW5jb2Rpbmc9InV0Zi04IikgYXMgZjoKICAgICAgICAgICAg
anNvbi5kdW1wKHJlcywgZiwgZW5zdXJlX2FzY2lpPUZhbHNlKQogICAgICAgIHdpdGggb3Blbihv
cy5wYXRoLmpvaW4oRE9TU0lFUiwgInVybC50eHQiKSwgInciLCBlbmNvZGluZz0idXRmLTgiKSBh
cyBmOgogICAgICAgICAgICBmLndyaXRlKHVybCkKICAgIGV4Y2VwdCBFeGNlcHRpb246CiAgICAg
ICAgcGFzcwogICAgcHJpbnQoanNvbi5kdW1wcyhyZXMsIGVuc3VyZV9hc2NpaT1GYWxzZSkpCgoK
ZGVmIG1vZGVfZGwodXJsLCBiNjQpOgogICAgaW1wb3J0IHl0X2RscAogICAgZnJvbSBtdXRhZ2Vu
Lm1wNCBpbXBvcnQgTVA0CgogICAgaWYgYjY0IGlzIE5vbmU6CiAgICAgICAgY2hlbWluX3RhZ3Mg
PSBvcy5wYXRoLmpvaW4oRE9TU0lFUiwgInRhZ3MudHh0IikKICAgICAgICB0cnk6CiAgICAgICAg
ICAgIHdpdGggb3BlbihjaGVtaW5fdGFncywgInIiLCBlbmNvZGluZz0idXRmLTgiKSBhcyBmOgog
ICAgICAgICAgICAgICAgdGV4dGUgPSBmLnJlYWQoKQogICAgICAgICAgICBvcy5yZW1vdmUoY2hl
bWluX3RhZ3MpCiAgICAgICAgZXhjZXB0IEV4Y2VwdGlvbjoKICAgICAgICAgICAgZXJyZXVyKCJ0
YWdzLnR4dCBpbnRyb3V2YWJsZSA6IGxlIFJhY2NvdXJjaSBuZSBsJ2EgcGFzIGVucmVnaXN0csOp
IikKICAgIGVsc2U6CiAgICAgICAgdHJ5OgogICAgICAgICAgICB0ZXh0ZSA9IGJhc2U2NC5iNjRk
ZWNvZGUoYjY0KS5kZWNvZGUoInV0Zi04IikKICAgICAgICBleGNlcHQgRXhjZXB0aW9uOgogICAg
ICAgICAgICBlcnJldXIoInRhZ3MgaWxsaXNpYmxlcyIpCiAgICBsaWduZXMgPSB0ZXh0ZS5yZXBs
YWNlKCJcciIsICIiKS5zcGxpdCgiXG4iKQogICAgbGlnbmVzICs9IFsiIl0gKiAoNSAtIGxlbihs
aWduZXMpKQogICAgdGFncyA9IGRpY3QoemlwKENIQU1QUywgW2wuc3RyaXAoKSBmb3IgbCBpbiBs
aWduZXNbOjVdXSkpCgogICAgb3MubWFrZWRpcnMoRE9TU0lFUiwgZXhpc3Rfb2s9VHJ1ZSkKICAg
IGZvciBmIGluIG9zLmxpc3RkaXIoRE9TU0lFUik6CiAgICAgICAgaWYgZi5zdGFydHN3aXRoKCJk
ZXJuaWVyLiIpOgogICAgICAgICAgICBvcy5yZW1vdmUob3MucGF0aC5qb2luKERPU1NJRVIsIGYp
KQoKICAgIG9wdHMgPSB7CiAgICAgICAgImZvcm1hdCI6ICJiZXN0YXVkaW9bZXh0PW00YV0vYmVz
dGF1ZGlvIiwKICAgICAgICAib3V0dG1wbCI6IG9zLnBhdGguam9pbihET1NTSUVSLCAiZGVybmll
ci4lKGV4dClzIiksCiAgICAgICAgInF1aWV0IjogVHJ1ZSwKICAgICAgICAibm9fd2FybmluZ3Mi
OiBUcnVlLAogICAgICAgICJub3BsYXlsaXN0IjogVHJ1ZSwKICAgIH0KICAgIHRyeToKICAgICAg
ICB3aXRoIHl0X2RscC5Zb3V0dWJlREwob3B0cykgYXMgeWRsOgogICAgICAgICAgICB5ZGwuZG93
bmxvYWQoW3VybF0pCiAgICBleGNlcHQgRXhjZXB0aW9uIGFzIGU6CiAgICAgICAgZXJyZXVyKCJ0
w6lsw6ljaGFyZ2VtZW50IGltcG9zc2libGUgKCIgKyBzdHIoZSlbOjE1MF0gKyAiKSIpCgogICAg
aWYgbm90IG9zLnBhdGguZXhpc3RzKEZJQ0hJRVIpOgogICAgICAgIGF1dHJlcyA9IFtmIGZvciBm
IGluIG9zLmxpc3RkaXIoRE9TU0lFUikgaWYgZi5zdGFydHN3aXRoKCJkZXJuaWVyLiIpXQogICAg
ICAgIGVycmV1cigicGFzIGRlIGZsdXggTTRBIGRpc3BvbmlibGUgKG9idGVudSA6ICIgKyAiLCAi
LmpvaW4oYXV0cmVzKSArICIpIikKCiAgICBhdWRpbyA9IE1QNChGSUNISUVSKQogICAgY29ycmVz
cG9uZGFuY2UgPSB7CiAgICAgICAgInRpdHJlIjogIlx4YTluYW0iLAogICAgICAgICJhcnRpc3Rl
IjogIlx4YTlBUlQiLAogICAgICAgICJhbGJ1bSI6ICJceGE5YWxiIiwKICAgICAgICAiYW5uZWUi
OiAiXHhhOWRheSIsCiAgICAgICAgImdlbnJlIjogIlx4YTlnZW4iLAogICAgfQogICAgZm9yIGNo
YW1wLCBjbGUgaW4gY29ycmVzcG9uZGFuY2UuaXRlbXMoKToKICAgICAgICBpZiB0YWdzLmdldChj
aGFtcCk6CiAgICAgICAgICAgIGF1ZGlvW2NsZV0gPSBbdGFnc1tjaGFtcF1dCiAgICBpZiB0YWdz
LmdldCgiYXJ0aXN0ZSIpOgogICAgICAgIGF1ZGlvWyJhQVJUIl0gPSBbdGFnc1siYXJ0aXN0ZSJd
XQogICAgYXVkaW8uc2F2ZSgpCiAgICBwcmludCgiT0siKQoKCmRlZiBtYWluKCk6CiAgICBzeXMu
YXJndiA9IFthLnN0cmlwKGNocigzNCkgKyBjaHIoMzkpICsgIiBcclxuXHQiKSBmb3IgYSBpbiBz
eXMuYXJndl0KICAgIGlmIGxlbihzeXMuYXJndikgPj0gMyBhbmQgc3lzLmFyZ3ZbMV0gPT0gImlu
Zm8iOgogICAgICAgIG1vZGVfaW5mbyhzeXMuYXJndlsyXSkKICAgIGVsaWYgbGVuKHN5cy5hcmd2
KSA+PSA0IGFuZCBzeXMuYXJndlsxXSA9PSAiZGwiOgogICAgICAgIG1vZGVfZGwoc3lzLmFyZ3Zb
Ml0sIHN5cy5hcmd2WzNdKQogICAgZWxpZiBsZW4oc3lzLmFyZ3YpID49IDIgYW5kIHN5cy5hcmd2
WzFdID09ICJkbCI6CiAgICAgICAgdHJ5OgogICAgICAgICAgICB3aXRoIG9wZW4ob3MucGF0aC5q
b2luKERPU1NJRVIsICJ1cmwudHh0IiksICJyIiwgZW5jb2Rpbmc9InV0Zi04IikgYXMgZjoKICAg
ICAgICAgICAgICAgIHVybCA9IGYucmVhZCgpLnN0cmlwKCkKICAgICAgICBleGNlcHQgRXhjZXB0
aW9uOgogICAgICAgICAgICBlcnJldXIoInVybCBpbnRyb3V2YWJsZSA6IGwnw6l0YXBlIGluZm8g
bidhIHBhcyBhYm91dGkiKQogICAgICAgIG1vZGVfZGwodXJsLCBzeXMuYXJndlsyXSBpZiBsZW4o
c3lzLmFyZ3YpID4gMiBlbHNlIE5vbmUpCiAgICBlbHNlOgogICAgICAgIGVycmV1cigidXNhZ2Ug
OiB5dG0ucHkgaW5mbyBVUkwgfCB5dG0ucHkgZGwgVVJMIEJBU0U2NCIpCgoKbWFpbigpCg==
"""


def titre(texte):
    print()
    print("== " + texte)


def verifier_bibliotheques():
    manquantes = []
    for nom in ("yt_dlp", "mutagen"):
        try:
            __import__(nom)
        except Exception:
            manquantes.append(nom.replace("_", "-"))
    if manquantes:
        print("Il manque : " + ", ".join(manquantes))
        print("Tapez d'abord cette commande, puis relancez l'installateur :")
        print("    pip install yt-dlp mutagen")
        sys.exit(1)
    print("yt-dlp et mutagen sont installés.")


def installer_script():
    source = base64.b64decode("".join(YTM_B64.split())).decode("utf-8")
    compile(source, "ytm.py", "exec")  # vérifie que le texte n'est pas abîmé
    os.makedirs(DOSSIER_MUSIQUE, exist_ok=True)
    if os.path.exists(CHEMIN_YTM):
        with open(CHEMIN_YTM, "r", encoding="utf-8") as f:
            ancien = f.read()
        if ancien == source:
            print("ytm.py est déjà à jour.")
            return
        os.replace(CHEMIN_YTM, CHEMIN_YTM + ".bak")
        print("L'ancien ytm.py est conservé sous le nom ytm.py.bak.")
    with open(CHEMIN_YTM, "w", encoding="utf-8") as f:
        f.write(source)
    print("ytm.py installé dans " + BASE)


def lire_cle_existante():
    try:
        with open(CHEMIN_CLE, "r", encoding="utf-8") as f:
            return f.read().strip()
    except Exception:
        return ""


def saisir(invite, secret=False):
    try:
        if secret:
            return getpass.getpass(invite).strip()
        return input(invite).strip()
    except (EOFError, KeyboardInterrupt):
        return ""


def tester_cle(cle):
    url = "https://generativelanguage.googleapis.com/v1beta/models?pageSize=1"
    req = urllib.request.Request(url, headers={"x-goog-api-key": cle})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            json.load(r)
        print("La clé est acceptée par Google.")
    except urllib.error.HTTPError as e:
        if e.code in (400, 401, 403):
            print("Google refuse cette clé (erreur " + str(e.code) + "). Vérifiez qu'elle est complète.")
        else:
            print("Vérification impossible pour le moment (erreur " + str(e.code) + ").")
    except Exception:
        print("Vérification impossible (pas de connexion ?). La clé est enregistrée quand même.")


def configurer_cle():
    existante = lire_cle_existante()
    if existante:
        rep = saisir("Une clé Gemini est déjà enregistrée. La conserver ? [O/n] ")
        if rep.lower() not in ("n", "non"):
            print("Clé conservée.")
            return
    print("Collez votre clé Gemini puis validez (rien ne s'affiche pendant la saisie).")
    print("Entrée seule pour passer : les tags viendront alors de YouTube uniquement.")
    cle = saisir("Clé Gemini : ", secret=True).strip('"').strip("'")
    if not cle:
        print("Aucune clé enregistrée. Relancez l'installateur plus tard pour en ajouter une.")
        return
    with open(CHEMIN_CLE, "w", encoding="utf-8") as f:
        f.write(cle)
    print("Clé enregistrée dans cle_gemini.txt.")
    tester_cle(cle)


def main():
    print("Installation de « YouTube vers VLC »")
    titre("1. Bibliothèques")
    verifier_bibliotheques()
    titre("2. Script")
    installer_script()
    titre("3. Clé Gemini")
    configurer_cle()
    titre("Terminé")
    print("Prochaines étapes :")
    print("  - importer le raccourci « YouTube vers VLC » (lien iCloud) ou le recréer ;")
    print("  - dans ses actions, re-sélectionner les dossiers a-Shell et VLC ;")
    print("  - tester avec une vidéo dont vous avez le droit de récupérer l'audio.")
    print("Pensez à ne pas photographier cet écran, et à taper : clear")


main()
