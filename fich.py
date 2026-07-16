# fich.py

import argparse
import sqlite3
import sys
from pathlib import Path


def echapper_nom_sql(nom: str) -> str:
    """
    Protège un nom de table SQLite.
    """
    return nom.replace('"', '""')


def recuperer_tables(curseur: sqlite3.Cursor) -> list[str]:
    """
    Récupère toutes les tables utilisateur de la base.
    Ignore les tables internes SQLite.
    """
    curseur.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
          AND name NOT LIKE 'sqlite_%'
        ORDER BY name
        """
    )

    return [ligne[0] for ligne in curseur.fetchall()]


def recuperer_vues(curseur: sqlite3.Cursor) -> list[str]:
    """
    Récupère les vues de la base de données.
    """
    curseur.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'view'
        ORDER BY name
        """
    )

    return [ligne[0] for ligne in curseur.fetchall()]


def recuperer_colonnes(
    curseur: sqlite3.Cursor,
    table: str
) -> list[tuple]:
    """
    Récupère les attributs d'une table.
    """
    table_securisee = echapper_nom_sql(table)
    curseur.execute(f'PRAGMA table_info("{table_securisee}")')

    return curseur.fetchall()


def recuperer_cles_etrangeres(
    curseur: sqlite3.Cursor,
    table: str
) -> list[tuple]:
    """
    Récupère les clés étrangères d'une table.
    """
    table_securisee = echapper_nom_sql(table)
    curseur.execute(f'PRAGMA foreign_key_list("{table_securisee}")')

    return curseur.fetchall()


def recuperer_index(
    curseur: sqlite3.Cursor,
    table: str
) -> list[dict]:
    """
    Récupère les index d'une table.
    """
    table_securisee = echapper_nom_sql(table)
    curseur.execute(f'PRAGMA index_list("{table_securisee}")')

    index_liste = []

    for index in curseur.fetchall():
        index_name = index[1]
        est_unique = bool(index[2])
        origine = index[3] if len(index) > 3 else None

        index_securise = echapper_nom_sql(index_name)
        curseur.execute(f'PRAGMA index_info("{index_securise}")')

        colonnes = [
            ligne[2]
            for ligne in curseur.fetchall()
            if ligne[2] is not None
        ]

        index_liste.append(
            {
                "nom": index_name,
                "unique": est_unique,
                "origine": origine,
                "colonnes": colonnes,
            }
        )

    return index_liste


def recuperer_sql_creation(
    curseur: sqlite3.Cursor,
    type_objet: str,
    nom: str
) -> str | None:
    """
    Récupère la requête SQL utilisée pour créer une table ou une vue.
    """
    curseur.execute(
        """
        SELECT sql
        FROM sqlite_master
        WHERE type = ?
          AND name = ?
        """,
        (type_objet, nom),
    )

    resultat = curseur.fetchone()

    return resultat[0] if resultat else None


def afficher_colonnes(
    colonnes: list[tuple],
    cles_etrangeres: list[tuple]
) -> None:
    """
    Affiche les colonnes avec leur type, clé primaire et clé étrangère.
    """
    colonnes_fk = {
        cle_etrangere[3]
        for cle_etrangere in cles_etrangeres
    }

    print("ATTRIBUTS :")

    if not colonnes:
        print("  Aucun attribut trouvé.")
        return

    for colonne in colonnes:
        # PRAGMA table_info retourne :
        # 0 cid
        # 1 name
        # 2 type
        # 3 notnull
        # 4 default value
        # 5 primary key

        nom = colonne[1]
        type_colonne = colonne[2] or "TYPE NON DÉFINI"
        est_not_null = bool(colonne[3])
        valeur_defaut = colonne[4]
        position_cle_primaire = colonne[5]

        indicateurs = []

        if position_cle_primaire:
            indicateurs.append("PK")

        if nom in colonnes_fk:
            indicateurs.append("FK")

        contraintes = []

        if est_not_null:
            contraintes.append("NOT NULL")
        else:
            contraintes.append("NULL")

        if valeur_defaut is not None:
            contraintes.append(f"DEFAULT {valeur_defaut}")

        indicateurs_texte = ""

        if indicateurs:
            indicateurs_texte = f" [{' | '.join(indicateurs)}]"

        contraintes_texte = " | ".join(contraintes)

        print(
            f"  - {nom} : {type_colonne}"
            f" | {contraintes_texte}"
            f"{indicateurs_texte}"
        )


def afficher_relations(
    table: str,
    cles_etrangeres: list[tuple]
) -> list[str]:
    """
    Affiche les relations d'une table et retourne leur description.
    """
    relations = []

    print("\nRELATIONS :")

    if not cles_etrangeres:
        print("  Aucune relation trouvée.")
        return relations

    for cle_etrangere in cles_etrangeres:
        # PRAGMA foreign_key_list retourne notamment :
        # 2 table référencée
        # 3 colonne locale
        # 4 colonne référencée
        # 5 ON UPDATE
        # 6 ON DELETE

        table_referencee = cle_etrangere[2]
        colonne_locale = cle_etrangere[3]
        colonne_referencee = cle_etrangere[4]
        on_update = cle_etrangere[5]
        on_delete = cle_etrangere[6]

        relation = (
            f"{table}.{colonne_locale} "
            f"-> {table_referencee}.{colonne_referencee}"
        )

        options = []

        if on_update and on_update != "NO ACTION":
            options.append(f"ON UPDATE {on_update}")

        if on_delete and on_delete != "NO ACTION":
            options.append(f"ON DELETE {on_delete}")

        if options:
            relation_complete = f"{relation} ({', '.join(options)})"
        else:
            relation_complete = relation

        relations.append(relation_complete)
        print(f"  - {relation_complete}")

    return relations


def afficher_index(index_liste: list[dict]) -> None:
    """
    Affiche les index d'une table.
    """
    print("\nINDEX :")

    if not index_liste:
        print("  Aucun index trouvé.")
        return

    for index in index_liste:
        colonnes = ", ".join(index["colonnes"]) or "colonnes inconnues"

        type_index = "UNIQUE" if index["unique"] else "NORMAL"

        print(
            f"  - {index['nom']} "
            f"({colonnes}) "
            f"[{type_index}]"
        )


def afficher_schema(
    chemin_base: str,
    afficher_sql: bool = False,
    afficher_vues: bool = True,
) -> None:
    """
    Affiche le schéma complet d'une base SQLite.
    """
    fichier = Path(chemin_base).expanduser().resolve()

    if not fichier.exists():
        print("\nERREUR")
        print(f"Le fichier n'existe pas : {fichier}")
        sys.exit(1)

    if not fichier.is_file():
        print("\nERREUR")
        print(f"Le chemin n'est pas un fichier : {fichier}")
        sys.exit(1)

    try:
        connexion = sqlite3.connect(str(fichier))
        curseur = connexion.cursor()

        # Vérification que le fichier est bien une base SQLite valide.
        curseur.execute("PRAGMA schema_version")
        curseur.fetchone()

    except sqlite3.DatabaseError as erreur:
        print("\nERREUR")
        print("Le fichier ne semble pas être une base SQLite valide.")
        print(f"Détail : {erreur}")
        sys.exit(1)

    try:
        tables = recuperer_tables(curseur)
        vues = recuperer_vues(curseur)

        print()
        print("=" * 80)
        print("SCHÉMA DE LA BASE DE DONNÉES SQLITE")
        print("=" * 80)
        print(f"Fichier : {fichier}")
        print(f"Nombre de tables : {len(tables)}")
        print(f"Nombre de vues : {len(vues)}")

        if not tables:
            print("\nAucune table trouvée dans la base de données.")
            return

        toutes_les_relations = []

        for numero, table in enumerate(tables, start=1):
            print()
            print("=" * 80)
            print(f"TABLE {numero}/{len(tables)} : {table}")
            print("=" * 80)

            colonnes = recuperer_colonnes(curseur, table)
            cles_etrangeres = recuperer_cles_etrangeres(
                curseur,
                table,
            )
            index_liste = recuperer_index(curseur, table)

            afficher_colonnes(colonnes, cles_etrangeres)

            relations = afficher_relations(
                table,
                cles_etrangeres,
            )

            toutes_les_relations.extend(relations)

            afficher_index(index_liste)

            if afficher_sql:
                sql_creation = recuperer_sql_creation(
                    curseur,
                    "table",
                    table,
                )

                print("\nSQL DE CRÉATION :")

                if sql_creation:
                    print(sql_creation)
                else:
                    print("  SQL de création non disponible.")

        print()
        print("=" * 80)
        print("RÉSUMÉ GLOBAL DES RELATIONS")
        print("=" * 80)

        if toutes_les_relations:
            for relation in toutes_les_relations:
                print(f"- {relation}")
        else:
            print("Aucune clé étrangère trouvée dans la base.")

        if afficher_vues and vues:
            print()
            print("=" * 80)
            print("VUES")
            print("=" * 80)

            for vue in vues:
                print(f"\nVUE : {vue}")

                colonnes_vue = recuperer_colonnes(
                    curseur,
                    vue,
                )

                afficher_colonnes(
                    colonnes_vue,
                    [],
                )

                if afficher_sql:
                    sql_vue = recuperer_sql_creation(
                        curseur,
                        "view",
                        vue,
                    )

                    print("\nSQL DE CRÉATION :")

                    if sql_vue:
                        print(sql_vue)

        print()
        print("=" * 80)
        print("FIN DU SCHÉMA")
        print("=" * 80)

    except sqlite3.Error as erreur:
        print("\nUne erreur SQLite est survenue :")
        print(erreur)
        sys.exit(1)

    finally:
        connexion.close()


def creer_parser() -> argparse.ArgumentParser:
    """
    Configure les arguments de la ligne de commande.
    """
    parser = argparse.ArgumentParser(
        description=(
            "Affiche les tables, les attributs, les clés primaires, "
            "les clés étrangères, les index et les relations "
            "d'une base SQLite."
        )
    )

    parser.add_argument(
        "fichier",
        nargs="?",
        help=(
            "Chemin du fichier SQLite. "
            "Exemple : backup.sqlite3"
        ),
    )

    parser.add_argument(
        "--url",
        "-u",
        dest="url",
        help=(
            "Chemin du fichier SQLite. "
            "Exemple : --url backup.sqlite3"
        ),
    )

    parser.add_argument(
        "--sql",
        action="store_true",
        help="Affiche également les requêtes SQL de création.",
    )

    parser.add_argument(
        "--sans-vues",
        action="store_true",
        help="N'affiche pas les vues.",
    )

    return parser


def main() -> None:
    parser = creer_parser()
    arguments = parser.parse_args()

    chemin_base = arguments.url or arguments.fichier

    if not chemin_base:
        parser.error(
            "Tu dois indiquer le fichier SQLite.\n"
            "Exemple : python fich.py "
            "--url backup_20260713_092630.sqlite3"
        )

    afficher_schema(
        chemin_base=chemin_base,
        afficher_sql=arguments.sql,
        afficher_vues=not arguments.sans_vues,
    )


if __name__ == "__main__":
    main()