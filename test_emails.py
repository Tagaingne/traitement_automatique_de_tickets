from gmail_reader import read_last_email
from agent_groq import classify_email

subject, body = read_last_email()

result = classify_email(subject, body)

print(result)
