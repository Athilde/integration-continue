# Tests et intégration continue

SIMONIN Mathilde

Ce fichier explique les tests du projet, les choix techniques et le workflow GitHub Actions.

## Tests unitaires

Les tests unitaires sont dans [`list/tests.py`](./list/tests.py). Ils testent la création d’équipes et la validation de leurs membres :

- accepter cinq pokémons différents ;
- accepter les numéros autorisés;
- refuser un pokémon en doublon 
- refuser un pokémon non importé ;
- refuser un pokémon déjà utilisé dans l’équipe
- refuser une position déjà utilisée dans l’équipe.

SimpleTestCase permet d'utiliser des mocks. Les tests ne dépendent pas de données locales.

Les tests suivent les trois étapes Arrange, Act, Assert pour préparer les données, exécuter le code, puis vérifier le résultat.

## Tests Selenium

Les tests Selenium sont dans [`list/test_selenium.py`](./list/test_selenium.py).
Ils vérifient deux parcours :

1. La page d’accueil affiche 20 pokémons, puis la page suivante affiche le 21
2. Une recherche de « pika » trouve Pikachu et ouvre sa fiche

StaticLiveServerTestCase démarre un serveur Django temporaire et prépare une base de test. Les Pokémon sont ajoutés directement à cette base. L'API n'est pas utilisée pour que les tests ne dépendent pas d'un système externe.

Selenium utilise Chrome. L’option `--headless=new` lance Chrome sans fenêtre graphique, ce qui convient à GitHub Actions.

## Workflow CI

Le workflow se trouve dans [`.github/workflows/ci.yml`](./.github/workflows/ci.yml). Il se lance quand :

- un commit est poussé sur `main` ;
- une pull request cible `main`.

Les deux jobs tournent en parallèle sur Ubuntu avec Python 3.12. Ils sont séparés pour séparer les tests backend des tests end to end

### Job backend

1. Récupère le code du dépôt
2. Installe Python 3.12, Django 4.2.30 et `requests`
3. Vérifie la configuration Django
4. Exécute les huit tests unitaires

### Job Selenium

1. Récupère le code du dépôt et installe Python 3.12
2. Installe Chrome
3. Installe Django, `requests` et Selenium
4. Exécute les deux tests navigateur

Le workflow limite chaque job à dix minutes pour éviter une exécution bloquée.

## Étapes de réalisation

1. Ajout des tests unitaires pour les [cas choisis](#tests-unitaires). Réalisation des tests pour les cas acceptés, les limites et les erreurs. Simulation des accès à la base avec des mocks
2. Ajout de deux tests Selenium sur la pagination, la recherche et l'affichage de la page détails.
3. Création d'une ci avec un job backend et un job Selenium pour chaque type de test
4. Vérification sur git
5. Ajout de la documentation

## Commandes

Tests backend : ```python manage.py test list.tests```

Tests Selenium : ```python manage.py test list.test_selenium```

Tous les tests : ```bashpython manage.py test list```
