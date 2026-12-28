"""Validación automática de sintaxis RDF, consistencia ontológica y consultas SPARQL."""

import ast
import sys
from pathlib import Path
from rdflib import Graph, OWL, RDF, RDFS, URIRef

ROOT = Path(__file__).resolve().parent.parent
ONT_NS = "http://educamadrid.linkeddata.es/ontology/CentroEducativo#"


def parse_rdf_files():
    print("=== 1. Validando sintaxis RDF/Turtle ===")
    files = {
        "ontology": ROOT / "ontology.ttl",
        "mapping": ROOT / "mapping.rml.ttl",
        "graph": ROOT / "rdf" / "centros-educativos-with-links.ttl",
    }
    graphs = {}
    for key, path in files.items():
        if not path.exists():
            raise FileNotFoundError(f"No se encontró el archivo requerido: {path}")
        g = Graph()
        g.parse(path, format="turtle")
        if len(g) == 0:
            raise AssertionError(f"El archivo RDF está vacío: {path.name}")
        print(f"  [OK] {path.relative_to(ROOT)}: {len(g):,} tripletas")
        graphs[key] = g
    return graphs["ontology"], graphs["mapping"], graphs["graph"]


def validate_semantic_consistency(g_ont: Graph, g_data: Graph):
    print("\n=== 2. Validando consistencia semántica (Ontología vs Grafo RDF) ===")
    ont_classes = {str(s) for s in g_ont.subjects(RDF.type, OWL.Class)}
    ont_obj_props = {str(s) for s in g_ont.subjects(RDF.type, OWL.ObjectProperty)}
    ont_data_props = {str(s) for s in g_ont.subjects(RDF.type, OWL.DatatypeProperty)}
    ont_props = ont_obj_props | ont_data_props

    data_classes = {
        str(o)
        for _, _, o in g_data.triples((None, RDF.type, None))
        if str(o).startswith(ONT_NS)
    }
    data_props = {str(p) for p in g_data.predicates() if str(p).startswith(ONT_NS)}

    errors = []

    undefined_classes = data_classes - ont_classes
    unused_classes = ont_classes - data_classes
    undefined_props = data_props - ont_props
    unused_props = ont_props - data_props

    if undefined_classes:
        errors.append(f"Clases usadas en el grafo pero sin definir en ontology.ttl: {undefined_classes}")
    if unused_classes:
        errors.append(f"Clases definidas en ontology.ttl pero sin instanciar en el grafo: {unused_classes}")
    if undefined_props:
        errors.append(f"Propiedades usadas en el grafo pero sin definir en ontology.ttl: {undefined_props}")
    if unused_props:
        errors.append(f"Propiedades definidas en ontology.ttl pero sin usar en el grafo: {unused_props}")

    # Comprobar rdfs:domain para todas las propiedades del dominio y rdfs:range para ObjectProperty
    for p_str in sorted(data_props):
        p = URIRef(p_str)
        short_name = p_str.split("#")[-1]
        domain = g_ont.value(p, RDFS.domain)
        if domain is not None:
            bad_domain = sum(
                1 for s, _, _ in g_data.triples((None, p, None))
                if (s, RDF.type, domain) not in g_data
            )
            if bad_domain > 0:
                errors.append(f"Propiedad ont:{short_name}: {bad_domain} tripletas incumplen rdfs:domain {domain}")

        if p_str in ont_obj_props:
            rng = g_ont.value(p, RDFS.range)
            if rng is not None:
                bad_range = sum(
                    1 for _, _, o in g_data.triples((None, p, None))
                    if (o, RDF.type, rng) not in g_data
                )
                if bad_range > 0:
                    errors.append(f"Propiedad ont:{short_name}: {bad_range} tripletas incumplen rdfs:range {rng}")

    if errors:
        for err in errors:
            print(f"  [ERROR] {err}", file=sys.stderr)
        raise AssertionError("Se detectaron inconsistencias semánticas entre ontology.ttl y el grafo RDF.")

    centers_count = len(set(g_data.subjects(RDF.type, URIRef(ONT_NS + "EducationalCenter"))))
    print(f"  [OK] Clases alineadas ({len(ont_classes)}), propiedades alineadas ({len(ont_props)})")
    print(f"  [OK] 0 inconsistencias de rdfs:domain / rdfs:range")
    print(f"  [OK] Centros educativos únicos verificados: {centers_count:,}")


def validate_app_sparql_queries(g_data: Graph):
    print("\n=== 3. Validando las 10 consultas SPARQL predefinidas de app.py ===")
    app_path = ROOT / "app.py"
    tree = ast.parse(app_path.read_text(encoding="utf-8"))

    queries = None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(t, ast.Name) and t.id == "PREDEFINED_QUERIES" for t in node.targets
        ):
            queries = ast.literal_eval(node.value)
            break

    if not isinstance(queries, dict) or len(queries) == 0:
        raise AssertionError("No se encontró el diccionario PREDEFINED_QUERIES en app.py")

    for title, sparql in queries.items():
        rows = list(g_data.query(sparql))
        if len(rows) == 0:
            raise AssertionError(f"La consulta SPARQL devolvió 0 resultados: {title}")
        print(f"  [OK] ({len(rows):4d} filas) {title}")


def main():
    g_ont, _, g_data = parse_rdf_files()
    validate_semantic_consistency(g_ont, g_data)
    validate_app_sparql_queries(g_data)
    print("\nTodas las validaciones semánticas y SPARQL pasaron correctamente.")


if __name__ == "__main__":
    main()
