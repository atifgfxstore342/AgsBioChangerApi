# [MARK: RENDER FLASK API] — Credit: AGS COMMUNITY | Packet: ags_atif
import os
from AgsBioChangerApi_2 import BIO_TEXT, run_single_account_bio
from flask import Flask, request, jsonify

from AgsBioChangerApi import BIO_TEXT, run_single_account_bio

app = Flask(__name__)


@app.get("/")
def home():
    return jsonify({
        "ok": True,
        "service": "AGS BIO CHANGER API",
        "endpoint": "/change-bio",
        "methods": ["GET", "POST"],
        "credit": "AGS COMMUNITY",
        "packet_credit": "ags_atif",
    }), 200


@app.get("/health")
def health():
    return jsonify({"ok": True, "status": "alive"}), 200


@app.route("/change-bio", methods=["GET", "POST"])
def change_bio():
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        uid = str(data.get("uid") or "").strip()
        password = str(data.get("password") or "")
        bio = str(data.get("bio") or BIO_TEXT)
        region = str(data.get("region") or "BD").strip().upper()
    else:
        uid = str(request.args.get("uid") or "").strip()
        password = str(request.args.get("password") or "")
        bio = str(request.args.get("bio") or BIO_TEXT)
        region = str(request.args.get("region") or "BD").strip().upper()

    if not uid or not password:
        return jsonify({
            "ok": False,
            "error": "uid and password are required",
            "usage": "/change-bio?uid=UID&password=PASS&bio=TEXT&region=BD",
            "credit": "AGS COMMUNITY",
            "packet_credit": "ags_atif",
        }), 400

    res = run_single_account_bio(uid=uid, password=password, bio_text=bio, region=region)
    code = 200 if res.get("status") == "success" else 400
    return jsonify(res), code


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
