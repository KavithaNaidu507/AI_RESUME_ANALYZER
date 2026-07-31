import re


def extract_email(text):

    email_pattern = r'\S+@\S+'

    email = re.findall(email_pattern, text)

    if email:
        return email[0]

    return "Not Found"



def extract_phone(text):

    phone_pattern = r'\b\d{10}\b'

    phone = re.findall(phone_pattern, text)

    if phone:
        return phone[0]

    return "Not Found"



def extract_name(text):

    lines = text.split("\n")

    for line in lines:

        line = line.strip()

        if line and len(line.split()) <= 4:
            return line

    return "Not Found"