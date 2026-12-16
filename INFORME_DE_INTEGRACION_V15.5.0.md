# ASTRION UNIVERSE V15.5.0 — integración para pruebas

**Rama:** `V15.5-development`
**Fecha:** 2026-12-16
**Alcance:** integración web/PWA para pruebas. No se fusionó, publicó ni desplegó ninguna rama.

## Fuente y comparación

`ASTRION_V15_5_0_DEV (1).zip` pasó la comprobación CRC de sus 138 entradas. SHA-256: `aff0e75131a489d5b6e00601ac71320e8f9cb301b02fd3811bc1d755ea5f77aa`. Se extrajo en un directorio fuera del repositorio y no se extrajo ningún elemento `.git`.

Se compararon los archivos fuente con V15.3.0 (`4b49e6c4a3ef4a433b80312b83a6e98ebc910b4d`) y con la base V15.4.0 indicada dentro del ZIP (`91717e38ddc0882e9797065cbf01161b33be5528`). El ZIP registra V15.5.0 como `166d65d4e81e07bfdab404279b27e82e6985cb71`.

## Archivos integrados

- **Actualizados:** `index.html`, `sw.js` y `privacy.html`.
- **Agregados:** `qa/codespaces_server.py`, `qa/harness.py`, `qa/suite.py`, `qa/es_parity.py` y `qa/diff_modes.py`.
- **Este informe:** `INFORME_DE_INTEGRACION_V15.5.0.md`.
- `manifest.webmanifest` y los tres iconos PNG son idénticos a los de la rama y no se modificaron. Se conservaron también el ZIP original y los demás archivos existentes.
- La política solo se actualizó para reflejar V15.5.0 y explicar que las conexiones de API de NASA están desactivadas inicialmente y se habilitan desde Ajustes. No se añadió el correo de contacto presente en el ZIP.

El servidor de pruebas sirve únicamente la app bajo `/ASTRION-WEB/`, redirige `/` a esa ruta y bloquea `.git` y el ZIP. No se encontraron en el repositorio archivos de Android, Capacitor, `www/` ni el identificador `com.astrion.app`; por tanto, no se modificó ni se pudo certificar ese proyecto nativo.

## Funcionalidades preservadas

- Los 16 módulos/secciones y las 9 pestañas de Universo están presentes y son navegables.
- Comparación estática: V15.3 tenía 275 IDs y 189 funciones detectables; V15.4, 277 y 192; V15.5, 287 y 208. No se perdió ningún ID ni función detectada de V15.3 o V15.4.
- Se conservaron los literales de almacenamiento anteriores. V15.5 añade únicamente `astrion_external_services_enabled_v1` para la preferencia de conexiones externas; no se migraron ni reescribieron datos existentes. Las llamadas NASA permanecen desactivadas por defecto.
- Se conservan observatorio, biblioteca/catálogos, planificador, proyectos, campañas, archivos, preferencias, respaldos, iconos SVG, simulador de tránsito y efecto Doppler.
- El Service Worker usa `astrion-shell-v15.5.0`; el manifiesto mantiene el identificador y las rutas `/ASTRION-WEB/`.

## Pruebas ejecutadas

`qa/suite.py`: **45 aprobadas, 0 fallidas** en Chromium, con servidor local:

- Sintaxis de JavaScript de `index.html`, `privacy.html` y `sw.js`; JSON, scope, iconos y dimensiones del manifest.
- Enlaces y recursos locales, IDs y funciones heredados, navegación por las 16 secciones y 9 pestañas; sin errores JavaScript.
- Diseño móvil en 360×740 y 390×800, en español e inglés, sin desbordamiento horizontal.
- Cambio de idioma inmediato y persistente, incluidas las fases lunares dinámicas; persistencia de los datos locales de prueba.
- Cálculo del simulador de tránsito y desplazamientos Doppler al rojo/azul.
- Registro del Service Worker, caché `astrion-shell-v15.5.0` y carga offline.
- Apertura local y cambio de idioma de la política de privacidad; conexiones NASA desactivadas por defecto.

`qa/es_parity.py`: **820/820** fragmentos de texto español de V15.3 conservados, exceptuando los textos de versión que cambian. `qa/diff_modes.py` no registró errores de navegador; sus 103 textos iguales entre idiomas corresponden a nombres propios, nombres de organizaciones/idiomas, símbolos, valores y unidades científicas.

También se verificó el servidor Codespaces: `/` redirige a `/ASTRION-WEB/`; la app, manifest, Service Worker, icono y política responden 200; el ZIP y `.git` responden 404. La comprobación de modo offline se realizó en Chromium con `localhost` (origen seguro).

## Pendientes y límites

- No se probó en un teléfono/emulador Android ni se instaló como PWA desde Chrome Android.
- No había un Codespace activo en esta sesión; la URL reenviada HTTPS de Codespaces y su acceso desde el teléfono deben comprobarse allí.
- No se probaron en vivo las API externas de NASA ni la traducción automática de Chrome. El cambio de idioma propio de ASTRION sí se probó.
- No se ejecutó de extremo a extremo la importación/exportación de respaldos; se verificaron la conservación de identificadores/funciones y la persistencia de los datos locales de prueba.
- No se verificó el contenido vigente del enlace público de privacidad de Netlify.
- El repositorio es web/PWA: el paquete Android, Capacitor, `www/` y `com.astrion.app` deben verificarse en su proyecto nativo aparte.

## Abrir ASTRION desde Chrome Android en Codespaces

1. Abrí el Codespace de `ASTRION-WEB` en la rama exacta `V15.5-development`.
2. Desde la raíz del repositorio ejecutá:

   ```bash
   python3 qa/codespaces_server.py --host 0.0.0.0 --port 8000
   ```

3. En **Ports**, reenviá el puerto `8000` si Codespaces no lo hizo automáticamente. Dejalo **Private** y usá **Open in Browser**. La raíz redirige a `/ASTRION-WEB/`; Codespaces presenta una URL HTTPS del tipo `https://<codespace>-8000.app.github.dev`.
4. Abrí esa URL HTTPS en Chrome Android. Para un puerto privado, iniciá sesión con la cuenta autorizada de GitHub. Si compartís la prueba, compartí la URL reenviada, no cambies el puerto a público.
5. Probá navegación, idioma, módulos científicos y, después de la primera carga online, el modo avión para comprobar el shell offline. Para probar la instalación PWA, usá el menú de Chrome **Instalar aplicación** o **Añadir a pantalla de inicio**.

Para repetir las pruebas automatizadas, instalá Playwright solo en un entorno de prueba; no es una dependencia de la app:

```bash
python3 -m venv .venv-qa
source .venv-qa/bin/activate
python -m pip install playwright
python -m playwright install chromium
python qa/suite.py
python qa/es_parity.py
python qa/diff_modes.py
```
