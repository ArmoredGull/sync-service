import logging
import requests
from tenacity import retry, stop_after_attempt, wait_fixed
from config import IPA_URL, IPA_LOGIN, IPA_PASSWORD, IPA_VERIFY_SSL

logger = logging.getLogger(__name__)
session = requests.Session()
session.auth = (IPA_LOGIN, IPA_PASSWORD)
session.verify = IPA_VERIFY_SSL

def ipa_request(method, params):
    payload = {
        "method": method,
        "params": [params, {"version": "2.235"}],
        "id": 0
    }
    response = session.post(IPA_URL, json=payload)
    response.raise_for_status()
    return response.json()

@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def update_user_in_ipa(uid, title, department):
    ipa_request("user_mod", [uid, {"title": title, "departmentnumber": department}])

def sync_to_ipa(employees):
    success_count = 0
    for emp in employees:
        try:
            uid = emp.get('login', emp['tab_number'])
            title = emp.get('position', '')
            department = emp.get('department', '')
            update_user_in_ipa(uid, title, department)
            logger.info(f"Обновлён {uid} в FreeIPA")
            success_count += 1
        except Exception as e:
            logger.error(f"Ошибка при обновлении {emp.get('fio')}: {e}")
    return success_count > 0