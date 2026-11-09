# Plantilla de Tesis — Escuela de Ingeniería Eléctrica, PUCV

Plantilla LaTeX para memorias de pregrado, tesis de magíster y tesis de
doctorado de la Escuela de Ingeniería Eléctrica de la Pontificia Universidad
Católica de Valparaíso.

Esta carpeta es **autocontenida**: puedes copiarla, comprimirla o subirla a
Overleaf completa y funciona sin depender de nada externo.

---

## Índice

1. [Empezar en cinco minutos](#empezar-en-cinco-minutos)
2. [Qué hay en cada archivo](#qué-hay-en-cada-archivo)
3. [Cómo compilar](#cómo-compilar)
4. [Configurar tu tipo de tesis](#configurar-tu-tipo-de-tesis)
5. [Datos de la portada](#datos-de-la-portada)
6. [Páginas preliminares](#páginas-preliminares)
7. [Escribir el cuerpo](#escribir-el-cuerpo)
8. [Bibliografía](#bibliografía)
9. [Anexos](#anexos)
10. [Problemas frecuentes](#problemas-frecuentes)
11. [Referencia rápida de comandos](#referencia-rápida-de-comandos)

---

## Empezar en cinco minutos

1. Copia esta carpeta completa y renómbrala con el nombre de tu tesis.
2. Abre `main.tex`.
3. En la primera línea de código está el tipo de tesis. La plantilla se entrega
   configurada como **tesis de magíster en español**:
   ```latex
   \documentclass[degree=master, lang=spanish]{pucvthesis}
   ```
   Si tu caso es otro, cámbiala. Por ejemplo, una memoria de pregrado:
   ```latex
   \documentclass[degree=bachelor, career=civil-electrica]{pucvthesis}
   ```
   De esa línea salen el idioma, los roles de supervisión y la redacción de la
   portada. Es el único lugar donde se configura el tipo de tesis.
4. Más abajo, reemplaza tus datos: `\title`, `\author`, `\advisor`,
   `\degreeyear`.
5. Compila con `latexmk -pdf main` y revisa que la portada salga correcta.
6. Empieza a escribir en `chapters/01_introduction.tex`.

### Los corchetes son marcadores

Todo lo que tienes que reemplazar viene escrito entre corchetes:

```latex
\title{[Título de la Tesis]}
\author{[Nombre del Autor]}
```

La regla práctica: **si al compilar ves un corchete en la portada, es un dato
que te falta reemplazar.** Los corchetes son texto común para LaTeX, así que nadie te va a
avisar; la revisión es visual.

El texto de los capítulos es relleno y sale de `\lipsum[...]`. Bórralo a medida
que avances; cuando ya no quede ninguno, puedes sacar `\usepackage{lipsum}` de
`main.tex`.

**¿Quieres una guía más larga y con ejemplos?** Está en
[`docs/tutorial.pdf`](docs/tutorial.pdf), ya compilada. Si prefieres generarla
tú, hazlo **desde esta carpeta**, no desde `docs/`:

```
latexmk -pdf -outdir=docs docs/tutorial
```

Produce un PDF que explica paso a paso cada funcionalidad, mostrando el código
y su resultado. Es el complemento de este README: aquí está la referencia, allá
está la explicación.

---

## Qué hay en cada archivo

| Archivo / carpeta | Para qué sirve | ¿Lo tocas? |
|---|---|---|
| `main.tex` | Archivo principal. Configuración, datos de portada y orden de los capítulos. | **Sí** |
| `chapters/` | Un archivo `.tex` por capítulo y por anexo. | **Sí** |
| `figures/` | Tus imágenes. Trae una de ejemplo que puedes borrar. | **Sí** |
| `references.bib` | Tus referencias bibliográficas. | **Sí** |
| `README.md` | Este archivo. | No |
| `pucvthesis.cls` | La clase: portada, márgenes, encabezados, idioma. | **No** |
| `logos_pucv/` | Escudos institucionales. | No |
| `docs/` | La guía extendida (`tutorial.tex` y su PDF). Se compila aparte. | No |
| `CONTRIBUTING.md` | Sólo para quien mantiene la plantilla. | No |
| `LICENSE` | MIT para el código. Quedan fuera los escudos (marca de la PUCV). | No |
| `.gitignore` | Deja fuera los auxiliares de LaTeX si versionas con git. | No |

**Hay un solo archivo principal para los tres grados.** No busques una versión
distinta para pregrado, magíster o doctorado: `main.tex` sirve para los tres, y
la diferencia la hacen las opciones de `\documentclass` que se explican en
[Configurar tu tipo de tesis](#configurar-tu-tipo-de-tesis).

Lo que sí cambia según tu grado son unas pocas líneas dentro de `main.tex`, y
están marcadas con comentarios donde corresponde:

| | Pregrado | Magíster | Doctorado |
|---|---|---|---|
| Opciones | `degree=bachelor` + `career=` | `degree=master` | `degree=phd` |
| Idioma | español (obligatorio) | español o inglés | inglés (obligatorio) |
| Autores | 1 ó 2 (`\secondauthor`, opcional) | 1 | 1 |
| Supervisión | `\correferente` (opcional, repetible) | `\addcodirector` + `\addexaminator` | `\addcodirector` + `\addexaminator` |
| Página de aprobación | no lleva | sí | sí |
| Resúmenes | `pucvabstract` + `pucvabstracten` | `pucvabstract` + `pucvabstracten` | `pucvabstract` + **`pucvresumen`** |
| Orden de los resúmenes | Resumen, luego Abstract | Resumen, luego Abstract (o al revés si `lang=english`) | **Abstract, luego Resumen** |

> **No edites `pucvthesis.cls`.** Todo lo que un estudiante necesita cambiar
> se controla desde `main.tex`. Si crees que necesitas modificar la clase,
> probablemente hay una opción que hace lo que buscas — revisa este README o
> pregunta antes de tocarla, porque de ahí sale el formato institucional.

Los archivos `main.aux`, `main.log`, `main.toc` y similares son basura temporal
que genera LaTeX. Se regeneran solos y no se entregan.

---

## Cómo compilar

### Opción recomendada

```
latexmk -pdf main
```

`latexmk` decide solo cuántas pasadas hacen falta y cuándo llamar a BibTeX.

Nombra siempre el archivo. La carpeta trae dos documentos compilables —tu tesis
y la guía de `docs/`— y un `latexmk -pdf` a secas intentaría construir los dos.

### Secuencia manual

Si tu editor no tiene `latexmk`:

```
pdflatex main
bibtex   main
pdflatex main
pdflatex main
```

**Sí, `pdflatex` va tres veces, y no es un error.** LaTeX escribe los números de
página y de figura en un archivo auxiliar durante una pasada y recién los usa en
la siguiente. Con una sola pasada verías `??` en lugar de los números.

### Limpiar archivos temporales

```
latexmk -C
```

### Overleaf

Sube la carpeta comprimida, marca `main.tex` como documento principal
(**Menu → Main document**) y elige **pdfLaTeX** como compilador. Overleaf hace
las pasadas solo.

---

## Configurar tu tipo de tesis

Todo se decide en una línea de `main.tex`:

```latex
\documentclass[degree=master, lang=spanish]{pucvthesis}
```

Ésa es exactamente la línea que trae la plantilla: el ejemplo que se entrega es
una **tesis de magíster en español**, y por eso los capítulos y apéndices de
muestra están en español. Si cambias `lang=`, cambian con él los títulos
automáticos ("Figura" / "Figure", "Índice" / "Contents"), la silabación y el
orden de los dos resúmenes — pero **no** el texto que escribas tú. Cambiar el
idioma y dejar la prosa como está produce un documento que dice "La Figura 2.1"
encima de un rótulo que dice "Figure 2.1".

### `degree` — qué estás escribiendo

| Valor | Documento | Aparece en la portada |
|---|---|---|
| `bachelor` *(por defecto)* | Memoria de pregrado | El nombre de tu carrera |
| `master` | Tesis de Magíster | Magíster en Ciencias de la Ingeniería con mención en Ingeniería Eléctrica |
| `phd` | Tesis de Doctorado | Doctor of Philosophy in Electrical Engineering |

### `career` — sólo pregrado

Con `degree=bachelor`, la portada lleva el nombre de la carrera:

| Valor | Se imprime |
|---|---|
| `electrica` | Ingeniería Eléctrica |
| `electronica` | Ingeniería Electrónica |
| `civil-electrica` *(por defecto)* | Ingeniería Civil Eléctrica |
| `civil-electronica` | Ingeniería Civil Electrónica |
| `civil-telecomunicaciones` | Ingeniería Civil en Telecomunicaciones |

Se usa el nombre de la **carrera**, no el título ("Ingeniero Civil Eléctrico"),
así que la portada queda correcta sin importar quién la escriba. En magíster y
doctorado esta opción se ignora.

### `lang` — el idioma lo fija el grado

**No es una elección libre.** Cada grado tiene un idioma obligatorio:

| Grado | Idioma | Si omites `lang` | Si pides el otro |
|---|---|---|---|
| `bachelor` | Sólo español | español | **error de compilación** |
| `master` | Cualquiera | español | — |
| `phd` | Sólo inglés | inglés | **error de compilación** |

Por eso casi nunca necesitas escribir `lang=`: el valor correcto se deduce del
grado. **El magíster es el único caso con elección real.**

Una tesis en inglés igual lleva un **resumen en español**, y va *después* del
abstract: el resumen en el idioma del documento siempre va primero — ver
[Páginas preliminares](#páginas-preliminares).

### Si te equivocas al escribir una opción

La compilación se detiene con un mensaje que dice qué valores son válidos:

```
! Class pucvthesis Error: Unknown option degree=magister.
   Valid values are: bachelor, master, phd.
```

Es deliberado. Un error silencioso te dejaría con una portada mal armada sin que
te enteres hasta la impresión.

---

## Datos de la portada

Van en el preámbulo de `main.tex`, **antes** de `\begin{document}`.

```latex
\title{[Título de la Tesis]}
\author{[Nombre del Autor]}
\advisor{[Nombre del Profesor Guía o Director]}{PUCV}
        {Escuela de Ingeniería Eléctrica \\
         Pontificia Universidad Católica de Valparaíso}
\degreeyear{2026}
\degreemonth{3}                    % opcional
```

El título y el nombre son marcadores; las afiliaciones vienen escritas de
verdad, porque para casi todos son las que corresponden. Cámbialas sólo si tu
caso es otro.

### Segundo autor — sólo pregrado, opcional

Si la memoria tiene dos autores, agrega `\secondauthor` debajo de `\author`:

```latex
\author{[Nombre del Primer Autor]}
\secondauthor{[Nombre del Segundo Autor]}
```

Ambos nombres aparecen en la portada en líneas consecutivas. No hay límite de
dos en la clase, pero la convención de la escuela es un máximo de dos autores.
En magíster y doctorado este comando se ignora con una advertencia.

### Los tres argumentos de `\advisor`

`\advisor` no lleva sólo el nombre. Lleva tres cosas, y cada una sale en una
página distinta:

| # | Qué es | Dónde sale |
|---|---|---|
| 1 | Nombre | Portada **y** página de aprobación |
| 2 | Abreviación | Sólo la portada, tras un guión: `Nombre — PUCV` |
| 3 | Afiliación completa | Sólo la página de aprobación, en sus propias líneas |

El desdoblamiento es por espacio. En la portada cada persona ocupa **una
línea**, así que sólo cabe la sigla; en la página de aprobación cada persona
tiene un **bloque propio** y la institución se escribe entera. El `\\` del
tercer argumento separa escuela de universidad.

Si te da lo mismo, repite el mismo texto en los argumentos 2 y 3. Y si dejas
alguno **vacío** (`{}`), esa parte no se imprime: no queda un guión suelto ni
una línea en blanco.

En pregrado el tercer argumento se escribe igual aunque no se use — la memoria
no lleva página de aprobación. Es a propósito: un comando que cambiara de forma
según el grado sería peor que un argumento de más.

`\correferente` y `\addexaminator` toman **exactamente los mismos tres
argumentos**.

### `\advisor` cambia de rótulo solo

Tú siempre escribes `\advisor`; la clase pone la etiqueta correcta:

| Grado | Rótulo | Roles adicionales |
|---|---|---|
| Pregrado | **Profesor Guía** | **Correferente(s)**, con `\correferente{...}{...}{...}` (opcional, repetible) |
| Magíster / Doctorado | **Director de Tesis** | **Co-director(es)**, con `\addcodirector{...}{...}{...}` (opcional, repetible) · **Comisión Evaluadora**, con `\addexaminator{...}{...}{...}` |

### `\degreemonth` es opcional

Sin él, la fecha queda sólo con el año.

```latex
\degreemonth{3}        % "Marzo de 2026" en español, "March 2026" en inglés
\degreemonth{03}       % igual
\degreemonth{Marzo}    % texto libre, tal cual lo escribas
```

Usar el **número** es más seguro: se traduce solo al idioma del documento, así
que sigue correcto si más adelante cambias `lang=`.

### Co-director de tesis — magíster y doctorado, opcional, repetible

Si tu tesis tiene co-director, agrega un `\addcodirector` por persona, con los
mismos tres argumentos que `\advisor`. Aparece en la portada (entre el director
y la comisión) y en la página de aprobación con su rótulo de rol:

```latex
\addcodirector{[Nombre del Co-director]}{PUCV}
              {Escuela de Ingeniería Eléctrica \\
               Pontificia Universidad Católica de Valparaíso}
```

Si no lo defines, no aparece nada. En `main.tex` viene comentado.

### Comisión evaluadora — magíster y doctorado

Un `\addexaminator` por integrante, con los mismos tres argumentos que
`\advisor`. Aparecen en la portada y en la página de aprobación, en el orden en
que las escribas:

```latex
\addexaminator{[Nombre del Primer Integrante]}{PUCV}
              {Escuela de Ingeniería Eléctrica \\
               Pontificia Universidad Católica de Valparaíso}
\addexaminator{[Nombre del Segundo Integrante]}{USM}
              {Departamento de Electrónica \\
               Universidad Técnica Federico Santa María}
```

**No se declara si el integrante es interno o externo.** Esa distinción no va en
la portada: la institución de cada uno ya lo dice — por eso el segundo del
ejemplo es de otra universidad.

### Correferente — sólo pregrado, opcional, repetible

```latex
\correferente{[Nombre del Correferente]}{PUCV}
             {Escuela de Ingeniería Eléctrica \\
              Pontificia Universidad Católica de Valparaíso}
```

Llama a `\correferente` una vez por persona si hay más de uno. Si no lo defines,
no aparece nada. En `main.tex` viene comentado.

### Cuántos integrantes caben

| Página | Límite |
|---|---|
| Portada | hasta **8** (7 si tu título ocupa tres líneas) |
| Página de aprobación | **10 o más** |

Hasta 5 integrantes la página de aprobación va en una columna; sobre eso pasa
sola a dos, y el profesor guía o director conserva su bloque completo arriba. En
dos columnas la afiliación completa puede partirse en dos líneas: es el precio
de que quepan más. Si te pasas del límite de la portada, el aviso es visual: la
fecha del pie se va sola a una página aparte. **LaTeX no emite advertencia por
esto**, así que revisa la portada con el ojo antes de entregar.

---

## Páginas preliminares

Van entre `\frontmatter` y `\mainmatter`, en este orden:

```latex
\frontmatter

\maketitlepage                        % portada — obligatoria
\makesignaturepage                    % aprobación — magíster y doctorado
\makededicationpage{[Dedicatoria]}    % opcional

\begin{pucvacknowledgements}
  ...
\end{pucvacknowledgements}

\begin{pucvabbreviations}
  \abbrev{MPC}{Model Predictive Control}
\end{pucvabbreviations}

\begin{pucvabstract}   ... \end{pucvabstract}     % 1º: idioma del documento
\begin{pucvabstracten} ... \end{pucvabstracten}   % 2º: la traducción

\tableofcontents
\listoffigures
\listoftables
```

`\frontmatter` numera estas páginas con romanos (i, ii, iii...); `\mainmatter`
reinicia en 1 con árabigos.

### La página de aprobación

Sólo existe en magíster y doctorado. En pregrado la clase la omite sola y te
avisa, así que puedes dejar la línea escrita sin romper nada.

Repite la composición de la portada sin el escudo y nombra a quienes aprueban la
tesis: el director, los co-directores (si los hay) **y** cada integrante de la
comisión. Cada persona ocupa un bloque centrado —nombre, afiliación completa y,
en el caso del director y cada co-director, el rótulo de su rol:

```
   [Nombre del Profesor Guía o Director]
    Escuela de Ingeniería Eléctrica
Pontificia Universidad Católica de Valparaíso
           Director de Tesis
```

**No lleva líneas para firmar.** Las firmas se recogen en el formulario
institucional aparte, no en esta hoja, así que una raya bajo cada nombre no
servía de nada y se llevaba el espacio vertical que hoy ocupa la afiliación.

### Resumen y Abstract: cuál va con cuál, y en qué orden

Hay tres entornos y se usan **de a pares**:

| Tu tesis está en | Primero | Después |
|---|---|---|
| Español | `pucvabstract` → *Resumen* | `pucvabstracten` → *Abstract* |
| Inglés | `pucvabstract` → *Abstract* | `pucvresumen` → *Resumen* |

`pucvabstract` es siempre el resumen **en el idioma de tu tesis**. El otro es la
traducción obligatoria, y su título nunca se traduce: `pucvresumen` siempre se
titula "Resumen" y `pucvabstracten` siempre "Abstract".

**El orden también depende del idioma.** Primero va el resumen en el idioma del
documento y después su traducción:

- Tesis en **español** (pregrado, y magíster en español) → **Resumen** primero,
  **Abstract** después.
- Tesis en **inglés** (doctorado, y magíster en inglés) → **Abstract** primero,
  **Resumen** después.

Como `pucvabstract` es siempre el del idioma del documento, la regla se cumple
sola si lo escribes primero y la traducción después. **La clase no ordena nada
por ti:** imprime los entornos en el orden en que aparezcan en `main.tex`, así
que el orden lo decides tú al escribirlos.

Cada resumen se compone con la silabación de su propio idioma, aunque el resto
del documento esté en el otro. Cierra cada uno con sus palabras clave —
`\textbf{Palabras clave:}` o `\textbf{Keywords:}`, como vienen en `main.tex`.

> No uses los tres a la vez: te quedarían dos capítulos con el mismo título. La
> clase no te lo impide, simplemente los imprime.

### Glosario de abreviaturas

```latex
\begin{pucvabbreviations}
  \abbrev{MPC}{Model Predictive Control}
  \abbrev{THD}{Total Harmonic Distortion}
\end{pucvabbreviations}
```

**No se ordenan solas.** Aparecen en el orden en que las escribas, así que
mantenlas alfabéticas tú.

Si tus siglas son largas y se encaraman sobre la definición, ensancha la primera
columna antes del entorno:

```latex
\setlength{\pucvabbrevwidth}{9em}
```

---

## Escribir el cuerpo

Cada capítulo es un archivo en `chapters/`, incorporado desde `main.tex`:

```latex
\mainmatter
\input{chapters/01_introduction}
\input{chapters/02_background}
```

En `\input` la ruta va **sin** la extensión `.tex`. El orden de estas líneas es
el orden de la tesis.

> **Truco:** mientras escribes un capítulo, comenta los `\input` de los demás.
> Compila mucho más rápido. Descoméntalos antes de entregar.

Un capítulo empieza siempre con `\chapter{}`:

```latex
\chapter{Introducción}
\label{ch:introduccion}

Texto del capítulo.

\section{Motivación}
\label{sec:motivacion}
```

### Referencias cruzadas

Pon `\label` después de cada `\chapter`, `\section`, `\caption` o ecuación que
quieras citar, y refiérete con `\ref`:

```latex
Como se vio en el Capítulo~\ref{ch:introduccion}...
La Figura~\ref{fig:esquema} muestra...
según la ecuación~\eqref{eq:modelo}
```

Usa `~` (tilde) antes de `\ref`: es un espacio que no se parte, así que el
número nunca queda solo al comienzo de una línea.

Prefijos recomendados para no confundirte: `ch:` capítulos, `sec:` secciones,
`fig:` figuras, `tab:` tablas, `eq:` ecuaciones, `app:` anexos.

### Figuras

Guarda el archivo en `figures/` y:

```latex
\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{esquema}
  \caption{Descripción de la figura.}
  \label{fig:esquema}
\end{figure}
```

No escribas la carpeta ni la extensión: `\graphicspath` ya las resuelve. Usa
`width=` relativo a `\textwidth` para que la figura escale con los márgenes.

`\label` va **después** de `\caption`, o el número no coincidirá.

No uses rutas que salgan de esta carpeta (`../`): la plantilla está pensada para
comprimirse y entregarse completa, y una ruta hacia afuera rompe eso.

### Tablas

```latex
\begin{table}[htbp]
  \centering
  \caption{Descripción de la tabla.}
  \label{tab:datos}
  \begin{tabular}{lcr}
    \toprule
    Columna A & Columna B & Columna C \\
    \midrule
    dato & dato & dato \\
    \bottomrule
  \end{tabular}
\end{table}
```

En tablas, el `\caption` va **arriba**; en figuras, **abajo**.

### Unidades

Con `siunitx`, para que el espacio y la tipografía queden correctos:

```latex
\SI{10}{\kilo\hertz}    \SI{5}{\milli\henry}    \SI{0.2}{\ohm}
```

---

## Bibliografía

Las referencias van en `references.bib`, una entrada por publicación:

```bibtex
@article{Rodriguez2002,
  author  = {Rodriguez, Jose and Lai, Jih-Sheng and Peng, Fang Zheng},
  title   = {Multilevel Inverters: A Survey of Topologies, Controls,
             and Applications},
  journal = {IEEE Transactions on Industrial Electronics},
  year    = {2002},
  volume  = {49},
  number  = {4},
  pages   = {724--738}
}
```

`Rodriguez2002` es la **clave**: la eliges tú y es como citas en el texto.

```latex
... ha sido ampliamente estudiado \cite{Rodriguez2002}.
... varios trabajos coinciden \cite{Rodriguez2002, Kouro2010}.
```

Sólo aparecen en la bibliografía las referencias que **efectivamente cites**.
Una entrada en el `.bib` que nunca citas no se imprime.

El estilo es `ieeetr` (numeración por orden de aparición), el estándar en
ingeniería eléctrica. La mayoría de los buscadores académicos —IEEE Xplore,
Google Scholar, Scopus— exportan BibTeX directamente: búscalo como "Cite" →
"BibTeX" y pega el resultado en `references.bib`.

Si agregas una cita nueva y la referencia sale como `[?]`, te faltó correr
BibTeX.

---

## Anexos

Después de la bibliografía:

```latex
\appendix
\input{chapters/A1_parameters}
\input{chapters/A2_derivation}
```

`\appendix` cambia la numeración de capítulos a letras (A, B, C...) y reinicia
la de tablas, figuras y ecuaciones dentro de cada uno: la Tabla A.1 es la
primera del Anexo A, no la continuación de las del cuerpo. El encabezado de
página cambia solo de "Capítulo" a "Apéndice".

Si tu tesis no lleva anexos, borra el bloque completo, **incluida** la línea
`\appendix`.

---

## Problemas frecuentes

| Síntoma | Causa | Solución |
|---|---|---|
| Aparece `??` en vez de un número | Falta una pasada | Compila de nuevo, o usa `latexmk` |
| Una cita sale como `[?]` | No corriste BibTeX | `bibtex main` y dos `pdflatex` más |
| El índice está vacío o desactualizado | Ídem | Compila de nuevo |
| Salió un corchete impreso en la portada | Quedó un marcador sin reemplazar | Busca `[` en el preámbulo de `main.tex` |
| `! Missing number, treated as zero` | Una línea que empieza con `[` justo después de un `\\`: LaTeX la lee como el argumento opcional del salto | Encierra esa línea en llaves: `{[...]}` |
| `Unknown option degree=...` | Escribiste mal una opción | Revisa la tabla de `degree` |
| `lang=english is not available for degree=bachelor` | Pregrado es sólo español | Quita `lang=english` |
| `lang=spanish is not available for degree=phd` | Doctorado es sólo inglés | Quita `lang=spanish` |
| `File 'xxx' not found` en una figura | La imagen no está en `figures/` o el nombre no coincide | Revisa nombre y extensión; distingue mayúsculas |
| `\makesignaturepage is not applicable...` | Es un aviso, no un error | Normal en pregrado; se ignora sola |
| `\addexaminator is ignored for degree=bachelor` | Ídem | En pregrado usa `\correferente` |
| `\addcodirector is ignored for degree=bachelor` | Ídem | En pregrado usa `\correferente` |
| `\correferente is ignored for degree=master/phd` | Ídem | En postgrado usa `\addcodirector` |
| `\secondauthor is ignored for degree=master/phd` | Ídem | Sólo pregrado puede tener dos autores |
| La fecha de la portada se fue a otra página | Demasiados examinadores | Ver [Cuántos integrantes caben](#cuántos-integrantes-caben) |
| Cambié algo y ahora falla raro | Auxiliares corruptos | `latexmk -C` y compila desde cero |

**Cómo leer un error de LaTeX.** Busca la primera línea que empieza con `!` —
las siguientes suelen ser consecuencias, no la causa. El número tras `l.` es la
línea del archivo donde se detuvo. Si el mensaje no dice nada útil, comenta la
mitad de lo que agregaste y vuelve a compilar para acotar dónde está.

---

## Referencia rápida de comandos

### Opciones de clase

```latex
\documentclass[degree=..., lang=..., career=...]{pucvthesis}
```

| Opción | Valores | Por defecto |
|---|---|---|
| `degree` | `bachelor`, `master`, `phd` | `bachelor` |
| `lang` | `spanish`, `english` | según el grado |
| `career` | `electrica`, `electronica`, `civil-electrica`, `civil-electronica`, `civil-telecomunicaciones` | `civil-electrica` |

### Datos (en el preámbulo)

| Comando | Obligatorio | Notas |
|---|---|---|
| `\title{...}` | sí | |
| `\author{...}` | sí | |
| `\secondauthor{nombre}` | no | Sólo pregrado; segundo autor opcional |
| `\advisor{nombre}{abrev}{afiliación}` | sí | El rótulo cambia según el grado |
| `\degreeyear{...}` | sí | |
| `\degreemonth{...}` | no | Número 1–12 o texto libre |
| `\correferente{nombre}{abrev}{afiliación}` | no | Sólo pregrado; repetible |
| `\addcodirector{nombre}{abrev}{afiliación}` | no | Sólo magíster/doctorado; repetible |
| `\addexaminator{nombre}{abrev}{afiliación}` | no | Sólo magíster/doctorado; repetible |

### Páginas y entornos (dentro del documento)

| Comando / entorno | Título que imprime |
|---|---|
| `\maketitlepage` | portada |
| `\makesignaturepage` | página de aprobación (magíster/doctorado) |
| `\makededicationpage{...}` | dedicatoria, sin título |
| `pucvacknowledgements` | Agradecimientos / Acknowledgements |
| `pucvabbreviations` + `\abbrev{}{}` | Glosario / Glossary |
| `pucvabstract` | Resumen / Abstract (según el idioma) — va **primero** |
| `pucvabstracten` | Abstract (siempre) — va **después**, en tesis en español |
| `pucvresumen` | Resumen (siempre) — va **después**, en tesis en inglés |

### Longitudes ajustables

| Longitud | Por defecto | Para qué |
|---|---|---|
| `\pucvabbrevwidth` | `6em` | Ancho de la columna de siglas del glosario |

### Colores institucionales

`PUCVBlue`, `PUCVGold` y `PUCVWine` están definidos y disponibles para tus
figuras y tablas. La plantilla **no** usa color en títulos ni en el texto, y
conviene mantenerlo así.

