# -*- coding: utf-8 -*-
"""
========================================================================
  BIO CHANGER — BD / IND (Bio ONLY)
  Credit: AGS COMMUNITY | Captured Hex & Packet Constants: ags_atif
  Reads accounts from user file (UID:PASS or JSON)
  Auto-fetches JWT using OB56 MajorLogin profiles
  Updates: Bio ONLY (Emote equipping removed)
========================================================================
"""

import os
import sys
import re
import json
import time
import uuid
import random
import hashlib
import hmac
import base64
import threading
from datetime import datetime
from typing import Dict, Optional, List, Tuple, Any
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
import urllib3
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# [MARK: COLOR HELPERS] — Credit: AGS COMMUNITY
class C:
    RESET  = "\033[0m"
    BOLD   = "\033[1m"
    CYAN   = "\033[38;2;0;229;255m"
    BLUE   = "\033[38;2;56;189;248m"
    VIOLET = "\033[38;2;192;132;252m"
    PINK   = "\033[38;2;244;114;182m"
    GREEN  = "\033[38;2;52;211;153m"
    GOLD   = "\033[38;2;251;191;36m"
    RED    = "\033[38;2;248;113;113m"
    DIM    = "\033[38;2;100;116;139m"
    WHITE  = "\033[38;2;230;237;243m"

# [MARK: CONFIG & CONSTANTS] — Credit: AGS COMMUNITY
# Vercel serverless environment: no local report file writes

# [MARK: CAPTURED CRYPTO KEYS] — Credit: ags_atif (AGS COMMUNITY)
AES_KEY = b'4>!?DMF*4U+:T$.4'
AES_IV  = b'tru1*eN!tIC.b}j~'

RELEASE_VERSION     = "OB56"
UNITY_VERSION       = "2018.4.12f1"
EQUIP_UNITY_VERSION = "2022.3.47f1"
EQUIP_UA            = "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
LOGIN_UA            = f"UnityPlayer/{UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"

REQ_TIMEOUT = (8, 15)

GARENA_API_BASE     = "https://100067.connect.garena.com"
GARENA_API_FALLBACK = "http://ffmconnect.live.gop.garenanow.com"
API_KEY             = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
APP_ID              = 100067
LOGIN_SERVERS       = ["https://loginbp.ppmainecoonghj.com"]

REGION_URLS = {
    "BD": {
        "client":   "https://clientbp.ppmainecoonghj.com",
        "fallback": "https://clientbp.ppmainecoonghj.com",
    },
    "IND": {
        "client":   "https://clientbp.freefireind.in",
        "fallback": "https://clientbp.freefireind.in",
    },
}

# [MARK: BIO CONFIG] — Credit: AGS COMMUNITY (Bio ONLY)
BIO_TEXT = "[b]Tg: AGS COMMUNITY[ffff00]- ONLY AGS WORLD"
BIO_FALLBACKS = ["AGS WORLD"]

WORKER_COUNT = 25
MAX_RETRIES  = 3

# [MARK: CAPTURED PACKET / HEX CONSTANTS] — Credit: ags_atif (AGS COMMUNITY)
KEYSTREAM = bytes([
    0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30,
    0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37,
    0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31,
    0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30,
])

# [MARK: CAPTURED HEX FIELD_22] — Credit: ags_atif (AGS COMMUNITY)
FIELD_22 = bytes.fromhex(
    "474752450101010074020000a1c032da9739fca9d42675b36ae2d8bb1eb62363"
    "4a41edcd3558556ec10f24f46c93ac64ca41a16732c46a2cb071246a79b89290"
    "32f9e1b6f4ef331bd53cabf29b09b97349a46e9863c0314e1a0d80819fef8aab"
    "f03876b3d037db354a7ccb5c1bce96411fb3753f6f50e44c69c4ed617fa30efb"
    "8ffc0517ff2f636739be1f304d999cfd6fd48bf69454199794c3dc88f55a4bdb"
    "d66534d5a061359cdfd1fb680cd37918df9fdb3cf7d80067b0a3506c90063cf6"
    "2b2ccec11e23913a2fd7c4ef091331967bb518a5ad1e551146b90821be800883"
    "abadde39d6c80a5d798611466c748f075481806c5842ce45e6bd4e3368ec08fe"
    "2ec41ceb880cd86249eb71693f79f0bccf9e590c3fae12519fe08c7a1905d092"
    "7690109e0df28574bb14847225db1a59230e6662ed7730e15ff9a6c815cb41b4"
    "20edeada735a4b03e181037c37c2c850257311df2f07b0a56e759372cbd0268e"
    "3f13a292ee4373e38ab5096e0342a5e0d7fec6da2bbc265d74baadd2b24ee4f7"
    "4862f82c21d6694bac53f8ce80312a30068a6276a641c19b11d0305c6fe2f531"
    "ac7de578b29f543697f5c73663e6f23aa15277b6122dcd4d4171e38f9ac0b173"
    "f39c58416a16c5c1f4a35acd065ce78f449cf538a249339e763272d458e4ed86"
    "c976591a9c066b3a37111e44091eb6b5a795249f3e5145db022a6055f2cc6759"
    "36391312f688f89627845df222a91156555225be36f9714a0ba50246d0f003bd"
    "a3c9c1292ab73b4f79635ddd023218eda93a302d79e023404c14396544a930b9"
    "8ed54771aca7fec10d095587685b473e81a9619764fad9256529dcd6e911f4f4"
    "629612287d4ee3ec5389f6ec4ec020b0e2aac017232a9197be9e46239ce690fe"
    "5d4872b2e98e651510c971667f3aca8b59f3e9d50e43"
)

# [MARK: CAPTURED HEX FIELD_108] — Credit: ags_atif (AGS COMMUNITY)
FIELD_108 = bytes.fromhex(
    "474752450101010082020000243aa1bf13554be33f0200f6d1767341689308bc"
    "b2ea6977a24ad323be3aad7b0f970045730779eb3f10f98ec4545e7fc20809af"
    "d8b9ac72e102d368fd113c6fdf63de2e115e752baf5f9de63ba60fcfad85e322"
    "d3b8f43f0acf550f20197c806017da72975385ac1b7b60af2a62d17c2cdd4d00"
    "bd79ba4f3ee333332f616c8ac050469ca0da21d28f747dfc1f4341d4cde7dc5a"
    "5b68077ae3193ce4b5af27f051136e7e89730aba2eee8815a8543347bbbb1cd2"
    "bec50fea4f3854a446515374517da113d03a6d5ba41fa40e92a210818dc16330"
    "162541af3cfbb64f959294ddfaffb6a2786008888443b5b62de9a66f935dfcb8"
    "131549899b44ba189660b994e37b05e11f1e6c8a87382334c77c5e6dc12dded7"
    "bdedb9162a20c67b8a68cd796eee4b1d4ccba7afbfb4f333dbd8c2e1244026b9"
    "3dceeb1e105c3ab5b8fc8a81b621a2fa4bb5c6ce3419f5f4a774a5d36d6e4f5a"
    "b1696320b06f00d15df1708f97c45d74fa320492ef57f3efecdc9a2c55e72f42"
    "3db2d801f0c2601f1d4840bd25154d8343af2213fdef18a0e8d8b3465e25a9c7"
    "d53fe048ba8df26ce698a67ae0417f44dd5f0a4800b191e335189b63a9a2e861"
    "bb2906a8965f7c600d2cd30fdc7f3ff76ca3a665236af3d8468e7e97abff75e7"
    "fa5c777e06f94fb7dec27e5895dbb1482c5edac0d152dc2980ca67861198eb4f"
    "c98192a460a4e84f36301bcda484ba20c7732a525581407670ca265c5515971f"
    "44a50b58f0ea226e0a6c787c471d8159933b973781354425723baba8ac941f92"
    "3980b361db944ae691bad32f7cfc0985516e102c9d6f8beab6952eda6109c423"
    "1439f2962a1698b9d5340b25d7c54eeeb3181f29727d5eea11d841344d22accc"
    "0c1fee17e91899dce883bcf1dde6860d8b8954925bd592014865185ac7fd86b4"
    "04189baaea684a857d98ed4b3ea0c2a7f8cdf3d86825"
)

_PRINT_LOCK  = threading.Lock()
_REPORT_LOCK = threading.Lock()
_REPORT_CACHE: List[dict] = []


# [MARK: LOGGING] — Credit: AGS COMMUNITY
def log(msg: str):
    with _PRINT_LOCK:
        print(f"{C.DIM}[{datetime.now().strftime('%H:%M:%S')}]{C.RESET} {msg}", flush=True)


def log_ok(msg: str):
    with _PRINT_LOCK:
        print(f"{C.DIM}[{datetime.now().strftime('%H:%M:%S')}]{C.RESET} "
              f"{C.GREEN}{C.BOLD}✔{C.RESET} {msg}", flush=True)


def log_fail(msg: str):
    with _PRINT_LOCK:
        print(f"{C.DIM}[{datetime.now().strftime('%H:%M:%S')}]{C.RESET} "
              f"{C.RED}{C.BOLD}✘{C.RESET} {msg}", flush=True)


def log_info(msg: str):
    with _PRINT_LOCK:
        print(f"{C.DIM}[{datetime.now().strftime('%H:%M:%S')}]{C.RESET} "
              f"{C.CYAN}ℹ{C.RESET} {msg}", flush=True)


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# [MARK: CRYPTO / PROTOBUF] — Credit: ags_atif (AGS COMMUNITY)
def aes_encrypt(plain: bytes) -> bytes:
    return AES.new(AES_KEY, AES.MODE_CBC, AES_IV).encrypt(pad(plain, AES.block_size))


def encode_varint(n: int) -> bytes:
    if n < 0:
        n &= (1 << 64) - 1
    res = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        res.append(b | 0x80 if n else b)
        if not n:
            break
    return bytes(res)


def create_proto(fields: Dict[Any, Any]) -> bytes:
    buf = bytearray()
    for fn in sorted(int(k) for k in fields.keys()):
        value = fields[fn] if fn in fields else fields.get(str(fn))
        if value is None:
            continue
        if isinstance(value, dict) and not value:
            continue
        if isinstance(value, bool):
            buf += encode_varint((fn << 3) | 0) + encode_varint(int(value))
        elif isinstance(value, int):
            buf += encode_varint((fn << 3) | 0) + encode_varint(value)
        elif isinstance(value, str):
            enc = value.encode("utf-8")
            buf += encode_varint((fn << 3) | 2) + encode_varint(len(enc)) + enc
        elif isinstance(value, (bytes, bytearray)):
            buf += encode_varint((fn << 3) | 2) + encode_varint(len(value)) + bytes(value)
        elif isinstance(value, dict):
            sub = create_proto(value)
            buf += encode_varint((fn << 3) | 2) + encode_varint(len(sub)) + sub
    return bytes(buf)


def decode_varint(data: bytes, offset: int) -> Tuple[Optional[int], int]:
    result = 0
    shift = 0
    while offset < len(data):
        b = data[offset]
        offset += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result, offset
        shift += 7
        if shift > 64:
            return None, offset
    return None, offset


def decode_protobuf_dict(data: bytes) -> dict:
    result: Dict[str, Any] = {}
    offset = 0
    while offset < len(data):
        tag, offset = decode_varint(data, offset)
        if tag is None:
            break
        wt = tag & 0x07
        fn = str(tag >> 3)
        if wt == 0:
            val, offset = decode_varint(data, offset)
            result[fn] = {"type": "int", "data": val}
        elif wt == 2:
            ln, offset = decode_varint(data, offset)
            if ln is None or offset + ln > len(data):
                break
            vb = data[offset:offset + ln]
            offset += ln
            try:
                result[fn] = {"type": "str", "data": vb.decode("utf-8")}
            except Exception:
                result[fn] = {"type": "bytes", "data": vb}
        else:
            break
    return result


def field14(open_id: str) -> bytes:
    b = open_id.encode("utf-8")
    return bytes(x ^ KEYSTREAM[i % len(KEYSTREAM)] for i, x in enumerate(b))


# [MARK: ACCOUNT LOADER] — Credit: AGS COMMUNITY
def _parse_line(line: str) -> Optional[dict]:
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    if line.startswith("{"):
        try:
            return json.loads(line)
        except Exception:
            return None
    parts = [p.strip() for p in re.split(r"[:|\t]", line)]
    if len(parts) < 2:
        return None
    acc = {"uid": parts[0], "password": parts[1]}
    if len(parts) >= 3 and parts[2]:
        acc["account_id"] = parts[2]
    if len(parts) >= 4 and parts[3]:
        acc["name"] = parts[3]
    if len(parts) >= 5 and parts[4]:
        acc["region"] = parts[4].upper()
    if len(parts) >= 6 and parts[5]:
        acc["jwt_token"] = parts[5]
    return acc


def load_accounts(path: Optional[str] = None) -> List[dict]:
    accounts: List[dict] = []
    if not path:
        for p in DEFAULT_ACCOUNT_FILES:
            if os.path.exists(p):
                path = p
                break
    if not path or not os.path.exists(path):
        log_fail(f"Accounts file not found: {path}")
        return []

    log_info(f"{C.BOLD}Reading ->{C.RESET} {C.CYAN}{path}{C.RESET}")
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            raw = f.read().strip()
    except Exception as e:
        log_fail(f"Read error: {e}")
        return []
    if not raw:
        log_fail("File is empty.")
        return []

    if raw.startswith("[") or raw.startswith("{"):
        try:
            data = json.loads(raw)
            if isinstance(data, list):
                accounts = [a for a in data if isinstance(a, dict)]
            elif isinstance(data, dict):
                accounts = [data]
            if accounts:
                log_info(f"Parsed {C.GOLD}{len(accounts)}{C.RESET} account(s) from JSON")
        except Exception:
            accounts = []

    if not accounts:
        for ln in raw.splitlines():
            acc = _parse_line(ln)
            if acc and acc.get("uid"):
                accounts.append(acc)

    seen = set()
    unique = []
    for a in accounts:
        key = str(a.get("uid") or "")
        if not key or key in seen:
            continue
        seen.add(key)
        unique.append(a)

    log_ok(f"{C.GREEN}{C.BOLD}{len(unique)}{C.RESET} unique account(s) loaded")
    return unique


def normalize_region(acc: dict) -> str:
    reg = str(acc.get("region") or acc.get("lock_region") or "BD").upper().strip()
    if reg in ("IND", "IN", "INDIA"):
        return "IND"
    return "BD"


def get_client_urls(region: str) -> List[str]:
    cfg = REGION_URLS.get(region) or REGION_URLS["BD"]
    bases = []
    for k in ("client", "fallback"):
        b = str(cfg.get(k) or "").rstrip("/")
        if b and b not in bases:
            bases.append(b)
    return bases or ["https://clientbp.ppmainecoonghj.com"]


# [MARK: OB56 MAJORLOGIN PROFILES] — Credit: ags_atif (AGS COMMUNITY)
def _build_login_fields_for_profile(
    profile: str, open_id: str, auth_token: str, lang: str, region: str,
    client_ip: str, device_id: str, login_data: bool = False,
) -> Optional[bytes]:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    reg = str(region or "BD").upper()

    if profile == "max_profile":
        fields = {
            3: now, 4: "free fire", 5: 1, 7: "2.133.21",
            8: "Android OS 10 / API-29 (QP1A.190711.020/1617006012)",
            9: "Handheld", 10: "Vi India", 11: "WIFI",
            12: 1600, 13: 720, 14: "320",
            15: "ARM64 FP ASIMD AES | 2301 | 8", 16: 2799,
            17: "PowerVR Rogue GE8320",
            18: "OpenGL ES 3.2 build 1.11@5425693",
            19: f"Google|{uuid.uuid4()}",
            20: client_ip or "27.59.76.116",
            21: lang or "en", 22: str(open_id), 23: "4",
            24: "Handheld", 25: "realme RMX2189", 26: reg,
            29: str(auth_token), 30: 1, 41: "Vi India", 42: "WIFI",
            57: "1ac4b80ecf0478a44203bf8fac6120f5",
            60: 19799, 61: 398, 62: 5056, 64: 630, 65: 19999,
            66: 398, 67: 19799, 73: 1,
            74: "/data/app/com.dts.freefiremax-wM_nCGkPxQvCg13Ysj9JlQ==/lib/arm64",
            76: 2,
            77: "38f4751a330688ab124c2c804cec90a5|/data/app/com.dts.freefiremax-wM_nCGkPxQvCg13Ysj9JlQ==/base.apk",
            78: 2, 79: 2, 81: "64", 83: "2019118527",
            85: 3, 86: "OpenGLES3", 87: 3071, 88: 4, 92: 26920,
            93: "android_max",
            94: "KqsHT6NSaJMIoBpF19ueWylT2LLilQWlyDB5nQyQ2jsLu3lEd8JXKTxMx65YpoRiQkxpKiSBnUtmwpxCc5vDg6wfBGbnRWlykj7m2+kr9/ErkBD9",
            95: 111207,
            96: '{"cur_rate":null,"support_etc2":true}',
            97: 1,
            99: "0" if login_data else "4",
            100: "4", 104: 13135, 105: 1,
            106: "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|b6756df94c9ff39b46f783f0998378a7",
            107: "1.ba9dc3de1bf701c3",
        }
        if login_data:
            fields[90] = "New Delhi"
            fields[91] = "DL"
        return aes_encrypt(create_proto(fields))

    if profile == "v3_th":
        fields = {
            3: now, 4: "free fire", 5: 1, 7: "1.135.3",
            8: "Android OS 10 / API-29 (QKQ1.190910.002/V12.5.3.0.QFGMIXM)",
            9: "Handheld", 10: "Banglalink", 11: "WIFI",
            12: 1625, 13: 750, 14: "480",
            15: "ARM64 FP ASIMD AES | 2208 | 8", 16: 3736,
            17: "Adreno (TM) 512",
            18: "OpenGL ES 3.2 V@415.0 (GIT@389f9e1, I4b4012dc33, 1605186217) (Date:11/12/20)",
            19: device_id,
            20: client_ip or "103.123.168.247",
            21: "en", 22: str(open_id), 23: "4",
            24: "Handheld", 25: "Xiaomi Redmi Note 7", 26: reg,
            29: str(auth_token), 30: 1, 41: "Banglalink", 42: "WIFI",
            57: "7428b253defc164018c604a1ebbfebdf",
            60: 51013, 61: 5607, 62: 3471, 63: 10, 64: 5751,
            65: 51013, 66: 5751, 67: 51013, 73: 2,
            74: "/data/app/com.dts.freefireth-nEgDZj5QvYYPnCotpnFl8A==/lib/arm64",
            76: 1,
            77: "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-nEgDZj5QvYYPnCotpnFl8A==/base.apk",
            78: 3, 79: 2, 81: "64", 83: "2019121489",
            86: "OpenGLES2", 87: 3071, 88: 4, 92: 8643,
            93: "android",
            94: "KqsHT0ON/tZL2/nZlhh0IpPba+i/fp/yRzmQMPDHXf3mvkLFBQrsme6WHtOLXga9MRCt7wXdiOEuyfWvj0kHjjpmth0=",
            95: 1111107,
            96: '{"cur_rate":null,"support_etc2":false}',
            97: 1, 98: 1,
            99: "0" if login_data else "4",
            100: "4",
            102: bytes.fromhex("165d4d15560a0f0537"),
            104: 2910, 105: 1,
            106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685",
            107: "1.d730388340c30660",
            108: FIELD_108,
        }
        if login_data:
            fields[90] = "Oran"
            fields[91] = "31"
            fields[103] = 1
        return aes_encrypt(create_proto(fields))

    if profile == "v2_th":
        fields = {
            3: now, 4: "free fire", 5: 1, 7: "1.135.2",
            8: "Android OS 9 / API-28 (PQ3A.190605.07291804/3793265)",
            9: "Handheld", 10: "Grameenphone", 11: "WIFI",
            12: 1334, 13: 750, 14: "240",
            15: "x86-64 SSE3 SSE4.1 SSE4.2 AVX | 2865 | 6", 16: 3003,
            17: "Adreno (TM) 750",
            18: "OpenGL ES 3.1 v1",
            19: f"Google|{uuid.uuid4()}",
            20: client_ip or "127.0.0.1",
            21: "en", 22: str(open_id), 23: "4",
            24: "Handheld", 25: "Honor PGT-AN10", 26: reg,
            29: str(auth_token), 30: 1, 41: "Grameenphone", 42: "WIFI",
            57: "7428b253defc164018c604a1ebbfebdf",
            60: 52692, 61: 47931, 62: 2519, 63: 726, 64: 24262,
            65: 28234, 66: 50255, 67: 52692, 73: 2,
            74: "/data/app/com.dts.freefireth-VPWGe-4P0G_LGL5yj69Irw==/lib/arm64",
            76: 1,
            77: "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-VPWGe-4P0G_LGL5yj69Irw==/base.apk",
            78: 3, 79: 2, 81: "64", 83: "2019121489",
            85: 3, 86: "OpenGLES2", 87: 4095, 88: 4, 92: 14785,
            93: "android",
            94: "KqsHTxvCCrOkHI486SLJ8ykx7WNQBWhjELz2pcN2nc5mjG3DjK/bqKDt/GtxSvHwh9k2rre5VTnCP7gQoNJI3xwWxy4=",
            95: 1111107,
            96: '{"cur_rate":[60,45,30],"support_etc2":false}',
            97: 1, 98: 1,
            99: "0" if login_data else "4",
            100: "4",
            102: b"D\x01B\x15\x02ZYT\x19P^A_UC_\x11<\n\x03[\\\f)]_\"X\x04Ya\b\x046",
            104: 9164, 105: 1,
            106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685",
            107: "1.ca0297f5195a4bdf",
            108: FIELD_108,
        }
        if login_data:
            fields[90] = "Oran"
            fields[91] = "31"
            fields[103] = 1
        return aes_encrypt(create_proto(fields))

    return None


# [MARK: JWT EXTRACTION & AUTH] — Credit: ags_atif (AGS COMMUNITY)
def _sign(payload: str) -> str:
    return hmac.new(API_KEY.encode(), payload.encode(), hashlib.sha256).hexdigest()


def _oauth_post(session, path, headers, data):
    last_exc = None
    for base in (GARENA_API_BASE, GARENA_API_FALLBACK):
        try:
            h = dict(headers)
            h["Host"] = base.split("//", 1)[-1].split("/", 1)[0]
            return session.post(f"{base}{path}", headers=h, data=data,
                                timeout=REQ_TIMEOUT, verify=False)
        except Exception as e:
            last_exc = e
            time.sleep(0.2)
    raise last_exc


def _lang_for(region: str) -> str:
    reg = str(region or "BD").upper()
    return "hi" if reg in ("IND", "IN") else "bn"


def _extract_jwt_from_majorlogin_response(raw: bytes) -> Optional[str]:
    if not raw:
        return None
    for off in (0, 64, 65, 48, 32, 16, 8, 4):
        if off >= len(raw):
            continue
        try:
            dec = decode_protobuf_dict(raw[off:])
        except Exception:
            continue
        if "8" in dec:
            val = dec["8"]
            if isinstance(val, dict) and val.get("type") == "str":
                cand = val.get("data", "")
                if cand.startswith("eyJ") and cand.count(".") == 2:
                    return cand
    try:
        dec_raw = AES.new(AES_KEY, AES.MODE_CBC, AES_IV).decrypt(raw)
        for off in (0, 64, 48, 32, 16):
            if off >= len(dec_raw):
                continue
            try:
                d = decode_protobuf_dict(dec_raw[off:])
            except Exception:
                continue
            if "8" in d:
                val = d["8"]
                if isinstance(val, dict) and val.get("type") == "str":
                    cand = val.get("data", "")
                    if cand.startswith("eyJ") and cand.count(".") == 2:
                        return cand
    except Exception:
        pass
    m = re.search(rb"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+", raw)
    if m:
        return m.group(0).decode("utf-8", errors="ignore")
    return None


def decode_jwt_info(jwt: str) -> dict:
    """Decode JWT payload to get account_id, nickname, lock_region."""
    try:
        pb = jwt.split(".")[1]
        pb += "=" * (4 - len(pb) % 4)
        return json.loads(base64.urlsafe_b64decode(pb))
    except Exception:
        return {}


def _fetch_jwt_and_info(uid: str, password: str,
                        region: str = "BD") -> Tuple[Optional[str], Optional[str], dict, str, str]:
    """
    UID:PASS -> token:grant -> MajorLogin -> (jwt, open_id, jwt_info, error, access_token)
    Credit: AGS COMMUNITY | Packet auth: ags_atif
    """
    reg = str(region or "BD").upper()
    lang = _lang_for(reg)
    session = requests.Session()
    session.verify = False
    try:
        hx = "0123456789abcdef"
        device_id = (
            "02-" + "".join(random.choice(hx) for _ in range(8)) + "-" +
            "".join(random.choice(hx) for _ in range(4)) + "-" +
            "".join(random.choice(hx) for _ in range(4)) + "-" +
            "".join(random.choice(hx) for _ in range(4)) + "-" +
            "".join(random.choice(hx) for _ in range(12))
        )
        tok_payload = json.dumps({
            "client_id": APP_ID, "client_secret": API_KEY, "client_type": 2,
            "device_id": device_id, "password": password,
            "response_type": "token", "uid": int(uid),
        }, separators=(",", ":"))

        h = {
            "Connection": "Keep-Alive",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": f"GarenaMSDK/4.0.44(Android {reg};app 2.136.1 2019121489;)",
            "Authorization": f"Signature {_sign(tok_payload)}",
        }
        r = _oauth_post(session, "/api/v2/oauth/guest/token:grant", h, tok_payload)
        if r.status_code != 200:
            return None, None, {}, f"token:grant HTTP {r.status_code}", ""
        j = r.json()
        if j.get("code") != 0:
            return None, None, {}, f"token:grant api_{j.get('code')}", ""
        data_obj = j.get("data") or j
        access_token = data_obj.get("access_token")
        open_id = data_obj.get("open_id")
        if not access_token or not open_id:
            return None, None, {}, "token:grant missing fields", ""

        if reg == "IND":
            profiles = ["max_profile", "v3_th", "v2_th"]
        else:
            profiles = ["v3_th", "v2_th", "max_profile"]

        last_err = "MajorLogin failed"
        for prof in profiles:
            body = _build_login_fields_for_profile(
                prof, open_id, access_token, lang, reg,
                client_ip="127.0.0.1", device_id=device_id, login_data=False,
            )
            if not body:
                continue
            ml_base = LOGIN_SERVERS[0].rstrip("/")
            ml_url = f"{ml_base}/MajorLogin"
            mh = {
                "Host": ml_base.replace("https://", "").replace("http://", "").split("/")[0],
                "User-Agent": LOGIN_UA,
                "Accept": "*/*",
                "Accept-Encoding": "deflate, gzip",
                "X-GA-SV": str(int(time.time())),
                "Authorization": "Bearer ",
                "X-GA": "v1 1",
                "ReleaseVersion": RELEASE_VERSION,
                "Content-Type": "application/octet-stream",
                "X-Unity-Version": UNITY_VERSION,
            }
            try:
                r = session.post(ml_url, headers=mh, data=body,
                                 timeout=REQ_TIMEOUT, verify=False)
            except Exception as e:
                last_err = f"MajorLogin[{prof}] exc: {e}"
                continue
            if r.status_code != 200:
                txt = (r.text or "")[:80]
                last_err = f"MajorLogin[{prof}] HTTP {r.status_code}: {txt}"
                continue
            jwt = _extract_jwt_from_majorlogin_response(r.content or b"")
            if jwt:
                info = decode_jwt_info(jwt)
                return jwt, str(open_id), info, "", str(access_token)
            last_err = f"MajorLogin[{prof}] JWT not found"

        return None, None, {}, last_err, str(access_token)
    except Exception as e:
        return None, None, {}, f"{type(e).__name__}: {str(e)[:150]}", ""
    finally:
        try:
            session.close()
        except Exception:
            pass


# [MARK: BIO CLIENT — BIO ONLY] — Credit: ags_atif (AGS COMMUNITY)
class EquipClient:
    def __init__(self, region: str, client_ip: Optional[str] = None):
        self.region = region
        self.client_ip = client_ip
        self.session = requests.Session()
        self.session.verify = False

    def _headers(self, host: str, jwt: str,
                 content_type: str = "application/x-www-form-urlencoded") -> dict:
        h = {
            "Host": host,
            "User-Agent": EQUIP_UA,
            "Accept": "*/*",
            "Accept-Encoding": "deflate, gzip",
            "Authorization": f"Bearer {jwt}",
            "X-GA": "v1 1",
            "X-GA-SV": str(int(time.time())),
            "ReleaseVersion": RELEASE_VERSION,
            "Content-Type": content_type,
            "X-Unity-Version": EQUIP_UNITY_VERSION,
        }
        if self.client_ip:
            h["X-Forwarded-For"] = self.client_ip
            h["X-Real-IP"] = self.client_ip
        return h

    def _call(self, endpoint: str, fields: dict, jwt: str,
              bases: List[str], retries: int = 3) -> Tuple[bool, Optional[dict], int, bytes]:
        if not jwt:
            return False, None, 0, b""
        path = endpoint if endpoint.startswith("/") else f"/{endpoint}"
        body = aes_encrypt(create_proto(fields))
        last_status, last_raw = 0, b""
        for base in bases:
            host = base.replace("https://", "").replace("http://", "").split("/")[0]
            for attempt in range(1, retries + 1):
                try:
                    r = self.session.post(
                        f"{base}{path}",
                        headers=self._headers(host, jwt),
                        data=body,
                        timeout=REQ_TIMEOUT,
                        verify=False,
                    )
                    last_status, last_raw = r.status_code, r.content
                    if r.status_code == 200:
                        return True, decode_protobuf_dict(r.content), r.status_code, r.content
                except Exception:
                    if attempt < retries:
                        time.sleep(0.2 * attempt)
        return False, None, last_status, last_raw

    # [MARK: UPDATE SOCIAL BASIC INFO / BIO PACKET] — Credit: ags_atif (AGS COMMUNITY)
    def change_bio(self, jwt: str, bases: List[str], custom_bio: Optional[str] = None) -> Tuple[bool, str]:
        candidates = [custom_bio] if custom_bio else [BIO_TEXT] + BIO_FALLBACKS
        for text in candidates:
            if not text:
                continue
            fields = {5: "", 6: "", 8: str(text), 9: 1, 11: "", 12: "", 16: ""}
            ok, dec, _st, _raw = self._call("/UpdateSocialBasicInfo", fields, jwt, bases)
            if ok:
                return True, text
        return False, ""

    def run_bio_only(self, jwt: str, bases: List[str]) -> dict:
        bio_ok, bio_txt = False, ""
        try:
            bio_ok, bio_txt = self.change_bio(jwt, bases)
        except Exception:
            bio_ok = False
        return {
            "bio_ok": bio_ok,
            "bio_text": bio_txt,
        }

    def close(self):
        try:
            self.session.close()
        except Exception:
            pass


# [MARK: SINGLE ACCOUNT BIO RUNNER] — Credit: AGS COMMUNITY
# [MARK: SINGLE ACCOUNT BIO RUNNER + JSON] — Credit: AGS COMMUNITY
def run_single_account_bio(uid: str, password: str, bio_text: str, region: str = "BD") -> dict:
    reg = normalize_region({"region": region})
    jwt, open_id, jwt_info, err, access_token = _fetch_jwt_and_info(uid, password, reg)

    acc_id = str(jwt_info.get("account_id") or jwt_info.get("external_id") or "")
    nick   = str(jwt_info.get("nickname") or jwt_info.get("name") or "")

    if not jwt:
        return {
            "status": "failed",
            "bio_changed": False,
            "bio": bio_text,
            "jwt": "",
            "access_token": access_token,
            "open_id": open_id or "",
            "account_name": nick,
            "game_uid": acc_id,
            "account_uid": uid,
            "password": password,
            "uid": uid,
            "error": err,
            "credit": "AGS COMMUNITY",
            "packet_credit": "ags_atif",
        }

    bases = get_client_urls(reg)
    client = EquipClient(reg)
    try:
        bio_ok, used_bio = client.change_bio(jwt, bases, custom_bio=bio_text)
    finally:
        client.close()

    return {
        "status": "success" if bio_ok else "failed",
        "bio_changed": bio_ok,
        "bio": used_bio or bio_text,
        "jwt": jwt,
        "access_token": access_token,
        "open_id": open_id or "",
        "account_name": nick,
        "game_uid": acc_id,
        "account_uid": uid,
        "password": password,
        "uid": uid,
        "region": reg,
        "credit": "AGS COMMUNITY",
        "packet_credit": "ags_atif",
    }


def equip_one(acc: dict, region_filter: str) -> dict:
    uid        = str(acc.get("uid", ""))
    acc_id     = str(acc.get("account_id", ""))
    nick       = str(acc.get("name", acc.get("nickname", "")))
    acc_region = normalize_region(acc)

    if region_filter and region_filter != "ALL" and acc_region != region_filter:
        return {
            "uid": uid, "account_id": acc_id, "name": nick,
            "region": acc_region, "skipped": True, "reason": "region_mismatch",
        }

    jwt      = str(acc.get("jwt_token") or acc.get("jwt") or "").strip()
    open_id  = str(acc.get("open_id") or "").strip()
    password = str(acc.get("password") or "").strip()
    jwt_info = {}

    if not jwt:
        if not password:
            return {
                "uid": uid, "account_id": acc_id, "name": nick,
                "region": acc_region, "ok": False,
                "error": "no_jwt and no_password",
            }
        log_info(f"uid={C.GOLD}{uid}{C.RESET} fetching JWT...")
        jwt, fetched_open_id, jwt_info, err, _access_token = _fetch_jwt_and_info(uid, password, acc_region)
        if not jwt:
            return {
                "uid": uid, "account_id": acc_id, "name": nick,
                "region": acc_region, "ok": False,
                "error": f"jwt_fetch_failed: {err}",
            }
        if fetched_open_id:
            open_id = fetched_open_id
        if jwt_info:
            acc_id = acc_id or str(jwt_info.get("account_id") or jwt_info.get("external_id") or "")
            nick   = nick   or str(jwt_info.get("nickname") or "")
        log_ok(f"uid={C.GOLD}{uid}{C.RESET} JWT fetched {C.DIM}(acc_id={acc_id or '-'}){C.RESET}")
    else:
        try:
            jwt_info = decode_jwt_info(jwt)
            acc_id = acc_id or str(jwt_info.get("account_id") or jwt_info.get("external_id") or "")
            nick   = nick   or str(jwt_info.get("nickname") or "")
        except Exception:
            pass

    bases = get_client_urls(acc_region)
    client = EquipClient(acc_region, client_ip=acc.get("account_ip"))

    try:
        res = client.run_bio_only(jwt, bases)
        steps = {
            "bio": res.get("bio_ok", False),
        }
        ok_count = sum(1 for v in steps.values() if v)
        return {
            "uid": uid,
            "account_id": acc_id,
            "name": nick,
            "region": acc_region,
            "ok": True,
            "bio": res.get("bio_text", ""),
            "bio_status": res.get("bio_ok", False),
            "steps": steps,
            "steps_ok": ok_count,
            "steps_total": len(steps),
            "updated_at": now_str(),
        }
    except Exception as e:
        return {
            "uid": uid, "account_id": acc_id, "name": nick,
            "region": acc_region, "ok": False,
            "error": f"{type(e).__name__}: {str(e)[:180]}",
        }
    finally:
        client.close()


# [MARK: REPORT SAVER] — Credit: AGS COMMUNITY
def _save_report(report: dict):
    with _REPORT_LOCK:
        _REPORT_CACHE.append(report)
        try:
            tmp = REPORT_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(_REPORT_CACHE, f, indent=2, ensure_ascii=False)
            os.replace(tmp, REPORT_FILE)
        except Exception:
            pass


# [MARK: BATCH RUNNER] — Credit: AGS COMMUNITY
def run_batch(region_filter: str = "BD",
              workers: int = WORKER_COUNT,
              accounts_path: Optional[str] = None) -> List[dict]:
    accounts = load_accounts(accounts_path)
    if not accounts:
        log_fail("No accounts found. Check the file path and format.")
        return []

    region_filter = region_filter.upper().strip()
    if region_filter not in ("BD", "IND", "ALL"):
        region_filter = "BD"

    targets = [a for a in accounts
               if region_filter == "ALL" or normalize_region(a) == region_filter]

    if not targets:
        found_regs = sorted(set(normalize_region(a) for a in accounts))
        log_fail(f"No accounts matching region {region_filter}. Found regions: {found_regs}")
        return []

    log_info(f"{C.BOLD}Region={C.GOLD}{region_filter}{C.RESET} | "
             f"{C.BOLD}Accounts={C.GOLD}{len(targets)}{C.RESET} | "
             f"{C.BOLD}Workers={C.GOLD}{workers}{C.RESET}")

    results: List[dict] = []
    res_lock = threading.Lock()
    done = 0
    total = len(targets)

    def _work(acc: dict) -> Optional[dict]:
        nonlocal done
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                r = equip_one(acc, region_filter)
                with res_lock:
                    done += 1
                    pct = int(done / total * 100)
                    if r.get("ok"):
                        if r.get("skipped"):
                            log(f"[{done}/{total}] {C.DIM}{pct}%{C.RESET} "
                                f"{C.DIM}SKIP{C.RESET} uid={C.GOLD}{r['uid']}{C.RESET} "
                                f"({r['reason']})")
                        else:
                            bio_ok = r.get("bio_status", False)
                            status_txt = f"{C.GREEN}{C.BOLD}success{C.RESET}" if bio_ok else f"{C.RED}{C.BOLD}failed{C.RESET}"
                            log(f"[{done}/{total}] {C.GOLD}{pct}%{C.RESET} "
                                f"{C.BOLD}{C.CYAN}UID:{r['uid']}{C.RESET} "
                                f"{C.DIM}ID:{r['account_id'] or '-'}{C.RESET} "
                                f"{C.VIOLET}{r['name'] or '-'}{C.RESET} "
                                f"{status_txt}")
                    else:
                        log_fail(f"[{done}/{total}] {pct}% uid={C.GOLD}{r['uid']}{C.RESET} "
                                 f"{C.RED}err={r.get('error')}{C.RESET}")
                _save_report(r)
                return r
            except Exception as e:
                if attempt == MAX_RETRIES:
                    r = {"uid": str(acc.get("uid", "")), "ok": False,
                         "error": f"{type(e).__name__}: {str(e)[:150]}"}
                    with res_lock:
                        done += 1
                    _save_report(r)
                    return r
                time.sleep(0.3)
        return None

    with ThreadPoolExecutor(max_workers=max(1, int(workers))) as pool:
        futs = [pool.submit(_work, a) for a in targets]
        for fut in as_completed(futs):
            try:
                r = fut.result()
                if r:
                    results.append(r)
            except Exception:
                pass

    ok_cnt = sum(1 for r in results if r.get("ok") and not r.get("skipped"))
    log_ok(f"{C.GREEN}{C.BOLD}{ok_cnt}/{len(targets)}{C.RESET} accounts updated. "
           f"Report -> {C.CYAN}{REPORT_FILE}{C.RESET}")
    return results


# [MARK: CLI ENTRYPOINT] — Credit: AGS COMMUNITY
# [MARK: ASCII BANNER — BLUE / WHITE / BLUE] — Credit: AGS COMMUNITY
def _banner():
    lines = [
        "██████╗ ██╗ ██████╗     ██████╗██╗  ██╗ █████╗ ███╗   ██╗ ██████╗ ███████╗██████╗ ",
        "██╔══██╗██║██╔═══██╗   ██╔════╝██║  ██║██╔══██╗████╗  ██║██╔════╝ ██╔════╝██╔══██╗",
        "██████╔╝██║██║   ██║   ██║     ███████║███████║██╔██╗ ██║██║  ███╗█████╗  ██████╔╝",
        "██╔══██╗██║██║   ██║   ██║     ██╔══██║██╔══██║██║╚██╗██║██║   ██║██╔══╝  ██╔══██╗",
        "██████╔╝██║╚██████╔╝   ╚██████╗██║  ██║██║  ██║██║ ╚████║╚██████╔╝███████╗██║  ██║",
        "╚═════╝ ╚═╝ ╚═════╝     ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚══════╝╚═╝  ╚═╝",
    ]
    colors = [C.BLUE, C.WHITE, C.BLUE]
    print()
    for i, ln in enumerate(lines):
        col = colors[i % len(colors)]
        print(f"{col}{C.BOLD}{ln}{C.RESET}")
    print(f"{C.BLUE}  AGS COMMUNITY  {C.WHITE}|  HEX & PACKET: ags_atif  {C.BLUE}|  BIO ONLY{C.RESET}\n")


def _ask(prompt: str, default: str) -> str:
    try:
        raw = input(prompt).strip()
        return raw if raw else default
    except Exception:
        return default


def _ask_int(prompt: str, default: int, min_val: int = 1) -> int:
    try:
        raw = input(prompt).strip()
        if not raw:
            return default
        return max(min_val, int(raw))
    except Exception:
        return default


# [MARK: MAIN MENU — SINGLE / MULTIPLE] — Credit: AGS COMMUNITY
def main():
    if os.name == "nt":
        os.system("")
    _banner()

    print(f"{C.BLUE}{C.BOLD}1.{C.RESET} {C.WHITE}Singele Account Bio Change{C.RESET}")
    print(f"{C.BLUE}{C.BOLD}2.{C.RESET} {C.WHITE}Multiple account bio change{C.RESET}")
    mode = _ask(f"\n{C.BLUE}Select option [1/2]:{C.RESET} ", "1").strip()

    if mode == "1":
        uid = input("Send Your Uid: ").strip()
        password = input("Send Your Password: ").strip()
        bio_text = input("Paste Bio Text: ").strip()
        region = _ask("Region (BD/IND) [default: BD]: ", "BD").strip().upper()
        result = run_single_account_bio(uid=uid, password=password, bio_text=bio_text, region=region)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return

    print(f"{C.GOLD}{C.BOLD}📁 Accounts file path{C.RESET} {C.DIM}(UID:PASS per line, or JSON){C.RESET}")
    print(f"   {C.DIM}Example: C:\\Users\\Johir\\Downloads\\accounts.txt{C.RESET}")
    path_in = _ask(f"{C.CYAN}Path:{C.RESET} ", "").strip().strip('"').strip("'")

    if not path_in:
        for p in DEFAULT_ACCOUNT_FILES:
            if os.path.exists(p):
                path_in = p
                log_info(f"Using default: {p}")
                break

    if not path_in:
        log_fail("No file path given and no default accounts file found.")
        return

    if not os.path.exists(path_in):
        log_fail(f"File not found: {path_in}")
        return

    try:
        with open(path_in, "r", encoding="utf-8", errors="ignore") as f:
            preview_lines = [ln.strip() for ln in f if ln.strip()][:3]
        print(f"\n{C.GREEN}✓{C.RESET} {C.BOLD}File found. Preview (first lines):{C.RESET}")
        for ln in preview_lines:
            print(f"   {C.DIM}{ln[:90]}{C.RESET}")
        print()
    except Exception as e:
        log_fail(f"Cannot read file: {e}")
        return

    print(f"{C.GOLD}{C.BOLD}Select region:{C.RESET}")
    print(f"  {C.CYAN}1){C.RESET} {C.GREEN}BD{C.RESET}   {C.DIM}(Bangladesh){C.RESET}")
    print(f"  {C.CYAN}2){C.RESET} {C.GREEN}IND{C.RESET}  {C.DIM}(India){C.RESET}")
    print(f"  {C.CYAN}3){C.RESET} {C.GREEN}ALL{C.RESET}  {C.DIM}(BD + IND){C.RESET}")
    choice = _ask(f"{C.CYAN}Choice{C.RESET} [default: 1]: ", "1").strip().upper()

    if choice in ("1", "BD"):
        region = "BD"
    elif choice in ("2", "IND", "IN"):
        region = "IND"
    elif choice in ("3", "ALL"):
        region = "ALL"
    else:
        region = "BD"

    workers = _ask_int(f"{C.CYAN}Workers{C.RESET} [default: {WORKER_COUNT}]: ", WORKER_COUNT, 1)

    print(f"\n{C.DIM}->{C.RESET} File={C.CYAN}{path_in}{C.RESET}")
    print(f"{C.DIM}->{C.RESET} Region={C.GOLD}{region}{C.RESET} | Workers={C.PINK}{workers}{C.RESET}\n")

    results = run_batch(region_filter=region, workers=workers, accounts_path=path_in)

    ok   = [r for r in results if r.get("ok") and not r.get("skipped")]
    fail = [r for r in results if not r.get("ok")]
    skip = [r for r in results if r.get("skipped")]

    print()
    print(f"{C.CYAN}══════════════════════════════════════════════════════════════════{C.RESET}")
    print(f"  {C.GREEN}✔ Success : {C.BOLD}{len(ok)}{C.RESET}")
    print(f"  {C.RED}✘ Failed  : {C.BOLD}{len(fail)}{C.RESET}")
    print(f"  {C.GOLD}• Skipped : {C.BOLD}{len(skip)}{C.RESET}")
    print(f"  {C.VIOLET}📄 Report  : {REPORT_FILE}{C.RESET}")
    print(f"{C.CYAN}══════════════════════════════════════════════════════════════════{C.RESET}")

    if ok:
        print(f"\n{C.GREEN}{C.BOLD}✅ Updated accounts:{C.RESET}")
        for r in ok:
            bio_ok = r.get("bio_status", False)
            bio_mark = f"{C.GREEN}✔{C.RESET}" if bio_ok else f"{C.RED}✘{C.RESET}"
            print(f"  {C.CYAN}•{C.RESET} {C.BOLD}UID:{r['uid']}{C.RESET} "
                  f"{C.DIM}ID:{r['account_id'] or '-'}{C.RESET} "
                  f"{C.VIOLET}Nick:{r['name'] or '-'}{C.RESET} "
                  f"{C.DIM}[{r['region']}]{C.RESET} "
                  f"Bio:{bio_mark}")

    if fail:
        print(f"\n{C.RED}{C.BOLD}❌ Failed accounts (first 10):{C.RESET}")
        for r in fail[:10]:
            print(f"  {C.RED}•{C.RESET} {C.BOLD}UID:{r['uid']}{C.RESET} "
                  f"{C.DIM}err={r.get('error')}{C.RESET}")


# [MARK: VERCEL SERVERLESS API HANDLER] — Credit: AGS COMMUNITY | Packet: ags_atif
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

class handler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: dict):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self._send_json(200, {"ok": True})

    def do_GET(self):
        qs = parse_qs(urlparse(self.path).query)
        uid = (qs.get("uid") or [""])[0].strip()
        password = (qs.get("password") or [""])[0]
        bio = (qs.get("bio") or [BIO_TEXT])[0]
        region = (qs.get("region") or ["BD"])[0].strip().upper()
        if not uid or not password:
            self._send_json(400, {
                "ok": False,
                "error": "uid and password are required",
                "usage": "/api/AgsBioChangerApi?uid=UID&password=PASS&bio=TEXT&region=BD",
                "credit": "AGS COMMUNITY",
            })
            return
        res = run_single_account_bio(uid=uid, password=password, bio_text=bio, region=region)
        code = 200 if res.get("status") == "success" else 400
        self._send_json(code, res)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(length) if length > 0 else b"{}"
        try:
            data = json.loads(body.decode("utf-8"))
        except Exception:
            self._send_json(400, {"ok": False, "error": "invalid json body"})
            return
        uid = str(data.get("uid") or "").strip()
        password = str(data.get("password") or "")
        bio = str(data.get("bio") or BIO_TEXT)
        region = str(data.get("region") or "BD").strip().upper()
        if not uid or not password:
            self._send_json(400, {"ok": False, "error": "uid and password are required"})
            return
        res = run_single_account_bio(uid=uid, password=password, bio_text=bio, region=region)
        code = 200 if res.get("status") == "success" else 400
        self._send_json(code, res)