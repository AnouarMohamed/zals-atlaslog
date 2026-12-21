"""Crée les comptes applicatifs (bcrypt coût 12) et 200 clients fictifs."""
import getpass
from faker import Faker
from app import db, hash_password

def main():
    fake = Faker("fr_FR")
    with db() as conn:
        for user in ("agent.zals", "superviseur.zals"):
            pwd = getpass.getpass(f"Mot de passe pour {user} (>= 12 caractères) : ")
            conn.execute("INSERT INTO app_user(username, password_hash) VALUES (%s, %s) ON CONFLICT (username) DO NOTHING",
                         (user, hash_password(pwd)))
        count = conn.execute("SELECT count(*) FROM customer").fetchone()[0]
        for i in range(count, 200):
            conn.execute(
                "INSERT INTO customer(full_name, email, phone, national_id, card_number, city) VALUES (%s,%s,%s,%s,%s,%s)",
                (fake.name(), f"client{i+1}@example.invalid", fake.phone_number(),
                 "TEST-" + fake.bothify("??######").upper(),          # identifiant fictif marqué TEST-
                 "TEST-4970" + fake.numerify("############"),          # carte fictive marquée TEST-
                 fake.city()))
    print("Données fictives chargées.")


if __name__ == "__main__":
    main()
