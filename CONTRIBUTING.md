# Cómo contribuir

Notas para quien **mantiene** la plantilla. Si sólo vas a escribir tu tesis con
ella, lo que necesitas está en [`README.md`](README.md) y en
[`docs/tutorial.pdf`](docs/tutorial.pdf); no hace falta que leas esto.

## Antes de tocar nada

Dos restricciones importantes.

**La carpeta es autocontenida.** No lee ningún archivo de fuera, para que se
pueda comprimir y subir a Overleaf tal cual. No uses rutas con `../` en ningún
`\input`, `\includegraphics` ni `\bibliography`.

**Que compile no basta.** Buena parte de la lógica de `pucvthesis.cls` decide
qué texto se imprime o dónde queda colocado, y si toma la rama equivocada
compila igual, sin errores. Hay que revisar el PDF:

```bash
latexmk -pdf main
pdftotext -f 1 -l 1 main.pdf - | head -20
```

## Los desbordes de página no dan error

Cuando la portada o la página de aprobación se pasan de largo, no aparece ningún
aviso: la línea de la fecha pasa a una página nueva y el log no registra ningún
`Overfull \vbox`. Hay que comprobarlo a mano:

```bash
pdftotext -f 1 -l 1 main.pdf - | grep -c "Marzo de 2026"   # portada:    1 = cabe
pdftotext -f 2 -l 2 main.pdf - | grep -c "Marzo de 2026"   # aprobación: 1 = cabe
```

Al cambiar algo de esas dos páginas conviene probar con distinto número de
examinadores (de 0 a unos 10) y con títulos de distinto largo. Las dos se
maquetan según cuántas líneas haya, y las dos fallan sin avisar. El caso de 0
examinadores merece una prueba aparte: con la comisión vacía se salta el bloque
entero, y ese es el camino donde suelen aparecer los condicionales mal escritos.

## Cuidados al medir con `pdftotext`

Tres detalles que han dado medidas equivocadas en este proyecto:

- Los saltos de página salen como **avance de página** (`^L`) en su propia
  línea, así que `grep -v '^$' | tail -1` devuelve el avance y no la última
  línea visible. Quítalo antes con `tr -d '\f'`.
- Por lo mismo, los títulos de capítulo **no** coinciden con `grep -x 'Glosario'`.
- Los marcadores de los `.docx` van **entre corchetes**, y `[Mes]` leído como
  expresión regular es una clase de caracteres. Usa `grep -F`; sin él todas las
  páginas parecen desbordadas, incluidas las que están bien.

## Si cambias la clase, cambia también los `.docx`

`tools/build_docx.py` reproduce a mano lo que hace `pucvthesis.cls`. Todo lo que
lo refleja está marcado con la sección de la clase de la que viene, así que un
cambio allá se puede rastrear hasta la línea de acá que debe seguirlo. Los pares
que importan: geometría (§8), tipografía y tamaños de encabezado (§9–10), ancho
de la regla (§11), cada cadena visible (§7), portada (§15) y página de
aprobación (§16).

```bash
python3 tools/build_docx.py     # desde la raíz del repositorio
soffice --headless --convert-to pdf --outdir /tmp/out docx/*.docx
pdffonts /tmp/out/magister.pdf  # sólo LMRoman*, o hubo sustitución
```

**Magíster es el caso a revisar** en ambos formatos: su preámbulo en español y
su nombre de grado envuelven a dos líneas cada uno, así que se queda sin espacio
vertical una línea antes que los otros dos.

`tools/ESPECIFICACION_WORD.md` tiene la tabla completa de equivalencias, con el
origen de cada valor en la clase, y una sección sobre las cinco diferencias
entre Word y LibreOffice que no se pueden verificar en Linux.

## La documentación del estudiante va en tres sitios

Se solapan a propósito: cada uno responde a una forma distinta de estar
atascado. **Los tres se actualizan juntos** cuando cambia la API de la clase;
una función documentada en sólo uno de ellos es un error.

| Dónde | Forma | Responde |
|---|---|---|
| `main.tex` | comentarios alrededor de cada bloque | «¿para qué es esta línea y la toco?» |
| `README.md` | tablas, guía de errores, índice de comandos | «¿cuáles eran los valores válidos?» |
| `docs/tutorial.tex` | 33 páginas con ejemplos resueltos | «¿cómo hago esto?» |

`docs/tutorial.tex` se **compila con la clase que documenta**, así que su propia
portada e índices son demostraciones vivas de lo que explica — y también un
detector de humo: si la clase se rompe, el tutorial deja de compilar.

```bash
latexmk -pdf -outdir=docs docs/tutorial     # desde la raiz del repo
```

Ojo con el directorio: se compila **desde la raíz** del repositorio, no desde
`docs/`. Es lo que permite que `\documentclass{pucvthesis}` encuentre la clase
sin escribir un `../`.

No confundas `README.md` (guía de LaTeX, para estudiantes) con
`tools/README_docx.md`, que es el máster de `docx/README.md`. Público distinto,
archivo distinto; edita siempre el máster, nunca la copia — `build_docx.py` la
sobrescribe en cada ejecución.

## Cosas que se quitaron a propósito

Conviene no reponerlas. Se anotan aquí para que no se restauren por error:

| Se quitó | Por qué sigue fuera |
|---|---|
| `\pucv@str@sigpageheader` | La página de aprobación no lleva título propio: repite la composición de la portada. Volver a añadirlo obliga a tocar también la §16 |
| `\pucv@str@chaptername` | Duplicaba `\chaptername` de la §6 y, al ser fijo, imprimía «Capítulo A» en los anexos. El encabezado usa `\@chapapp`, que sigue solo al documento hasta los anexos |
| `emptypage` | Servía para limpiar las hojas en blanco que insertaba `\cleardoublepage`. Con `oneside`/`openany` ya no hay ninguna |
| Redacción doctoral en español | El doctorado es sólo en inglés (§3). Reponerla obliga a relajar esa regla |
