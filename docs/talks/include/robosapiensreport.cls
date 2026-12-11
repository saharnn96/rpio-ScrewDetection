%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% robosapiensreport.cls
% Template for RoboSapiens Report (e.g. deliverable, tech note)
% Peter Gorm Larsen, 2023
% Thomas Wright,     2024
%
% USAGE:
% \documentclass[a4paper, 12pt, twoside]{robosapiensreport}
% \reportnumber{DXX}
% \reporttitle{Report on xxxx}
% \status{Public Document}
% \submissiondate{31 January 2024}
% \contributors{
%    Peter Gorm Larsen & AU
% }
% \editors{
%    Peter Gorm Larsen & AU
% }
% \reviewers{Peter Gorm Larsen & AU}

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

\NeedsTeXFormat{LaTeX2e}\relax
\ProvidesClass{include/robosapiensreport}[2023/01/08 RoboSapiens Report Template]

% \RequirePackage{fontspec}
% \setmainfont[
% Path           = ./include/fonts/,
% Extension      = .ttf,
% Ligatures      = TeX
% ]{Gotham-Light}

%%Add [final] option to the report class to switch between draft and final version of the report
\newif\iffinalversion						%Define new if
\finalversionfalse							%Default value is false
\DeclareOption{final}{\finalversiontrue}	%Set to true if final option is given
% Add [lineno] option to the report class to add line numbers to each text line
\newif\iflineno								%Define new if
\linenotrue                                  %Default value is true
\DeclareOption{lineno}{\linenotrue}			%Set to true if option is given
% Add [narrowmargin] option to the report class to use narrow margins
% \newif\ifnarrowmargin								%Define new if
% \narrowmarginfalse                                 %Default value is true
% \DeclareOption{narrowmargin}{\narrowmargintrue}			%Set to true if option is given


%%%% Load class article and redefine \maketitle after
%%%% declaring all the options
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass{article}

%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%% Requiring Packages%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%


%\RequirePackage[T1]{fontenc}
\RequirePackage{ifthen}

%%%% Require package for display URL; use {hyperref} instead of {url} %%%%
\RequirePackage{hyperref}

%%%% Require graphicx for various images %%%%
\RequirePackage{graphicx}

%%%% Require color %%%%
\RequirePackage[RGB]{xcolor}

\selectcolormodel{natural}
\RequirePackage{ninecolors}
\selectcolormodel{rgb}
\RequirePackage{tabularray}

%%%% Require fancy header %%%%
\RequirePackage{fancyhdr}

%%%% Require table colour package for version history table %%%%
\RequirePackage{colortbl}

\RequirePackage{tcolorbox}

\RequirePackage{tabularx}	% Adds possibility to maximize the width of columns (and enables word wrap)

\RequirePackage{sectsty} % Restyling section headings

\RequirePackage{titlesec}

% \renewcommand{\sfdefault}{phv}
% \renewcommand{\familydefault}{\sfdefault}


%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Conditional package includes dependent on the class options
%%%%%%%%%%%%%%%%%%%%%%%%%%%
\iffinalversion
  % Process final version stuff
\else
  % Process options for the draft mode
  \iflineno
    \RequirePackage{lineno}	% Show line numbers for reviewing purposes (Ubuntu: texlive-humanities package)
    \linenumbers[1]
  \fi % lineno
\fi % finalversion
% \ifnarrowmargin
% Process narrow margins
% \usepackage[left=1.0in, right=1.0in, top=1.0in, bottom=1.0in]{geometry}
% \else
% Equalise the margins with the ISDI style
\usepackage[left=2cm, right=2cm, top=2.0cm, bottom=3cm]{geometry}
% \fi % narrowmargins

% Font setup
\RequirePackage{fontspec}
% \setmainfont[
%   Path           = ./include/fonts/,
%   Extension      = .ttf,
%   Ligatures      = TeX
% ]{Gotham-Light}
\setmainfont[
  Path           = ./include/fonts/,
  Extension      = .ttf,
  Ligatures      = TeX,
  UprightFont    = *-Light,
  BoldFont       = *-Bold,
  ItalicFont       = *-LightItalic,
]{Gotham}
\setsansfont[
  Path           = ./include/fonts/,
  Extension      = .ttf,
  Ligatures      = TeX,
  UprightFont    = *-Light,
  BoldFont       = *-Bold,
  ItalicFont       = *-LightItalic,
]{Gotham}
\newfontfamily{\robosapiensblack}[
  Path           = ./include/fonts/,
  Extension      = .ttf,
  Ligatures      = TeX,
  UprightFont    = *-Black,
  BoldFont       = *-Black,
  ItalicFont       = *-BlackItalic,
]{Gotham}

%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%% Defining variables%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%

%%%% Various variables %%%%
\newcommand{\robosapiens@reportnumber}{Document Number}
\newcommand{\reportnumber}[1]{\renewcommand{\robosapiens@reportnumber}{#1}}
\newcommand{\robosapiens@workpackage}{}
\newcommand{\workpackage}[1]{\renewcommand{\robosapiens@workpackage}{#1}}
\newcommand{\robosapiens@reporttitle}{Document Title}
\newcommand{\reporttitle}[1]{\renewcommand{\robosapiens@reporttitle}{#1}}
\newcommand{\robosapiens@shortreporttitle}{Short Document Title}
\newcommand{\shortreporttitle}[1]{\renewcommand{\robosapiens@shortreporttitle}{#1}}
\newcommand{\robosapiens@reportstatus}{Document Status}
\newcommand{\reportstatus}[1]{\renewcommand{\robosapiens@reportstatus}{#1}}
\newcommand{\robosapiens@duemonth}{MX}
\newcommand{\duemonth}[1]{\renewcommand{\robosapiens@duemonth}{#1}}
\newcommand{\robosapiens@submissiondate}{Submission date}
\newcommand{\submissiondate}[1]{\renewcommand{\robosapiens@submissiondate}{#1}}

%%%%% Optional variables %%%%%
\newcommand{\robosapiens@editors}{Document Editors}
\newcommand{\editors}[1]{\renewcommand{\robosapiens@editors}{#1}}
\newcommand{\robosapiens@contributors}{Document Contributors}
\newcommand{\contributors}[1]{\renewcommand{\robosapiens@contributors}{#1}}
\newcommand{\robosapiens@reviewers}{Document Reviewers}
\newcommand{\reviewers}[1]{\renewcommand{\robosapiens@reviewers}{#1}}

% Abstract environment
\renewenvironment{abstract}{%
  \subsection*{\abstractname}%
}

%%%% Determine whether deliverable or technote %%%%
%%%% (from KGP Destecs addition, 2010/10/06) %%%%
\newif\iftechnote
  % default to original behaviour
  \technotefalse
  \newcommand{\doctype}{\iftechnote{Technical Note}\else{Deliverable}\fi}


%%%%%%%%%%%%%%%%%%%%%%%%
%%%% Define colours %%%%
%%%%%%%%%%%%%%%%%%%%%%%%
\definecolor{robosapiensbeige}{RGB}{249, 235, 228}
\definecolor{robosapiensyellow}{RGB}{248, 174, 57}
\definecolor{robosapiensred}{RGB}{237, 52, 26}
\definecolor{robosapiensdarkblue}{RGB}{0, 32, 96}
\definecolor{robosapiensmidblue}{RGB}{68, 114, 196}
\definecolor{robosapienslightblue}{RGB}{94, 200, 224}
\definecolor{robosapiensblack}{RGB}{10, 18, 36}
\definecolor{robosapienslightgray}{RGB}{242, 242, 242}

%%%%%%%%%%%%%%%%%%%%%%
%%%% Style things %%%%
%%%%%%%%%%%%%%%%%%%%%%


%%%% Make paragraphs start on new line, with no indentation %%%%
\RequirePackage[parfill]{parskip}

%%%% Set depth of table of contents %%%%
\setcounter{tocdepth}{2}


%%%% Set change log details %%%%
\def\@changelog{\relax}
% #1: version
% #2: date
% #3: author
% #4: description
\def\addversion#1#2#3#4{
  \expandafter\def\expandafter\@changelog\expandafter{\@changelog
    #1 & #2 & #3 & #4 \\\hline
  }
  \def\robosapiens@docversion{#1}
}

\sectionfont{\color{robosapiensred}\selectfont}
\subsectionfont{\color{robosapiensdarkblue}\selectfont}

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%% Abstract Environment %%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

\renewenvironment{abstract}
{
  \textbf{\Large\color{robosapiensdarkblue}\abstractname}
}
{}

\urlstyle{same}

\renewcommand\tableofcontents{%
  \textbf{\Large\color{robosapiensdarkblue}\contentsname}
  \@mkboth{\MakeUppercase\contentsname}{\MakeUppercase\contentsname}%
  \@starttoc{toc}%
}

\renewenvironment{thebibliography}[1]
{\textbf{\Large\color{robosapiensdarkblue}\refname}
  \@mkboth{\MakeUppercase\refname}{\MakeUppercase\refname}%
  \list{\@biblabel{\@arabic\c@enumiv}}%
  {\settowidth\labelwidth{\@biblabel{#1}}%
    \leftmargin\labelwidth
    \advance\leftmargin\labelsep
    \@openbib@code
    \usecounter{enumiv}%
    \let\p@enumiv\@empty
    \renewcommand\theenumiv{\@arabic\c@enumiv}}%
  \sloppy
  \clubpenalty4000
  \@clubpenalty \clubpenalty
  \widowpenalty4000%
  \sfcode`\.\@m}
{\def\@noitemerr
  {\@latex@warning{Empty `thebibliography' environment}}%
  \endlist}

\renewcommand{\extrarowheight}{1.5ex}
\tcbset{doctab/.style={fonttitle=\bfseries\large,fontupper=\normalsize\sffamily,
      colback=robosapiensyellow,colframe=black,colbacktitle=robosapienslightblue,
      coltitle=black,center title}}

\newcommand{\marginsecnumber}[1]{%
  \makebox[0pt][r]{#1\hspace{6pt}}%
}

\titleformat{\section}
{\color{robosapiensred}\normalfont\Large\bfseries}
{\marginsecnumber\thesection}
{5pt}
{}
% \titleformat{\subsection}
%   {\normalfont\large\bfseries}
%   {\marginsecnumber\thesubsection}
%   {0pt}
%   {}
% \titleformat{\subsubsection}
%   {\normalfont\normalsize\bfseries}
%   {\marginsecnumber\thesubsubsection}
%   {0pt}
%   {}
\titleformat{\paragraph}[runin]
{\normalfont\normalsize\bfseries}
{\marginsecnumber\theparagraph}
{0pt}
{}
\titleformat{\subparagraph}[runin]
{\normalfont\normalsize\bfseries}
{\marginsecnumber\thesubparagraph}
{0pt}
{}

\titlespacing*{\subsection}{0pt}{*3.25}{*1.5}%
%
% \renewcommand\thesection{\arabic{section}}
% \renewcommand\thesubsection{\thesection.\arabic{subsection}}
% \renewcommand\thesubsubsection{\thesubsection.\arabic{subsubsection}}

%%%%%%%%%%%%%%%%%%%%%%%%%
%%%% Defining Header %%%%
%%%%%%%%%%%%%%%%%%%%%%%%%

\fancyhf{}
\pagestyle{fancy}
%Left side of header - include doc number, short title and report status
% \setlength{\headheight}{1.07cm}
\setlength{\headheight}{42.66698pt}
% \setlength{\headheight}{48.77814pt}
% \addtolength{\topmargin}{-6.11116pt}
\setlength{\footskip}{39.6316pt}
\lhead{
  \parbox[][1.07cm][t]{15cm}{
    \sffamily \robosapiens@reportnumber\ -\ \robosapiens@shortreporttitle\ (\robosapiens@reportstatus)}
}
\rhead{\includegraphics[height=1.07cm]{include/RoboSapiensNewLogo}} %robosapiens logo
\renewcommand{\headrulewidth}{0pt} %solid line

\lfoot{\includegraphics[height=1.24cm]{include/eu-funding-logo}}
\rfoot{\thepage}
% \setlength{\headheight}{15pt}
% \renewcommand{\headrulewidth}{0.5pt} %solid line
\clearpage


%%%%%%%%%%%%%%%%%%%%%%%
%%%% Document Info %%%%
%%%%%%%%%%%%%%%%%%%%%%%

%% Change 'titlepage' into a page containing the document information
\def\maketitle{
  \createdocinfo
}

\def\createdocinfo{
  %%%% Title page%%%%
  \thispagestyle{empty}
  \begin{center}
    % \sffamily
    % \includegraphics[width=0.8\textwidth]{include/horizoneurope-logo}\\
    % %   \vfill
    % {\large Project: RoboSapiens}\\[2ex]
    % {\large Grant Agreement: 101133807}\\[2ex]
    % {\large  \textbf{Robo}tic \textbf{S}afe \textbf{A}da\textbf{P}tation \textbf{I}n unpr\textbf{E}cede\textbf{N}ted \textbf{S}ituations}\\
    % \vfill
    \includegraphics[width=.6\textwidth]{include/RoboSapiensFullLogo}\\
    % \vfill
    {\textbf{\color{robosapiensdarkblue}\Large \robosapiens@reportnumber}}\\[2ex]
    {\textbf{\color{robosapiensdarkblue}\Large \robosapiens@reporttitle}}\\[2ex]
    \ifx\robosapiens@workpackage\@empty
      \else
      {\textbf{\color{robosapiensdarkblue}\Large \robosapiens@workpackage}}\\[2ex]
    \fi
    \textbf{\robosapiens@reportstatus}\\[2ex]

    % {\large \doctype\ Number: \robosapiens@reportnumber}\\[2ex]
    % {\large Version: \robosapiens@docversion}\\[2ex]
    % {\large Date: \robosapiens@submissiondate}\\[4ex]
    % \SetTblrInner{rowsep=1ex}
    \vfill
    \begin{tblr}{
        rowspec={|X|X|X|X|X|X|},
        rowsep=1ex,
        colspec={|X|X|},
      }
      \SetColumn{robosapiensmidblue,fg=white,font=\robosapiensblack}
      Grant Agreement    & 101133807                   \\
      Project            & RoboSapiens                 \\
      Deliverable Number & \robosapiens@reportnumber   \\
      Version            & \robosapiens@docversion     \\
      Due Month          & \robosapiens@duemonth       \\
      Date               & \robosapiens@submissiondate
    \end{tblr}
    \vfill
    {\textbf{\url{http://robosapiens-eu.tech/}}}
  \end{center}
  \vfill
  \begin{minipage}{\textwidth}
    \begin{minipage}{2.2606cm}
      \includegraphics[width=\textwidth]{include/eu-flag}
    \end{minipage}
    \hfill
    \begin{minipage}{0.845\textwidth}
      \small
      Funded by the European Union. Views and opinions expressed are however those of the author(s) only and do not necessarily reflect those of the European Union or HADEA. Neither the European Union nor the granting authority can be held responsible for them.
    \end{minipage}
  \end{minipage}

  \clearpage


  %%%% Contributors etc
  \ifx\robosapiens@contributors\@empty
  \else
    \textbf{\color{robosapiensdarkblue}\large \textbf{Contributors:}}

    \bigskip
    \robosapiens@contributors
  \fi

  \ifx\robosapiens@editors\@empty
  \else
    \bigskip
    \textbf{\color{robosapiensdarkblue}\large \textbf{Editors:}}

    \bigskip
    \robosapiens@editors
  \fi

  \ifx\robosapiens@reviewers\@empty
  \else
    \bigskip
    \textbf{\color{robosapiensdarkblue}\large \textbf{Reviewers:}}

    \bigskip
    \robosapiens@reviewers
  \fi

  \vskip0.5cm
  \textbf{\color{robosapiensdarkblue}\large \textbf{Consortium:}}
  % \vskip0.5cm
  \noindent

  % \begin{tabular}{| l | l | l | l |}
  \begin{tblr}{colspec={|X[3,c]|X[1,c,font=\bfseries]|X[3,c]|X[1,c,font=\bfseries]|}, rowsep=1.5ex, row{odd} = {robosapienslightgray}}
    \hline
    Aarhus University                    & AU   & University of Antwerp                          & UA   \\
    \hline
    Aristotle University of Thessaloniki & AUTH & Norwegian University of Science and Technology & NTNU \\
    \hline
    Danish Technological Institute       & DTI  & PAL Robotics                                   & PAL  \\
    \hline
    Fraunhofer IFF                       & IFF  & ISDI Accelerator                               & ISDI \\
    \hline
    University of York                   & UoY  & Simula Research Lab                            & SRL  \\
    \hline
  \end{tblr}
  %

  %%%% Document history page %%%%
  \vskip0.5cm
  \if\@changelog\relax\else

    \subsection*{Document Revision History:}
    \vskip0.5cm
    \begin{tabularx}{\linewidth}[h!]{| l | l | l | X |}
      \rowcolor[gray]{.8}\hline
      \textbf{Ver} & \textbf{Date} & \textbf{Author} & \textbf{Description} \\\hline
      \@changelog
    \end{tabularx}
    \vskip0.5cm
    \clearpage
  \fi
}
