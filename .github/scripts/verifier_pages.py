#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Vérifie les pages statiques publiées par GitHub Pages.

- syntaxe JavaScript (node --check) des fichiers .js suivis et des scripts en ligne
  des pages HTML ;
- existence des fichiers locaux référencés par les pages (src, href).

Usage : python3 .github/scripts/verifier_pages.py (Node doit être dans le PATH).
"""

import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

RACINE = Path(__file__).resolve().parents[2]
TYPES_JS = {"", "text/javascript", "application/javascript", "module"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.refs = []  # (ligne, valeur)
        self.scripts = []  # (ligne, code)
        self._script = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        ligne = self.getpos()[0]
        for nom in ("src", "href"):
            if attrs.get(nom):
                self.refs.append((ligne, attrs[nom]))
        type_js = (attrs.get("type") or "").lower() in TYPES_JS
        if tag == "script" and "src" not in attrs and type_js:
            self._script = (ligne, [])

    def handle_data(self, data):
        if self._script:
            self._script[1].append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._script:
            self.scripts.append((self._script[0], "".join(self._script[1])))
            self._script = None


def fichiers_suivis(*motifs):
    sortie = subprocess.run(
        ["git", "-C", str(RACINE), "ls-files", "-z", "--", *motifs],
        check=True,
        capture_output=True,
    ).stdout
    return [RACINE / nom for nom in sortie.decode("utf-8").split("\0") if nom]


def node_check(chemin, libelle, erreurs):
    res = subprocess.run(
        ["node", "--check", str(chemin)], check=False, capture_output=True, text=True
    )
    if res.returncode:
        erreurs.append(
            f"{libelle} : erreur de syntaxe JavaScript\n{res.stderr.strip()}"
        )


def main():
    erreurs = []
    for fichier in fichiers_suivis("*.js", "*.mjs"):
        node_check(fichier, fichier.relative_to(RACINE), erreurs)

    with tempfile.TemporaryDirectory() as tmp:
        for page_html in fichiers_suivis("*.html"):
            nom = page_html.relative_to(RACINE)
            page = Page()
            page.feed(page_html.read_text(encoding="utf-8"))
            for i, (ligne, code) in enumerate(page.scripts):
                extrait = Path(tmp) / f"{nom.as_posix().replace('/', '_')}-{i}.js"
                extrait.write_text(code, encoding="utf-8")
                node_check(extrait, f"{nom}:{ligne} (script en ligne)", erreurs)
            for ligne, valeur in page.refs:
                morceaux = urlsplit(valeur)
                if (
                    morceaux.scheme
                    or valeur.startswith(("#", "//"))
                    or not morceaux.path
                ):
                    continue
                cible = (page_html.parent / unquote(morceaux.path)).resolve()
                if not cible.is_relative_to(RACINE) or not cible.exists():
                    erreurs.append(f"{nom}:{ligne} : fichier introuvable : {valeur}")

    for erreur in erreurs:
        print(erreur)
    if erreurs:
        print(f"{len(erreurs)} problème(s)")
        return 1
    print("Pages vérifiées")
    return 0


if __name__ == "__main__":
    sys.exit(main())
