import os
import logging
from flask import Flask, request, jsonify, render_template
from config import FLASK_HOST, FLASK_PORT, SECRET_KEY, MAX_BATCH_SIZE, SYNC_MODE
from ad_sync import sync_to_ad
from ipa_sync import sync_to_ipa
from demo_sync import sync_to_ad_demo, sync_to_ipa_demo, _load_demo_data
from data_generator import generate_employees

# ------------------------------------------------------------
# Настройка логирования (до всего остального, чтобы папка была создана)
# ------------------------------------------------------------
LOG_DIR = 'logs'
LOG_FILE = os.path.join(LOG_DIR, 'sync_service.log')
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Хранилище последних логов для веб-интерфейса
latest_logs = []

class LogHandler(logging.Handler):
    def emit(self, record):
        log_entry = self.format(record)
        latest_logs.append(log_entry)
        if len(latest_logs) > 100:
            latest_logs.pop(0)

log_handler = LogHandler()
log_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(log_handler)

# ------------------------------------------------------------
# Flask приложение
# ------------------------------------------------------------
app = Flask(__name__)
app.secret_key = SECRET_KEY

# ------------------------------------------------------------
# API эндпоинты
# ------------------------------------------------------------
@app.route('/api/sync', methods=['POST'])
def sync():
    """Принимает пачку сотрудников от 1С."""
    data = request.get_json()
    if not data:
        logger.error('Получен пустой запрос')
        return jsonify({'error': 'No data provided'}), 400

    if not isinstance(data, list):
        logger.error('Данные должны быть массивом')
        return jsonify({'error': 'Data must be a list'}), 400

    if len(data) > MAX_BATCH_SIZE:
        logger.warning(f'Пачка размером {len(data)} превышает лимит {MAX_BATCH_SIZE}')
        return jsonify({'error': f'Batch size exceeds maximum {MAX_BATCH_SIZE}'}), 400

    logger.info(f'Получена пачка из {len(data)} сотрудников')

    # Выбор режима
    if SYNC_MODE == 'demo':
        ad_result = sync_to_ad_demo(data)
        ipa_result = sync_to_ipa_demo(data)
    else:
        ad_result = sync_to_ad(data)
        ipa_result = sync_to_ipa(data)

    response = {
        'ad': 'OK' if ad_result else 'ERROR',
        'ipa': 'OK' if ipa_result else 'ERROR'
    }
    status_code = 200 if ad_result and ipa_result else 207
    return jsonify(response), status_code

@app.route('/api/generate_demo', methods=['POST'])
def generate_demo():
    """Генерирует случайных сотрудников и сохраняет их в демо-данные."""
    count = request.json.get('count', 50)
    if count > 500:
        count = 500
    employees = generate_employees(count)
    # В демо-режиме просто сохраняем в файл (перезаписываем)
    from demo_sync import _save_demo_data
    _save_demo_data(employees)
    logger.info(f'Сгенерировано {count} тестовых сотрудников')
    return jsonify({'status': 'ok', 'count': count})

@app.route('/api/clear_demo', methods=['POST'])
def clear_demo():
    """Очищает демо-данные."""
    from demo_sync import _save_demo_data
    _save_demo_data([])
    logger.info('Демо-данные очищены')
    return jsonify({'status': 'ok'})

@app.route('/api/demo_data', methods=['GET'])
def get_demo_data():
    """Возвращает текущие демо-данные."""
    data = _load_demo_data()
    return jsonify(data)

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Возвращает последние логи."""
    return jsonify({'logs': latest_logs})

# ------------------------------------------------------------
# Веб-интерфейс
# ------------------------------------------------------------
@app.route('/')
def index():
    """Главная страница с информацией о состоянии."""
    return render_template('index.html', mode=SYNC_MODE, max_batch=MAX_BATCH_SIZE)

@app.route('/logs')
def logs():
    """Страница с логами."""
    return render_template('logs.html')

# ------------------------------------------------------------
# Запуск
# ------------------------------------------------------------
if __name__ == '__main__':
    # Дополнительно убедимся, что папки существуют
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    app.run(host=FLASK_HOST, port=FLASK_PORT, debug=True)