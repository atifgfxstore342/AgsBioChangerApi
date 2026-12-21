<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:0A192F,50:1D4ED8,100:00E5FF&height=210&section=header&text=AGS%20BIO%20CHANGER%20API&fontSize=44&fontColor=FFFFFF&fontAlignY=35&desc=BD%20%26%20IND%20Safe%20Bio%20Changer%20%E2%80%A2%20Vercel%20Serverless%20Edition&descAlignY=60&descSize=16" width="100%" alt="AGS Bio Changer API Banner"/>

<br/>

<a href="https://git.io/typing-svg">
  <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=700&size=20&duration=2600&pause=900&color=38BDF8&center=true&vCenter=true&repeat=true&width=760&lines=Bio+ONLY+%E2%80%A2+Zero+Emote+Overhead;OB56+MajorLogin+JWT+Auto-Fetch;1-Click+Vercel+Serverless+Endpoint;Crafted+by+AGS+COMMUNITY+%7C+Hex%3A+ags_atif" alt="Typing SVG" />
</a>

<br/><br/>

<p>
  <img src="https://img.shields.io/badge/RUNTIME-Python%203.12-0A192F?style=for-the-badge&logo=python&logoColor=38BDF8&labelColor=0F172A" alt="Python"/>
  <img src="https://img.shields.io/badge/DEPLOY-Vercel%20Serverless-000000?style=for-the-badge&logo=vercel&logoColor=FFFFFF&labelColor=1E293B" alt="Vercel"/>
  <img src="https://img.shields.io/badge/PROTOCOL-OB56%20Protobuf%20%2B%20AES-1D4ED8?style=for-the-badge&logo=shield&logoColor=FFFFFF&labelColor=0F172A" alt="Protocol"/>
  <img src="https://img.shields.io/badge/REGIONS-BD%20%7C%20IND-0284C7?style=for-the-badge&logo=globe&logoColor=E0F2FE&labelColor=0F172A" alt="Regions"/>
  <img src="https://img.shields.io/badge/CREDIT-AGS%20COMMUNITY-00E5FF?style=for-the-badge&labelColor=0A192F" alt="Credit"/>
</p>

<a href="https://vercel.com/new">
  <img src="https://vercel.com/button" alt="Deploy with Vercel"/>
</a>

</div>

---

> [!IMPORTANT]
> **Bio-Only Architecture:** Emote equipping logic has been completely stripped out. This API focuses strictly on updating account bios cleanly via `/UpdateSocialBasicInfo` while returning full session metadata (`jwt`, `access_token`, `open_id`, `account_name`, `game_uid`, `account_uid`, and `password`).

---

## ✨ Key Highlights

| Feature | Status | Technical Notes |
| :--- | :---: | :--- |
| **Single-Account API** | `READY` | Stateless `GET` & `POST` serverless handler for Vercel |
| **Auto JWT & Auth Flow** | `ENABLED` | `token:grant` → OB56 `MajorLogin` profile fallback (`max_profile`, `v3_th`, `v2_th`) |
| **AES + Protobuf Codec** | `VERIFIED` | CBC encryption + varint protobuf encoding/decoding |
| **Read-Only Safe** | `VERIFIED` | No local report disk writes—safe for serverless execution |
| **Multi-Region Routing** | `BD / IND` | Dedicated client endpoints for Bangladesh & India |

---

## 📁 Project Structure

```text
ags-bio-api/
├── api/
│   └── AgsBioChangerApi.py     # Vercel serverless handler & OB56 bio engine
├── requirements.txt            # requests, urllib3, pycryptodome
├── vercel.json                 # Python 3.12 runtime & timeout config
└── README.md                   # Project documentation
⚙️ Configuration FilesPlaintextrequests==2.32.3
urllib3==2.2.3
pycryptodome==3.21.0
{
  "$schema": "[https://openapi.vercel.sh/vercel.json](https://openapi.vercel.sh/vercel.json)",
  "functions": {
    "api/AgsBioChangerApi.py": {
      "runtime": "python3.12",
      "maxDuration": 30
    }
  }
}
🚀 1-Click Deployment (Vercel)Push the repository containing api/AgsBioChangerApi.py, requirements.txt, and vercel.json to GitHub.Open Vercel → Add New Project and import the repository.Keep default build settings and click Deploy.Your live endpoint will be available at:https://<your-project>.vercel.app/api/AgsBioChangerApi🔌 API UsagePOST RequestHTTPPOST https://<your-project>.vercel.app/api/AgsBioChangerApi
Content-Type: application/json
{
  "uid": "123456789",
  "password": "your_password",
  "bio": "[b]Tg: AGS COMMUNITY[ffff00]- ONLY AGS WORLD",
  "region": "BD"
}
GET RequestBashcurl -G "https://<your-project>.vercel.app/api/AgsBioChangerApi" \
  --data-urlencode "uid=123456789" \
  --data-urlencode "password=your_password" \
  --data-urlencode "bio=[b]Tg: AGS COMMUNITY[ffff00]- ONLY AGS WORLD" \
  --data-urlencode "region=BD"
📦 Response Examples{
  "status": "success",
  "bio_changed": true,
  "bio": "[b]Tg: AGS COMMUNITY[ffff00]- ONLY AGS WORLD",
  "jwt": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "access_token": "garena_access_token_example",
  "open_id": "1234567890abcdef",
  "account_name": "AGS_PLAYER",
  "game_uid": "987654321",
  "account_uid": "123456789",
  "password": "your_password",
  "uid": "123456789",
  "region": "BD",
  "credit": "AGS COMMUNITY",
  "packet_credit": "ags_atif"
}
{
  "status": "failed",
  "bio_changed": false,
  "bio": "[b]Tg: AGS COMMUNITY[ffff00]- ONLY AGS WORLD",
  "jwt": "",
  "access_token": "",
  "open_id": "",
  "account_name": "",
  "game_uid": "",
  "account_uid": "123456789",
  "password": "your_password",
  "uid": "123456789",
  "error": "token:grant api_100",
  "credit": "AGS COMMUNITY",
  "packet_credit": "ags_atif"
}
🛡️ Credits & OwnershipProject & Architecture: AGS COMMUNITYCaptured Hex, Packet Constants & Auth Profiles: ags_atif
