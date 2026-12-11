\ProvidesClass{include/robosapienspresentation}[RoboSapiens Presentation Template]

\LoadClass[noamsthm,13pt,aspectratio=1610]{beamer}

\RequirePackage{tabularx}
\RequirePackage{fontspec}

\setmainfont[
	Path           = ./include/fonts/,
	Extension      = .ttf,
	Ligatures      = TeX,
	UprightFont    = *-Light,
	BoldFont       = *-Bold,
	ItalicFont     = *-LightItalic,
	BoldItalicFont = *-BoldItalic,
]{Gotham}
\setsansfont[
	Path           = ./include/fonts/,
	Extension      = .ttf,
	Ligatures      = TeX,
	UprightFont    = *-Light,
	BoldFont       = *-Bold,
	ItalicFont     = *-LightItalic,
	BoldItalicFont = *-BoldItalic,
]{Gotham}
\newfontfamily{\robosapiensblack}[
	Path           = ./include/fonts/,
	Extension      = .ttf,
	Ligatures      = TeX,
	UprightFont    = *-Black,
	BoldFont       = *-Black,
	ItalicFont       = *-BlackItalic,
]{Gotham}
\newfontfamily{\robosapiensbook}[
	Path           = ./include/fonts/,
	Extension      = .ttf,
	Ligatures      = TeX,
	UprightFont    = *-Book,
	BoldFont       = *-Medium,
	ItalicFont       = *-MediumItalic,
]{Gotham}
\newfontfamily{\robosapiensmedium}[
	Path           = ./include/fonts/,
	Extension      = .ttf,
	Ligatures      = TeX,
	UprightFont    = *-Medium,
	BoldFont       = *-Medium,
	ItalicFont       = *-MediumItalic,
]{Gotham}

\definecolor{robosapiensbeige}{RGB}{249, 235, 228}
\definecolor{robosapiensyellow}{RGB}{248, 174, 57}
\definecolor{robosapiensred}{RGB}{237, 52, 26}
\definecolor{robosapiensdarkblue}{RGB}{0, 32, 96}
\definecolor{robosapiensmidblue}{RGB}{68, 114, 196}
\definecolor{robosapienslightblue}{RGB}{94, 200, 224}
\definecolor{robosapiensblack}{RGB}{10, 18, 36}
\definecolor{robosapienslightgray}{RGB}{242, 242, 242}

\setbeamerfont*{title}{size=\Large, series=\robosapiensblack}
\setbeamerfont*{title page}{series=\robosapiensmedium}
\setbeamerfont*{frametitle}{size=\Large, series=\robosapiensblack}

\RequirePackage{mathtools}
\RequirePackage{bm}
\RequirePackage{amssymb}
\RequirePackage{stmaryrd}
\RequirePackage{graphicx}
\RequirePackage{multicol}
\RequirePackage{color}
\RequirePackage{include/colornames}
% \RequirePackage{enumitem}


\setbeamertemplate{itemize item}{\raisebox{-0.3ex}{$\text{\includegraphics[width=12pt, height=12pt]{include/icon.pdf}}$}}
\setbeamertemplate{itemize subitem}{\raisebox{-0.2ex}{$\text{\includegraphics[width=10pt, height=10pt]{include/icon.pdf}}$}}
\setbeamertemplate{itemize subsubitem}{\raisebox{-0.15ex}{$\text{\includegraphics[width=8pt, height=8pt]{include/icon.pdf}}$}}

% \setitemize{label=\usebeamerfont*{itemize item}%
% \usebeamercolor[fg]{itemize item}
% \usebeamertemplate{itemize item}}

\mode<presentation>{
	\usetheme[compress]{Dresden}
	\setbeamercolor*{palette primary}{fg=white,bg=black}
	% \setbeamercolor*{palette secondary}{fg=white,bg=beamer@line}

	\definecolor{requirementspurple}{HTML}{4900b8}
	\definecolor{modellinggreen}{HTML}{008937}
	\definecolor{verificationred}{HTML}{c20000}
	\definecolor{assuranceyellow}{HTML}{d98600}

	%  \setbeamercolor{frametitle}{fg=black,bg=gray!10!white}
	%  \setbeamercolor{structure}{fg=beamer@header}
	%  \setbeamercolor{title}{parent=palette primary,bg=white,fg=robosapiensblack}
	\setbeamercolor{titlelike}{parent=palette primary,bg=white,fg=robosapiensblack}
	%  \setbeamercolor{navigation symbols}{fg=beamer@line, bg=beamer@header}
	\expandafter\def\expandafter\insertshorttitle\expandafter{%
		\insertshorttitle\hfill%
		\hfill\hspace{6cm}\insertframenumber\,/\,\inserttotalframenumber}
	% Comment the line below if you want to use the navigation symbols.
	\beamertemplatenavigationsymbolsempty
}

\newcommand\scalemath[2]{\scalebox{#1}{\mbox{\ensuremath{\displaystyle #2}}}}

\AtBeginSection[]{
	\begin{frame}
		\vfill
		\centering
		\begin{beamercolorbox}[sep=8pt,center,shadow=false,rounded=false]{title}
			\usebeamerfont{title}\insertsectionhead\par%
		\end{beamercolorbox}
		\vfill
	\end{frame}
}

\newcommand{\emphcolor}[2]{\textbf{\color{#1}{#2}}}

\let\oldfootnotesize\footnotesize
\renewcommand*{\footnotesize}{\fontsize{8}{10}\selectfont}
\newcommand*\cmc[1]{\omit\hfil$\displaystyle#1$\hfil\ignorespaces}
\setbeamertemplate{headline}{}
\makeatletter
\setbeamercolor{left in head/foot}{fg=black, bg=white}
\setbeamercolor{right in head/foot}{fg=black, bg=white}
\setbeamertemplate{footline}
{
	\leavevmode%
	\tiny
	\hbox{%
		% Reserve a separate bottom-left region for the funding logo so that
		% none of the footer text can overlap it.
		\begin{beamercolorbox}[wd=.21\paperwidth,ht=7ex,dp=.5ex,left]{left in head/foot}%
			\includegraphics[height=0.28in]{include/eu-funding-slide}%
		\end{beamercolorbox}%
		\begin{beamercolorbox}[wd=.35\paperwidth,ht=7ex,dp=.5ex,leftskip=.008\paperwidth]{left in head/foot}%
			\usebeamerfont{author in head/foot}%
			{\robosapiensmedium R}obotic {\robosapiensmedium S}afe {\robosapiensmedium A}da{\robosapiensmedium P}tation {\robosapiensmedium I}n unpr{\robosapiensmedium E}cede{\robosapiensmedium N}ted {\robosapiensmedium S}ituations:\newline
			{\robosapiensmedium RoboSAPIENS}%
		\end{beamercolorbox}%
		\begin{beamercolorbox}[wd=.25\paperwidth,ht=7ex,dp=.5ex,center]{right in head/foot}%
			\raisebox{1.4ex}{\url{www.robosapiens-eu.tech}}%
		\end{beamercolorbox}%
		\begin{beamercolorbox}[wd=.19\paperwidth,ht=7ex,dp=.5ex,right]{right in head/foot}%
			\raisebox{1.2ex}{\insertframenumber{} / \inserttotalframenumber}\hspace*{1ex}%
			\raisebox{0.5ex}{\includegraphics[height=3ex]{include/robosapiens-mini-robot}}%
			\hspace*{2ex}%
		\end{beamercolorbox}%
	}%
	\vskip1pt%
}%

\titlegraphic{
	\includegraphics[height=9ex]{include/robosapiens-medium-robot}
}

\setbeamertemplate{title page}{
	\vbox{}
	\vfill
	\begingroup
	\centering
	\usebeamertemplate{titlegraphic}
	\vskip0.5ex
	\usebeamertemplate{title}
	% \vspace{-1ex}
	\usebeamertemplate{author}
	% \vspace{-1ex}
	% \begin{center}
	%     \fbox{
	%         \robosapiensbook
	%         \tiny
	%         \begin{tabularx}{0.8\textwidth}{X X}
	%             \multicolumn{2}{l}{\textbf{PROJECT PARTNERS}}                   \\
	%             Aarhus University                              & PAL Robotics   \\
	%             University of Antwerp                          & Fraunhofer IFF \\
	%             Aristotle University of Thessaloniki           &
	%             ISDI Accelerator                                                \\
	%             Norwegian University of Science and Technology &
	%             University of York                                              \\
	%             Danish Technological Institute                 &
	%             Simula Research Lab
	%         \end{tabularx}
	%     }
	% \end{center}
	\endgroup
	\vfill
}

\newcommand{\thanksslide}[0]{
	{
			\usebackgroundtemplate{%
				\includegraphics[width=\paperwidth]{include/thanks-slide}%
			}
			\begin{frame}[plain]
			\end{frame}
		}

}

\setbeamerfont{footnote}{size=\tiny}
