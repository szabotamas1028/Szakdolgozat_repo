"""Neo4j gráfadatbázis: a gráf betöltése és visszaolvasása. Mindkét rendszer innen olvas.

Minden csomópont graph_id-t kap, így több gráf megfér egy adatbázisban. Egy gráf betöltése
előbb törli az azonos graph_id-jú csomópontokat .

Kapcsolat: NEO4J_URI (alapból bolt://127.0.0.1:7687), NEO4J_USER (neo4j), NEO4J_PASSWORD
a környezetből vagy a .env fájlból.
"""
from __future__ import annotations

import os

from rendszer import llm

_DRIVER = None


def driver():
    """Egyetlen közös Neo4j-kapcsolat."""
    global _DRIVER
    if _DRIVER is None:
        from neo4j import GraphDatabase
        llm.load_env()
        auth = (os.getenv("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"])
        _DRIVER = GraphDatabase.driver(os.getenv("NEO4J_URI", "bolt://127.0.0.1:7687"), auth=auth)
        _DRIVER.verify_connectivity()
    return _DRIVER


def query(cypher: str, **params) -> list[dict]:
    """Egy Cypher-lekérdezés eredménye soronként szótárként."""
    records, _, _ = driver().execute_query(cypher, parameters_=params, database_="neo4j")
    return [r.data() for r in records]

# Írás
def _install(tx, gid: str, name: str, sections: list[dict], entities: list[dict], mentions: list[dict],
             relations: list[dict], references: list[dict]) -> None:
    tx.run("MATCH (n {graph_id:$gid}) DETACH DELETE n", gid=gid).consume()
    tx.run("CREATE (:Law {graph_id:$gid, name:$name})", gid=gid, name=name).consume()
    tx.run("""MATCH (law:Law {graph_id:$gid}) UNWIND $rows AS row
              CREATE (s:Section {graph_id:$gid}) SET s += row CREATE (law)-[:CONTAINS]->(s)""",
           gid=gid, rows=sections).consume()
    tx.run("UNWIND $rows AS row CREATE (:Entity {graph_id:$gid, name:row.name, type:row.type})",
           gid=gid, rows=entities).consume()
    tx.run("""UNWIND $rows AS row
              MATCH (s:Section {graph_id:$gid, number:row.number}) MATCH (e:Entity {graph_id:$gid, name:row.entity})
              CREATE (s)-[:MENTIONS {detected_by:row.detected_by, source_spans:row.spans}]->(e)""",
           gid=gid, rows=mentions).consume()
    tx.run("""UNWIND $rows AS row
              MATCH (a:Entity {graph_id:$gid, name:row.source}) MATCH (b:Entity {graph_id:$gid, name:row.target})
              CREATE (a)-[:RELATION {kind:row.kind, section:row.section}]->(b)""",
           gid=gid, rows=relations).consume()
    tx.run("""UNWIND $rows AS row
              MATCH (a:Section {graph_id:$gid, number:row.source}) MATCH (b:Section {graph_id:$gid, number:row.target})
              CREATE (a)-[:REFERS_TO {surface:row.surface, kind:row.kind}]->(b)""",
           gid=gid, rows=references).consume()


def write_graph(gid: str, name: str, sections: list[dict], entities: list[dict], mentions: list[dict],
                relations: list[dict], references: list[dict]) -> None:
    """Egy gráf betöltése egyetlen tranzakcióban (hiba esetén semmi nem változik)."""
    with driver().session(database="neo4j") as session:
        session.execute_write(_install, gid, name, sections, entities, mentions, relations, references)


# Olvasás
SECTIONS = """
MATCH (:Law {graph_id:$gid})-[:CONTAINS]->(s:Section)
RETURN s.number AS number, s.text AS text, s.page AS page, s.part AS part, s.chapter AS chapter,
       s.subheading AS subheading, s.position AS position, s.parent_number AS parent_number,
       s.paragraph AS paragraph, s.synthetic AS synthetic, s.embedding AS embedding
ORDER BY s.position
"""
ENTITIES = "MATCH (e:Entity {graph_id:$gid}) RETURN e.name AS name, e.type AS type"
MENTIONS = """
MATCH (s:Section {graph_id:$gid})-[:MENTIONS]->(e:Entity {graph_id:$gid})
RETURN s.number AS number, e.name AS entity
"""
RELATIONS = """
MATCH (a:Entity {graph_id:$gid})-[r:RELATION]->(b:Entity {graph_id:$gid})
RETURN a.name AS source, r.kind AS kind, b.name AS target, r.section AS section
"""
REFERENCES = """
MATCH (a:Section {graph_id:$gid})-[:REFERS_TO]->(b:Section {graph_id:$gid})
RETURN a.number AS source, b.number AS target
"""
# A rögzített lexikális lekérdezés: az LLM csak a kulcsszavakat adja, a lekérdezés rögzített;
# pontszám = hány kulcsszó szerepel a bekezdés kisbetűs szövegében.
LEXICAL = """
MATCH (:Law {graph_id:$gid})-[:CONTAINS]->(s:Section)
WITH s, [k IN $keywords WHERE toLower(s.text) CONTAINS k] AS matched
WITH s, size(matched) AS score
WHERE score > 0
RETURN s.number AS number, score
ORDER BY score DESC, s.number ASC
"""


def read_graph(gid: str) -> dict:
    """Egy gráf minden adata a Neo4j-ból: bekezdések (embeddinggel), entitások, említések, relációk, hivatkozások."""
    sections = query(SECTIONS, gid=gid)
    if not sections:
        raise SystemExit(f"A(z) {gid} gráf nincs a Neo4j-ban.")
    return {"sections": sections, "entities": query(ENTITIES, gid=gid), "mentions": query(MENTIONS, gid=gid),
            "relations": query(RELATIONS, gid=gid), "references": query(REFERENCES, gid=gid)}


def lexical(gid: str, keywords: list[str]) -> list[tuple[str, int]]:
    """(bekezdés, pontszám) a rögzített lexikális lekérdezésből, csökkenő pontszám, majd bekezdésszám szerint."""
    return [(r["number"], r["score"]) for r in query(LEXICAL, gid=gid, keywords=keywords)]
