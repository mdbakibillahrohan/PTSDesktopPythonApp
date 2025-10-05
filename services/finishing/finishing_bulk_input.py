import requests

from services.auth_service import get_login_token
from utils.contants import Constant

def get_finishing_bulk_hourly_input_summary(date, line_id):
    res = requests.get(Constant.BASE_URL + "/v2/finish-input/summary-with-line?date="+date+"&lineId="+str(line_id), headers={"Content-Type": "application/json", "Authorization": "Bearer " + get_login_token()})
    return res

def get_finishing_bulk_style_wise_input_summary(date, line_id):
    res = requests.get(Constant.BASE_URL + "/v2/finish-input/style-wise-summary-with-line?date="+date+"&lineId="+str(line_id), headers={"Content-Type": "application/json", "Authorization": "Bearer " + get_login_token()})
    return res

def finishing_input_with_rfid(line_id, is_forced, rf_ids, gmt_ids):
    res = requests.post(Constant.BASE_URL + "/v2/finish-input/input-with-rfid",
                        json={
                            "LineId": line_id,
                            "IsForced": is_forced,
                            "Rfids": rf_ids,
                            "GmtIds": gmt_ids
                        }, headers={"Content-Type": "application/json", "Authorization": "Bearer " + get_login_token()})
    return res