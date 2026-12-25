# Cómo contribuir

Gracias por tu interés en contribuir a este material. El repositorio
es un complemento docente y de investigación a un libro doctoral, lo
que condiciona algunas decisiones sobre qué tipos de contribución se
aceptan y cómo se procesan.

## Tipos de contribución bienvenidos

- **Correcciones**. Erratas en textos o en el código, fallos en los
  scripts, comportamientos inesperados de las funciones de
  verificación, problemas de instalación que se reproduzcan
  consistentemente en una plataforma concreta. Estas son las
  contribuciones más útiles y se procesan con prioridad.
- **Mejoras de claridad pedagógica**. Reformulaciones de
  explicaciones, diagramas alternativos, ejercicios propuestos
  adicionales que enriquezcan el material. La sugerencia previa por
  vía de issue ayuda a alinear el enfoque antes de que escribas el
  pull request.
- **Adaptaciones a otras plataformas**. Variantes de instalación
  para macOS Apple Silicon, para distribuciones Linux específicas o
  para Windows ARM, siempre que se mantengan en archivos separados
  para no romper la base actual.
- **Traducciones**. La documentación del repositorio está en
  español. Traducciones a inglés son bienvenidas, idealmente como
  archivos adicionales en una carpeta `docs/en/` para conservar la
  versión original.

## Tipos de contribución que no aceptamos por ahora

- **Cambios profundos de arquitectura o estructura**. El repositorio
  está sincronizado con un libro publicado, lo que limita la
  capacidad de reorganizar carpetas o renombrar archivos sin romper
  las referencias cruzadas del texto.
- **Reescrituras estilísticas masivas**. Las convenciones del libro
  son deliberadas, en particular el uso del español en comentarios,
  el formato del entorno `codigo` para listados LaTeX y el uso de
  separadores decimales según contexto.
- **Adición de nuevas piezas grandes sin coordinación previa**. Si
  quieres añadir un capítulo, una red de prueba o un método nuevo,
  abre primero un issue para discutirlo. Esto evita esfuerzo en
  vano si la propuesta no encaja con la línea editorial.

## Flujo recomendado

1. Antes de escribir código, abre un issue describiendo el problema
   o la mejora propuesta. Si la propuesta es pequeña (errata,
   typo, fallo evidente) puedes ir directamente al paso 2.
2. Haz un fork del repositorio. Crea una rama descriptiva, por
   ejemplo `fix/instalacion-windows` o `docs/mejora-parte2`.
3. Realiza los cambios y prueba el resultado localmente. Si el
   cambio afecta a un script de Parte~I o Parte~II, ejecútalo
   completo y verifica que la salida sigue siendo correcta. Si
   afecta a Parte~III, al menos verifica que la importación del
   módulo no rompe y que `train.py --agent ppo --steps 1000`
   completa una iteración.
4. Abre un pull request hacia la rama `main` del repositorio
   original. Describe brevemente qué cambia, por qué y cómo lo has
   probado.
5. La revisión la haré yo, normalmente en un plazo de uno a dos
   semanas, dependiendo de la carga del proyecto doctoral. Las
   correcciones puntuales suelen procesarse mucho más rápido que
   las propuestas de cambio grande.

## Convenciones de código

Para los archivos Python:

- Indentación de cuatro espacios. Sin tabuladores.
- Comentarios y docstrings en español. Nombres de funciones y
  variables en español también, salvo cuando vengan impuestos por
  la API de una librería externa (`pp.create_bus`,
  `cp.Variable`, `model.learn`, etc.).
- Anotaciones de tipo recomendadas en funciones públicas, no
  obligatorias en internas.
- Formato compatible con `black` y `ruff` con las configuraciones
  por defecto. No es necesario aplicarlos siempre, pero el PR debe
  pasar el linter local antes de proponerlo.

Para los archivos MATLAB:

- Punto y coma al final de cada línea para evitar salida verbose.
- Bloques de comentario explicativos al inicio de cada script.
- Sin acentos en cadenas de salida para evitar problemas de
  codificación en consolas heterogéneas.

Para la documentación Markdown:

- Una idea por párrafo, sin abuso de listas. Los párrafos pueden
  ser largos.
- Evitar emojis salvo que el contexto lo justifique claramente.
- Uso de `\filepath{}` en ejemplos LaTeX, y de comillas inversas
  simples en Markdown para rutas de archivo.

## Cláusula de licencia para contribuciones

Al abrir un pull request aceptas que tu contribución se distribuye
bajo las mismas licencias que el resto del repositorio: MIT para el
código y CC BY 4.0 para la documentación. Conservas tu derecho de
atribución, que se reflejará en los créditos del repositorio y, si
procede, en futuras versiones del libro.

## Código de conducta breve

Trato cortés, foco técnico, paciencia con quien empieza. Si en algún
momento la conversación se desvía de la materia, el autor del
repositorio se reserva el derecho de cerrar el hilo y archivar el
issue. Las decisiones editoriales últimas las toma el autor, dado
que el repositorio acompaña a su libro.
