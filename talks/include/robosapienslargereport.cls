%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% intocpsreport.cls
% Template for large robosapiens Report (e.g. deliverable, tech
% note). This style allows for the use of chapters as well
% as sections, subsections, etc.
% Richard Payne, 2011
% Adapted From DEPLOY Report Template, Thai Son Hoang, 2008
% Doc History page from DESTECS stylem, 2011
%
% USAGE:
% \documentclass[a4paper, 12pt, twoside]{robosapiensreportlarge}
% \reportnumber{DXX}
% \reporttitle{Report on xxxx}
% \status{Public Document}
% \submissiondate{31 January 2011}
% \contributors{
%    John Fitzgerald & NCL \\
%    Peter Gorm Larsen & AU
% }
% \editors{
%    John Fitzgerald & NCL \\
%    Peter Gorm Larsen & AU
% }
% \reviewers{John Fitzgerald & NCL \\
%    Peter Gorm Larsen & AU}

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

\NeedsTeXFormat{LaTeX2e}\relax
\ProvidesClass{include/robosapienslargereport}[2014/11/21 robosapiens Large Report Template]

%%Add [final] option to the report class to switch between draft and final version of the report
\newif\iffinalversion						%Define new if
\finalversionfalse							%Default value is false
\DeclareOption{final}{\finalversiontrue}	%Set to true if final option is given
% Add [lineno] option to the report class to add line numbers to each text line
\newif\iflineno								%Define new if
\linenotrue                                  %Default value is true
\DeclareOption{lineno}{\linenotrue}			%Set to true if option is given
% Add [narrowmargin] option to the report class to use narrow margins
\newif\ifnarrowmargin								%Define new if
\narrowmarginfalse                                 %Default value is true
\DeclareOption{narrowmargin}{\narrowmargintrue}			%Set to true if option is given


%%%% Load class article and redefine \maketitle after
%%%% declaring all the options
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{report}}
\ProcessOptions\relax
\LoadClass{report}


%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%% Requiring Packages%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%


\RequirePackage[T1]{fontenc}

%\RequirePackage{ifthen}

%%%% Require package for display URL; use {hyperref} instead of {url} %%%%
\RequirePackage{hyperref}

%%%% Require graphicx for various images %%%%
\RequirePackage{graphicx}

%%%% Require color %%%%
\RequirePackage[RGB]{xcolor}

%%%% Require fancy header %%%%
\RequirePackage{fancyhdr}

%%%% Require table colour package for version history table %%%%
\RequirePackage{colortbl}

\RequirePackage{tabularx}	% Adds possibility to maximize the width of columns (and enables word wrap)


\renewcommand{\sfdefault}{phv}
\renewcommand{\familydefault}{\sfdefault}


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
\ifnarrowmargin
	% Process narrow margins
\usepackage[left=1.0in, right=1.0in, top=1.0in, bottom=1.0in]{geometry}
\fi % narrowmargins




%%%%%%%%%%%%%%%%%%%%%%%%%%%
%%%% Defining variables%%%%
%%%%%%%%%%%%%%%%%%%%%%%%%%%

%%%% Various variables %%%%
\newcommand{\robosapiens@reportnumber}{Document Number}
\newcommand{\reportnumber}[1]{\renewcommand{\robosapiens@reportnumber}{#1}}
\newcommand{\robosapiens@reporttitle}{Document Title}
\newcommand{\reporttitle}[1]{\renewcommand{\robosapiens@reporttitle}{#1}}
\newcommand{\robosapiens@shortreporttitle}{Short Document Title}
\newcommand{\shortreporttitle}[1]{\renewcommand{\robosapiens@shortreporttitle}{#1}}
\newcommand{\robosapiens@reportstatus}{Document Status}
\newcommand{\reportstatus}[1]{\renewcommand{\robosapiens@reportstatus}{#1}}
\newcommand{\robosapiens@submissiondate}{Submission date}
\newcommand{\submissiondate}[1]{\renewcommand{\robosapiens@submissiondate}{#1}}

%%%%% Optional variables %%%%%
\newcommand{\robosapiens@editors}{Document Editors}
\newcommand{\editors}[1]{\renewcommand{\robosapiens@editors}{#1}}
\newcommand{\robosapiens@contributors}{Document Contributors}
\newcommand{\contributors}[1]{\renewcommand{\robosapiens@contributors}{#1}}
\newcommand{\robosapiens@reviewers}{Document Reviewers}
\newcommand{\reviewers}[1]{\renewcommand{\robosapiens@reviewers}{#1}}

%%%% Determine whether deliverable or technote %%%%
%%%% (from KGP Destecs addition, 2010/10/06) %%%%
\newif\iftechnote
% default to original behaviour
\technotefalse
\newcommand{\doctype}{\iftechnote{Technical Note}\else{Deliverable}\fi}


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


%%%%%%%%%%%%%%%%%%%%%%%%%
%%%% Defining Header %%%%
%%%%%%%%%%%%%%%%%%%%%%%%%

 \pagestyle{fancy}
 %Left side of header - include doc number, short title and report status
 \lhead{\sffamily \robosapiens@reportnumber\ -\ \robosapiens@shortreporttitle\ (\robosapiens@reportstatus)}
 \rhead{\includegraphics[height=0.6cm]{include/RoboSapiensNewLogo}}%robosapiens-logo-horiz}} %robosapiens logo
 \setlength{\headheight}{15pt}
 \renewcommand{\headrulewidth}{0.5pt} %solid line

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
   \sffamily
   \includegraphics[width=0.8\textwidth]{include/horizoneurope-logo}\\
  %   \vfill
   %{\large Project: robosapiens}\\[2ex]
   {\large Grant Agreement: 101133807}\\[2ex]
   {\large \textbf{Robo}tic \textbf{S}afe \textbf{A}da\textbf{P}tation \textbf{I}n unpr\textbf{E}cede\textbf{N}ted \textbf{S}ituations}\\
     \vfill
   \includegraphics[width=.6\textwidth]{include/RoboSapiensFullLogo}
     \vfill
   {\textbf{\Large \robosapiens@reporttitle}}\\[4ex]
   {\large \doctype\ Number: \robosapiens@reportnumber}\\[2ex]
   {\large Version: \robosapiens@docversion}\\[2ex]
   {\large Date: \robosapiens@submissiondate}\\[4ex]
   {\large \robosapiens@reportstatus\ Document}
     \vfill
   {\url{http://robosapiens-eu.tech/}}
 \end{center}
 \clearpage


 %%%% Contributors etc
 \ifx\robosapiens@contributors\@empty
 \else
   \textbf{\large Contributors:}

   \bigskip
     \robosapiens@contributors
 \fi

 \ifx\robosapiens@editors\@empty
 \else
 \bigskip
 \bigskip
   \textbf{\large Editors:}

   \bigskip
     \robosapiens@editors
 \fi

 \ifx\robosapiens@reviewers\@empty
 \else
 \bigskip
   \textbf{\large Reviewers:}

   \bigskip
     \robosapiens@reviewers
 \fi

\vfill
\textbf{\large Consortium:}
\noindent
\begin{table*}[!h]
\centering
{\scriptsize
\begin{tabular}{| l | l | l | l |}
\hline
\footnotesize Aarhus University & AU & University of Antwerp & UA \\
\hline
Aristotle University of Thessaloniki & AUTH & Norwegian University of Science and Technology & NTNU \\
\hline
Danish Technological Institute & DTI & PAL Robotics  & PAL \\
\hline
Fraunhofer IFF& Fraunhofer & ISDI Accelerator & ISDI \\
\hline
University of York & UoY & Simula Research Lab & SRL \\
\hline
\end{tabular}}
\end{table*}%
%
\clearpage


%%%% Document history page %%%%
 \vskip0.5cm
 \if\@changelog\relax\else

 \section*{Document History}
 \begin{tabularx}{\linewidth}[h!]{| l | l | l | X |}
 \rowcolor[gray]{.8}\hline
 \textbf{Ver} & \textbf{Date} & \textbf{Author} & \textbf{Description} \\\hline
 \@changelog
 \end{tabularx}
 \vskip0.5cm
 \clearpage
 \fi
}
