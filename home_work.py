from datetime import date


# -------- Часть А -------
# 1. Нормализация email адресов
def normalize_addresses(value: str) -> str:
    """
    Возвращает значение,
    в котором адрес приведен к нижнему регистру
    и очищен от пробелов по краям.
    """
    return value.lower().strip()


# 2. Сокращенная версия тела письма
def add_short_body(email: dict) -> dict:
    """
    Возвращает email с новым ключом email["short_body"] —
    первые 10 символов тела письма + "...".
    """
    email["short_body"] = email["body"][0:10] + "..."
    return email


# 3. Очистка текста письма
def clean_body_text(body: str) -> str:
    """
    Заменяет табы и переводы строк на пробелы.
    """
    return body.replace("\t", " ").replace("\n", " ")


# 4. Формирование итогового текста письма
def build_sent_text(email: dict) -> str:
    """
    Формирует текст письма в формате:

    Кому: {to}, от {from}
    Тема: {subject}, дата {date}
    {clean_body}
    """
    return f"""
    Кому: {email['recipient']}, от {email['sender']}
    Тема: {email['subject']}, дата {email['date']}
    {email['body']}
    """.strip()


# 5. Проверка пустоты темы и тела
def check_empty_fields(subject: str, body: str) -> tuple[bool, bool]:
    """
    Возвращает кортеж (is_subject_empty, is_body_empty).
    True, если поле пустое.
    """
    is_subject_empty = not bool(subject.strip())
    is_body_empty = not bool(body.strip())
    return is_subject_empty, is_body_empty


# 6. Маска email отправителя
def mask_sender_email(login: str, domain: str) -> str:
    """
    Возвращает маску email: первые 2 символа логина + "***@" + домен.
    """
    return login[0:2] + "***@" + domain


# 7. Проверка корректности email адресов
def get_correct_email(email_list: list[str]) -> list[str]:
    """
    Возвращает список корректных email.
    Адрес считается корректным, если:
    - содержит символ @;
    - оканчивается на один из доменов: .com, .ru, .net
    """
    correct_email_list = []
    for email in email_list:
        if '@' in email and email.strip().lower().endswith(('.com', '.ru', '.net')):
            correct_email_list.append(email)
    return correct_email_list


# test_emails = [
#     # Корректные адреса
#     "user@gmail.com",
#     "admin@company.ru",
#     "test_123@service.net",
#     "Example.User@domain.com",
#     "default@study.com",
#     " hello@corp.ru  ",
#     "user@site.NET",
#     "user@domain.coM",
#     "user.name@domain.ru",
#     "usergmail.com",
#     "user@domain",
#     "user@domain.org",
#     "@mail.ru",
#     "name@.com",
#     "name@domain.comm",
#     "",
#     "   ",
# ]
#
# value = get_correct_email(test_emails)
# print(value)


# 8. Создание словаря письма
def create_email(sender: str, recipient: str, subject: str, body: str) -> dict:
    """
    Создает словарь email с базовыми полями:
    'sender', 'recipient', 'subject', 'body'
    """
    email = {
        'sender': sender,
        'recipient': recipient,
        'subject': subject,
        'body': body
    }
    return email


# 9. Добавление даты отправки
def add_send_date(email: dict) -> dict:
    """
    Возвращает email с добавленным ключом email["date"] —
    текущая дата в формате YYYY-MM-DD.
    """
    email["date"] = date.today().strftime("%Y-%m-%d")
    return email


# 10. Получение логина и домена
def extract_login_domain(address: str) -> tuple[str, str]:
    """
    Возвращает логин и домен отправителя.
    Пример: "user@mail.ru" -> ("user", "mail.ru")
    """
    login, domain = address.split("@")
    return login, domain


# -------- Часть B -------
def sender_email(recipient_list: list[str], subject: str, message: str, *, sender="default@study.com") -> list[dict]:
    """
        Отправляет письма с базовой валидацией адресов и логикой выбора отправителя.

        Args:
            recipient_list: список emails получателей
            subject: заголовок письма
            message: текст письма
            sender: email отправителя (именованный аргумент, по умолчанию "default@study.com")

        Returns:
            list[dict]: список писем с добавленными полями
        """

    # 1. Проверить, что recipient_list не пустой
    if not recipient_list:
        return []

    # 2. Проверить корректность email отправителя и получателей через get_correct_email()
    correct_sender_email = get_correct_email([sender])
    correct_recipient_email = get_correct_email(recipient_list)

    if not correct_sender_email or not correct_recipient_email:
        return []

    correct_sender = correct_sender_email[0]

    # 3. Проверить пустоту темы и тела письма. Если одно из них пустое — вернуть пустой список
    is_subject_empty, is_body_empty = check_empty_fields(subject, message)
    if is_subject_empty or is_body_empty:
        return []

    # 4. Исключить отправку самому себе
    filtered_recipients = []
    for email in correct_recipient_email:
        if email != correct_sender:
            filtered_recipients.append(email)

    if not filtered_recipients:
        return []

    # 5. Нормализовать: subject, body, recipient_list и sender → с помощью normalize_addresses()
    normalized_subject = clean_body_text(subject)
    normalized_body = clean_body_text(message)
    normalized_correct_recipient_email = [normalize_addresses(email) for email in filtered_recipients]
    normalized_correct_sender_email = normalize_addresses(correct_sender)

    # 6. Создать письмо для каждого получателя
    emails = []
    for recipient_email in normalized_correct_recipient_email:
        email = create_email(
            normalized_correct_sender_email, recipient_email, normalized_subject, normalized_body
        )

        # 7. Добавить дату отправки
        email = add_send_date(email)

        # 8. Замаскировать email отправителя
        login, domain = extract_login_domain(normalized_correct_sender_email)
        email["masked_sender"] = mask_sender_email(login, domain)

        # 9. Создать короткую версию тела письма
        email = add_short_body(email)

        # 10. Сформировать итоговый текст письма
        email["sent_text"] = build_sent_text(email)
        emails.append(email)

    return emails


if __name__ == "__main__":
    test_recipients = [
        "user@gmail.com",
        "  FRIEND@MAIL.RU  ",
        "myself@study.com",  # этот будет исключен (сам себе)
        "invalid-email",
        "colleague@company.net"
    ]

    result = sender_email(
        recipient_list=test_recipients,
        subject="  Важное   совещание  ",
        message="Привет!\nНапоминаю о встрече завтра в 10:00.\nЖду!",
        sender="myself@study.com"
    )

    for i, email in enumerate(result, 1):
        print(f"\n--- Письмо {i} ---")
        print(f"Кому: {email['recipient']}")
        print(f"От: {email['sender']} (маска: {email['masked_sender']})")
        print(f"Дата: {email['date']}")
        print(f"Тема: {email['subject']}")
        print(f"Коротко: {email['short_body']}")
        print(f"Текст:\n{email['sent_text']}")
