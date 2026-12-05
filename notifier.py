import json, os, time, threading, smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

PENDING_DIR = './pending'
os.makedirs(PENDING_DIR, exist_ok=True)

SMTP_HOST = os.getenv('SMTP_HOST')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
SMTP_USER = os.getenv('SMTP_USER')
SMTP_PASS = os.getenv('SMTP_PASS')
FROM_EMAIL = os.getenv('SMTP_FROM', SMTP_USER)
INTERVAL = 2 * 60  # TEMPS EN SECONDES


def _pending_path(family):
    return os.path.join(PENDING_DIR, f'{family}.json')


def mark_modified(family):
    """Appelé à chaque écriture de family.json → enregistre un flag."""
    path = _pending_path(family)
    if not os.path.exists(path):
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({'since': datetime.now().isoformat()}, f)


def _read_pending(family):
    path = _pending_path(family)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def _clear_pending(family):
    path = _pending_path(family)
    if os.path.exists(path):
        os.remove(path)


def _build_email(family, tasks):
    """Construit un mail récapitulatif de toutes les tâches actuelles."""
    lines = [f"Il y a de nouvelles tâches sur la TODO List de la famille {family} :", ""]
    lines.append("Rendez vous sur https://famtodo.apodev.fr pour les consulter")
    lines.append("")
    lines.append(f"— Notification automatique du {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    return "\n".join(lines)


def _send(family):
    email_file = f'./json/{family}_email.json'
    task_file = f'./json/{family}.json'
    if not os.path.exists(email_file):
        return

    with open(email_file, 'r', encoding='utf-8') as f:
        recipients = json.load(f)
    if not recipients:
        return

    with open(task_file, 'r', encoding='utf-8') as f:
        tasks = json.load(f)

    body = _build_email(family, tasks)

    msg = MIMEMultipart()
    msg['From'] = FROM_EMAIL
    msg['To'] = ", ".join(recipients)
    msg['Subject'] = f"[Tâches {family}] Récapitulatif des modifications"
    msg.attach(MIMEText(body, 'plain', 'utf-8'))

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(SMTP_USER, SMTP_PASS)
        server.send_message(msg)

    print(f"[notifier] Mail envoyé pour {family} → {recipients}")


def _worker():
    while True:
        time.sleep(INTERVAL)
        try:
            for fname in os.listdir(PENDING_DIR):
                if fname.endswith('.json'):
                    family = fname[:-5]
                    try:
                        _send(family)
                        _clear_pending(family)
                    except Exception as e:
                        print(f"[notifier] Erreur envoi {family}: {e}")
        except Exception as e:
            print(f"[notifier] Erreur worker: {e}")


def start_worker():
    """À appeler une seule fois au démarrage de l'app."""
    t = threading.Thread(target=_worker, daemon=True)
    t.start()