import PyPDF2


def extract_text_from_pdf(file_path):

    text = ""

    with open(file_path, "rb") as file:

        pdf_reader = PyPDF2.PdfReader(file)

        for page in pdf_reader.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text
def clean_text(text):

    # Remove extra spaces
    text = "\n".join(line.strip() for line in text.split("\n"))

    # Remove empty lines
    lines = []

    for line in text.split("\n"):
        if line:
            lines.append(line)

    return "\n".join(lines)