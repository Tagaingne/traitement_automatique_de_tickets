# agent_groq.py

import os
import json
from dotenv import load_dotenv
from groq import Groq, RateLimitError


# 1) Charger le fichier .env (où se trouve key_groq)

load_dotenv()

# Vérification (tu peux supprimer après test)
print("Clé Groq chargée :", os.getenv("key_groq"))

# Initialisation du client Groq
client = Groq(api_key=os.getenv("key_groq"))



# 2) Fonction principale : classification d'un email

def classify_email(subject: str, body: str) -> dict:
    """
    Appelle le LLM Groq pour classifier un email selon :
    - catégorie
    - urgence
    - synthèse
    """

    # -------- Prompt léger et optimisé --------
    prompt = f"""
Tu es un système de classification d'emails.

Donne :
- "categorie" (choisir EXACTEMENT parmi) :
  Problème technique informatique,
  Demande administrative,
  Problème d’accès / authentification,
  Demande de support utilisateur,
  Bug ou dysfonctionnement d’un service

- "urgence" (choisir EXACTEMENT parmi) :
  Anodine, Faible, Modérée, Élevée, Critique

- "synthese" (1 ou 2 phrases)

Réponds EXCLUSIVEMENT en JSON :
{{"categorie":"...", "urgence":"...", "synthese":"..."}}

Sujet :
{subject}

Corps :
{body[:800]}
"""

    # ----- Appel Groq sécurisé -----
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # modèle léger → consomme moins
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
        )
    except RateLimitError:
        print("\n Limite de tokens Groq atteinte ! Réessaie dans quelques secondes.\n")
        return {
            "categorie": "Demande de support utilisateur",
            "urgence": "Modérée",
            "synthese": "Impossible de classifier (rate limit Groq atteint)."
        }

    # ----- Récupération de la réponse -----
    raw = completion.choices[0].message.content

    # ----- Parsing JSON -----
    try:
        data = json.loads(raw)
    except Exception:
        data = {
            "categorie": "Demande de support utilisateur",
            "urgence": "Modérée",
            "synthese": "Réponse JSON invalide (erreur parsing)."
        }

    return data


# 3) Test local si on lance le fichier directement

if __name__ == "__main__":

    sujet_test = "Impossible d’accéder à mon espace client"
    corps_test = """
Bonjour,

Depuis ce matin, je ne peux plus accéder à mon espace client.
Message : “Compte introuvable”.
C'est urgent, je dois accéder à mes documents.

Merci,
Pierre
"""

    resultat = classify_email(sujet_test, corps_test)

    print("\n=== RÉSULTAT DE L'AGENT GROQ ===\n")
    print(json.dumps(resultat, indent=2, ensure_ascii=False))
    print("\n=================================\n")
