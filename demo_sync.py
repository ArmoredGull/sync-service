import logging
import json
import os
from datetime import datetime

logger = logging.getLogger(__name__)
DEMO_FILE = 'demo_data.json'

def _load_demo_data():
    if os.path.exists(DEMO_FILE):
        with open(DEMO_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def _save_demo_data(data):
    with open(DEMO_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def sync_to_ad_demo(employees):
    """Имитация синхронизации с AD: сохраняем данные в JSON."""
    data = _load_demo_data()
    for emp in employees:
        # Поиск по табельному номеру
        found = False
        for item in data:
            if item['tab_number'] == emp['tab_number']:
                item.update(emp)
                item['last_sync_ad'] = datetime.now().isoformat()
                found = True
                break
        if not found:
            emp_copy = emp.copy()
            emp_copy['last_sync_ad'] = datetime.now().isoformat()
            data.append(emp_copy)
    _save_demo_data(data)
    logger.info(f"Демо AD: обработано {len(employees)} записей")
    return True

def sync_to_ipa_demo(employees):
    """Имитация синхронизации с FreeIPA."""
    data = _load_demo_data()
    for emp in employees:
        for item in data:
            if item['tab_number'] == emp['tab_number']:
                item['last_sync_ipa'] = datetime.now().isoformat()
                break
    _save_demo_data(data)
    logger.info(f"Демо FreeIPA: обработано {len(employees)} записей")
    return True