# Licencias de este repositorio

Este repositorio adopta una doble licencia para reflejar la naturaleza
distinta de sus contenidos. La separación es necesaria porque el código
fuente y la documentación científica responden a usos diferentes en la
práctica académica: el código se distribuye como herramienta y la
documentación se distribuye como contenido educativo.

## Código fuente

Toda la base de código del repositorio, incluyendo los archivos con
extensiones `.py`, `.m`, `.dss`, `.yml`, `.yaml`, `.toml`, `.json` y
`.csv` cuando contienen datos generados o configuración, se distribuye
bajo la **MIT License**. El texto completo está en
[`LICENSE-CODE`](LICENSE-CODE).

La licencia MIT permite uso, copia, modificación, fusión, publicación,
distribución, sublicencia y venta del software a cualquier persona,
con la única condición de mantener el aviso de copyright y la
atribución original.

## Documentación

Todos los archivos de texto del repositorio, incluyendo los archivos
con extensión `.md` (excepto los archivos `LICENSE*`), las guías de
instalación y de reproducibilidad, los README de cada parte y los
comentarios extensos en formato literario, se distribuyen bajo
**Creative Commons Attribution 4.0 International (CC BY 4.0)**. El
texto completo de la licencia está en
[`LICENSE-DOCS`](LICENSE-DOCS) o en la versión canónica de Creative
Commons en `https://creativecommons.org/licenses/by/4.0/`.

La licencia CC BY 4.0 permite compartir, copiar, redistribuir y
adaptar el material, incluso con fines comerciales, con la única
condición de atribuir el origen y, si se han hecho modificaciones,
indicarlo expresamente.

## Atribución sugerida

Si reutilizas código de este repositorio en otro proyecto o en una
publicación, la atribución sugerida es:

> Moreno Alfonso, N. (2026). *Herramientas para redes eléctricas:
> código y datos del libro*. GitHub.
> https://github.com/valoreficaz/libro-herramientas-redes-electricas

Si reutilizas la documentación, las guías o el texto descriptivo,
mantén la atribución y, si has modificado o traducido el material,
indícalo. La forma estándar de citar trabajos bajo CC BY 4.0 es:

> N. Moreno Alfonso, "Herramientas para redes eléctricas: código y
> datos del libro", 2026, licenciado bajo CC BY 4.0.

## Datos de terceros

Los datos numéricos del repositorio (`data/profiles_24h.csv`,
parámetros eléctricos en `data/network_5bus.py`) son sintéticos y
fabricados por el autor para este proyecto pedagógico, no provienen
de fuentes externas con licencia propia. La red de prueba está
inspirada en el patrón típico de alimentador residencial español de
baja tensión pero no copia ninguna red real concreta.

Si en algún momento se incorporan al repositorio datos de terceros
(por ejemplo, perfiles reales de PVGIS, NHTS o Elaadnl), se
respetará la licencia original de cada conjunto de datos y se
indicará explícitamente en este archivo.

## Resumen rápido

| Recurso | Licencia | Archivo |
|---|---|---|
| Código `.py`, `.m`, `.dss`, `.yml` | MIT | `LICENSE-CODE` |
| Datos sintéticos `.csv` generados | MIT | `LICENSE-CODE` |
| Documentación `.md`, READMEs, guías | CC BY 4.0 | `LICENSE-DOCS` |
| Figuras del repositorio (si las hay) | CC BY 4.0 | `LICENSE-DOCS` |
| Cubierta del libro, `.github/cubierta.webp` | Todos los derechos reservados | No aplica |
