from fastapi import FastAPI
from datetime import datetime, timedelta
import pytz

app = FastAPI()

@app.get("/ping")
def ping():
    return "PONG!"

# имитация работы реального сервиса http://worldclockapi.com/api/json/utc/now
@app.get("/fake/worldclockapi/api/json/utc/now")
def get_current_utc_time():
    # Получаем текущее время в UTC
    now = datetime.now(pytz.utc)

    # Формируем ответ
    response = {
        "$id": "1",
        "currentDateTime": now.strftime("%Y-%m-%dT%H:%MZ"),
        "utcOffset": "00:00:00",
        "isDayLightSavingsTime": False,
        "dayOfTheWeek": now.strftime("%A"),
        "timeZoneName": "UTC",
        "currentFileTime": int(now.timestamp() * 10**7),
        "ordinalDate": now.strftime("%Y-%j"),
        "serviceResponse": None
    }

    return response

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=16001)