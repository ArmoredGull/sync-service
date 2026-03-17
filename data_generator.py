from faker import Faker
import random

fake = Faker('ru_RU')

def generate_employees(count=100):
    employees = []
    departments = ['Бухгалтерия', 'ИТ-отдел', 'Отдел кадров', 'Юридический отдел',
                   'Маркетинг', 'Продажи', 'Производство', 'Логистика']
    positions = ['Руководитель', 'Специалист', 'Инженер', 'Аналитик', 'Менеджер',
                 'Бухгалтер', 'Программист', 'Тестировщик']

    for i in range(count):
        tab_number = f"{random.randint(1000, 9999)}"
        first_name = fake.first_name()
        last_name = fake.last_name()
        patronymic = fake.middle_name()
        fio = f"{last_name} {first_name} {patronymic}"
        department = random.choice(departments)
        position = random.choice(positions)
        login = f"{first_name.lower()}.{last_name.lower()}"
        email = f"{login}@company.ru"

        employees.append({
            'tab_number': tab_number,
            'fio': fio,
            'department': department,
            'position': position,
            'login': login,
            'email': email
        })
    return employees