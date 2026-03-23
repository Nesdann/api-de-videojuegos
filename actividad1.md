# Parte 1: Jugando con APIs (curl)

## Ejercicio 1 — Búsqueda de entidades en Wikidata

**Consigna:**
Realizar una búsqueda del término "zelda" en Wikidata usando curl. Analizar la respuesta JSON.

**Comando:**

```bash
curl -A "LabRedes2026/1.0" "https://www.wikidata.org/w/api.php?action=wbsearchentities&search=zelda&language=es&format=json" | python3 -m json.tool
```

**Ejemplo de respuesta relevante:**

```json
{
  "searchinfo": {
    "search": "zelda"
  },
  "search": [
    {
      "id": "Q8079",
      "label": "The Legend of Zelda",
      "description": "serie de videojuegos"
    }
  ]
}
```

**Respuestas:**

* searchinfo.search: "zelda"
* Ejemplo elegido:

  * id: Q8079
  * label: The Legend of Zelda
  * description: serie de videojuegos

---

## Ejercicio 2 — Obtener una entidad por ID

**Consigna:**
A partir de un Q-id obtenido anteriormente, consultar sus labels y descriptions.

**Comando:**

```bash
curl -A "LabRedes2026/1.0" "https://www.wikidata.org/w/api.php?action=wbgetentities&ids=Q8079&format=json&props=labels|descriptions" | python3 -m json.tool
```

**Ejemplo de respuesta relevante:**

```json
{
  "entities": {
    "Q8079": {
      "labels": {
        "es": { "value": "The Legend of Zelda" },
        "en": { "value": "The Legend of Zelda" }
      },
      "descriptions": {
        "en": { "value": "video game series" }
      }
    }
  }
}
```

**Respuestas:**

* Label (es): The Legend of Zelda
* Label (en): The Legend of Zelda
* Description (en): video game series

---

## Ejercicio 3 — Búsqueda con límite

**Consigna:**
Buscar el término "mario" limitando los resultados a 5.

**Comando:**

```bash
curl -A "LabRedes2026/1.0" "https://www.wikidata.org/w/api.php?action=wbsearchentities&search=mario&language=es&limit=5&format=json" | python3 -m json.tool
```

**Ejemplo de respuesta relevante:**

```json
{
  "search": [
    { "id": "Q318", "label": "Mario", "description": "personaje de videojuegos" },
    { "id": "Q188451", "label": "Super Mario Bros.", "description": "videojuego de 1985" }
  ]
}
```

**Respuestas:**

* Cantidad de elementos: 5
* Ejemplo videojuego:

  * id: Q188451
  * description: videojuego de 1985

---

## Ejercicio 4 — Búsqueda en otro idioma (inglés)

**Consigna:**
Realizar una búsqueda del término "pokemon" en inglés.

**Comando:**

```bash
curl -A "LabRedes2026/1.0" "https://www.wikidata.org/w/api.php?action=wbsearchentities&search=pokemon&language=en&format=json" | python3 -m json.tool
```

**Ejemplo de respuesta relevante:**

```json
{
  "search": [
    {
      "id": "Q3966183",
      "label": "Pokémon",
      "description": "media franchise"
    }
  ]
}
```

---

## Ejercicio 5 — Obtener múltiples entidades

**Consigna:**
Consultar múltiples entidades al mismo tiempo usando varios Q-id.

**Comando:**

```bash
curl -A "LabRedes2026/1.0" "https://www.wikidata.org/w/api.php?action=wbgetentities&ids=Q8079|Q188451&format=json&props=labels" | python3 -m json.tool
```

**Ejemplo de respuesta relevante:**

```json
{
  "entities": {
    "Q8079": {
      "labels": {
        "en": { "value": "The Legend of Zelda" }
      }
    },
    "Q188451": {
      "labels": {
        "en": { "value": "Super Mario Bros." }
      }
    }
  }
}
```

---

**Fin del documento**
