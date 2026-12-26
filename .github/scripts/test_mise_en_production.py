"""La pile de production : version livrée, HTTPS devant nginx, sauvegarde et restauration.

Les scripts sont exécutés pour de vrai, avec une fausse commande de composition : ce qui est vérifié est
leur comportement (archive complète, échec signalé, ancienne archive gardée), pas leur texte.
"""
import io
import os
import pathlib
import re
import shutil
import subprocess
import tarfile
import tempfile
import time
import unittest

RACINE = pathlib.Path(__file__).resolve().parents[2]
DOCKER = RACINE / "docker"
BASH = shutil.which("bash")
PIECES = ("x-database.sql.gz", "x-files.tgz", "x-private-files.tgz", "x-site_config_backup.json")
VIEUX = 90 * 86400


def lire(nom: str) -> str:
    return (DOCKER / nom).read_text(encoding="utf-8")


class TestVersion(unittest.TestCase):
    def test_l_image_porte_la_version_de_l_app(self):
        source = (RACINE / "apps/openlab_academy/openlab_academy/__init__.py").read_text(encoding="utf-8")
        version = re.search(r'__version__ = "([^"]+)"', source).group(1)
        self.assertIn(f"image: openlab-academy:{version}\n", lire("docker-compose.yml"))


class TestHttps(unittest.TestCase):
    def test_nginx_transmet_le_protocole_du_frontal(self):
        gabarit = lire("nginx.conf.template")
        self.assertIn("map $http_x_forwarded_proto $protocole", gabarit)
        self.assertIn("proxy_set_header X-Forwarded-Proto $protocole;", gabarit)

    def test_nginx_efface_les_entetes_que_le_visiteur_pourrait_forger(self):
        for entete in ("Host", "Port", "Prefix"):
            with self.subTest(entete=entete):
                self.assertIn(f'proxy_set_header X-Forwarded-{entete} "";', lire("nginx.conf.template"))

    def test_socketio_rappelle_le_site_sans_port(self):
        self.assertRegex(lire("nginx.conf.template"), r"(?m)^\s+listen 80;")

    def test_nginx_n_ecoute_que_sur_la_machine_par_defaut(self):
        self.assertIn('"${PORT_HTTP:-127.0.0.1:8080}:8080"', lire("docker-compose.yml"))
        self.assertIn("\nPORT_HTTP=127.0.0.1:8080\n", lire(".env.example"))

    def test_le_frontal_https_et_les_cookies_surs(self):
        surcouche = lire("docker-compose.https.yml")
        self.assertIn('USE_PROXY: "1"', surcouche)
        self.assertIn('"443:443"', surcouche)
        self.assertIn("reverse_proxy nginx:8080", lire("Caddyfile"))


class TestDurcissement(unittest.TestCase):
    """Un service compromis ne doit ni gagner de droits, ni réécrire son image."""

    def services(self):
        import yaml
        for nom in ("docker-compose.yml", "docker-compose.https.yml"):
            for service, reglages in yaml.safe_load(lire(nom))["services"].items():
                if "image" in reglages:
                    yield f"{nom}:{service}", reglages

    def test_chaque_service_est_enferme(self):
        vus = 0
        for nom, reglages in self.services():
            vus += 1
            with self.subTest(service=nom):
                self.assertIn("no-new-privileges:true", reglages.get("security_opt", []))
                self.assertEqual(reglages.get("cap_drop"), ["ALL"])
                self.assertIs(reglages.get("read_only"), True)
        self.assertEqual(vus, 8)

    def test_les_archives_ne_tiennent_pas_en_memoire(self):
        import yaml
        web = yaml.safe_load(lire("docker-compose.yml"))["services"]["web"]
        self.assertIn("/tmp", web["volumes"])
        self.assertFalse([d for d in web["tmpfs"] if d.split(":")[0] == "/tmp"])

    def test_l_hote_envoye_par_le_visiteur_n_atteint_pas_l_application(self):
        gabarit = lire("nginx.conf.template")
        self.assertNotRegex(gabarit, r"proxy_set_header\s+\S+\s+[^;]*\$(http_host|host)\b")
        self.assertEqual(gabarit.count("proxy_set_header Host $site;"), 2)

    def test_une_page_etrangere_n_ouvre_pas_le_temps_reel(self):
        self.assertIn("if ($hote_origine != $site) { return 403; }", lire("nginx.conf.template"))


@unittest.skipUnless(BASH, "bash absent")
class TestScripts(unittest.TestCase):
    def setUp(self):
        self.dossier = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dossier, ignore_errors=True)
        self.archives = self.dossier / "archives"
        self.journal = self.dossier / "journal"
        self.contenu = self.dossier / "contenu.tar"

    def _composition(self, pieces=PIECES, code=0) -> str:
        """Fausse composition : note ses appels, et rend un tar des pièces quand on lui en demande un."""
        tampon = io.BytesIO()
        with tarfile.open(fileobj=tampon, mode="w") as tar:
            for nom in pieces:
                info = tarfile.TarInfo(f"./{nom}")
                info.size = 2
                tar.addfile(info, io.BytesIO(b"ok"))
        self.contenu.write_bytes(tampon.getvalue())
        faux = self.dossier / "composition.sh"
        faux.write_text(
            "#!/usr/bin/env bash\n"
            f'echo "$*" >> "{self.journal.as_posix()}"\n'
            'case "$*" in\n'
            f'  *"-cf -"*) cat "{self.contenu.as_posix()}" ;;\n'
            f'  *" backup "*) exit {code} ;;\n'
            '  *"-xf -"*) cat > /dev/null ;;\n'
            "esac\n", encoding="utf-8", newline="\n")
        return f"bash {faux.as_posix()}"

    def _lancer(self, script, *args, composition, entree=""):
        env = {**os.environ, "COMPOSE": composition, "SITE_NAME": "academie.test",
               "DOSSIER_SAUVEGARDES": self.archives.as_posix(), "JOURS_GARDES": "14"}
        return subprocess.run([BASH, (DOCKER / script).as_posix(), *args], env=env, input=entree,
                              capture_output=True, text=True, encoding="utf-8", timeout=60)

    def _fichiers(self):
        return sorted(p.name for p in self.archives.glob("*")) if self.archives.exists() else []

    def _deposer_ancienne(self, nom):
        self.archives.mkdir(exist_ok=True)
        (self.archives / nom).write_bytes(b"x")
        os.utime(self.archives / nom, (time.time() - VIEUX,) * 2)

    def test_sauvegarde_complete(self):
        r = self._lancer("sauvegarder.sh", composition=self._composition())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(self._fichiers()), 1)
        self.assertRegex(self._fichiers()[0], r"^academie\.test-\d{8}-\d{6}\.tar$")
        self.assertIn("--with-files", self.journal.read_text())

    def test_une_piece_manquante_fait_echouer_sans_laisser_d_archive(self):
        for absente in PIECES:
            with self.subTest(absente=absente):
                r = self._lancer("sauvegarder.sh",
                                 composition=self._composition([p for p in PIECES if p != absente]))
                self.assertNotEqual(r.returncode, 0)
                self.assertEqual(self._fichiers(), [])

    def test_un_echec_de_bench_ne_purge_rien(self):
        self._deposer_ancienne("academie.test-20200101-000000.tar")
        r = self._lancer("sauvegarder.sh", composition=self._composition(code=1))
        self.assertNotEqual(r.returncode, 0)
        self.assertEqual(self._fichiers(), ["academie.test-20200101-000000.tar"])

    def test_la_purge_ne_touche_que_ses_archives_anciennes(self):
        self._deposer_ancienne("academie.test-20200101-000000.tar")
        self._deposer_ancienne("notes.txt")
        r = self._lancer("sauvegarder.sh", composition=self._composition())
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("notes.txt", self._fichiers())
        self.assertNotIn("academie.test-20200101-000000.tar", self._fichiers())

    def test_restaurer_exige_le_nom_du_site(self):
        r = self._lancer("restaurer.sh", self.contenu.as_posix(), composition=self._composition(),
                         entree="oui\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.journal.exists(), "rien ne doit partir vers la pile sans confirmation")

    def test_restaurer_refuse_une_archive_incomplete(self):
        r = self._lancer("restaurer.sh", self.contenu.as_posix(), composition=self._composition(PIECES[:1]),
                         entree="academie.test\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse(self.journal.exists())

    def test_restaurer_remet_base_fichiers_et_cle(self):
        r = self._lancer("restaurer.sh", self.contenu.as_posix(), composition=self._composition(),
                         entree="academie.test\n")
        self.assertEqual(r.returncode, 0, r.stderr)
        appels = self.journal.read_text()
        for attendu in ("--with-public-files", "--with-private-files", "encryption_key", "migrate"):
            with self.subTest(attendu=attendu):
                self.assertIn(attendu, appels)


if __name__ == "__main__":
    unittest.main()
