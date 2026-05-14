# Replace the Neo4j username and password in lines 12 and 13
# Change the anime ingestion limit in line 29

import requests
import pandas as pd
import time
from neo4j import GraphDatabase

# -----------------------------
# NEO4J CONNECTION
# -----------------------------

URI = "bolt://localhost:7687"
USERNAME = "USERNAME"
PASSWORD = "PASSWORD"

driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)

# -----------------------------
# FETCH ANIME FROM JIKAN
# -----------------------------

anime_list = []

print("Fetching anime data from Jikan...\n")

for anime_id in range(1, 10):

    try:

        url = f"https://api.jikan.moe/v4/anime/{anime_id}"
        response = requests.get(url, timeout=10)

        if response.status_code != 200:
            print(f"Skipped ID {anime_id}")
            continue

        anime = response.json()["data"]

        anime_data = {
            "id": anime.get("mal_id"),
            "title": anime.get("title"),
            "score": anime.get("score"),
            "synopsis": anime.get("synopsis"),
            "poster": anime["images"]["jpg"]["image_url"]
            if anime.get("images")
            else None,

            "genres": [
                g["name"] for g in anime.get("genres", [])
            ],

            "studios": [
                s["name"] for s in anime.get("studios", [])
            ],

            "themes": [
                t["name"] for t in anime.get("themes", [])
            ]
        }

        anime_list.append(anime_data)

        print(f"Added: {anime_data['title']}")

        time.sleep(1)

    except Exception as e:
        print(f"Error with anime {anime_id}: {e}")

# -----------------------------
# SAVE CSV
# -----------------------------
path = r"Data\anime_data.csv"
df = pd.DataFrame(anime_list)

df.to_csv(path, index=False)

print("\nCSV SAVED!")

# -----------------------------
# CREATE GRAPH DATA
# -----------------------------

def create_anime_graph(tx, anime):

    # CREATE ANIME NODE
    query = """
    MERGE (a:Anime {id:$id})

    SET a.title = $title,
        a.score = $score,
        a.synopsis = $synopsis,
        a.poster = $poster
    """

    tx.run(
        query,
        id=anime["id"],
        title=anime["title"],
        score=anime["score"],
        synopsis=anime["synopsis"],
        poster=anime["poster"]
    )

    # CREATE GENRES
    for genre in anime["genres"]:

        genre_query = """
        MATCH (a:Anime {id:$anime_id})

        MERGE (g:Genre {name:$genre})

        MERGE (a)-[:HAS_GENRE]->(g)
        """

        tx.run(
            genre_query,
            anime_id=anime["id"],
            genre=genre
        )

    # CREATE STUDIOS
    for studio in anime["studios"]:

        studio_query = """
        MATCH (a:Anime {id:$anime_id})

        MERGE (s:Studio {name:$studio})

        MERGE (a)-[:PRODUCED_BY]->(s)
        """

        tx.run(
            studio_query,
            anime_id=anime["id"],
            studio=studio
        )

    # CREATE THEMES
    for theme in anime["themes"]:

        theme_query = """
        MATCH (a:Anime {id:$anime_id})

        MERGE (t:Theme {name:$theme})

        MERGE (a)-[:HAS_THEME]->(t)
        """

        tx.run(
            theme_query,
            anime_id=anime["id"],
            theme=theme
        )

# -----------------------------
# LOAD DATA INTO NEO4J
# -----------------------------

print("\nLoading into Neo4j...\n")

with driver.session() as session:

    for anime in anime_list:

        session.execute_write(
            create_anime_graph,
            anime
        )

        print(f"Inserted: {anime['title']}")

print("\nDONE!")
driver.close()