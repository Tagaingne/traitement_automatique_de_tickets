# main.py

import time
from gmail_reader import read_all_emails
from agent_groq import classify_email
from sheets_writer import write_ticket


def main():
    # 1) Lire tous les emails
    emails = read_all_emails(max_emails=549)

    if not emails:
        print("❌ Aucun email récupéré.")
        return

    print(f"\n📧 {len(emails)} emails récupérés, début de la classification...\n")

    # 2) Classifier et écrire chaque email
    for i, email in enumerate(emails):
        subject = email['subject']
        body = email['body']

        print(f"[{i+1}/{len(emails)}] Classification de : {subject[:50]}")

        # Classifier avec Groq
        result = classify_email(subject, body)

        categorie = result.get("categorie", "Demande de support utilisateur")
        urgence = result.get("urgence", "Modérée")
        synthese = result.get("synthese", "")

        print(f"  → Catégorie : {categorie} | Urgence : {urgence}")

        # Écrire dans le Google Sheet
        write_ticket(
            categorie=categorie,
            sujet=subject,
            urgence=urgence,
            synthese=synthese
        )

        # Pause pour éviter le rate limit Groq
        time.sleep(1)

    print("\n✅ Tous les tickets ont été traités !")


if __name__ == "__main__":
    main()