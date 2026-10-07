# skill: argos-translate
# danaco-id: danaco-id-0374
# program: argos-translate
# plik: scripts/zestaw-testowy.py
import sys

ZDANIA = {
    "pl": [
        "Dziękujemy za złożenie zamówienia; faktura zostanie wysłana w ciągu dwóch dni roboczych.",
        "Prosimy o pilny kontakt w sprawie opóźnionej dostawy towaru do magazynu w Poznaniu.",
        "Umowa wchodzi w życie z dniem podpisania i obowiązuje przez okres dwunastu miesięcy.",
        "Zamawiający może odstąpić od umowy w terminie czternastu dni bez podania przyczyny.",
        "Nasz zespół przygotuje projekt strony internetowej do końca przyszłego tygodnia.",
        "Cena nie obejmuje kosztów transportu ani montażu urządzeń u klienta.",
        "W załączniku przesyłam zaktualizowany harmonogram prac oraz kosztorys.",
        "Reklamację należy zgłosić pisemnie, podając numer zamówienia i opis usterki.",
        "Spotkanie zostało przełożone na czwartek o godzinie dziesiątej.",
        "Gwarantujemy zwrot pieniędzy, jeśli produkt nie spełni Państwa oczekiwań.",
    ],
    "en": [
        "Thank you for placing your order; the invoice will be sent within two business days.",
        "Please contact us urgently regarding the delayed delivery of goods to the warehouse in Poznań.",
        "The agreement enters into force on the date of signing and is valid for a period of twelve months.",
        "The ordering party may withdraw from the agreement within fourteen days without giving a reason.",
        "Our team will prepare the website design by the end of next week.",
        "The price does not include the costs of transport or installation of the equipment at the customer's site.",
        "Please find attached the updated work schedule and cost estimate.",
        "Complaints must be submitted in writing, stating the order number and a description of the defect.",
        "The meeting has been rescheduled to Thursday at ten o'clock.",
        "We guarantee a refund if the product does not meet your expectations.",
    ],
}

if len(sys.argv) != 2 or sys.argv[1] not in ZDANIA:
    sys.exit("użycie: zestaw-testowy.py pl|en (dziesięć zdań biznesowych, wzorzec do pomiaru chrF)")

print("\n".join(ZDANIA[sys.argv[1]]))

# © 2025–2026 Danaco Holding Group Sp. z o.o. Wszelkie prawa zastrzeżone.
# Skill `argos-translate` · danaco-id-0374 · plik `scripts/zestaw-testowy.py`
