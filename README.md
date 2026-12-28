# 🎓 Educa Madrid — Grafo de Conocimiento y Buscador Semántico

**Educa Madrid** es un proyecto de **Web Semántica y Linked Data** que transforma los datos abiertos de los **1.619 centros educativos** de la ciudad de Madrid en un **Grafo de Conocimiento RDF** modelado con una ontología OWL propia, reglas de mapeo RML y enlaces `owl:sameAs` a **Wikidata**.

Incluye una aplicación web interactiva desarrollada con **Python**, **RDFLib**, **PyDeck** y **Streamlit** que permite ejecutar consultas **SPARQL** en vivo, filtrar centros, inspeccionar sus fichas detalladas y explorarlos sobre un mapa geográfico interactivo.

---

## ✨ Funcionalidades principales

* **Motor de consultas SPARQL en vivo:**
  * Catálogo de **10 consultas predefinidas** listas para ejecutar y editar libremente.
  * **Generador dinámico de SPARQL** que traduce automáticamente los filtros aplicados en la interfaz lateral a código SPARQL ejecutable.
* **Buscador multifiltro:** Filtrado combinado por distrito, barrio, tipología de centro, código postal, código de accesibilidad y búsqueda por texto libre (nombre, enseñanza/etapa, equipamiento y transporte).
* **Fichas detalladas con Linked Data:** Muestra los metadatos presentes en el grafo para cada centro, su URI RDF, enlace a la ficha oficial del Portal de Madrid y enlaces directos a **Wikidata** en su distrito y barrio.
* **Mapa geográfico interactivo:** Visualización con `PyDeck` (`ScatterplotLayer`), *tooltips* al pasar el cursor y selección de centros mediante clic para abrir su ficha completa.
* **Panel de estadísticas:** Gráficos de distribución de los centros filtrados por distrito y por código de accesibilidad.

---

## 📁 Estructura del proyecto

```text
WebSemantica/
├── csv/
│   └── 300614-1-centros-educativos-csv-updated.csv   # Dataset tabular de origen (Datos Abiertos de Madrid)
├── rdf/
│   └── centros-educativos-with-links.ttl             # Grafo de Conocimiento final (35.438 tripletas + enlaces Wikidata)
├── ontology.ttl                                      # Ontología OWL del dominio Educa Madrid
├── mapping.rml.ttl                                   # Reglas de mapeo RML (CSV -> RDF)
├── app.py                                            # Aplicación web interactiva (Streamlit + RDFLib + PyDeck)
├── Comprobador.py                                    # Script de verificación SPARQL por consola
├── requirements.txt                                  # Dependencias Python del proyecto
└── README.md                                         # Documentación del proyecto
```

---

## 🔄 Flujo de construcción del Grafo de Conocimiento

La construcción del grafo final (`rdf/centros-educativos-with-links.ttl`) sigue un proceso en **dos etapas**:

1. **Etapa 1 — Transformación base (CSV → RDF):**
   A partir del dataset original (`csv/300614-1-centros-educativos-csv-updated.csv`), se aplican las reglas definidas en `mapping.rml.ttl` siguiendo el vocabulario especificado en `ontology.ttl`. En esta fase se generan las instancias de centros educativos (con URIs únicas mediante `{NOMBRE}-{PK}` para evitar colisiones de nombre), sus direcciones físicas, distritos y barrios.

2. **Etapa 2 — Normalización de topónimos y enlazado con Wikidata (Linked Data):**
   Sobre el grafo generado se realiza una fase de enriquecimiento en la que se normalizan los nombres de los **21 distritos** y **130 barrios** (formato ortográfico con mayúsculas, minúsculas y tildes) y se incorporan enlaces externos `owl:sameAs` hacia sus entidades oficiales en **Wikidata** (por ejemplo, `District/Retiro owl:sameAs https://wikidata.org/entity/Q2002296`). El resultado consolidado de ambas etapas es el archivo `rdf/centros-educativos-with-links.ttl` (**35.438 tripletas RDF**).

---

## 🧠 Modelo semántico (`ontology.ttl`)

Namespace principal: `http://educamadrid.linkeddata.es/ontology/CentroEducativo#`

* **Clases (4):**
  * `ont:EducationalCenter` *(subclase de `schema:EducationalOrganization`)*
  * `ont:Address` *(subclase de `schema:PostalAddress`)*
  * `ont:District` *(subclase de `schema:AdministrativeArea`)*
  * `ont:Neighborhood` *(subclase de `schema:AdministrativeArea`)*
* **Propiedades de objeto (4):** `ont:hasAddress`, `ont:inDistrict`, `ont:inNeighborhood`, `ont:belongsToDistrict`.
* **Propiedades de datos (17):** `ont:pk`, `ont:centerName`, `ont:centerType`, `ont:description`, `ont:schedule`, `ont:equipment`, `ont:transportation`, `ont:telephone`, `ont:email`, `ont:contentUrl`, `ont:accessibilityCode`, `ont:streetType`, `ont:streetName`, `ont:streetNumber`, `ont:postalCode`, `ont:latitude`, `ont:longitude`.
* **Enlaces externos:** `owl:sameAs` hacia entidades de **Wikidata** en `ont:District` y `ont:Neighborhood`.

---

## 🚀 Instalación y ejecución

### 1. Requisitos previos
* Python 3.9 o superior.

Instala las dependencias necesarias:

```bash
pip install -r requirements.txt
```

### 2. Ejecutar la aplicación web

```bash
streamlit run app.py
```

*(Si tu entorno no reconoce el comando `streamlit`, ejecuta `python -m streamlit run app.py`.)*

### 3. Ejecutar el comprobador SPARQL por consola (opcional)

```bash
python Comprobador.py
```

---

## 📜 Licencia y fuente de datos

* **Ontología:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
* **Datos de origen:** Portal de Datos Abiertos del Ayuntamiento de Madrid — Catálogo de Centros Educativos.
