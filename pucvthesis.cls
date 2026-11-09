%%============================================================
%% pucvthesis.cls
%% PUCV EIE Thesis Class
%%
%% Visual identity:
%%   - Font: Latin Modern
%%   - Chapter headings: plain \bfseries, no decoration, no color,
%%     one size down from book's default -- see section 10.
%%   - A4, one-sided, fancyhdr running head carrying \leftmark
%%     -- see section 2 for why oneside.
%%   - Title page: fully centered, no colors, no rules
%%
%% Compile with pdfLaTeX.
%%
%% Options:  degree = bachelor | master | phd   (default: bachelor)
%%           lang   = spanish  | english        (default: per degree)
%%           career = electrica | electronica | civil-electrica
%%                  | civil-electronica | civil-telecomunicaciones
%%                    (default: civil-electrica; degree=bachelor only)
%%
%% NOTE: the language is fixed by the degree --
%%         bachelor -> Spanish only  (lang=english is an error)
%%         master   -> either        (defaults to Spanish)
%%         phd      -> English only  (lang=spanish is an error)
%%============================================================
\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{pucvthesis}[2024/01/01 v1.0 PUCV EIE Thesis]

%%------------------------------------------------------------
%% 1. OPTION SYSTEM
%%------------------------------------------------------------
\RequirePackage{kvoptions}
\SetupKeyvalOptions{family=pucv, prefix=pucv@}
\DeclareStringOption[bachelor]{degree}
%% "auto" = resolve from degree in section 3 (spanish for
%% bachelor/master, english for phd). Not a documented value.
\DeclareStringOption[auto]{lang}
\DeclareStringOption[civil-electrica]{career}
\ProcessKeyvalOptions*

%%------------------------------------------------------------
%% 2. BASE CLASS  (A4, one-sided)
%%
%% ONESIDE, not twoside. Every page is a recto: the binding margin
%% stays on the left throughout and there are no verso pages, so
%% nothing about this document alternates by page parity.
%%
%% OPENANY goes with it. openright makes each chapter start on an
%% odd page. Under twoside that is the front of a printed leaf and a
%% blank page is worth inserting to reach it; printed on one side
%% only, the parity is not visible, so the blanks serve no purpose.
%% Chapters begin on whatever page follows.
%%
%% Three things follow from this pair, all of them elsewhere:
%%   - section 8 sets left/right, not inner/outer (nothing mirrors);
%%   - section 11 puts the running head on one side only;
%%   - documents use \clearpage, not \cleardoublepage.
%%------------------------------------------------------------
\LoadClass[12pt,a4paper,oneside,openany]{book}

%%------------------------------------------------------------
%% 3. BOOLEAN FLAGS + OPTION VALIDATION
%%
%% Every option is validated here rather than silently ignored:
%% an unrecognised degree used to leave ALL flags false, which
%% dropped the degree line from the title page without warning.
%%
%% This block must stay BEFORE section 4 — it can force
%% \pucv@spanishtrue, and babel is loaded from the flag.
%%------------------------------------------------------------
\RequirePackage{etoolbox}
\newif\ifpucv@bachelor
\newif\ifpucv@master
\newif\ifpucv@phd
\newif\ifpucv@spanish

%% -- degree ---------------------------------------------------
\newif\ifpucv@degreeok
\ifdefstring{\pucv@degree}{bachelor}{\pucv@bachelortrue\pucv@degreeoktrue}{}
\ifdefstring{\pucv@degree}{master}  {\pucv@mastertrue\pucv@degreeoktrue}  {}
\ifdefstring{\pucv@degree}{phd}     {\pucv@phdtrue\pucv@degreeoktrue}     {}
\ifpucv@degreeok\else
  \ClassError{pucvthesis}{Unknown option degree=\pucv@degree}{%
    Valid values are: bachelor, master, phd.\MessageBreak
    Falling back to degree=bachelor.}%
  \pucv@bachelortrue
\fi

%% -- lang -----------------------------------------------------
%%    The default is degree-dependent, so it is resolved here,
%%    after the degree flags: pregrado and magister default to
%%    Spanish, doctorado to English. The sentinel default keeps
%%    a bare "degree=phd" from tripping the Spanish-only check
%%    below on a language the user never asked for.
\newif\ifpucv@langok
\ifdefstring{\pucv@lang}{spanish}{\pucv@spanishtrue\pucv@langoktrue}{}
\ifdefstring{\pucv@lang}{english}{\pucv@langoktrue}{}
\ifdefstring{\pucv@lang}{auto}{%
  \ifpucv@phd\else\pucv@spanishtrue\fi
  \pucv@langoktrue
}{}
\ifpucv@langok\else
  \ClassError{pucvthesis}{Unknown option lang=\pucv@lang}{%
    Valid values are: spanish, english.\MessageBreak
    Falling back to the default for this degree.}%
  \ifpucv@phd\else\pucv@spanishtrue\fi
\fi

%% -- language is fixed by degree, per PUCV regulations --------
%%
%%    bachelor -> Spanish only   master -> either   phd -> English only
%%
%%    Both restrictions are enforced the same way: a \ClassError
%%    plus a forced correction, so the build fails loudly but
%%    still produces a document in the mandated language.

%% Pregrado: Spanish only. There is no English wording for the
%% five carreras, so the combination is rejected outright rather
%% than typeset half-translated.
\ifpucv@bachelor
  \ifpucv@spanish\else
    \ClassError{pucvthesis}{lang=english is not available for
      degree=bachelor}{%
      Undergraduate (pregrado) theses are written in Spanish
      only.\MessageBreak
      Use lang=spanish, or switch to degree=master for a
      bilingual document.\MessageBreak
      The document has been forced back to lang=spanish.}%
    \pucv@spanishtrue
  \fi
\fi

%% Doctorado: English only, as required by the doctoral
%% regulations. The Spanish doctoral wording is not defined in
%% section 7 at all -- see the comment there.
\ifpucv@phd
  \ifpucv@spanish
    \ClassError{pucvthesis}{lang=spanish is not available for
      degree=phd}{%
      Doctoral theses must be written in English under the
      doctoral regulations.\MessageBreak
      Use lang=english (the default for degree=phd), or switch
      to degree=master for a Spanish document.\MessageBreak
      The document has been forced to lang=english.}%
    \pucv@spanishfalse
  \fi
\fi

%%------------------------------------------------------------
%% 4. PACKAGES
%%------------------------------------------------------------
\RequirePackage[T1]{fontenc}
\RequirePackage[utf8]{inputenc}
\RequirePackage{lmodern}   % Latin Modern: improved Computer Modern
\RequirePackage{microtype}

\ifpucv@spanish
  \RequirePackage[main=spanish,english]{babel}
\else
  \RequirePackage[main=english,spanish]{babel}
\fi

\RequirePackage{geometry}
\RequirePackage{setspace}
\RequirePackage{ragged2e}
%% No emptypage: it existed to strip the head and the page number off
%% the blanks \cleardoublepage inserts before a chapter. openany (see
%% section 2) does not insert any, so the package had nothing left to
%% act on -- removed rather than left loaded, per the convention in
%% this file.

\RequirePackage[dvipsnames,svgnames,x11names]{xcolor}
\RequirePackage{graphicx}

\RequirePackage{fancyhdr}
\RequirePackage{titlesec}
\RequirePackage{titletoc}

\RequirePackage[hidelinks,unicode,pdfdisplaydoctitle]{hyperref}

%%------------------------------------------------------------
%% 5. PUCV BRAND COLORS
%%    Defined for use in figures/tables only.
%%    NOT used in running text, headings, or title page.
%%------------------------------------------------------------
\definecolor{PUCVBlue}{RGB}{41,88,140}
\definecolor{PUCVGold}{RGB}{183,140,48}
\definecolor{PUCVWine}{RGB}{157,51,84}

%%------------------------------------------------------------
%% 6. BABEL CAPTION OVERRIDES
%%------------------------------------------------------------
\addto\captionsspanish{%
  \renewcommand{\figurename}{Figura}%
  \renewcommand{\tablename}{Tabla}%
  \renewcommand{\contentsname}{\'{I}ndice de Contenidos}%
  \renewcommand{\listfigurename}{\'{I}ndice de Figuras}%
  \renewcommand{\listtablename}{\'{I}ndice de Tablas}%
  \renewcommand{\bibname}{Referencias Bibliogr\'{a}ficas}%
  \renewcommand{\appendixname}{Ap\'{e}ndice}%
  \renewcommand{\chaptername}{Cap\'{i}tulo}%
}
\addto\captionsenglish{%
  \renewcommand{\figurename}{Figure}%
  \renewcommand{\tablename}{Table}%
  \renewcommand{\contentsname}{Contents}%
  \renewcommand{\listfigurename}{List of Figures}%
  \renewcommand{\listtablename}{List of Tables}%
  \renewcommand{\bibname}{References}%
  \renewcommand{\appendixname}{Appendix}%
  \renewcommand{\chaptername}{Chapter}%
}

%%------------------------------------------------------------
%% 7. BILINGUAL STRINGS
%%------------------------------------------------------------
\ifpucv@spanish
  \newcommand{\pucv@str@university}{Pontificia Universidad Cat\'{o}lica de Valpara\'{i}so}
  \newcommand{\pucv@str@school}{Escuela de Ingenier\'{i}a El\'{e}ctrica}
  \newcommand{\pucv@str@location}{Valpara\'{i}so, Chile}
  %% Pregrado leads to a professional title tied to a carrera;
  %% postgrado leads to an academic degree. Different preamble.
  %%
  %% The postgrado line is a direct translation of the English one
  %% below ("Thesis submitted in partial fulfillment of the
  %% requirements for the degree of"), so the Spanish and English
  %% title pages of a magister say the same thing. It replaced the
  %% shorter "Tesis para optar al grado academico de"; the tail
  %% "optar al grado academico de" was kept because that is the
  %% institutional phrasing, and because it is what distinguishes
  %% postgrado from the pregrado "titulo profesional" line above.
  %%
  %% Only degree=master reaches this branch -- doctorado is
  %% English-only, so its Spanish preamble is never typeset.
  \ifpucv@bachelor
    \newcommand{\pucv@str@degreepreamble}{Memoria para optar al t\'{i}tulo profesional de la carrera de}
  \else
    %% ONE LINE, deliberately -- do not add a \\ here.
    %%
    %% It is a tight fit: measured on the title page, 437.3pt of text
    %% in a 436.5pt measure, edge to edge, with no overfull box
    %% reported. An explicit break before "para optar" was tried and
    %% rejected: it dropped the widest line to 276.8pt but the
    %% resulting three-line block read worse than the full-width one.
    %%
    %% The consequence is that this string has no slack. Adding a word
    %% to it, or changing the title-page font or margins, wraps it at
    %% whatever point TeX picks. If you touch any of those, re-render
    %% the title page and look at it -- the log will not warn you.
    \newcommand{\pucv@str@degreepreamble}{Tesis presentada en cumplimiento parcial de los requisitos para optar al grado acad\'{e}mico de}
  \fi
  \newcommand{\pucv@str@degreemaster}{Mag\'{i}ster en Ciencias de la Ingenier\'{i}a con menci\'{o}n en Ingenier\'{i}a El\'{e}ctrica}
  %% No Spanish doctoral wording: doctoral theses are English-only
  %% (section 3 forces lang=english for degree=phd), so this branch
  %% is unreachable when \ifpucv@phd is true. Do not add one back
  %% without also relaxing that rule.
  %% Pregrado is supervised by a profesor guia + correferente;
  %% postgrado by a director de tesis + comision evaluadora.
  \ifpucv@bachelor
    \newcommand{\pucv@str@advisor}{Profesor Gu\'{i}a}
  \else
    \newcommand{\pucv@str@advisor}{Director de Tesis}
  \fi
  \newcommand{\pucv@str@correferente}{Correferente}
  \newcommand{\pucv@str@codirector}{Co-director de Tesis}
  \newcommand{\pucv@str@committee}{Comisi\'{o}n Evaluadora}
  %% Heads the whole approving group on the approval page -- director AND
  %% comision, not the comision alone: the director approves too, which is
  %% why section 16 lists them together in the first place.
  %%
  %% FEMININE on purpose, and it is safe in all three degrees: it agrees
  %% with the document, and "tesis" and "memoria" are both feminine. A
  %% masculine "Aprobado por" would be wrong for every one of them.
  \newcommand{\pucv@str@approvedby}{Aprobada por}
  %% No \pucv@str@sigpageheader: the approval page carries no heading
  %% of its own -- it repeats the title page composition instead.
  %% Removed rather than left unreachable; re-adding one means editing
  %% section 16 too.
  \newcommand{\pucv@str@acknowledgements}{Agradecimientos}
  \newcommand{\pucv@str@abstract}{Resumen}
  \newcommand{\pucv@str@abstracten}{Abstract}
  %% "Glosario" is the heading used most often for the abbreviation /
  %% acronym list in Chilean engineering theses. "Nomenclatura" (symbol
  %% lists) and "Lista de Abreviaturas" are the usual alternatives --
  %% swap this one string if the department prefers either.
  \newcommand{\pucv@str@abbreviations}{Glosario}
  %% No \pucv@str@chaptername: it duplicated \chaptername from section 6
  %% and, being fixed, printed "Capitulo A" in the appendices. The
  %% running header uses \@chapapp instead -- see section 11.
\else
  \newcommand{\pucv@str@university}{Pontificia Universidad Cat\'{o}lica de Valpara\'{i}so}
  \newcommand{\pucv@str@school}{School of Electrical Engineering}
  \newcommand{\pucv@str@location}{Valpara\'{i}so, Chile}
  %% English is reachable only for master/phd — see the pregrado
  %% guard in section 3.
  \newcommand{\pucv@str@degreepreamble}{Thesis submitted in partial fulfillment of the requirements for the degree of}
  \newcommand{\pucv@str@degreemaster}{Master of Science in Electrical Engineering}
  \newcommand{\pucv@str@degreephd}{Doctor of Philosophy in Electrical Engineering}
  \newcommand{\pucv@str@advisor}{Thesis Advisor}
  %% Unreachable (pregrado is Spanish-only) but kept defined so the
  %% title page never expands an undefined macro.
  \newcommand{\pucv@str@correferente}{Co-referee}
  \newcommand{\pucv@str@codirector}{Thesis Co-advisor}
  \newcommand{\pucv@str@committee}{Examining Committee}
  \newcommand{\pucv@str@approvedby}{Approved by}
  \newcommand{\pucv@str@acknowledgements}{Acknowledgements}
  \newcommand{\pucv@str@abstract}{Abstract}
  \newcommand{\pucv@str@abstracten}{Abstract}
  \newcommand{\pucv@str@abbreviations}{Glossary}
\fi

%% Always Spanish, in both language branches: this is the heading of
%% the Spanish summary that an English thesis must carry (environment
%% pucvresumen), the mirror of \pucv@str@abstracten for Spanish ones.
\newcommand{\pucv@str@resumen}{Resumen}

%%------------------------------------------------------------
%% 7b. UNDERGRADUATE CAREERS  (pregrado, Spanish only)
%%
%% The five carreras of the Escuela de Ingenieria Electrica.
%% Selected with career=<key>; rendered on the title page as
%% \pucv@str@degreebachelor when degree=bachelor.
%%
%% The carrera name is used verbatim (not the gendered titulo
%% "Ingeniero/a Civil Electrico/a"), so the page stays correct
%% for any author.
%%------------------------------------------------------------
\newif\ifpucv@careerok
\ifdefstring{\pucv@career}{electrica}%
  {\newcommand{\pucv@str@degreebachelor}{Ingenier\'{i}a El\'{e}ctrica}\pucv@careeroktrue}{}
\ifdefstring{\pucv@career}{electronica}%
  {\newcommand{\pucv@str@degreebachelor}{Ingenier\'{i}a Electr\'{o}nica}\pucv@careeroktrue}{}
\ifdefstring{\pucv@career}{civil-electrica}%
  {\newcommand{\pucv@str@degreebachelor}{Ingenier\'{i}a Civil El\'{e}ctrica}\pucv@careeroktrue}{}
\ifdefstring{\pucv@career}{civil-electronica}%
  {\newcommand{\pucv@str@degreebachelor}{Ingenier\'{i}a Civil Electr\'{o}nica}\pucv@careeroktrue}{}
\ifdefstring{\pucv@career}{civil-telecomunicaciones}%
  {\newcommand{\pucv@str@degreebachelor}{Ingenier\'{i}a Civil en Telecomunicaciones}\pucv@careeroktrue}{}
\ifpucv@careerok\else
  \ifpucv@bachelor
    \ClassError{pucvthesis}{Unknown option career=\pucv@career}{%
      Valid values are:\MessageBreak
      \space\space electrica, electronica, civil-electrica,\MessageBreak
      \space\space civil-electronica, civil-telecomunicaciones.\MessageBreak
      Falling back to career=civil-electrica.}%
  \fi
  \newcommand{\pucv@str@degreebachelor}{Ingenier\'{i}a Civil El\'{e}ctrica}
\fi

%%------------------------------------------------------------
%% 8. PAGE GEOMETRY  (A4, wider left margin for binding)
%%
%% 155mm x ~250mm text block, the same on every page.
%%
%% The values:
%%   left   30mm   -- the binding edge, 5mm wider than the right
%%   right  25mm
%%   top/bottom 0.9in ~= 22.9mm
%%   headsep 0.5cm
%%
%% Two traps if you edit this block:
%%
%%  - includeheadfoot, NOT includehead. This style prints a centred
%%    page number, and includehead alone leaves the footer outside
%%    the declared bottom margin -- the numbers would match while
%%    the printed pages did not.
%%  - left/right, NOT inner/outer. They are the same keys to geometry,
%%    but inner/outer only mean anything when the document alternates,
%%    and section 2 made it oneside. The extra 5mm is a binding
%%    allowance and belongs on the left of EVERY page; spelling it
%%    "inner" would suggest a mirroring that no longer happens.
%%------------------------------------------------------------
\geometry{%
  a4paper,%
  left    = 30mm,%
  right   = 25mm,%
  top     = 0.9in,%
  bottom  = 0.9in,%
  headheight = 15pt,%
  headsep    = 0.5cm,%
  includeheadfoot%
}

%%------------------------------------------------------------
%% 9. TYPOGRAPHY
%%------------------------------------------------------------
\onehalfspacing
\setlength{\parindent}{1.5em}
\setlength{\parskip}{0pt}
\setcounter{secnumdepth}{3}
\setcounter{tocdepth}{2}

%%------------------------------------------------------------
%% 10. CHAPTER AND SECTION HEADING STYLES
%%
%% Plain headings, no decoration: book's default chapter style
%% (\huge\bfseries) one size down, with the chapter number
%% presented inline via titlesec [hang] shape:
%%
%%   N  Chapter Title Here   ← \LARGE\bfseries, no color, no rule
%%
%% Unnumbered chapters: just the title in the same weight.
%% Sections and subsections: plain bold, no color.
%%------------------------------------------------------------
\titleformat{\chapter}[hang]%
  {\normalfont\LARGE\bfseries\raggedright}%
  {\thechapter}{0.8em}{}%
  []

\titlespacing*{\chapter}{0pt}{30pt}{20pt}

\titleformat{name=\chapter,numberless}[block]%
  {\normalfont\LARGE\bfseries\raggedright}%
  {}{0pt}{}%
  []

\titlespacing*{name=\chapter,numberless}{0pt}{30pt}{16pt}

%% Plain roman serif, no color — the same minimal style.
\titleformat{\section}
  {\normalfont\large\bfseries}
  {\thesection}{1em}{}

%% Explicit spacing. Left implicit, titlesec inherited book's
%% \@startsection values, which under \onehalfspacing opened ~38pt
%% between the last line of a chapter's opening paragraphs and its
%% first \section -- against ~2.4pt between ordinary lines. The
%% before-skip is cut to about half; the after-skip is left where it
%% was, so the heading does not close up on its own text.
%%
%% The starred form suppresses the indent of the paragraph that
%% follows, matching the negative before-skip book used.
\titlespacing*{\section}      {0pt}{16pt plus 3pt minus 3pt}{9pt plus 1pt}
\titlespacing*{\subsection}   {0pt}{13pt plus 2pt minus 2pt}{7pt plus 1pt}
\titlespacing*{\subsubsection}{0pt}{11pt plus 2pt minus 2pt}{6pt plus 1pt}

\titleformat{\subsection}
  {\normalfont\normalsize\bfseries}
  {\thesubsection}{1em}{}

\titleformat{\subsubsection}
  {\normalfont\normalsize\itshape}
  {\thesubsubsection}{1em}{}

%%------------------------------------------------------------
%% 11. HEADERS AND FOOTERS
%%       \fancyhead[R]{\leftmark}
%%       \fancyfoot[C]{\thepage}
%%
%%     A twosided layout would write [RO,LE] -- "outer edge": right
%%     on a recto, left on a verso. With oneside there is no verso,
%%     so LE never applies and the pair is equivalent to R. It is
%%     written as [R] because [RO,LE] would suggest that the
%%     document still alternates.
%%------------------------------------------------------------
\pagestyle{fancy}
\fancyhf{}
\fancyhead[R]{\small\nouppercase{\leftmark}}
\fancyfoot[C]{\small\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\footrulewidth}{0pt}

%% \@chapapp, not a fixed string: book's \appendix redefines it from
%% \chaptername to \appendixname, so the running header follows the
%% document into the appendices ("Apendice A ..." instead of the
%% "Capitulo A ..." a hardcoded string would print). Both words come
%% from the babel caption overrides in section 6, so this tracks the
%% language too.
\renewcommand{\chaptermark}[1]{%
  \markboth{\@chapapp\ \thechapter\quad #1}{}}

\fancypagestyle{plain}{%
  \fancyhf{}%
  \fancyfoot[C]{\small\thepage}%
  \renewcommand{\headrulewidth}{0pt}%
  \renewcommand{\footrulewidth}{0pt}%
}

%%------------------------------------------------------------
%% 12. TOC ENTRY STYLES
%%     \normalfont page numbers prevent the T1/lmr/bx/sc warning
%%     from babel Spanish \es@scroman + bold chapter entries.
%%------------------------------------------------------------
\titlecontents{chapter}
  [1.5em]
  {\addvspace{0.8em}\normalfont\bfseries}
  {\contentslabel{1.5em}}
  {\hspace*{-1.5em}}
  {\hfill\normalfont\small\thecontentspage}
  [\addvspace{0.2em}]

\titlecontents{section}
  [3.8em]
  {\normalfont\small}
  {\contentslabel{2.3em}}
  {\hspace*{-2.3em}}
  {\titlerule*[0.5pc]{.}\thecontentspage}
  []

\titlecontents{subsection}
  [6.6em]
  {\normalfont\small}
  {\contentslabel{3.2em}}
  {\hspace*{-3.2em}}
  {\titlerule*[0.5pc]{.}\thecontentspage}
  []

%%------------------------------------------------------------
%% 13. USER METADATA COMMANDS
%%------------------------------------------------------------
\renewcommand{\title}[1]{\gdef\pucv@title{#1}\gdef\@title{#1}}
\renewcommand{\author}[1]{\gdef\pucv@author{#1}\gdef\@author{#1}}
%% Optional second author -- pregrado only; at most two authors per thesis.
%% Warns and ignores if used for master/phd.
\newcommand{\secondauthor}[1]{%
  \ifpucv@bachelor
    \gdef\pucv@secondauthor{#1}%
  \else
    \ClassWarning{pucvthesis}{%
      \string\secondauthor\space is ignored for degree=master/phd;
      only bachelor theses may have two authors}%
  \fi
}
\gdef\pucv@secondauthor{}

%%---- Supervision: name, short affiliation, full affiliation ----
%%
%% Every person on the front pages carries THREE fields, and the two
%% pages use different ones:
%%
%%   #1 name    -- both pages
%%   #2 short   -- the TITLE page, after an em dash: "Name --- PUCV"
%%   #3 full    -- the APPROVAL page, on its own line(s) under the
%%                 name; may contain \\ for a multi-line affiliation
%%
%% That split is the whole point of the three arguments: the title
%% page lists a committee one entry per LINE, so it can only afford an
%% abbreviation, while the approval page gives each member a block and
%% can spell the institution out. Passing the same text twice is legal
%% and simply prints it in both places.
%%
%% All three are mandatory in all three degrees, deliberately. Pregrado
%% has no approval page, so #3 is declared and never typeset -- but a
%% command whose arity depended on degree= would be a trap far worse
%% than one unused argument.
%%
%% #2 and #3 may be left EMPTY ({}); each one then drops its own
%% element rather than printing a stray dash or a blank line.
\newcommand{\advisor}[3]{%
  \gdef\pucv@advisor{#1}%
  \gdef\pucv@advisorshort{#2}%
  \gdef\pucv@advisorfull{#3}%
}
%% Pregrado only; REPEATABLE -- multiple calls add one correferente each.
%% Warns and ignores the call if used for master/phd
%% (use \addcodirector for a co-director of a postgrad thesis).
\newcounter{pucv@corecount}
\setcounter{pucv@corecount}{0}

\newcommand{\correferente}[3]{%
  \ifpucv@bachelor
    \stepcounter{pucv@corecount}%
    \expandafter\gdef\csname pucv@core@\thepucv@corecount @name\endcsname{#1}%
    \expandafter\gdef\csname pucv@core@\thepucv@corecount @short\endcsname{#2}%
    \expandafter\gdef\csname pucv@core@\thepucv@corecount @full\endcsname{#3}%
  \else
    \ClassWarning{pucvthesis}{%
      \string\correferente\space is ignored for degree=master/phd;
      use \string\addcodirector\space instead}%
  \fi
}
\newcommand{\pucv@foreachcore}[2]{%
  \ifnum#1>\value{pucv@corecount}\else
    #2{#1}%
    \expandafter\pucv@foreachcore
      \expandafter{\the\numexpr#1+1\relax}{#2}%
  \fi
}
\newcommand{\pucv@corename}[1]{\csname pucv@core@#1@name\endcsname}

\newcommand{\degreeyear}[1]{\gdef\pucv@year{#1}}

\gdef\pucv@title{[T\'{i}tulo de la Tesis]}
\gdef\pucv@author{[Nombre del Autor]}
\ifpucv@bachelor
  \gdef\pucv@advisor{[Profesor Gu\'{i}a]}
\else
  \gdef\pucv@advisor{[Director de Tesis]}
\fi
%% Empty rather than a placeholder: an unset affiliation should print
%% nothing at all, not "[Afiliacion]" on the front page of a thesis.
\gdef\pucv@advisorshort{}
\gdef\pucv@advisorfull{}
\gdef\pucv@year{\the\year}

%%------------------------------------------------------------
%% 13b. DEGREE MONTH  (optional)
%%
%% \degreemonth is optional: left unset, the date on the title and
%% signature pages stays the bare year, exactly as before.
%%
%% The argument may be a month NUMBER (1-12, leading zero allowed),
%% which is rendered in the document language, or free text, which is
%% typeset verbatim. So all three of these give "Marzo de 2024" in a
%% Spanish document:
%%
%%   \degreemonth{3}   \degreemonth{03}   \degreemonth{Marzo}
%%
%% A number is the portable form -- it follows lang= automatically, so
%% the same preamble is correct in either language. The month name is
%% resolved once, here at call time, rather than at typesetting time.
%%
%% Capitalised on purpose: RAE orthography lowercases Spanish month
%% names in running text, but thesis covers capitalise them. Pass the
%% name verbatim (\degreemonth{marzo}) to override.
%%------------------------------------------------------------
\newcommand{\pucv@setmonth}[2]{%
  \ifpucv@spanish\gdef\pucv@str@month{#1}\else\gdef\pucv@str@month{#2}\fi
}
\newcommand{\pucv@trymonth}[3]{%
  %% #1 = number, #2 = Spanish name, #3 = English name.
  %% Both spellings are tested; "01".."09" are as likely as "1".."9",
  %% and for 10-12 the "0#1" probe simply never matches.
  \ifdefstring{\pucv@month}{#1}{\pucv@setmonth{#2}{#3}}{}%
  \ifdefstring{\pucv@month}{0#1}{\pucv@setmonth{#2}{#3}}{}%
}
\newcommand{\degreemonth}[1]{%
  \gdef\pucv@month{#1}%
  \gdef\pucv@str@month{#1}%   free text: kept verbatim unless a probe hits
  \pucv@trymonth{1}{Enero}{January}%
  \pucv@trymonth{2}{Febrero}{February}%
  \pucv@trymonth{3}{Marzo}{March}%
  \pucv@trymonth{4}{Abril}{April}%
  \pucv@trymonth{5}{Mayo}{May}%
  \pucv@trymonth{6}{Junio}{June}%
  \pucv@trymonth{7}{Julio}{July}%
  \pucv@trymonth{8}{Agosto}{August}%
  \pucv@trymonth{9}{Septiembre}{September}%
  \pucv@trymonth{10}{Octubre}{October}%
  \pucv@trymonth{11}{Noviembre}{November}%
  \pucv@trymonth{12}{Diciembre}{December}%
}
\gdef\pucv@month{}       % empty = the date is the year alone
\gdef\pucv@str@month{}

%% The date as printed on the title and signature pages:
%%   month unset   -> "2024"
%%   spanish       -> "Marzo de 2024"
%%   english       -> "March 2024"
\newcommand{\pucv@date}{%
  \ifdefempty{\pucv@month}{}{%
    \pucv@str@month
    \ifpucv@spanish\space de\space\else\space\fi
  }%
  \pucv@year
}

%%------------------------------------------------------------
%% 14. EXAMINER AND CO-DIRECTOR LIST MANAGEMENT
%%------------------------------------------------------------
\newcounter{pucv@examcount}
\setcounter{pucv@examcount}{0}

%% {name}{short affiliation}{full affiliation} -- the same three fields
%% as \advisor, see section 13. Short goes on the title page, full on
%% the approval page; either may be empty.
%%
%% There is no ROLE field any more. It used to hold free text such as
%% "Internal Member, PUCV" or "External Member, MIT", which mixed two
%% different things -- a standing inside the committee and an
%% institution -- into one string, and then printed that same string on
%% both pages. Internal/external is not a distinction the faculty
%% records on the cover, so the field was removed rather than repurposed.
\newcommand{\addexaminator}[3]{%
  \stepcounter{pucv@examcount}%
  \expandafter\gdef\csname pucv@exam@\thepucv@examcount @name\endcsname{#1}%
  \expandafter\gdef\csname pucv@exam@\thepucv@examcount @short\endcsname{#2}%
  \expandafter\gdef\csname pucv@exam@\thepucv@examcount @full\endcsname{#3}%
}

\newcommand{\pucv@foreachexam}[2]{%
  \ifnum#1>\value{pucv@examcount}\else
    #2{#1}%
    \expandafter\pucv@foreachexam
      \expandafter{\the\numexpr#1+1\relax}{#2}%
  \fi
}

%% Field accessors. \csname expands its body, so an index built with
%% \number\numexpr resolves before the name is assembled -- which is
%% what lets the pair loop below reach entry #1+1 without \edef.
\newcommand{\pucv@examname}[1]{\csname pucv@exam@#1@name\endcsname}
%% No accessors for @short and @full. Both are printed through an
%% emptiness test (\ifcsempty, section 14b) that needs the macro's NAME,
%% not its expansion, so every call site builds "pucv@exam@N@short" as a
%% string instead. An accessor returning the text would only be usable
%% by code that skips the test -- removed rather than left as a second,
%% wrong way to reach the same field.

%% Co-directors of postgrad theses (master/phd only; repeatable).
%% Same three-field convention as \advisor and \addexaminator.
%% On the approval page each co-director carries a role label
%% (\pucv@str@codirector), full-width, like the advisor.
%% On the title page they appear between the advisor and the committee.
\newcounter{pucv@codircount}
\setcounter{pucv@codircount}{0}

\newcommand{\addcodirector}[3]{%
  \ifpucv@bachelor
    \ClassWarning{pucvthesis}{%
      \string\addcodirector\space is ignored for degree=bachelor;
      use \string\correferente\space instead}%
  \else
    \stepcounter{pucv@codircount}%
    \expandafter\gdef\csname pucv@codir@\thepucv@codircount @name\endcsname{#1}%
    \expandafter\gdef\csname pucv@codir@\thepucv@codircount @short\endcsname{#2}%
    \expandafter\gdef\csname pucv@codir@\thepucv@codircount @full\endcsname{#3}%
  \fi
}
\newcommand{\pucv@foreachcodir}[2]{%
  \ifnum#1>\value{pucv@codircount}\else
    #2{#1}%
    \expandafter\pucv@foreachcodir
      \expandafter{\the\numexpr#1+1\relax}{#2}%
  \fi
}
\newcommand{\pucv@codirname}[1]{\csname pucv@codir@#1@name\endcsname}

%%------------------------------------------------------------
%% 14b. TWO-COLUMN COMMITTEE LAYOUT  (approval page only)
%%
%% Above \c@pucv@maxonecol examiners the APPROVAL page pairs its
%% signature slots into two columns. Raise the counter to force one
%% column, or set it to 0 to force two always.
%%
%% Why only the approval page. Both pages overflow with a large
%% committee, but only one of them is helped by columns:
%%
%%   approval page — a block is 3 lines tall (name, school,
%%     university) plus the gap below it. Pairing halves the number of
%%     rows and halves the height.
%%
%%     The trade-off changed when the blocks gained their full
%%     affiliation: a half-width column is ~200pt, and a spelled-out
%%     university line is about that wide, so paired blocks sit on the
%%     edge of wrapping. Columns still buy more than they cost here --
%%     unlike on the title page -- but the threshold below was
%%     re-measured rather than inherited.
%%
%%   title page — an entry is ONE line, "Name --- Abbrev" inline. Half
%%     a page is too narrow for that, so the role drops under the
%%     name and every entry becomes 2 lines. Five members go from 5
%%     lines in one column to 3 rows x 2 lines = 6 in two. Measured,
%%     not assumed: at 5 examiners the one-column title page fits and
%%     the two-column one does NOT. Columns there are a pessimisation,
%%     so the title page stays single-column at every size and buys
%%     its room from shrinkable vertical space instead (section 15).
%%
%% The overflow this guards against is silent -- a page that spills
%% its closing date line onto a page of its own reports no overfull
%% \vbox -- so it is only ever caught by looking at the output.
%%------------------------------------------------------------
%% Re-measured after the signature rules were dropped and the blocks
%% gained their full affiliation. One column now holds the advisor plus
%% FIVE examiners; at six it overflows, and two columns carry it from
%% there. It was 4, which sent a five-member committee into two columns
%% one member too early -- and columns are not free here: a spelled-out
%% "Pontificia Universidad Catolica de Valparaiso" wraps in a half-width
%% column, so every paired block costs a fourth line. Prefer one column
%% wherever it fits.
\newcounter{pucv@maxonecol}
\setcounter{pucv@maxonecol}{5}

\newif\ifpucv@twocol
\newcommand{\pucv@setcolmode}{%
  \ifnum\value{pucv@examcount}>\value{pucv@maxonecol}\relax
    \pucv@twocoltrue
  \else
    \pucv@twocolfalse
  \fi
}

%% Walk the examiners two at a time. Used by the APPROVAL page only,
%% so the field passed through is the FULL affiliation, never the short
%% one -- the title page never pairs anything.
%%   #1 = starting index
%%   #2 = renderer for a full pair, taking {name}{affilcs}{name}{affilcs}
%%   #3 = renderer for an odd trailing entry, taking {name}{affilcs}
%% "affilcs" is the NAME OF the macro holding the affiliation, not its
%% text -- see \pucv@nameshort below for why the distinction matters.
%% An odd committee therefore ends with one full-width centered entry
%% rather than a half-empty row.
\newcommand{\pucv@foreachexampair}[3]{%
  \ifnum#1>\value{pucv@examcount}\else
    \ifnum\numexpr#1+1\relax>\value{pucv@examcount}\relax
      #3{\pucv@examname{#1}}{pucv@exam@#1@full}%
    \else
      #2{\pucv@examname{#1}}{pucv@exam@#1@full}%
        {\pucv@examname{\number\numexpr#1+1\relax}}%
        {pucv@exam@\number\numexpr#1+1\relax @full}%
    \fi
    \expandafter\pucv@foreachexampair
      \expandafter{\the\numexpr#1+2\relax}{#2}{#3}%
  \fi
}

%% Two minipages side by side, 0.46+0.04+0.46 = 0.96\linewidth, left
%% for the enclosing \centering to centre as one line.
%%
%% NOT \hfill between them: under \centering the surrounding \leftskip
%% and \rightskip are themselves 1fil, so an \hfill would share the
%% slack with them three ways and pull the columns off-centre. A rigid
%% \hspace cannot.
\newcommand{\pucv@twoup}[2]{%
  \begin{minipage}[t]{0.46\linewidth}\centering#1\end{minipage}%
  \hspace{0.04\linewidth}%
  \begin{minipage}[t]{0.46\linewidth}\centering#2\end{minipage}%
  \par
}

%%---- title page renderer ------------------------------------
%% "Name --- SHORT" on one line. ALWAYS one column, at any committee
%% size -- see the note above on why two columns cannot help here.
%%
%% The short affiliation is what keeps this to one line; the full one
%% would wrap and double the height of the block, which is exactly the
%% overflow section 14b exists to avoid. The dash and the abbreviation
%% are dropped together when the field is empty, so an entry with no
%% affiliation prints as a bare name rather than "Name ---".
%%
%% #2 is the NAME OF the macro holding the short affiliation, not the
%% macro itself. That is not a style choice: \ifblank does not expand its
%% argument, so testing \pucv@advisorshort directly reports "not blank"
%% for the control sequence whatever is behind it, and an unset
%% affiliation printed a bare trailing dash. \ifcsempty builds the name
%% and looks at the body, which is the test actually wanted here.
%%
%% UPRIGHT, not italic. The abbreviation used to be \itshape, inherited
%% from the role text it replaced -- a role is a description of a person
%% and reads as an aside, but an institution is a proper name and does
%% not. It also put the whole page out of step with itself: nothing else
%% in the title-page stack is italic, and the .docx never italicised this
%% either, so the two formats disagreed. The em dash already separates
%% the two fields; the change in shape was doing nothing the dash was not.
%% The role line on the APPROVAL page stays italic -- it really is a role.
\newcommand{\pucv@nameshort}[2]{%
  #1\ifcsempty{#2}{}{\enspace{---}\enspace\csname #2\endcsname}%
}
\newcommand{\pucv@titleexam}[1]{%
  \pucv@nameshort{\pucv@examname{#1}}{pucv@exam@#1@short}\\[2pt]%
}
%% Same renderer for correferentes (pregrado) and co-directors (postgrado)
%% on the title page.
\newcommand{\pucv@titlecore}[1]{%
  \pucv@nameshort{\pucv@corename{#1}}{pucv@core@#1@short}\\[2pt]%
}
\newcommand{\pucv@titlecodir}[1]{%
  \pucv@nameshort{\pucv@codirname{#1}}{pucv@codir@#1@short}\\[2pt]%
}

%% Separation BETWEEN member blocks on the approval page. Deliberately
%% GLUE, not a rigid length:
%%
%%   plus  — with a small committee the blocks spread down the page
%%           instead of huddling under the degree line;
%%   minus — with a large one they compress before the page overflows.
%%
%% The stretch component is smaller than the closing \vfill's, so slack
%% still pools at the bottom rather than inflating every gap.
%%
%% It used to be 1.3cm, and that was not separation: it was blank space
%% left above each rule for a handwritten signature. The signatures are
%% collected on a separate institutional form, so the rules went (see
%% \pucv@memberblock below) and this became an ordinary gap between
%% blocks -- 0.55cm, about a third of what it was. Each block is now
%% taller (name + affiliation lines instead of name + role), so the two
%% changes roughly cancel and the page holds a similar committee.
\newlength{\pucv@sigskip}
\setlength{\pucv@sigskip}{0.55cm plus 0.25fil minus 0.2cm}

%% Leading INSIDE one block. The document is \onehalfspacing, which is
%% right for running prose and much too airy for a three-line stack of
%% name / school / university -- it made one member read as three
%% unrelated lines. \singlespacing pulls the block together so it reads
%% as one unit, which is what makes \pucv@sigskip legible as the
%% boundary between members.
\newcommand{\pucv@blockspacing}{\singlespacing}

%% The content of one approval-page block, with NO trailing space, so
%% it can be stacked or dropped into a minipage. Vertical space between
%% blocks is added by the callers below, never here: a \vspace at the
%% end of a minipage is discarded.
%%
%%   #1 name           -- always printed
%%   #2 affiliation    -- full form, may contain \\; dropped if empty
%%                        (as the NAME OF the macro holding it, see
%%                        \pucv@nameshort -- it is dropped when that
%%                        macro is empty)
%%   #3 role label     -- "Director de Tesis" for the advisor, and
%%                        literally EMPTY for every committee member --
%%                        so \ifblank is the right test for this one
%%
%% Shared by the advisor and by every committee member, so the
%% supervisor's block is identical to the examiners' apart from that
%% last line -- the whole point of listing them together.
%%
%% There is NO signature rule. The page identifies who approves the
%% thesis; the signatures themselves go on a separate institutional
%% form, so a rule here would be an empty gesture taking a centimetre
%% of vertical space per member. Removed rather than left as decoration,
%% per the convention in this file -- which is also why \pucv@sigrulefrac
%% is gone: nothing measured a rule any more.
%%
%% Committee members pass an empty #3 on purpose. The old field held
%% free text like "Internal Member, PUCV"; internal/external is not a
%% distinction the cover records, and the institution is already on the
%% affiliation line above. See \addexaminator in section 14.
\newcommand{\pucv@memberblock}[3]{%
  {\pucv@blockspacing
    {\small #1\par}%
    \ifcsempty{#2}{}{{\small\csname #2\endcsname\par}}%
    \ifblank{#3}{}{{\small\itshape #3\par}}%
  }%
}

%% One block across the full width — the advisor, a small committee,
%% or the odd trailing member of a large one.
\newcommand{\pucv@sigslot}[3]{%
  \pucv@memberblock{#1}{#2}{#3}%
  \vspace{\pucv@sigskip}%
}

%% Committee members never carry a role line, so the two renderers the
%% pair loop calls take {name}{affiliation} and pass an empty third.
\newcommand{\pucv@sigslotexam}[2]{\pucv@sigslot{#1}{#2}{}}

\newcommand{\pucv@sigexam}[1]{%
  \pucv@sigslot{\pucv@examname{#1}}{pucv@exam@#1@full}{}%
}
%% Co-director block: carries a role label like the advisor, full-width.
\newcommand{\pucv@sigcodir}[1]{%
  \pucv@sigslot{\pucv@codirname{#1}}{pucv@codir@#1@full}{\pucv@str@codirector}%
}

%% Two blocks side by side.
\newcommand{\pucv@sigrow}[4]{%
  \pucv@twoup
    {\pucv@memberblock{#1}{#2}{}}%
    {\pucv@memberblock{#3}{#4}{}}%
  \vspace{\pucv@sigskip}%
}

%%------------------------------------------------------------
%% 15.  \maketitlepage
%%
%% Fully centered, no colors, no decorative rules — a plain
%% typographic approach.
%%
%%  [University name, \large, centered]
%%  [School name, \normalsize, centered]
%%  [Location, \normalsize, centered]
%%  [PUCV logo, 0.375\textwidth, centered]
%%  [Thesis title, \Large\bfseries, centered]
%%  [Author name, \large, centered]
%%  [Degree statement + advisor + committee, \small, centered]
%%  [vfill]
%%  [Year, \normalsize, centered]
%%------------------------------------------------------------
\newcommand{\maketitlepage}{%
  \ifpucv@bachelor
    \ifnum\value{pucv@examcount}>0\relax
      \ClassWarning{pucvthesis}{%
        \string\addexaminator\space is ignored for degree=bachelor;
        use \string\correferente\space instead}%
    \fi%
  \fi
  \newgeometry{margin=1.1in}%
  \begin{titlepage}%
    \thispagestyle{empty}%
    \centering%
    {\large\pucv@str@university\par}%
    \vspace{2pt}%
    {\normalsize\pucv@str@school\par}%
    \vspace{2pt}%
    {\normalsize\pucv@str@location\par}%
    %% Every gap below the header is shrinkable. The title page has no
    %% column trick available to it (section 14b), so this is the only
    %% thing standing between a large committee and a silent overflow:
    %% ~2.5cm of total give, worth about three committee lines.
    %% Ordinary title pages never use it and look exactly as before.
    \vspace{1cm minus 0.35cm}%
    \includegraphics[width=0.375\textwidth]{logos_pucv/Escudo_PUCV-2016__Perfil Redes TW_FB}\par%
    \vspace{1.0cm minus 0.35cm}%
    {\Large\bfseries\pucv@title\par}%
    \vspace{1.5cm minus 0.6cm}%
    {\large\pucv@author\par}%
    \ifx\pucv@secondauthor\@empty\else
      {\large\pucv@secondauthor\par}%
    \fi%
    \vspace{1.5cm minus 0.6cm}%
    {\small%
      \pucv@str@degreepreamble\\%
      \bfseries%
        \ifpucv@bachelor\pucv@str@degreebachelor\fi%
        \ifpucv@master  \pucv@str@degreemaster\fi%
        \ifpucv@phd     \pucv@str@degreephd\fi%
      \par%
    }%
    \vspace{1.5cm minus 0.6cm}%
    {\small%
      %% Everyone on this page is "Name --- SHORT AFFILIATION": the
      %% supervisor through \pucv@nameshort exactly like each examiner,
      %% so the three roles differ only in their label. The FULL
      %% affiliation belongs to the approval page (section 16); putting
      %% it here would wrap every entry onto a second line and eat the
      %% shrink this page depends on.
      \textbf{\pucv@str@advisor:}\enspace
        \pucv@nameshort{\pucv@advisor}{pucv@advisorshort}\par%
      \ifpucv@bachelor
        %% Pregrado: profesor guia + correferentes (optional, repeatable).
        \ifnum\value{pucv@corecount}>0\relax
          \vspace{8pt}%
          \textbf{\pucv@str@correferente:}\par%
          \vspace{4pt}%
          \pucv@foreachcore{1}{\pucv@titlecore}%
        \fi%
      \else
        %% Postgrado: co-directors (optional) then committee (optional).
        \ifnum\value{pucv@codircount}>0\relax
          \vspace{8pt}%
          \textbf{\pucv@str@codirector:}\par%
          \vspace{4pt}%
          \pucv@foreachcodir{1}{\pucv@titlecodir}%
        \fi%
        \ifnum\value{pucv@examcount}>0\relax
          \vspace{8pt}%
          \textbf{\pucv@str@committee:}\par%
          \vspace{4pt}%
          %% Always one column here -- see section 14b.
          \pucv@foreachexam{1}{\pucv@titleexam}%
        \fi%
      \fi
    }%
    \vfill%
    {\normalsize\pucv@date\par}%
  \end{titlepage}%
  \restoregeometry%
}

%%------------------------------------------------------------
%% 16.  \makesignaturepage  (master / phd only)
%%
%% Composed as an echo of \maketitlepage: same centered stack, same
%% strings, same \newgeometry. Only the logo is dropped, and the
%% vertical space it occupied is what pays for the signature slots.
%%
%%  [University name, \large, centered]
%%  [School name, \normalsize, centered]
%%  [Location, \normalsize, centered]
%%  [Thesis title, \Large\bfseries, centered]   <- as on the title page
%%  [Author name, \large, centered]
%%  [Degree statement, \small, centered]
%%  ["Aprobada por:" / "Approved by:", \small\bfseries, centered]
%%  [Block: advisor    — name / full affiliation / role label]
%%  [Block: one per committee member — name / full affiliation]
%%  [vfill]
%%  [Date, centered]                            <- date only, no location
%%
%% There is deliberately NO "Pagina de Aprobacion" heading and no
%% rule beneath it. The page is meant to read as the title page with
%% the approving parties named under it, not as a separate
%% administrative form -- which is also why \pucv@str@sigpageheader no
%% longer exists in section 7.
%%
%% NO SIGNATURE RULES EITHER, and that is what this page is for now.
%% It used to leave ~1.3cm of blank above a rule per person. The
%% signatures are collected on a separate institutional form, so the
%% rules named a ceremony that never happens on this sheet while
%% costing the most vertical space on it. What replaced them is
%% information: each person's FULL affiliation, spelled out on its own
%% line(s) under the name -- the field the title page can only afford
%% to abbreviate. See \pucv@memberblock in section 14b.
%%
%% The advisor is rendered through the same \pucv@sigslot as the
%% examiners, labelled with \pucv@str@advisor, so it says "Director
%% de Tesis" or "Profesor Guia" according to the degree, exactly as
%% on the title page. It is the only block that carries such a label.
%%------------------------------------------------------------
\newcommand{\makesignaturepage}{%
  \ifpucv@bachelor
    \ClassWarning{pucvthesis}{%
      \string\makesignaturepage\space is not applicable for
      bachelor's degree and has been omitted%
    }%
  \else
    \clearpage
    \newgeometry{margin=1.1in}%
    \thispagestyle{empty}%
    {%
      \setlength{\parindent}{0pt}%
      \centering%
      {\large\pucv@str@university\par}%
      \vspace{2pt}%
      {\normalsize\pucv@str@school\par}%
      \vspace{2pt}%
      {\normalsize\pucv@str@location\par}%
      %% Shrinkable for the same reason as on the title page: a long,
      %% three-line title used to push a four-examiner approval page
      %% over the edge while a two-line one fitted.
      \vspace{1.2cm minus 0.45cm}%
      {\Large\bfseries\pucv@title\par}%
      \vspace{0.9cm minus 0.3cm}%
      {\large\pucv@author\par}%
      \vspace{0.9cm minus 0.3cm}%
      {\small%
        \pucv@str@degreepreamble\\%
        \bfseries%
          \ifpucv@master\pucv@str@degreemaster\fi%
          \ifpucv@phd   \pucv@str@degreephd\fi%
        \par%
      }%
      %% Shrinkable too, so a large committee compresses this gap
      %% before it compresses the blocks below.
      \vspace{1.1cm minus 0.45cm}%
      %% "Aprobada por:" / "Approved by:" heads the whole approving
      %% group, the advisor included -- he or she is the first entry
      %% below, not a separate case. It sits above the first block, not
      %% between the advisor and the committee, for exactly that reason.
      %%
      %% This is the ONE heading on the page. The removed
      %% \pucv@str@sigpageheader was different: it titled the SHEET
      %% ("Pagina de Aprobacion"), which made it read as an
      %% administrative form. This one labels a list.
      {\small\bfseries\pucv@str@approvedby:\par}%
      \vspace{0.5cm minus 0.2cm}%
      %% The advisor always keeps a full-width block, even in two-column
      %% mode: pairing the supervisor next to an examiner would flatten
      %% a distinction the title page makes.
      %%
      %% The advisor AND each co-director carry a role label (the advisor
      %% gets \pucv@str@advisor; each co-director gets \pucv@str@codirector).
      %% Both appear full-width, before the committee. Committee members
      %% close with their affiliation only.
      \pucv@sigslot{\pucv@advisor}{pucv@advisorfull}{\pucv@str@advisor}%
      %% Co-directors (if any) each carry their role label, full-width.
      \ifnum\value{pucv@codircount}>0\relax
        \pucv@foreachcodir{1}{\pucv@sigcodir}%
      \fi%
      \ifnum\value{pucv@examcount}>0\relax
        \pucv@setcolmode
        \ifpucv@twocol
          \pucv@foreachexampair{1}{\pucv@sigrow}{\pucv@sigslotexam}%
        \else
          \pucv@foreachexam{1}{\pucv@sigexam}%
        \fi
      \fi%
      \vfill%
      %% The date alone, with no "Valparaiso, Chile" before it: the
      %% location already appears in this page's own header block, three
      %% lines under the university, so repeating it at the foot was
      %% saying it twice on one page. The title page closes the same way.
      {\small\pucv@date\par}%
    }%
    \clearpage
    \restoregeometry%
  \fi
}

%%------------------------------------------------------------
%% 17. CONVENIENCE FRONTMATTER ENVIRONMENTS
%%------------------------------------------------------------
\newcommand{\makededicationpage}[1]{%
  \clearpage%
  \thispagestyle{empty}%
  \vspace*{\fill}%
  \begin{flushright}%
    \itshape #1%
  \end{flushright}%
  \vspace*{\fill}%
  \clearpage%
}

\newenvironment{pucvabstract}{%
  \chapter*{\pucv@str@abstract}%
  \phantomsection%
  \addcontentsline{toc}{chapter}{\pucv@str@abstract}%
}{}

%% The two "other language" summaries are mirror images of each other,
%% and both wrap their body in babel's otherlanguage so hyphenation and
%% \figurename-style strings follow the text, not the document default:
%%
%%   spanish document -> pucvabstract  = "Resumen",  pucvabstracten
%%   english document -> pucvabstract  = "Abstract", pucvresumen
%%
%% Both headings are fixed strings, never translated -- an "Abstract"
%% inside a Spanish thesis is still headed "Abstract".
\newenvironment{pucvabstracten}{%
  \chapter*{\pucv@str@abstracten}%
  \phantomsection%
  \addcontentsline{toc}{chapter}{\pucv@str@abstracten}%
  \begin{otherlanguage}{english}%
}{%
  \end{otherlanguage}%
}

%% Spanish summary for an English thesis (degree=phd always, and
%% degree=master under lang=english). Both language branches load
%% babel with spanish available, so the switch is always valid.
\newenvironment{pucvresumen}{%
  \chapter*{\pucv@str@resumen}%
  \phantomsection%
  \addcontentsline{toc}{chapter}{\pucv@str@resumen}%
  \begin{otherlanguage}{spanish}%
}{%
  \end{otherlanguage}%
}

\newenvironment{pucvacknowledgements}{%
  \chapter*{\pucv@str@acknowledgements}%
  \phantomsection%
  \addcontentsline{toc}{chapter}{\pucv@str@acknowledgements}%
}{}

%%------------------------------------------------------------
%% 17b. ABBREVIATIONS / GLOSSARY
%%
%%   \begin{pucvabbreviations}
%%     \abbrev{MPC}{Model Predictive Control}
%%     \abbrev{THD}{Total Harmonic Distortion}
%%   \end{pucvabbreviations}
%%
%% A plain two-column list rather than a tabular, so a long list
%% breaks across pages by itself and a long definition wraps into a
%% hanging-indented block instead of overflowing the margin.
%%
%% The term column is \pucvabbrevwidth wide; widen it from the
%% document preamble when the acronyms are long:
%%
%%   \setlength{\pucvabbrevwidth}{9em}
%%
%% This is deliberately NOT the glossaries package: no \gls markup, no
%% extra build step, no sorting -- entries appear in the order written.
%% Load glossaries in main.tex instead if you need those.
%%------------------------------------------------------------
\newlength{\pucvabbrevwidth}
\setlength{\pucvabbrevwidth}{6em}

\newenvironment{pucvabbreviations}{%
  \chapter*{\pucv@str@abbreviations}%
  \phantomsection%
  \addcontentsline{toc}{chapter}{\pucv@str@abbreviations}%
  \begin{list}{}{%
    \setlength{\labelwidth}{\pucvabbrevwidth}%
    \setlength{\leftmargin}{\pucvabbrevwidth}%
    \addtolength{\leftmargin}{\labelsep}%
    \setlength{\itemsep}{4pt}%
    \setlength{\parsep}{0pt}%
    \setlength{\topsep}{6pt}%
    %% \hfil, not \hfill: flush left inside the label box, and the box
    %% is allowed to overrun when a term is wider than \labelwidth.
    \renewcommand{\makelabel}[1]{\bfseries##1\hfil}%
  }%
}{%
  \end{list}%
}

\newcommand{\abbrev}[2]{\item[#1] #2}

%%------------------------------------------------------------
%% 18. HYPERREF PDF METADATA
%%------------------------------------------------------------
\AtBeginDocument{%
  \hypersetup{%
    pdftitle    = {\pucv@title},%
    pdfauthor   = {\pucv@author
                   \ifx\pucv@secondauthor\@empty\else
                     , \pucv@secondauthor
                   \fi},%
    pdfsubject  = {PUCV -- Escuela de Ingenier\'{i}a El\'{e}ctrica},%
    pdfproducer = {pdfLaTeX + pucvthesis.cls},%
  }%
}
