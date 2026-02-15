import csv
import re
from pprint import pprint


def process_phonebook():
    """Основная функция обработки телефонной книги"""

    # Читаем исходный файл
    with open("phonebook_raw.csv", encoding="utf-8") as f:
        rows = csv.reader(f, delimiter=",")
        contacts_list = list(rows)

    print("Исходные данные:")
    pprint(contacts_list)

    # Шаг 1: Нормализация ФИО
    normalized_contacts = []
    normalized_contacts.append(contacts_list[0])  # заголовок

    for contact in contacts_list[1:]:
        # Объединяем первые три поля и разбиваем по пробелам
        full_name = ' '.join(contact[:3]).split()

        # Заполняем ФИО
        lastname = full_name[0] if len(full_name) > 0 else ''
        firstname = full_name[1] if len(full_name) > 1 else ''
        surname = full_name[2] if len(full_name) > 2 else ''

        # Создаем нормализованный контакт
        normalized_contact = [
            lastname,  # Фамилия
            firstname,  # Имя
            surname,  # Отчество
            contact[3],  # Организация
            contact[4],  # Должность
            contact[5],  # Телефон (будет обработан позже)
            contact[6]  # Email
        ]

        normalized_contacts.append(normalized_contact)

    # Шаг 2: Нормализация телефонов
    phone_pattern = re.compile(
        r'(\+7|8)?\s*\(?(\d{3})\)?[\s-]*(\d{3})[\s-]*(\d{2})[\s-]*(\d{2})'
        r'(?:\s*(?:\(|доб\.?)\s*(\d+)\)?)?'
    )

    for contact in normalized_contacts[1:]:
        phone = contact[5]
        if phone:
            match = phone_pattern.search(phone)
            if match:
                # Формируем основной номер
                formatted = f"+7({match.group(2)}){match.group(3)}-{match.group(4)}-{match.group(5)}"
                # Добавляем добавочный, если есть
                if match.group(6):
                    formatted += f" доб.{match.group(6)}"
                contact[5] = formatted

    # Шаг 3: Объединение дубликатов
    unique_dict = {}

    for contact in normalized_contacts[1:]:
        # Создаем ключ из фамилии и имени
        key = (contact[0], contact[1])

        if key in unique_dict:
            # Объединяем записи, беря непустые значения
            existing = unique_dict[key]
            for i in range(2, 7):  # от отчества до email
                if not existing[i] and contact[i]:
                    existing[i] = contact[i]
        else:
            unique_dict[key] = contact

    # Собираем финальный список
    final_list = [normalized_contacts[0]]  # заголовок
    final_list.extend(unique_dict.values())

    # Сортировка по фамилии
    final_list[1:] = sorted(final_list[1:], key=lambda x: x[0])

    print("\n" + "=" * 60)
    print("РЕЗУЛЬТАТ ОБРАБОТКИ:")
    print("=" * 60)
    pprint(final_list)

    # Сохраняем результат
    with open("phonebook.csv", "w", encoding="utf-8", newline='') as f:
        writer = csv.writer(f, delimiter=',')
        writer.writerows(final_list)

    print("\n Файл phonebook.csv успешно сохранен!")
    print(f" Было записей: {len(contacts_list) - 1}, стало: {len(final_list) - 1}")


# Запускаем обработку
if __name__ == "__main__":
    process_phonebook()