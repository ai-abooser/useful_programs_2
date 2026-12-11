\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{stelle_cv}[2026/12/11 Honkai: Star Rail Stelle Overleaf CV Class]

\LoadClass[10pt,a4paper]{article}

% --- Encoding & Language (Overleaf + local TeX Live compatible) ---
\RequirePackage[utf8]{inputenc}
\RequirePackage[T1]{fontenc}
\IfFileExists{polish.ldf}{%
  \RequirePackage[polish]{babel}%
}{}

% --- Typography (Lato on Overleaf, TeX Gyre Heros fallback locally) ---
\IfFileExists{lato.sty}{%
  \RequirePackage[default]{lato}%
}{%
  \RequirePackage{tgheros}%
  \renewcommand{\familydefault}{\sfdefault}%
}
\RequirePackage{microtype}

% --- Layout & Packages ---
\RequirePackage[a4paper, left=6mm, right=10mm, top=9.5mm, bottom=9.5mm]{geometry}
\RequirePackage{xcolor}
\RequirePackage{amssymb}
\RequirePackage{tikz}
\usetikzlibrary{calc, shapes.geometric}
\RequirePackage{eso-pic}
\RequirePackage{paracol}
\RequirePackage{graphicx}
\RequirePackage{enumitem}
\RequirePackage{tabularx}
\RequirePackage{array}
\RequirePackage{tcolorbox}
\tcbuselibrary{skins}
\RequirePackage[hidelinks]{hyperref}

\pagestyle{empty}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}

% --- Astral Express Color Palette ---
\definecolor{AstralDark}{HTML}{151926}      % Deep cosmic obsidian navy
\definecolor{AstralDarkCard}{HTML}{1E2436}  % Slightly lighter navy card
\definecolor{StellaronGold}{HTML}{D4AF37}   % Signature Trailblazer gold
\definecolor{GoldMuted}{HTML}{B38D22}       % Darker gold for white background readability
\definecolor{GoldSoft}{HTML}{F3DF9C}        % Soft highlight gold on dark bg
\definecolor{TextMain}{HTML}{222634}        % Primary body text
\definecolor{TextMuted}{HTML}{5A6073}       % Secondary metadata text
\definecolor{LightRule}{HTML}{E3E6EE}       % Subtle divider rule
\definecolor{TagBg}{HTML}{F5F1E3}           % Warm pale gold pill background
\definecolor{SidebarText}{HTML}{E8ECF4}     % Crisp light text in sidebar
\definecolor{SidebarMuted}{HTML}{9EA6BA}    % Muted text in sidebar

% --- Full-Bleed Sidebar Background on Every Page ---
\AddToShipoutPictureBG{%
  \begin{tikzpicture}[remember picture, overlay]
    % Dark sidebar full bleed (0 to 68.5mm)
    \fill[AstralDark] (current page.north west) rectangle ($(current page.south west) + (68.5mm, 0)$);
    % Gold vertical accent divider line
    \fill[StellaronGold] ($(current page.north west) + (68.5mm, 0)$) rectangle ($(current page.south west) + (69.6mm, 0)$);
    % Subtle top-right gold accent bar
    \fill[StellaronGold] ($(current page.north west) + (69.6mm, 0)$) rectangle ($(current page.north east) + (0, -2.2mm)$);
    % Subtle geometric orbital rings watermark at bottom of sidebar
    \begin{scope}[opacity=0.07]
      \draw[StellaronGold, line width=0.9pt] ($(current page.south west) + (12mm, 14mm)$) circle (24mm);
      \draw[StellaronGold, line width=0.5pt, dashed] ($(current page.south west) + (12mm, 14mm)$) circle (32mm);
    \end{scope}
  \end{tikzpicture}%
}

% --- Custom Portable Vector Icons ---
\newcommand{\iconmail}{%
  \tikz[baseline=-0.3pt]{%
    \draw[StellaronGold, line width=0.7pt, rounded corners=0.7pt] (0,0) rectangle (0.28,0.19);
    \draw[StellaronGold, line width=0.7pt] (0,0.18) -- (0.14,0.08) -- (0.28,0.18);
  }%
}
\newcommand{\iconpin}{%
  \tikz[baseline=-0.3pt]{%
    \draw[StellaronGold, line width=0.75pt] (0.14,0.17) circle (0.075);
    \fill[StellaronGold] (0.14,0.17) circle (0.025);
    \draw[StellaronGold, line width=0.75pt] (0.07,0.12) -- (0.14,-0.01) -- (0.21,0.12);
  }%
}
\newcommand{\iconid}{%
  \tikz[baseline=-0.3pt]{%
    \draw[StellaronGold, line width=0.7pt, rounded corners=0.7pt] (0,0) rectangle (0.28,0.19);
    \fill[StellaronGold] (0.07,0.10) circle (0.032);
    \draw[StellaronGold, line width=0.7pt] (0.13,0.13) -- (0.24,0.13);
    \draw[StellaronGold, line width=0.7pt] (0.13,0.07) -- (0.22,0.07);
  }%
}
\newcommand{\iconlink}{%
  \tikz[baseline=-0.3pt]{%
    \draw[StellaronGold, line width=0.75pt] (0.14,0.10) circle (0.10);
    \draw[StellaronGold, line width=0.55pt] (0.04,0.10) -- (0.24,0.10);
    \draw[StellaronGold, line width=0.55pt] (0.14,0.00) -- (0.14,0.20);
  }%
}
\newcommand{\iconstar}{%
  \tikz[baseline=-0.35ex]{%
    \fill[StellaronGold] (0,0.13) -- (0.035,0.035) -- (0.13,0) -- (0.035,-0.035) -- (0,-0.13) -- (-0.035,-0.035) -- (-0.13,0) -- (-0.035,0.035) -- cycle;
  }%
}
\newcommand{\iconstarsmall}{%
  \tikz[baseline=-0.1ex]{%
    \fill[StellaronGold] (0,0.10) -- (0.028,0.028) -- (0.10,0) -- (0.028,-0.028) -- (0,-0.10) -- (-0.028,-0.028) -- (-0.10,0) -- (-0.028,0.028) -- cycle;
  }%
}

% --- Circular Gold-Framed Avatar Widget ---
% Automatically clips ANY square/portrait image cleanly into a circle!
\newcommand{\cvavatar}[1]{%
  \begin{center}
    \begin{tikzpicture}
      \draw[StellaronGold, opacity=0.45, line width=0.6pt, dashed] (0,0) circle (2.02cm);
      \fill[StellaronGold] (40:2.02cm) circle (1.3pt);
      \fill[StellaronGold] (220:2.02cm) circle (1.3pt);
      \draw[StellaronGold, line width=2pt] (0,0) circle (1.82cm);
      \begin{scope}
        \clip (0,0) circle (1.74cm);
        \node[inner sep=0pt, anchor=center] at (0,0) {\includegraphics[width=3.60cm]{#1}};
      \end{scope}
    \end{tikzpicture}
  \end{center}
  \vspace{-3.5mm}
}

% --- Sidebar Section Header ---
\newcommand{\sideheading}[1]{%
  \vspace{3.6mm}
  {\color{StellaronGold}\fontsize{8.6}{10}\selectfont\bfseries\MakeUppercase{#1}}\par
  \vspace{1mm}
  {\color{StellaronGold}\hrule height 0.6pt}\par
  \vspace{2.2mm}
}

% --- Sidebar Contact Item (Pixel-aligned icon + multiline text) ---
\newcommand{\contactitem}[2]{%
  \noindent\makebox[5.8mm][l]{#1}%
  \parbox[t]{\dimexpr\linewidth-6mm\relax}{\raggedright\color{SidebarText}\fontsize{7.9}{10.5}\selectfont #2}\par
  \vspace{1.8mm}%
}

% --- Path Mastery Progress Bar ---
\newcommand{\pathbar}[3]{%
  \noindent{\color{SidebarText}\fontsize{8.1}{10}\selectfont\bfseries #1}\hfill
  {\color{GoldSoft}\fontsize{7.3}{9}\selectfont #2}\par
  \vspace{0.9mm}
  \noindent\begin{tikzpicture}
    \fill[AstralDarkCard, rounded corners=1.4pt] (0,0) rectangle (\linewidth, 3.6pt);
    \fill[StellaronGold, rounded corners=1.4pt] (0,0) rectangle (#3\linewidth, 3.6pt);
  \end{tikzpicture}\par
  \vspace{2.0mm}
}

% --- Sidebar Skill Pill (Flush-left wrapping) ---
\newcommand{\sidepill}[1]{%
  \tikz[baseline=(char.base)]{%
    \node[shape=rectangle, rounded corners=2pt, draw=StellaronGold!65, fill=AstralDarkCard,
          inner xsep=3.8pt, inner ysep=2.0pt, text=SidebarText, font=\fontsize{7.3}{8.8}\selectfont] (char) {#1};
  }\hspace{1.2mm}\vspace{1.6mm}\allowbreak%
}

% --- Main Column Section Header (Zero overfull!) ---
\newcommand{\cvsection}[1]{%
  \vspace{2.6mm}
  \noindent\begin{tikzpicture}
    \node[anchor=west, inner sep=0pt, font=\fontsize{10.1}{11.8}\selectfont\bfseries, text=AstralDark] (title) {\iconstar\hspace{1.8mm}\MakeUppercase{#1}};
    \draw[GoldMuted, line width=0.85pt] (0, -0.24) -- (\dimexpr\linewidth-0.9pt\relax, -0.24);
  \end{tikzpicture}\par
  \vspace{1.5mm}
}

% --- Main Column Experience / Mission Entry (Zero collision, tight vertical balance) ---
\newcommand{\cventry}[4]{%
  \noindent\begin{tabularx}{\linewidth}{@{}>{\raggedright\arraybackslash}X@{\hspace{2.5mm}}r@{}}
    {\color{AstralDark}\fontsize{9.2}{11.0}\selectfont\bfseries #1} &
    {\color{GoldMuted}\fontsize{7.8}{9.8}\selectfont\bfseries #2} \\[0.3mm]
    {\color{TextMuted}\fontsize{7.9}{9.8}\selectfont\itshape #3} &
    \tikz[baseline=(t.base)]{\node[fill=TagBg, draw=GoldMuted!55, rounded corners=1.8pt, inner xsep=4pt, inner ysep=1.1pt, font=\fontsize{7.0}{8.4}\selectfont\bfseries, text=AstralDark] (t) {#4};}
  \end{tabularx}\par
  \vspace{0.6mm}
}

% --- Compact Bullet List for Main Column ---
\newenvironment{cvbullets}{%
  \begin{itemize}[leftmargin=3.8mm, itemsep=0.8pt, topsep=0.3pt, parsep=0pt, label={\color{GoldMuted}\tiny$\blacktriangleright$}]
  \fontsize{8.3}{10.7}\selectfont\color{TextMain}
}{%
  \end{itemize}\vspace{1.8mm}
}

% --- Reference Quote Card (Equal-height rows!) ---
\newcommand{\refcard}[4]{%
  \begin{tcolorbox}[enhanced, equal height group=#4, colback=TagBg!45, colframe=GoldMuted!55, boxrule=0.55pt,
    left=2.6mm, right=2.6mm, top=2.0mm, bottom=2.0mm, arc=1.5mm, before skip=0pt, after skip=0pt]
    {\color{AstralDark}\fontsize{8.2}{10}\selectfont\bfseries #1} {\color{TextMuted}\fontsize{7.4}{9}\selectfont --- #2}\par
    \vspace{1.0mm}
    {\color{TextMain}\fontsize{7.8}{10.2}\selectfont\itshape ,,#3''}
  \end{tcolorbox}
}
