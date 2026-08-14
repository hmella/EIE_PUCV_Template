# Plantillas .docx — instrucciones y límites

Estos archivos replican la plantilla LaTeX en Word. Se generan con
`python3 tools/build_docx.py` desde la raíz del repositorio; no los edite a
mano si quiere poder regenerarlos.

| Archivo | Grado | Idioma |
|---|---|---|
| `pregrado.docx` | Pregrado — las cinco carreras en un solo archivo | Español |
| `magister.docx` | Magíster en Ciencias de la Ingeniería con mención en Ingeniería Eléctrica | Español |
| `doctorado.docx` | Doctor of Philosophy in Electrical Engineering | Inglés |

Las reglas de idioma por grado son las mismas que aplica la clase `.cls`:
pregrado sólo en español, doctorado sólo en inglés, magíster en cualquiera de
los dos.

## Instale primero las tipografías

**Hágalo antes de abrir los archivos.** La plantilla compone en **Latin
Modern**, que es la fuente de LaTeX y no viene con Office. Si no la instala,
Word la reemplaza por otra sin avisar y el documento se ve distinto en todo.

Los archivos están en la carpeta `fonts/`, junto a estos `.docx`:

| Sistema | Cómo |
|---|---|
| Windows | Seleccione los cuatro `.otf`, clic derecho → **Instalar para todos los usuarios** |
| macOS | Doble clic en cada `.otf` → **Instalar fuente** |
| Linux | Cópielos a `~/.local/share/fonts/` y ejecute `fc-cache -f` |

Después reinicie Word. En la lista de fuentes debe aparecer **Latin Modern
Roman**.

Si por alguna razón no puede instalarlas, el documento igual se abre y se
imprime; sólo cambia la tipografía. En ese caso conviene elegir una sola
sustituta para todo el documento (Cambria es la más cercana) en vez de dejar
que Word decida.

## Al abrirlo por primera vez en Word

Estos archivos se generan y se revisan en Linux, con LibreOffice. Word no se
comporta igual en todo, así que la primera vez conviene revisar cinco puntos. Si
alguno falla, avísele a quien mantiene la plantilla en vez de corregirlo a mano
en cada archivo.

1. **Que abra sin avisos.** Si Word dice que el contenido es ilegible o que va a
   reparar el archivo, no siga y repórtelo.
2. **Que los títulos de capítulo salgan en Latin Modern**, no en Calibri Light.
   Si el cuerpo se ve bien y los títulos no, falta instalar la fuente.
3. **Que se actualicen los campos.** Word suele ofrecerlo al abrir (índices,
   número de página, encabezado). Si no lo ofrece, seleccione todo y pulse `F9`.
4. **Que la línea «Tesis presentada en cumplimiento parcial…» de la portada del
   magíster quepa en un solo renglón.**
5. **Que la primera página de cada capítulo** no lleve encabezado ni línea
   horizontal.

## Antes de escribir

1. **Actualice los índices.** El índice de contenidos y las listas de figuras
   y tablas son *campos* de Word, no texto fijo. Selecciónelo todo (`Ctrl+E`)
   y pulse `F9`, o haga clic derecho sobre cada índice y elija «Actualizar
   campos». Hasta entonces muestran un texto de aviso.
2. **Pregrado: elija su carrera.** La portada lista las cinco carreras
   separadas por barras. Borre las que no correspondan y deje sólo la suya;
   elimine también la línea roja de instrucción.
3. **Rellene los campos entre corchetes** — `[Título de la Tesis]`,
   `[Nombre del Autor]`, `[Mes] de [Año]`, etc. Ojo con los de las personas,
   que son tres y van en sitios distintos: `[Nombre]` en las dos páginas,
   `[Sigla]` sólo en la portada, y `[Escuela o Departamento]` +
   `[Universidad]` sólo en la página de aprobación.
4. **Use los estilos, no formato manual.** «Título 1» para capítulos, «Título
   2» y «Título 3» para secciones. El índice se construye a partir de ellos: si
   aplica negrita a mano en vez del estilo, esa entrada no aparecerá.
5. **Borre lo que no use.** El glosario y los anexos son opcionales; si su
   tesis no los lleva, elimine la sección completa. Las **dos** páginas de
   resumen, en cambio, son obligatorias: toda tesis lleva el resumen en su
   propio idioma y su traducción.
6. **No cambie el orden de los dos resúmenes.** Primero va el resumen escrito
   en el idioma de la tesis y después su traducción — en `pregrado.docx` y
   `magister.docx` (español) eso es *Resumen* y luego *Abstract*; en
   `doctorado.docx` (inglés) es *Abstract* y luego *Resumen*. Ya vienen en el
   orden correcto.

## El documento es a una cara

La plantilla es a una cara (`oneside`), igual que la versión LaTeX. En la
práctica:

- Los márgenes no se alternan. Los 30 mm de la izquierda son el margen de
  encuadernación y van en ese lado en todas las páginas, y los 25 mm de la
  derecha igual.
- No se insertan hojas en blanco. Cada capítulo empieza en la página siguiente,
  sea par o impar. Si aparece una página en blanco, viene de algún salto de
  página que haya agregado usted.

Imprima a una sola cara. Si necesita imprimir por ambas caras, consúltelo antes
con su profesor guía: los márgenes no están pensados para eso y el lomo quedaría
descompensado en las páginas pares.

## Lo que sí se replica

- Geometría A4 con los mismos márgenes del `.cls`: **30 mm a la izquierda**
  (encuadernación), 25 mm a la derecha, 0,9 in arriba y abajo, iguales en todas
  las páginas. La portada y la página de aprobación usan sus propios márgenes de
  1,1 in, igual que en LaTeX.
- **Tipografía Latin Modern**, la misma de la versión LaTeX (ver arriba).
- Portada y página de aprobación con la misma composición y los mismos textos.
  La página de aprobación repite la portada sin el escudo y sin título propio,
  encabeza la lista con **«Aprobada por:»** y nombra a quienes aprueban la
  tesis: primero el profesor guía o director, después la comisión, todos en
  bloques idénticos.
- En la portada cada persona ocupa **una línea**, con la sigla de su
  institución: `[Nombre] — [Sigla]`. En la página de aprobación cada persona
  ocupa un **bloque centrado** con su nombre, su institución escrita entera en
  las líneas siguientes y —sólo el director— el rótulo de su rol.
- **La página de aprobación no lleva líneas para firmar.** Las firmas se
  recogen en el formulario institucional aparte, no en esta hoja.
- Preliminares en el mismo orden: dedicatoria, agradecimientos, glosario,
  resumen en el idioma del documento, resumen en el otro idioma, índices.
  **El orden de las dos páginas de resumen depende del idioma del documento**
  y ya viene resuelto en cada archivo: `pregrado.docx` y `magister.docx` están
  en español y llevan **Resumen primero y Abstract después**; `doctorado.docx`
  está en inglés y lleva **Abstract primero y Resumen después**. Si reordena
  esas dos páginas a mano, queda mal: primero va siempre el resumen escrito en
  el idioma de la tesis.
- Encabezado con el título del capítulo mediante campo `STYLEREF` (equivalente
  a `\leftmark`), precedido de «Capítulo» o «Apéndice» según corresponda, y pie
  con número de página centrado.
- La primera página de cada capítulo va sin encabezado y sin regla, igual que en
  LaTeX. Para eso cada capítulo es una sección de Word con «Primera página
  diferente» activado. Si agrega capítulos, vea la nota de más abajo.
- Numeración romana en preliminares y arábiga en el cuerpo, justificación y
  sangría de primera línea de 0,635 cm (los 1,5 em del `.cls`).
- Interlineado exacto de 17,93 pt, en lugar de la opción «1,5 líneas» de Word.
  No dan el mismo resultado: el `\onehalfspacing` de LaTeX a 12 pt equivale a un
  factor de 1,241 y no de 1,5, con lo que la opción de Word abre unos 3 pt de
  más por línea. El valor está medido sobre el PDF de LaTeX.
- Tamaños de título equivalentes a los del `.cls`: capítulo 20,5 pt, sección
  14,5 pt, subsección 12 pt. Cada uno lleva su propio interlineado (31, 22,3 y
  18 pt), porque con interlineado exacto se recorta cualquier texto más alto que
  el renglón.

- Dos anexos de ejemplo, numerados con letras (A, B).

Todos los valores, con su origen en el `.cls` y su equivalente en los menús de
Word, están tabulados en `ESPECIFICACION_WORD.md`.

## Diferencias respecto de la versión LaTeX

Son inevitables; el `.docx` es una réplica funcional, no una copia exacta.

- **Composición.** Word no tiene el algoritmo de párrafo de TeX ni
  `microtype`. Los cortes de línea, la separación silábica y el color de página
  serán distintos aunque los márgenes coincidan al milímetro.

- **Espaciado vertical de portada y aprobación.** LaTeX usa `\vfill` y espacio
  elástico: la fecha queda pegada al borde inferior y los bloques se reparten
  solos. Word no tiene equivalente, así que esas separaciones son valores
  fijos, calculados para que quepan. Si alarga mucho el título o agrega
  integrantes a la comisión, revise que la fecha no se vaya a la página
  siguiente.

  La página de aprobación admite al director más tres integrantes. Con cuatro o
  más se desborda sin dar ningún aviso, y la fecha pasa a una hoja nueva. Si su
  comisión es mayor, seleccione los párrafos de los nombres y baje **Párrafo →
  Espaciado → Anterior** de 30 a unos 18 pt. En LaTeX no hace falta, porque ahí
  ese espacio se comprime solo.

- **Numeración de capítulos y secciones.** Va escrita literalmente (`1`, `1.1`,
  `1.1.1`, `A.1`). Si inserta o reordena capítulos debe renumerarlos, o
  convertirlos a una lista multinivel de Word.

- **Para agregar un capítulo hace falta un salto de sección, no uno de página.**
  Cada capítulo es una sección propia, y así su primera página queda sin
  encabezado ni regla. Al crear uno nuevo use **Disposición → Saltos → Página
  siguiente** y luego, en **Configurar página → Diseño**, marque **Primera
  página diferente**. Con un salto de página normal, encima del título nuevo
  aparece el encabezado del capítulo anterior.

  Revise además dos cosas en la sección nueva: que el número de página esté en
  **«Continuar desde la sección anterior»** (Word hereda «Iniciar en 1» y
  reiniciaría el conteo), y que el encabezado diga «Capítulo» o «Apéndice» según
  donde esté — esa palabra es texto literal, no se actualiza sola.

- **Bibliografía.** No hay BibTeX. Las referencias son una lista con formato
  IEEE que se mantiene a mano, o puede usar el gestor de referencias de Word.

- **Ecuaciones.** Escríbalas con el editor de ecuaciones de Word; no hay
  equivalente de `amsmath`.

- **Glosario.** En LaTeX es una lista con sangría francesa; aquí es una tabla
  sin bordes de dos columnas, que se ve igual y se edita más fácil. En ninguna
  de las dos versiones se ordena solo: mantenga las siglas alfabéticas usted.
