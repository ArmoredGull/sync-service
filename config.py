import os
from dotenv import load_dotenv

load_dotenv()

SYNC_MODE = os.getenv('SYNC_MODE', 'demo')  # demo или production

FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
FLASK_PORT = int(os.getenv('FLASK_PORT', 5000))
SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-change-in-production')

# Active Directory
AD_SERVER = os.getenv('AD_SERVER', 'ldap://dc.domain.local')
AD_USER = os.getenv('AD_USER', 'domain\\sync_user')
AD_PASSWORD = os.getenv('AD_PASSWORD', 'password')
AD_SEARCH_BASE = os.getenv('AD_SEARCH_BASE', 'DC=domain,DC=local')

# FreeIPA
IPA_URL = os.getenv('IPA_URL', 'https://ipa.domain.local/ipa/json')
IPA_LOGIN = os.getenv('IPA_LOGIN', 'admin')
IPA_PASSWORD = os.getenv('IPA_PASSWORD', 'password')
IPA_VERIFY_SSL = os.getenv('IPA_VERIFY_SSL', 'False').lower() == 'true'

MAX_BATCH_SIZE = int(os.getenv('MAX_BATCH_SIZE', 100))