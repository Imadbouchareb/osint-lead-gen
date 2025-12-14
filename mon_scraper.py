import time
import pandas as pd
import dns.resolver
from unidecode import unidecode
import re
import random

# Bibliothèques pour piloter Chrome
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

# ==========================================
# 1. CONFIGURATION
# ==========================================

TARGET_ROLES = [
    "Head of Data", "Chief Data Officer", "Lead Data Scientist", 
    "Lead Data Engineer", "Lead Data", "CTO", "Head of AI"
]

TARGET_LOCATION = "France"
EXCLUSIONS = "-stagiaire -alternant -intern -offres -jobs -freelance"

# ==========================================
# 2. BLACKLISTS (Mise à jour V5)
# ==========================================

SLUG_BLACKLIST = [
    # Nouveaux ajouts correctifs (phd, labs, telecom...)
    "phd", "labs", "lab", "telecom", "senior", "junior", "executive", "ecole", "school",
    "projet", "gis", "intelligence", "transformation", "cto", "cio", 
    "data", "scientist", "engineer", "sales", "marketing", "manager", "head", 
    "lead", "chief", "officer", "france", "paris", "europe", "consulting", 
    "consultant", "partner", "founder", "co-founder", "director", "vp", 
    "president", "program", "product", "system", "systems", 
    "tech", "technology", "technologies", "digital", "solutions", "group", 
    "groupe", "learning", "operations", "analyst", "analytics", "business", 
    "works", "assistant", "intern", "stagiaire", "recruitment", "human", 
    "resources", "talent", "acquisition", "services", "advisor", "conseil"
]

DOMAIN_BLACKLIST = [
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "orange.fr", "wanadoo.fr",
    "phd.com", "phd.fr", "labs.com", "labs.fr", "telecom.fr", "telecom.com",
    "projet.com", "projet.fr", "gis.com", "gis.fr",
    "intelligence.com", "transformation.fr", "transformation.com",
    "cto.com", "cto.fr", "officer.com", "officer.fr", "officer.io",
    "scientist.com", "scientist.fr", "scientist.io", "engineerscientist.com",
    "analyst.com", "analyst.fr", "analyst.io", "analytics.com",
    "solutions.com", "solutions.fr", "solutions.io",
    "systems.com", "system.com", "systems.fr",
    "works.com", "works.fr", "works.io",
    "sales.com", "sales.io", "sales.fr",
    "business.com", "business.fr",
    "group.com", "groupe.com", "group.fr",
    "leader.com", "manager.com", "manager.fr", "head.com",
    "technologies.com", "technology.com",
    "consulting.com", "consultant.com",
    "france.com", "france.fr", "paris.com",
    "data.com", "data.fr", "data.io", "dataai.fr", "dataai.com",
    "lead.com", "lead.fr", 
    "engineering.com", "operations.com",
    "services.com", "partners.com", "partner.fr",
    "program.io", "program.com", "program.fr"
]

# ==========================================
# 3. CORE FUNCTIONS
# ==========================================

def clean_text(text):
    if not text: return ""
    text = unidecode(text).lower()
    return re.sub(r'[^a-z0-9]', '', text)

def verify_domain_mx(domain):
    try:
        dns.resolver.resolve(domain, 'MX')
        return True
    except:
        return False

def extract_company_slug(company_raw):
    raw = unidecode(company_raw).lower()
    
    target = ""
    if " chez " in raw:
        target = raw.split(" chez ")[-1]
    elif " at " in raw:
        target = raw.split(" at ")[-1]
    elif " @ " in raw:
        target = raw.split(" @ ")[-1]
    else:
        target = raw.split()[-1] if raw.split() else "inconnu"

    for ban in ["groupe", "group", "sas", "sa", "company", "limited", "ltd", "inc", "corp", "solutions"]:
        target = target.replace(f" {ban}", "").replace(f"{ban} ", "")
    
    slug = re.sub(r'[^a-z0-9-]', '', target)
    
    if len(slug) < 3: return "inconnu"
    if slug in SLUG_BLACKLIST: return "inconnu"
        
    return slug

def generate_emails(full_name, company_raw):
    slug = extract_company_slug(company_raw)
    if slug == "inconnu": return []
    
    parts = unidecode(full_name).lower().split()
    if len(parts) < 2: return []
    
    prenom, nom = clean_text(parts[0]), clean_text(parts[-1])
    
    domains_to_test = [f"{slug}.com", f"{slug}.fr", f"{slug}.io"]
    valid_emails = []
    
    print(f"      [DNS] Verification domaine '{slug}'...")
    
    for domain in domains_to_test:
        if domain in DOMAIN_BLACKLIST:
            print(f"      [BLOCKED] Domaine interdit : {domain}")
            continue 
            
        if verify_domain_mx(domain):
            print(f"      [OK] Domaine valide : {domain}")
            valid_emails.append(f"{prenom}.{nom}@{domain}")
            break 
            
    return valid_emails

# ==========================================
# 4. MAIN ENGINE
# ==========================================

def start_browser():
    print("[INIT] Ouverture du navigateur Chrome...")
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled") 
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    return driver

def google_xray_selenium(driver, role):
    role_leads = []
    base_query = f'site:fr.linkedin.com/in/ "{role}" "{TARGET_LOCATION}" {EXCLUSIONS}'
    print(f"\n[GOOGLE] Recherche pour : {role}...")
    
    # Pagination Top 100
    for start_index in range(0, 100, 10):
        page_num = (start_index // 10) + 1
        print(f"   [PAGE] Scraping de la page {page_num}...")
        
        driver.get(f"https://www.google.fr/search?q={base_query}&start={start_index}")
        time.sleep(random.uniform(3, 6))
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        all_links = soup.find_all('a', href=True)
        count_page = 0
        
        for link in all_links:
            href = link['href']
            if "linkedin.com/in/" in href and "google" not in href:
                try:
                    h3 = link.find('h3')
                    raw_title = h3.get_text() if h3 else link.get_text()
                    if not raw_title or len(raw_title) < 5: continue

                    clean = raw_title.replace(" - LinkedIn", "").replace(" | LinkedIn", "")
                    parts = clean.split(" - ")
                    
                    if len(parts) >= 2:
                        name = parts[0].strip()
                        info = parts[1].strip()
                        company_guess = info
                        if " chez " in info: company_guess = info.split(" chez ")[-1]
                        elif " at " in info: company_guess = info.split(" at ")[-1]

                        if not any(d['Nom Complet'] == name for d in role_leads):
                            role_leads.append({"Nom Complet": name, "Info Brut": info, "Entreprise Devinee": company_guess})
                            count_page += 1
                except: continue
        
        print(f"      >>> {count_page} profils trouvés.")
        if count_page == 0: break
    
    return role_leads

# ==========================================
# 5. EXECUTION
# ==========================================

print("[START] Demarrage Agent OSINT (V5 Final)...")
driver = start_browser()
driver.get("https://www.google.fr")

print("\n" + "="*50)
print("   ACTION : CLIQUEZ SUR 'TOUT ACCEPTER' & APPUYEZ SUR ENTREE")
print("="*50 + "\n")
input(">>> ")

all_data = []

for role in TARGET_ROLES:
    leads = google_xray_selenium(driver, role)
    for lead in leads:
        emails = generate_emails(lead['Nom Complet'], lead['Entreprise Devinee'])
        if emails:
            lead['Email_Probable'] = emails[0]
            all_data.append(lead)
    time.sleep(random.uniform(5, 8))

driver.quit()

if all_data:
    df = pd.DataFrame(all_data)
    filename = "leads_data_final.csv"
    df[["Nom Complet", "Email_Probable", "Entreprise Devinee"]].to_csv(filename, index=False)
    print(f"\n[SUCCES] {len(all_data)} leads exportés dans '{filename}'")
else:
    print("\n[INFO] Aucun résultat.")