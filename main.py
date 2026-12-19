from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import requests

app = FastAPI(title="Titan Win Bot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

API_URL = "https://draw.ar-lottery01.com/WinGo/WinGo_30S/GetHistoryIssuePage.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Referer": "https://131win1.com/",
    "Origin": "https://131win1.com",
    "Accept": "application/json, text/plain, /",
}
}


def extract_number(item: dict):
    for key in ["number", "num", "result", "winNumber", "openNum"]:
        if key in item and item[key] is not None:
            try:
                return int(str(item[key]).strip())
            except ValueError:
                pass
    return None


def predict_from_history(history_list: list):
    numbers = []
    for item in history_list:
        val = extract_number(item)
        if val is not None:
            numbers.append(val)

    recent = numbers[:10]
    if not recent:
        return {
            "predicted_size": "BIG",
            "predicted_color": "GREEN",
            "confidence": "50%",
            "reason": "No numeric history parsed yet; default fallback used.",
        }

    big_count = sum(1 for x in recent if x >= 5)
    small_count = len(recent) - big_count

    if big_count > small_count:
        pred_size = "SMALL" if recent[0] >= 5 else "BIG"
    else:
        pred_size = "BIG" if recent[0] < 5 else "SMALL"

    odd_count = sum(1 for x in recent if x % 2 == 1)
    pred_color = "RED" if odd_count > (len(recent) / 2) else "GREEN"

    confidence_val = min(85, max(52, 50 + abs(big_count - small_count) * 6))

    return {
        "predicted_size": pred_size,
        "predicted_color": pred_color,
        "confidence": f"{confidence_val}%",
        "recent_numbers": recent[:5],
    }


@app.get("/")
def home():
    return {"bot": "Titan Win Bot", "status": "online"}


@app.get("/predict")
def get_prediction():
    try:
        resp = requests.get(API_URL, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        payload = resp.json()

        history_list = (
            payload.get("data", {}).get("list", [])
            if isinstance(payload, dict)
            else []
        )

        latest_item = history_list[0] if history_list else {}
        latest_issue = latest_item.get("issueNumber", "N/A")
        latest_num = extract_number(latest_item) if latest_item else None

        prediction = predict_from_history(history_list)

        return {
            "bot": "Titan Win Bot",
            "game": "WinGo 30S",
            "latest_issue": latest_issue,
            "latest_number": latest_num,
            "prediction": prediction,
            "history_count": len(history_list),
        }
    except Exception as e:
        return {
            "bot": "Titan Win Bot",
            "status": "error",
            "message": str(e),
        }
