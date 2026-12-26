# PULSO IA · Diario de inteligencia artificial

Versión inicial: 26 de diciembre de 2026. Sitio adaptable a celular, Windows, macOS y otras pantallas.

## Ya funciona

- Abrir `index.html` directamente en el navegador muestra **13 noticias iniciales con enlaces a fuentes**.
- Buscar palabras, filtrar categorías, marcar noticias guardadas, activar modo oscuro.
- El botón **Compartir** funciona cuando el sitio ya tiene una dirección HTTPS; un archivo en la computadora no genera un enlace público.
- Guardados y preferencias se almacenan **en el navegador de cada dispositivo** y no se sincronizan entre celular y PC.

## Cómo publicarlo para tener un enlace desde cualquier dispositivo

**Recomendación: GitHub Pages**. No requiere servidor permanente ni token de API de IA.

1. Ingresá a https://github.com/new y creá un repositorio nuevo (por ejemplo `pulso-ia`). Para el GitHub Pages gratis de repositorio público, seleccioná **Public**. **Public es visible por cualquier persona con el enlace o que encuentre el repositorio**: no subas datos laborales ni privados.
2. Subí **el contenido completo** de esta carpeta al repositorio en la rama `main` (incluida `.github/workflows` y `data/noticias.json`).
3. En el repositorio abrí **Settings → Pages → Build and deployment → Deploy from a branch**, elegí `main` y `/ (root)`. Guardá.
4. La dirección generalmente tiene la forma `https://USUARIO.github.io/pulso-ia/`. **La dirección exacta la muestra GitHub** en Settings → Pages. No se puede saber de antemano sin publicar.
5. En **Actions → Actualizar noticias de IA → Run workflow**, realizá la primera actualización manual. Luego el flujo programado intenta refrescar las noticias cada 6 horas. GitHub puede demorar, posponer o desactivar flujos programados por inactividad; el sitio mostrará la última fecha confirmada.
6. Desde el celular abrí la URL y añadila a la pantalla de inicio con la opción del navegador. En el trabajo, abrí la misma URL.

## Cómo funciona la actualización

- El flujo de GitHub Actions ejecuta `python scripts/actualizar.py`, consulta RSS de TechCrunch, The Verge, Google y otros medios, y actualiza `data/noticias.json`.
- Se conservan **las 13 noticias seleccionadas de la edición inicial** junto a hasta 70 noticias RSS de las últimas 3 semanas.
- No utiliza OpenAI API, no consume tokens ChatGPT, no requiere claves ni pagos por generación de resúmenes.
- Si todas las fuentes fallan, la edición publicada permanece intacta.
- Las noticias futuras procedentes de RSS se muestran con título y breve extracto en el idioma de la fuente (pueden ser español o inglés). La selección inicial está redactada en español.
- El medio original es responsable por su contenido; los enlaces y títulos automáticos no se verifican uno a uno editorialmente.
- **No envía notificaciones push** ni corre en segundo plano en el teléfono. Sí ofrece un sitio que puede actualizarse solo al publicarse.
- **No se ha publicado desde ChatGPT ni configurado el repositorio en tu cuenta.** Esta entrega está preparada para publicar, sin compartir datos con terceros.

## Archivos

- `index.html`: interfaz responsive y edición inicial incorporada (abre incluso sin internet; los enlaces requieren conexión).
- `data/noticias.json`: datos de la edición visible en línea.
- `scripts/actualizar.py`: agregador RSS escrito usando solo la biblioteca estándar de Python.
- `.github/workflows/actualizar-noticias.yml`: automatización cada 6 horas.

## Seguridad y privacidad

El sitio es **solo lectura**. No se conecta a Drive, correo ni a datos CIEMSA. No incluye credenciales, archivos personales ni scripts de control de PC. No usa claves API ni servicios que cobren por token. No rastrea visitas ni incorpora analytics; la fuente de Google Fonts se consulta externamente si hay internet. Las URL de RSS y Google News son externas a GitHub.

## Pruebas realizadas

El proyecto incluye validación JSON y sintaxis Python. La actualización real contra internet debe probarse en GitHub Actions, porque el entorno de generación no dispone de conexión directa a RSS.
