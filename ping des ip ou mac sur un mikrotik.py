#ce code se connecte a un mikrotik, fais un ping et enregistre le resultat

from librouteros import connect
from datetime import datetime

# --- CONNEXION AU ROUTEUR ---
connection = connect(
    username="admin",
    password="",
    host="192.168.88.1"
)

# --- Liste des IP à pinger ---
ip_list = ["192.168.88.1", "8.8.8.8", "1.1.1.1"]

TXT_FILE = "ping_results.txt"

# --- Ouverture du fichier pour écrire tous les résultats ---
with open(TXT_FILE, mode="w") as file:
    # En-tête du tableau avec colonnes très espacées
    file.write(f"{'SEQ':<6}{'HOST':<25}{'SIZE':<8}{'TTL':<8}{'TIME':<10}{'STATUS'}\n")

    # Boucle sur chaque IP
    for ip_addr in ip_list:
        ping_params = {"address": ip_addr, "count": "10", "interval": "100ms"}
        print(f"⏳ Exécution : /ping {ping_params}")
        results = connection(cmd="/ping", **ping_params)

        sent = 0
        received = 0
        times = []

        for res in results:
            if "seq" in res:
                sent += 1
                host = ip_addr
                size = res.get("size", 56)
                ttl = res.get("ttl", 64)
                time = res.get("time", "-")

                # Gestion du statut exact avec cas vide
                if "status" in res and res["status"]:
                    status = res["status"]
                elif "time" in res:
                    status = "replied"
                else:
                    status = "-"

                if "time" in res:
                    received += 1
                    try:
                        times.append(int(str(res["time"]).replace("ms", "")))
                    except:
                        pass

                # écriture formatée
                file.write(f"{res['seq']:<6}{host:<25}{size:<8}{ttl:<8}{time:<10}{status}\n")

        # --- Statistiques finales pour cette IP ---
        packet_loss = 100 - int(received * 100 / sent) if sent > 0 else 100
        min_rtt = f"{min(times)}ms" if times else "0ms"
        avg_rtt = f"{sum(times)//len(times)}ms" if times else "0ms"
        max_rtt = f"{max(times)}ms" if times else "0ms"

        file.write("\n")
        file.write(f"sent={sent} received={received} packet-loss={packet_loss}% "
                   f"min-rtt={min_rtt} avg-rtt={avg_rtt} max-rtt={max_rtt}\n\n")

print(f"✅ Tous les résultats sauvegardés dans {TXT_FILE}")
