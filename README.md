# 🕵️‍♂️ OSINT Lead Generation Agent

> **Automated Data Pipeline for B2B Sourcing**

Un agent autonome en Python conçu pour automatiser l'identification et la qualification de talents Tech (Data & Engineering) à partir de sources publiques (Google Dorks / OSINT).

## 🚀 Fonctionnalités
- **Scraping Intelligent** : Bypass des protections anti-bot via Selenium (comportement humain).
- **Quality Gate** : Algorithme de filtrage des faux positifs (Blacklisting dynamique des domaines génériques).
- **Email Discovery** : Reconstitution des emails pro via permutations et vérification DNS en temps réel (`dnspython`).
- **Pagination** : Capacité de scanner jusqu'à 100 pages de résultats par requête.

## 🛠 Installation
```bash
git clone [https://github.com/Imadbouchareb/osint-lead-gen.git](https://github.com/Imadbouchareb/osint-lead-gen.git)
pip install -r requirements.txt
python main.py