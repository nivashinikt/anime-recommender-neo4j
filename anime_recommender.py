# Replace the Neo4j username and password in lines 7 and 8

import streamlit as st
from neo4j import GraphDatabase

URI = "bolt://localhost:7687"
USERNAME = "USERNAME"
PASSWORD = "PASSWORD"

driver = GraphDatabase.driver(
    URI,
    auth=(USERNAME, PASSWORD)
)

st.title("Anime Recommendation System")

anime_name = st.text_input("Enter Anime Name")

if anime_name:

    query = """
    MATCH (a:Anime {title:$title})-[:HAS_GENRE]->(g)<-[:HAS_GENRE]-(rec:Anime)

    WHERE rec.title <> $title

    RETURN rec.title AS title,
           rec.poster AS poster,
           COUNT(g) AS score

    ORDER BY score DESC
    LIMIT 10
    """

    with driver.session() as session:

        results = session.run(
            query,
            title=anime_name
        )

        for record in results:

            st.subheader(record["title"])

            if record["poster"]:
                st.image(record["poster"], width=200)

            st.write("Recommended based on similar genres and themes.")