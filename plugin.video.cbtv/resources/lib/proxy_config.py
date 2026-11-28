"""h
proxy_config.py - Webshare Proxy Pool per bypass blocchi AGCOM/ISP
Utilizzato ESCLUSIVAMENTE per handshake, create_link e risoluzione del redirect Stalker Portal.
Il flusso video effettivo (CDN) scorre in connessione diretta senza passare dal proxy.
"""
import random
import requests

# ---------------------------------------------------------------------------
# Webshare Residential/Datacenter Proxy Pool aggiornato
# Format: http://username:password@ip:port
# ---------------------------------------------------------------------------
WEBSHARE_PROXIES = [
    "http://anjfzzgf:8z4iqw56jbnh@64.137.10.153:5803",   # Germany, Frankfurt
    "http://anjfzzgf:8z4iqw56jbnh@45.38.107.97:6014",    # UK, London
    "http://anjfzzgf:8z4iqw56jbnh@64.137.96.74:6641",    # Spain, Madrid
    "http://anjfzzgf:8z4iqw56jbnh@198.23.243.226:6361",  # US, Los Angeles
    "http://anjfzzgf:8z4iqw56jbnh@38.154.185.97:6370",   # US, Piscataway
    "http://anjfzzgf:8z4iqw56jbnh@191.96.254.138:6185",  # US, Los Angeles
    "http://anjfzzgf:8z4iqw56jbnh@198.46.161.42:5092",   # US, Los Angeles
    "http://anjfzzgf:8z4iqw56jbnh@104.164.49.38:7693",   # US, Santa Clara
    "http://anjfzzgf:8z4iqw56jbnh@23.26.71.145:5628",    # US, Orem
]

# Proxy esclusivamente europei (necessari per Server 18 z1mag.xyz:8080 che blocca tutti i proxy US con 403)
EU_PROXIES = [
    "http://anjfzzgf:8z4iqw56jbnh@64.137.10.153:5803",   # Germany, Frankfurt
    "http://anjfzzgf:8z4iqw56jbnh@45.38.107.97:6014",    # UK, London
    "http://anjfzzgf:8z4iqw56jbnh@64.137.96.74:6641",    # Spain, Madrid
]

# Flag per attivare/disattivare i proxy Webshare (False = connessione diretta / VPN utente;
# i server Stalker s12 rispondono 200 OK in diretta ma bannano gli IP datacenter Webshare con 403)
USE_PROXY = False

def get_random_proxy(force=False, eu_only=False):
    """Restituisce un proxy casuale dal pool Webshare se abilitato (o se force=True)."""
    pool = EU_PROXIES if eu_only else WEBSHARE_PROXIES
    if (not USE_PROXY and not force) or not pool:
        return None
    if eu_only and len(pool) >= 2:
        # Privilegia Germania (più stabile su z1mag.xyz), con fallback UK/Spagna
        return random.choices(pool, weights=[5, 3, 2][:len(pool)], k=1)[0]
    return random.choice(pool)

def get_shuffled_proxies(force=False, eu_only=False):
    """Restituisce una lista casuale di tutti i proxy disponibili per retry."""
    if not USE_PROXY and not force:
        return []
    pool = list(EU_PROXIES if eu_only else WEBSHARE_PROXIES)
    random.shuffle(pool)
    return pool

def get_proxy_session(proxy_url=None, force=False, eu_only=False):
    """Crea una requests.Session con proxy Webshare configurato."""
    session = requests.Session()
    session.trust_env = False
    if USE_PROXY or force:
        p = proxy_url or get_random_proxy(force=force, eu_only=eu_only)
        if p:
            session.proxies = {
                "http": p,
                "https": p
            }
    return session
