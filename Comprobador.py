import os
from rdflib import Graph

# 1. Localizar y cargar el archivo Turtle enlazado mediante ruta relativa
base_dir = os.path.dirname(os.path.abspath(__file__))
rdf_path = os.path.join(base_dir, "rdf", "centros-educativos-with-links.ttl")

g = Graph()
print(f"Cargando el Grafo de Conocimiento desde: {rdf_path} ...")
g.parse(rdf_path, format="turtle")
print(f"¡Grafo cargado con éxito! Total de tripletas: {len(g)}\n")

# 2. Batería de consultas SPARQL para verificar y explotar el grafo
queries = {
    "Consulta 1: Total de centros educativos por distrito (con enlace a Wikidata)": """
        PREFIX ont: <http://educamadrid.linkeddata.es/ontology/CentroEducativo#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX owl: <http://www.w3.org/2002/07/owl#>

        SELECT ?distritoLabel (COUNT(DISTINCT ?center) AS ?total) ?wikidata
        WHERE {
            ?center a ont:EducationalCenter ;
                    ont:hasAddress ?address .
            ?address ont:inDistrict ?district .
            ?district rdfs:label ?distritoLabel ;
                      owl:sameAs ?wikidata .
        }
        GROUP BY ?distritoLabel ?wikidata
        ORDER BY DESC(?total)
        LIMIT 10
    """,
    "Consulta 2: Muestra de centros educativos con su barrio, distrito y URI de Wikidata": """
        PREFIX ont: <http://educamadrid.linkeddata.es/ontology/CentroEducativo#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        PREFIX owl: <http://www.w3.org/2002/07/owl#>

        SELECT ?name ?barrioLabel ?wikidataBarrio ?distritoLabel
        WHERE {
            ?center a ont:EducationalCenter ;
                    ont:centerName ?name ;
                    ont:hasAddress ?address .
            ?address ont:inDistrict ?district ;
                     ont:inNeighborhood ?neighborhood .
            ?district rdfs:label ?distritoLabel .
            ?neighborhood rdfs:label ?barrioLabel ;
                          owl:sameAs ?wikidataBarrio .
        }
        LIMIT 10
    """
}

# 3. Ejecutar e imprimir resultados
for title, sparql in queries.items():
    print(f"=== {title} ===")
    for row in g.query(sparql):
        print(" | ".join(str(val) for val in row))
    print()