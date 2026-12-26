# PULSO IA 📰

**Periódico digital sobre inteligencia artificial.** Noticias sobre modelos, agentes, programación, herramientas creativas, investigación y el impacto de la IA.

🌐 **Sitio:** https://nemiska.github.io/pulso-ia/ (disponible al habilitar GitHub Pages).

## Características

- Diseño adaptable a teléfonos y computadoras.
- Buscador, categorías, noticias guardadas y modo oscuro.
- Noticias iniciales seleccionadas, con enlace directo al medio.
- Actualización automática de noticias RSS mediante GitHub Actions, prevista cada seis horas.
- No utiliza la API de OpenAI ni consume tokens por cada visita.
- No contiene datos privados o laborales.

## Publicar con GitHub Pages

En este repositorio, abrir **Settings → Pages → Build and deployment**:
- **Source:** `Deploy from a branch`
- **Branch:** `main`
- **Folder:** `/ (root)`
- Guardar y abrir el enlace mostrado por GitHub al terminar la publicación.

La automatización `.github/workflows/actualizar-noticias.yml` consulta RSS y guarda las novedades en `data/noticias.json`. Se puede ejecutar desde **Actions → Actualizar noticias de IA → Run workflow**.

> La hora programada es aproximada; GitHub puede retrasar ejecuciones. Los títulos y extractos que llegan por RSS provienen de medios externos, no se verifican individualmente. Confirmá las afirmaciones relevantes en sus fuentes originales. Los favoritos se guardan por navegador y no se sincronizan entre dispositivos.

## Estructura

- `index.html` — sitio web público.
- `data/noticias.json` — contenido del diario.
- `scripts/actualizar.py` — agregador RSS sin dependencias externas.
- `.github/workflows/actualizar-noticias.yml` — programación automática.

Proyecto personal independiente de CIEMSA.