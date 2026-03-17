import logging
from ldap3 import Server, Connection, ALL, MODIFY_REPLACE
from ldap3.core.exceptions import LDAPException
from tenacity import retry, stop_after_attempt, wait_fixed
from config import AD_SERVER, AD_USER, AD_PASSWORD, AD_SEARCH_BASE

logger = logging.getLogger(__name__)

@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def update_user_in_ad(conn, dn, attributes):
    conn.modify(dn, attributes)
    if conn.result['result'] != 0:
        raise LDAPException(f"Ошибка модификации: {conn.result}")

def sync_to_ad(employees):
    try:
        server = Server(AD_SERVER, get_info=ALL)
        conn = Connection(server, user=AD_USER, password=AD_PASSWORD, auto_bind=True)
        logger.info('Подключение к AD успешно')
    except LDAPException as e:
        logger.error(f'Ошибка подключения к AD: {e}')
        return False

    success_count = 0
    for emp in employees:
        try:
            search_filter = f"(employeeID={emp['tab_number']})"
            conn.search(search_base=AD_SEARCH_BASE, search_filter=search_filter, attributes=['dn'])
            if not conn.entries:
                logger.warning(f"Пользователь {emp['tab_number']} не найден в AD")
                continue
            dn = conn.entries[0].entry_dn
            attributes = {
                'department': [(MODIFY_REPLACE, [emp.get('department', '')])],
                'title': [(MODIFY_REPLACE, [emp.get('position', '')])],
            }
            update_user_in_ad(conn, dn, attributes)
            logger.info(f"Обновлён {dn}")
            success_count += 1
        except LDAPException as e:
            logger.error(f"Ошибка при обработке {emp.get('fio')}: {e}")
        except KeyError as e:
            logger.error(f"Отсутствует обязательное поле {e} в записи {emp}")
    conn.unbind()
    return success_count > 0