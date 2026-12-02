"""
Peuplement de la base de données avec des données de démonstration.
Lance: python seed.py
"""
import random
import math
from datetime import datetime, timedelta
from app import create_app
from app.extensions import db
from app.models import User, Server, ServerMetric, Alert, AlertLog, Command, CommandLog


def seed_database():
    app = create_app()
    with app.app_context():
        print("Réinitialisation de la base de données...")
        db.drop_all()
        db.create_all()

        # ── Utilisateurs ──────────────────────────────────────────────────
        print("  → Création des utilisateurs...")
        admin = User(username='admin', email='admin@panel-adm.local', role='admin', is_active=True)
        admin.set_password('admin123')

        u1 = User(username='jean.dupont', email='jean.dupont@panel-adm.local', role='user', is_active=True)
        u1.set_password('user123')

        u2 = User(username='marie.martin', email='marie.martin@panel-adm.local', role='user', is_active=True)
        u2.set_password('user123')

        u3 = User(username='paul.bernard', email='paul.bernard@panel-adm.local', role='user', is_active=False)
        u3.set_password('user123')

        db.session.add_all([admin, u1, u2, u3])
        db.session.flush()

        # ── Serveurs ───────────────────────────────────────────────────────
        print("  → Création des serveurs...")
        servers_data = [
            {'name': 'web-prod-01',    'ip': '192.168.1.10', 'os': 'Ubuntu 22.04',        'env': 'production',  'status': 'online',   'desc': 'Serveur web principal — Nginx + PHP-FPM'},
            {'name': 'db-prod-01',     'ip': '192.168.1.20', 'os': 'CentOS 8',            'env': 'production',  'status': 'online',   'desc': 'Base de données primaire — PostgreSQL 15'},
            {'name': 'app-staging-01', 'ip': '192.168.2.10', 'os': 'Ubuntu 20.04',        'env': 'staging',     'status': 'warning',  'desc': 'Serveur applicatif de staging'},
            {'name': 'cache-prod-01',  'ip': '192.168.1.30', 'os': 'Debian 11',           'env': 'production',  'status': 'online',   'desc': 'Cache distribué — Redis 7'},
            {'name': 'monitor-01',     'ip': '192.168.1.40', 'os': 'Ubuntu 22.04',        'env': 'production',  'status': 'online',   'desc': 'Monitoring — Prometheus + Grafana'},
            {'name': 'backup-01',      'ip': '192.168.3.10', 'os': 'Debian 11',           'env': 'production',  'status': 'offline',  'desc': 'Serveur de sauvegarde — maintenance planifiée'},
            {'name': 'api-dev-01',     'ip': '192.168.4.10', 'os': 'Rocky Linux 9',       'env': 'development', 'status': 'online',   'desc': 'Environnement de développement API'},
        ]
        servers = []
        for s in servers_data:
            srv = Server(name=s['name'], ip_address=s['ip'], os_type=s['os'],
                         environment=s['env'], status=s['status'], description=s['desc'])
            db.session.add(srv)
            servers.append(srv)
        db.session.flush()

        # ── Métriques historiques (24 h, tous les 10 min) ─────────────────
        print("  → Génération des métriques historiques (24 h)...")
        now = datetime.utcnow()
        for srv in servers:
            if srv.status == 'offline':
                continue
            base_cpu  = 30 + (srv.id * 7)  % 50
            base_mem  = 45 + (srv.id * 11) % 40
            base_disk = 35 + (srv.id * 13) % 50
            for i in range(145, 0, -1):
                t         = now.timestamp() - i * 600
                timestamp = now - timedelta(minutes=i * 10)
                spike     = 1.5 if i % 22 == 0 else 1.0
                trend     = math.sin(t * 0.0001) * 15
                cpu  = max(5,  min(99, (base_cpu  + trend + random.gauss(0, 8))  * spike))
                mem  = max(10, min(98,  base_mem  + trend * 0.5 + random.gauss(0, 5)))
                disk = max(10, min(95,  base_disk + i * 0.008 + random.gauss(0, 2)))
                if srv.status == 'warning' and i < 50:
                    cpu = min(97, cpu * 1.3)
                db.session.add(ServerMetric(
                    server_id=srv.id,
                    cpu_usage=round(cpu, 1),
                    memory_usage=round(mem, 1),
                    disk_usage=round(disk, 1),
                    network_in=round(random.uniform(2, 140), 2),
                    network_out=round(random.uniform(1, 70), 2),
                    timestamp=timestamp,
                ))
        db.session.flush()

        # ── Alertes ────────────────────────────────────────────────────────
        print("  → Création des alertes...")
        alerts_data = [
            {'name': 'CPU Critique — Tous serveurs',    'metric': 'cpu',    'threshold': 90.0, 'op': '>',  'sev': 'critical', 'srv': None},
            {'name': 'Mémoire élevée — Production',     'metric': 'memory', 'threshold': 85.0, 'op': '>',  'sev': 'warning',  'srv': None},
            {'name': 'Disque presque plein',             'metric': 'disk',   'threshold': 80.0, 'op': '>',  'sev': 'critical', 'srv': None},
            {'name': 'CPU DB Élevé',                    'metric': 'cpu',    'threshold': 75.0, 'op': '>',  'sev': 'warning',  'srv': servers[1].id},
            {'name': 'Mémoire Cache Critique',          'metric': 'memory', 'threshold': 90.0, 'op': '>',  'sev': 'critical', 'srv': servers[3].id},
            {'name': 'Réseau entrant anormal',          'metric': 'network_in', 'threshold': 120.0, 'op': '>', 'sev': 'warning', 'srv': None},
        ]
        alert_objs = []
        for a in alerts_data:
            al = Alert(name=a['name'], metric_type=a['metric'], threshold=a['threshold'],
                       operator=a['op'], severity=a['sev'], is_active=True,
                       server_id=a['srv'], created_by=admin.id)
            db.session.add(al)
            alert_objs.append(al)
        db.session.flush()

        # Quelques logs d'alertes pour la démo
        for i in range(8):
            al = random.choice(alert_objs)
            srv = random.choice([s for s in servers if s.status != 'offline'])
            db.session.add(AlertLog(
                alert_id=al.id, server_id=srv.id,
                triggered_value=round(al.threshold + random.uniform(1, 10), 1),
                triggered_at=now - timedelta(minutes=random.randint(5, 120)),
            ))
        db.session.flush()

        # ── Commandes ──────────────────────────────────────────────────────
        print("  → Création des commandes de maintenance...")
        commands_data = [
            {'name': 'Vérification santé système',     'cat': 'diagnostic',  'desc': 'Vérifie l\'état général (CPU, mémoire, disque)', 'script': 'top -bn1 | head -20 && df -h && free -m'},
            {'name': 'Redémarrer Nginx',               'cat': 'service',     'desc': 'Redémarre le service web Nginx',                  'script': 'systemctl restart nginx && systemctl status nginx'},
            {'name': 'Redémarrer Redis',               'cat': 'service',     'desc': 'Redémarre le service cache Redis',                'script': 'systemctl restart redis && redis-cli PING'},
            {'name': 'Vider le cache Redis',           'cat': 'maintenance', 'desc': 'Vide le cache Redis (FLUSHDB)',                   'script': 'redis-cli FLUSHDB && redis-cli PING'},
            {'name': 'Rotation des logs',              'cat': 'maintenance', 'desc': 'Force la rotation des fichiers de log',           'script': 'logrotate -f /etc/logrotate.conf'},
            {'name': 'Nettoyage fichiers temporaires', 'cat': 'maintenance', 'desc': 'Supprime les fichiers temporaires > 7 jours',     'script': 'find /tmp -type f -mtime +7 -delete && du -sh /tmp'},
            {'name': 'Backup base de données',         'cat': 'backup',      'desc': 'Lance une sauvegarde immédiate PostgreSQL',       'script': 'pg_dump -U postgres mydb | gzip > /backup/db_$(date +%Y%m%d_%H%M%S).sql.gz'},
            {'name': 'Analyse sécurité ports',         'cat': 'security',    'desc': 'Liste les ports en écoute et connexions actives', 'script': 'ss -tlnp && netstat -an | grep ESTABLISHED | wc -l'},
            {'name': 'Mise à jour certificats SSL',    'cat': 'security',    'desc': 'Renouvelle les certificats SSL Let\'s Encrypt',   'script': 'certbot renew --dry-run && certbot certificates'},
            {'name': 'Statut des services critiques',  'cat': 'monitoring',  'desc': 'Vérifie l\'état de tous les services critiques',  'script': 'systemctl status nginx postgresql redis prometheus'},
        ]
        cmd_objs = []
        for c in commands_data:
            cmd = Command(name=c['name'], description=c['desc'], script=c['script'],
                          category=c['cat'], is_active=True)
            db.session.add(cmd)
            cmd_objs.append(cmd)
        db.session.flush()

        # Quelques logs d'exécution
        for i in range(6):
            cmd = random.choice(cmd_objs)
            srv = random.choice([s for s in servers if s.status == 'online'])
            db.session.add(CommandLog(
                command_id=cmd.id, user_id=admin.id, server_id=srv.id,
                status='success', output='Exécution simulée avec succès.',
                executed_at=now - timedelta(minutes=random.randint(10, 500)),
            ))

        db.session.commit()

        print("\n" + "=" * 52)
        print("  Base de données initialisée avec succès !")
        print("=" * 52)
        print(f"  Utilisateurs : 4  (admin / admin123,  jean.dupont / user123)")
        print(f"  Serveurs     : {len(servers_data)}")
        print(f"  Alertes      : {len(alerts_data)}")
        print(f"  Commandes    : {len(commands_data)}")
        print("=" * 52)


if __name__ == '__main__':
    seed_database()
