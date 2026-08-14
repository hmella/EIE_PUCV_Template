# Especificación Word ↔ LaTeX — plantilla de tesis PUCV EIE

Valores necesarios para reproducir a mano, en los menús de Word, el formato que
produce `pucvthesis.cls`. Cada fila indica de dónde sale el valor en la clase,
para poder revisar un `.docx` además de construirlo.

`tools/build_docx.py` aplica estos mismos valores. Si alguna vez no coinciden,
vale lo que diga el script, que es lo que genera los `.docx`.

## De dónde salen los valores

Hay dos orígenes:

- **Derivados** de `pucvthesis.cls` y de `size12.clo`: tamaños de fuente,
  márgenes nominales y cadenas de texto. Son exactos.
- **Medidos** sobre `main.pdf` con `pdftotext -bbox-layout` y ajustados hasta
  que coincidan. Se usan donde Word y TeX no miden la misma magnitud, cosa
  bastante habitual: LaTeX reparte espacio elástico entre cajas y deja que los
  descendentes entren en el margen, mientras que Word suma el espacio en los
  bordes del párrafo y exige que la caja de línea entera quepa.

Comprobación del estado actual, con `magister.docx` convertido a PDF y comparado
con `main.pdf`: desviación máxima de 0,04 pt (0,013 mm).

> Aviso que vale para todo el documento: en Word, igual que en LaTeX, los
> desbordes de portada no dan ningún error. La página termina antes y la fecha
> pasa a una hoja nueva. Sólo se detecta mirando el resultado.

---

## 1. Configurar página

Word: **Disposición → Configurar página**.

### Cuerpo del documento (preliminares y capítulos)

| Campo de Word | Valor | Origen |
|---|---|---|
| Tamaño del papel | A4, 21 × 29,7 cm | `a4paper`, §8 |
| Márgenes simétricos | **desactivado** | la clase es `oneside`, §2 |
| Margen izquierdo | **3,00 cm** | `left=30mm`, §8 — encuadernación |
| Margen derecho | **2,50 cm** | `right=25mm`, §8 |
| Margen superior | **3,317 cm** | derivado, ver abajo |
| Margen inferior | **3,344 cm** | derivado, ver abajo |
| Encabezado desde el borde | **2,366 cm** | medido |
| Pie desde el borde | **1,995 cm** | medido |

**Por qué el margen superior no es 0,9 in.** Es el error más fácil de cometer al
portar esta plantilla. La opción `includeheadfoot` hace que `top=0.9in` se mida
hasta **el borde superior del encabezado**, mientras que el margen superior de
Word se mide hasta **el cuerpo del texto**. No son la misma magnitud:

```
  borde del encabezado = 0.9in                                 = 64,80 pt
  inicio del cuerpo    = 0.9in + headheight 15pt + headsep 5mm = 94,03 pt = 3,317 cm
  fin del cuerpo       = 0.9in + footskip 30pt                 = 94,80 pt = 3,344 cm
```

Mapearlos 1:1 deja el texto **10,3 mm demasiado arriba** en todas las páginas.

Las distancias del encabezado y del pie son distintas entre sí porque Word ancla
el encabezado por su borde superior y el pie por el inferior, mientras `fancyhdr`
sitúa ambos respecto del bloque de texto. Están medidas para que los glifos caigan
donde los pone LaTeX: encabezado a 68,16 pt del borde superior, pie a 72,32 pt
del inferior.

### Portada y página de aprobación (sección propia)

`\newgeometry{margin=1.1in}` fija **los cuatro** lados, no sólo el par
horizontal, y estas páginas no llevan encabezado ni pie.

| Campo de Word | Valor | Origen |
|---|---|---|
| Márgenes izquierdo y derecho | **2,794 cm** | `margin=1.1in`, §15/§16 |
| Margen superior | **2,684 cm** | 1,1 in − 1,10 mm (medido) |
| Margen inferior | **2,580 cm** | 1,1 in + 2,14 mm (medido) |
| Encabezado y pie desde el borde | 1,27 cm | cualquier valor menor que el margen |

Las dos correcciones del eje vertical son la misma discrepancia vista por sus dos
extremos. Arriba, TeX coloca la primera línea por `\topskip` (12 pt) y deja que
los acentos de la línea de universidad sobresalgan 1,67 pt **por encima** del
margen; Word arranca la caja de línea en el margen. Abajo, `\vfill` apoya la
**línea base** de la fecha en el último renglón legal y deja los descendentes
invadir el margen; Word exige que quepa la caja entera y, si no, manda la fecha
a una página nueva sin avisar.

Cuidado con el encabezado: si su distancia al borde **iguala** el margen
superior, un encabezado vacío ocupa igualmente una línea y empuja el cuerpo
hacia abajo. Debe quedar estrictamente por dentro.

---

## 2. Estilos

Word: **Inicio → Estilos → Modificar**. Fuente **Latin Modern Roman** en todos
(ver §6 sobre por qué no un sustituto).

| Estilo | Tamaño | Estilo de fuente | Interlineado | Ant. | Post. | Sangría 1.ª |
|---|---|---|---|---|---|---|
| **Normal** | 12 pt | normal, justificado | **Exacto 17,93 pt** | 0 | **0 pt** | **0,635 cm** |
| **Título 1** (capítulo) | **20,5 pt** | negrita, izquierda | Exacto 31 pt | 56,5 pt | 10,8 pt | 0 |
| **Título 2** (sección) | **14,5 pt** | negrita, izquierda | Exacto 22,3 pt | 19,6 pt | 3,9 pt | 0 |
| **Título 3** (subsección) | 12 pt | negrita, izquierda | Exacto 18 pt | 15,0 pt | 3,9 pt | 0 |
| **Título 4** (subsubsección) | 12 pt | **cursiva**, izquierda | Exacto 18 pt | 13,0 pt | 2,9 pt | 0 |
| **Encabezado** | 11 pt | normal | Exacto 16,9 pt | 0 | 0 | 0 |
| **Pie de página** | 11 pt | normal | Exacto 16,9 pt | 0 | 0 | 0 |

Ningún título lleva color: en Word hay que poner **Automático → Negro
explícito**, porque el tema por defecto los tiñe de azul. La clase no usa color
en ningún encabezado (§10); `PUCVBlue`, `PUCVGold` y `PUCVWine` existen pero
están reservados a figuras y tablas.

### El interlineado va en puntos, no en «1,5 líneas»

Es la equivalencia que más se falla. `\onehalfspacing` **no** es 1,5: el paquete
`setspace` aplica a 12 pt un `\setstretch{1.241}`, porque el `\baselineskip`
base ya es 1,2 veces el cuerpo. El resultado real es

```
  14,5 pt (baselineskip de \normalsize en size12.clo) x 1,241 = 17,99 pt
  medido sobre main.pdf p.19:  193,165 -> 211,092 -> 229,019 = 17,93 pt
```

La opción «1,5 líneas» de Word abre alrededor de **3 pt de más por línea**, que
sobre una página de 40 renglones son 120 pt: cuatro líneas de deriva.

Word guarda el interlineado en veinteavos de punto, así que 17,93 se almacena
como 359 y se representa como 17,95 pt. Esa diferencia de 0,02 pt no se puede
evitar.

### Efectos del interlineado exacto

En Word, «Exacto» fija la altura del renglón en vez de dejarla crecer. Eso tiene
dos consecuencias:

1. **Cada nivel de título necesita el suyo.** Los estilos heredan de Normal, y
   un Título 1 de 20,5 pt dentro de una caja de 17,93 pt sale recortado. Los
   valores de la tabla (31 / 22,3 / 18 pt) son el `\baselineskip` propio de cada
   tamaño en `size12.clo` multiplicado por el mismo 1,241.
2. **El escudo se recorta.** Una imagen dentro de un párrafo con interlineado
   exacto se corta a la altura del renglón, y el escudo queda reducido a una
   franja de unos 6 mm. El párrafo del logo debe llevar interlineado
   **Sencillo**, que sí crece hasta la imagen.

### Sangría y espacio entre párrafos

| LaTeX | Valor | Word |
|---|---|---|
| `\parindent 1.5em` | 1,5 × 12 pt = 18 pt | Sangría especial → Primera línea **0,635 cm** |
| `\parskip 0pt` | 0 | Espacio posterior **0 pt** |

Conviene revisar `\parskip 0pt`: Word añade 8 o 10 pt entre párrafos por
omisión, y con ese espacio el resultado ya no se parece al original aunque todo
lo demás coincida.

---

## 3. Espaciado de los títulos

Los valores «Anterior» y «Posterior» de la tabla de estilos **no** son los de
`\titlespacing*` de la §10 copiados tal cual, y no pueden serlo: en LaTeX son
pegamento entre cajas, con el `\baselineskip` del propio título participando; en
Word son espacio añadido en los bordes del párrafo, y el glifo cae donde lo deje
el interlineado exacto.

Cada par es el valor de `\titlespacing` más una corrección medida diferenciando
las distancias de glifo a glifo entre ambos PDF:

| Distancia (borde superior de glifo a glifo) | LaTeX | `\titlespacing` | Corrección | Word |
|---|---|---|---|---|
| Inicio del cuerpo → capítulo | 58,09 pt | 30 | +26,50 | **56,5** |
| Capítulo → primera línea | 41,04 pt | 20 | −9,21 | **10,8** |
| Cuerpo → sección | 38,09 pt | 16 | +3,59 | **19,6** |
| Sección → cuerpo | 25,64 pt | 9 | −5,11 | **3,9** |
| Cuerpo → subsección | 32,91 pt | 13 | +1,98 | **15,0** |
| Subsección → cuerpo | 21,96 pt | 7 | −3,06 | **3,9** |

Las referencias se tomaron de `main.pdf` **p. 22**, que no tiene flotantes. La
p. 21 lleva una figura, y su pegamento estirado se lee como 17 pt de separación
de sección que en realidad no existe: medir ahí da valores falsos.

La subsubsección no aparece en el cuerpo de ejemplo, así que no tiene medición
propia; toma la corrección de la subsección, con la que comparte tamaño e
interlineado.

---

## 4. Tamaños de fuente

`size12.clo` define los comandos de tamaño para un documento de 12 pt. `\Large` y
`\LARGE` se diferencian en 3,5 pt y es fácil confundirlos: una versión anterior
de `build_docx.py` tenía anotado `\LARGE = 17.28pt`, que en realidad es
`\Large`, y los títulos de capítulo salieron 3,74 pt más pequeños de lo debido.

| Comando | Puntos | Word (medios puntos) | Dónde se usa |
|---|---|---|---|
| `\small` | 10,95 | **11** | encabezado, pie, bloque de grado y de aprobación |
| `\normalsize` | 12 | 12 | cuerpo, subsección, fecha de portada |
| `\large` | 14,4 | **14,5** | sección, universidad, autor |
| `\Large` | 17,28 | **17,5** | título de la tesis |
| `\LARGE` | 20,74 | **20,5** | título de capítulo |
| `\huge` | 24,88 | — | no se usa |

Word almacena el cuerpo en **medios puntos**, así que 20,74 y 10,95 no son
representables; la columna central da el valor legal más cercano. El error
máximo es de 0,26 pt, en `\LARGE`.

Comprobación independiente de que `\LARGE` son 20,74 pt y no 17,28: la altura de
glifo medida sobre el PDF da 18,55 pt para `\LARGE` y 22,26 pt para `\huge`, y
18,55/20,74 = 22,26/24,88 = 0,894 — la misma razón. Con 17,28 no cuadra.

---

## 5. Portada y página de aprobación

Ambas centradas, sin color y sin reglas. La página de aprobación es la portada
**sin el escudo**: mismo orden, mismas cadenas, mismos márgenes. No lleva título
propio («Página de Aprobación») ni regla superior, y el profesor guía o director
va **primero**, en un bloque idéntico al de los examinadores. Tampoco lleva
líneas de firma: ver «El bloque de cada persona» más abajo.

### Portada (§15)

| Elemento | Tamaño | Estilo | Espacio posterior |
|---|---|---|---|
| Universidad | 14,5 pt (`\large`) | — | 2 pt |
| Escuela | 12 pt | — | 2 pt |
| Ciudad, país | 12 pt | — | 18 pt |
| Escudo PUCV | ancho **6,165 cm** | interlineado Sencillo | 14 pt |
| Título de la tesis | 17,5 pt (`\Large`) | negrita | 18 pt |
| Autor | 14,5 pt (`\large`) | — | 18 pt |
| Preámbulo del grado | 11 pt (`\small`) | — | 4 pt |
| Nombre del grado / carrera | 11 pt (`\small`) | negrita | 16 pt |
| Profesor guía o director | 11 pt (`\small`) | rótulo en negrita | — |
| Comisión evaluadora | 11 pt (`\small`) | rótulo negrita; «Nombre — Sigla» | 2 pt |
| *(hueco que sustituye a `\vfill`)* | — | — | ver abajo |
| Fecha | 12 pt (`\normalsize`) | — | — |

El escudo mide `0.4\textwidth` sobre la caja de 154,12 mm de la portada =
**61,65 mm**. Es el archivo
`logos_pucv/Escudo_PUCV-2016__Perfil Redes TW_FB.png`.

### El preámbulo del magíster en español necesita −0,1 pt de espaciado

Sólo esa cadena, y en las dos páginas (portada y aprobación):

> «Tesis presentada en cumplimiento parcial de los requisitos para optar al
> grado académico de»

La §7 del `.cls` la declara **de una sola línea a propósito** y anota que ocupa
437,3 pt en una medida de 436,5 pt: entra al ras porque TeX comprime el espacio
interpalabra hasta el límite. Word no tiene esa elasticidad, y encima `\small`
(10,95 pt) no es representable en medios puntos, así que a 11 pt la línea se va
a unos 445,3 pt y el «de» final **cae a un segundo renglón que el PDF de LaTeX
no tiene**.

La corrección es **Fuente → Avanzado → Espaciado entre caracteres: Comprimido,
0,1 pt** sobre ese párrafo. Con sus 91 caracteres recupera unos 9,1 pt y la
línea queda en 436,6 pt, frente a los 437,3 pt del original. Se ajusta el
espaciado y no la escala de los glifos, que es el mismo intercambio que hace
TeX.

No lo aplique a nada más: el preámbulo de pregrado y el de doctorado son mucho
más cortos y entran de sobra, y comprimirlos sería una desviación gratuita.

Vale aquí la misma advertencia que trae el `.cls`: esta línea no tiene holgura.
Una palabra más, u otro tipo o margen en la portada, y vuelve a partirse por
donde decida el programa.

**El hueco antes de la fecha depende del grado.** Word no tiene `\vfill`, así que
es un valor fijo, y cada grado arrastra distinta altura por encima: pregrado
lleva las cinco carreras más la nota en rojo, magíster tiene preámbulo y nombre
de grado que envuelven a dos líneas cada uno.

| Grado | Espacio posterior del párrafo vacío |
|---|---|
| Pregrado | 186,8 pt |
| Magíster | 129,6 pt |
| Doctorado | 146,5 pt |

Con estos valores la fecha cae en los 751,33 pt del original en los tres casos.
**Si alarga el título a una línea más, la fecha se mueve** — y si se pasa, salta
a una página propia sin ningún aviso. Es inherente a un `.docx` estático.

### Página de aprobación (§16)

Calibrada igual que los títulos: se mide la separación de glifo a glifo sobre
`main.pdf` p. 2, se resta lo que ya aportan las cajas de línea y el resto se
pone como espacio de párrafo.

| Unión | LaTeX | Cajas | Espacio a poner |
|---|---|---|---|
| universidad → escuela | 22,19 | 21,72 | **0,5** (posterior) |
| escuela → ciudad | 19,92 | 18,00 | **1,9** (posterior) |
| ciudad → título | 60,45 | 19,10 | **41,4** (posterior) |
| título → autor | 46,26 | 26,79 | **19,5** (posterior) |
| autor → preámbulo | 48,44 | 21,94 | **26,5** (posterior) |
| preámbulo → grado | 16,71 | 16,83 | **0** |
| grado → «Aprobada por:» | 48,00 | 16,90 | **31,1** (anterior) |
| «Aprobada por:» → 1.er nombre | 42,28 | 13,60 | **28,7** (anterior) |
| nombre → afiliación | 13,55 | 13,60 | **0** |
| afiliación → afiliación / rol | 13,55 | 13,60 | **0** |
| última línea → nombre siguiente | 43,59 | 13,60 | **30,0** (anterior) |
| última línea → fecha | 93,51 | 16,90 | **62,0** (anterior, ajustado) |

> **Ponga el espacio en un solo lado de cada unión.** Word **suma** el espacio
> posterior de un párrafo con el anterior del siguiente; LibreOffice toma el
> **mayor** de los dos. Si rellena ambos, la separación mide bien en uno y sale
> más ancha en el otro. Con un lado en cero los dos coinciden.

Los 93,51 pt hasta la fecha **no son un valor puesto**: son lo que sobra
después del `\vfill`. Word no tiene `\vfill`, así que los 62,0 están ajustados
a mano para que la fecha caiga al pie de la página 2 y no más allá.

### El bloque de cada persona

No hay línea de firma, y eso es lo que define esta página. Antes se dejaba
~1,3 cm en blanco sobre una raya por persona; las firmas se recogen en el
formulario institucional aparte, así que la raya nombraba un acto que no
ocurre en esta hoja y se llevaba el espacio vertical más caro de ella. Lo que
la reemplazó es información: la **afiliación completa** de cada persona, en sus
propias líneas bajo el nombre — el dato que la portada sólo puede abreviar.

| Parte del bloque | Valor |
|---|---|
| Nombre | 11 pt, interlineado 13,6 pt, sin espacio posterior |
| Afiliación | 11 pt, un párrafo por línea, sin espacio a ningún lado |
| Rol | 11 pt cursiva, **sólo el director**; los integrantes no llevan |

El interlineado dentro del bloque es **13,6 pt, no los 16,9 del resto**. Es el
`\small` sin `\onehalfspacing`, que es lo que hace `\pucv@blockspacing`
(`\singlespacing`) en §14b: con el interlineado del cuerpo, nombre, escuela y
universidad se leían como tres líneas sin relación entre sí. Comprimido, el
bloque se lee como una unidad y los 30 pt entre bloques se leen como el
límite entre personas.

La página abre esa lista con **«Aprobada por:» / «Approved by:»** (§7,
`\pucv@str@approvedby`), en negrita y centrado. Va sobre el **primer** bloque,
no entre el director y la comisión: el director también aprueba, y por eso
aparece en la misma lista. Es el único rótulo de la página — distinto del
desaparecido `\pucv@str@sigpageheader`, que titulaba la *hoja* («Página de
Aprobación») y la hacía leerse como un formulario administrativo. Éste rotula
una lista.

La página cierra con la fecha **sola**, sin «Valparaíso, Chile» delante: la
ciudad ya aparece tres líneas más arriba, en el bloque de cabecera de esa misma
página.

#### Capacidad: director + 3 integrantes

Estos valores reproducen la página de referencia, pero **son los que LaTeX
rinde ya estirados**. `\pucv@sigskip` es pegamento (`0.55cm plus 0.25fil minus
0.2cm`): con pocos integrantes se estira, con muchos se comprime. Word no
tiene nada equivalente y los 30 pt quedan fijos.

Medido con margen inferior de 24,5 mm: **cabe el director más 3 integrantes; a
partir de 4 se desborda.** Es la misma capacidad que antes de quitar las
rayas — los bloques crecieron de 2 líneas a 3 o 4, y las dos cosas se
compensan.

LaTeX aguanta bastante más: director + 5 en una columna, y desde 6 pasa solo a
dos columnas (§14b), algo que aquí no está implementado. Si su comisión tiene
cuatro integrantes o más, seleccione los párrafos de los nombres y baje
**Párrafo → Espaciado → Anterior** de 30 a unos 18 pt. El desborde es
silencioso: la fecha se va sola a una página nueva y nada avisa.

---

## 6. Fuente: Latin Modern Roman, no un sustituto

La clase compone en `lmodern` y nada más — una sola familia en todo el
documento, sin contraste con palo seco.

**No lo reemplace por Cambria ni por Latin Modern «parecida».** Las métricas no
coinciden y todo lo tabulado aquí deja de cuadrar. Los cuatro OTF viajan junto a
los `.docx` en `docx/fonts/` (regular, negrita, cursiva y negrita cursiva) y el
estudiante los instala; un `.docx` referencia las fuentes por nombre, no las
incrusta, así que sin instalarlas Word sustituye en silencio.

Al fijar la fuente en Word hay que **eliminar la referencia al tema**, no sólo
escribir el nombre. Los estilos de título de la plantilla por defecto de
python-docx apuntan a `w:asciiTheme="majorHAnsi"`, y ese atributo **gana** sobre
el `w:ascii` que esté a su lado: se acaba con los títulos en Calibri Light y el
cuerpo correcto. En la interfaz de Word esto se evita eligiendo la fuente en la
lista **por su nombre**, en la zona de «todas las fuentes», no en el par de
fuentes del tema.

La comprobación fiable no es leer el XML sino `pdffonts` sobre el PDF
convertido: si aparece algo que no sea `LMRoman*`, hubo sustitución.

---

## 7. Encabezados, pies y numeración

| Elemento | Valor | Origen |
|---|---|---|
| Encabezado, **todas** las páginas | `Capítulo N  Título`, alineado a la **derecha** | `\fancyhead[R]{\leftmark}` |
| Campo de Word | texto literal `Capítulo ` + `STYLEREF "Título 1"` | `\chaptermark` con `\@chapapp` |
| Regla del encabezado | borde **inferior** de 0,4 pt | `\headrulewidth 0.4pt`, §11 |
| Pie | número de página **centrado**, campo `PAGE` | `\fancyfoot[C]{\thepage}` |
| Regla del pie | ninguna | `\footrulewidth 0pt` |
| **Primera página de cada capítulo** | **sin encabezado y sin regla**, con número | `\thispagestyle{plain}`, §11 |
| Página de dedicatoria | sin encabezado, sin regla y **sin número** | `\thispagestyle{empty}` |
| Preliminares | números **romanos** en minúscula, desde i | `\frontmatter` |
| Cuerpo | números **arábigos**, reiniciando en 1 | `\mainmatter` |
| Portada y aprobación | sin encabezado, sin pie, sin numerar | `\thispagestyle{empty}` |

### Una sección de Word por capítulo

`book` aplica `\thispagestyle{plain}` en la página donde abre un capítulo: se
conserva el número de página, desaparecen el encabezado y su regla. **Word no
tiene estilos por página** — el encabezado pertenece a la sección — así que la
única forma de reproducirlo es dar a cada capítulo **su propia sección** con
«Diseño → Configurar página → Diseño → **Primera página diferente**» activado, y
dejar vacío su encabezado de primera página.

Con un simple salto de página, el encabezado del capítulo *anterior* (y su regla)
aparece encima del título del capítulo nuevo, que es exactamente lo que no hace
LaTeX.

Dos consecuencias prácticas:

- Al crear una sección nueva, Word **hereda la numeración de la anterior,
  incluido el «Iniciar en 1»**. Hay que ponerla en «Continuar desde la sección
  anterior», o cada capítulo reinicia el conteo en 1.
- El pie de la primera página **sí lleva número**: `plain` conserva
  `\fancyfoot[C]{\thepage}`. Sólo la dedicatoria, que es `empty`, va sin él.

### El prefijo «Capítulo» / «Apéndice»

`\chaptermark` compone `\@chapapp\ \thechapter\quad <título>`, y `\@chapapp` vale
`\chaptername` en el cuerpo y `\appendixname` después de `\appendix`: el
encabezado pasa de «Capítulo 2 …» a «Apéndice A …» **por sí solo**.

Word no tiene ese mecanismo. `STYLEREF "Título 1"` sólo devuelve el texto del
título (`2  Marco Teórico`), así que la palabra va como **texto literal delante
del campo**, y por eso hay que escribir «Apéndice» a mano en las secciones de
anexo. Preliminares y bibliografía van **sin prefijo**: en LaTeX
`\tableofcontents` y `thebibliography` fijan la marca con `\@mkboth` sin
anteponer nada.

**Los campos con `w:dirty` se recalculan al abrir el documento, y al hacerlo
descartan el texto cacheado junto con su formato.** Por eso el tamaño del
encabezado y del pie tiene que venir del **estilo del párrafo** (Encabezado y Pie
de página, 11 pt en la tabla de §2) y no de un formato aplicado sobre el campo:
eso último es un no-op silencioso, y deja ambos al tamaño del cuerpo.

---

## 8. Que no se pierda el formato en Word / Office 365

Las comprobaciones de este documento se hacen con LibreOffice, que es menos
estricto que Word en cinco puntos. En todos ellos el archivo se ve bien en Linux
y falla al abrirlo en Windows. `build_docx.py` ya los tiene resueltos; la lista
sirve para no deshacerlos por descuido.

### 1. Orden de los elementos en `settings.xml`

`CT_Settings` es una secuencia: sus hijos van en un orden fijo. Word valida el
esquema y puede dar el documento por dañado; LibreOffice no lo comprueba. La
versión anterior dejaba `mirrorMargins` y `evenAndOddHeaders` al final del
archivo, cuando les corresponden las posiciones 15 y 48, antes de `compat`,
`rsids` y `listSeparator`. Al añadir un elemento hay que insertarlo en su
posición, no al final.

### 2. Fuente por omisión en `docDefaults` y en el tema

No basta con fijar la fuente en Normal y en los estilos Título N. La plantilla
base deja `w:docDefaults` apuntando al tema (`w:asciiTheme="minorHAnsi"`), y el
tema declara Calibri y Cambria. En Word, cualquier estilo o texto sin fuente
explícita toma esa; en LibreOffice se ve correcto igual.

Hay que corregir los dos sitios: `docDefaults` con las cuatro ranuras de fuente
y sin atributos de tema, y el tema apuntado también a Latin Modern Roman. Si se
corrige sólo uno, queda una vía por la que la fuente vuelve a Calibri.

### 3. Kerning

LibreOffice aplica kerning de pares por omisión; Word no aplica ninguno si falta
`w:kern`. Sin él, Word compone cada línea un poco más ancha que lo medido aquí,
lo suficiente para que el preámbulo del magíster de la §5 vuelva a partirse en
dos. Se fija `w:kern` a 1 pt en `docDefaults` para que aplique kerning a
cualquier tamaño.

### 4. Espacio entre párrafos

Word **suma** el espacio posterior de un párrafo con el anterior del siguiente;
LibreOffice usa el **mayor** de los dos. Por eso todas las separaciones de esta
especificación llevan valor en un solo lado. También está indicado en la §5.

### 5. Idioma y partición de palabras

La plantilla base marca todo el documento como `en-US`. En un texto en español
eso desactiva la partición silábica y marca todas las palabras como mal
escritas. Se fija `es-CL` (o `en-US` en doctorado) en `docDefaults` y en
`themeFontLang`, y el resumen en el otro idioma lleva su propio `w:lang` en los
runs, igual que el `otherlanguage` de babel.

**El idioma también fija el orden de las dos páginas de resumen**, igual que en
LaTeX: primero el resumen escrito en el idioma del documento y después su
traducción. En `pregrado.docx` y `magister.docx` (español) es *Resumen* y luego
*Abstract*; en `doctorado.docx` (inglés) es *Abstract* y luego *Resumen*. En
`build_docx.py` eso es `front_section()` emitiendo `str["abstract"]` antes que
`str["abstract_other"]`, que es el par `pucvabstract` + `pucvabstracten` /
`pucvresumen` de §17. Intercambiar esas dos llamadas es un defecto, no una
opción de estilo.

También se activa `autoHyphenation`. TeX parte palabras y Word no lo hace por
omisión; sin esa opción el texto justificado en español queda con espacios
bastante más abiertos que en el original.

### Cómo comprobarlo en Windows

Estos cinco puntos no se pueden verificar en este repositorio, porque aquí no
hay Word. Al abrir los archivos por primera vez en Office 365, revise en este
orden:

1. Que el archivo abra sin aviso de contenido ilegible (si aparece, es el
   punto 1).
2. Que las fuentes Latin Modern estén instaladas y que los títulos salgan en
   Latin Modern y no en Calibri Light (punto 2).
3. Que el preámbulo del magíster siga en una sola línea (punto 3).
4. Que la primera página de cada capítulo siga sin encabezado ni regla.
5. Que la fecha siga al pie de la portada y de la página de aprobación.
6. Que ninguna página tenga el margen ancho a la derecha. Los 3 cm van a la
   izquierda en todas. Si alternan, Word está aplicando `mirrorMargins` desde
   algún sitio y la clase ya no lo pide.

## 9. Lo que no se puede reproducir

Documentado también en `LEEME.md`, para el estudiante.

- **Composición de párrafo.** Word no tiene el algoritmo de TeX ni `microtype`.
  Los cortes de línea y la partición silábica difieren aunque los márgenes
  coincidan al micrómetro. Es la diferencia visible que queda, y no tiene arreglo.
- **`\vfill`.** Sustituido por huecos fijos por grado (§5). Cualquier cambio de
  contenido en la portada los invalida.
- ~~**`\cleardoublepage` y márgenes espejo.**~~ **Ya no aplica.** Mientras la
  clase fue `twoside`, el `.docx` heredaba un defecto conocido: la numeración
  reinicia en el cuerpo y LibreOffice alineaba los márgenes simétricos con el
  **número impreso** en vez de con la hoja física, así que la alternancia era
  correcta en las preliminares y se invertía a partir del reinicio. Con
  `oneside` no hay nada que alternar y el problema desaparece por completo: se
  quitaron `w:mirrorMargins` y `w:evenAndOddHeaders`, y los saltos de sección
  pasaron de «página impar» a «página siguiente». Verificado página por página
  en los tres archivos: cero páginas con el margen invertido.
- **Numeración automática de capítulos y secciones.** Son texto literal.
- **Bibliografía.** No hay BibTeX; las referencias se escriben a mano.
- **Ecuaciones.** Requieren el editor de ecuaciones de Word.

---

## 10. Cómo verificar

Compilar no demuestra nada: casi todo lo de aquí decide **dónde** cae algo, y una
posición equivocada se maqueta igual de limpiamente.

```bash
python3 tools/build_docx.py
soffice --headless --convert-to pdf --outdir /tmp/out docx/*.docx

pdffonts /tmp/out/magister.pdf        # sólo LMRoman*, o hubo sustitución
pdftotext -f 1 -l 1 /tmp/out/magister.pdf - | grep -cF "[Mes] de [Año]"
```

Hay que usar `grep -F`: `[Mes]` leído como expresión regular es una clase de
caracteres que casa con `M`, `e` o `s`, y sin `-F` **todas** las páginas parecen
desbordadas, incluidas las que están bien.

Para el ritmo vertical, `pdftotext -bbox-layout` y diferencias entre los `yMin`
consecutivos: 17,95 pt entre líneas de cuerpo, y las distancias de la tabla de §3
entre los títulos y su texto.

**Magíster es el caso a revisar** en ambos formatos: su preámbulo en español y su
nombre de grado envuelven a dos líneas cada uno, así que se queda sin espacio
vertical una línea antes que los otros dos.
