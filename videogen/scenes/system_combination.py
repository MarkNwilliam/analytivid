'''
Scene: System Combination Diagram
- adjustbox overflow protection
- Predictive key support (training/validation, train/val)
- Label truncation for long text
'''
from typing import Dict, List, Any

def escape_latex(text):
    if not isinstance(text, str): return str(text)
    for ch, rep in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),
                     ('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),
                     ('}','\\}'),('~','\\textasciitilde{}')]:
        text = text.replace(ch, rep)
    return text

def generate_system_combination(slide=None):
    data = slide.get('content', {})

    # ── Predictive: support training/train, validation/val ─────────
    training = data.get('training') or data.get('train', {})
    validation = data.get('validation') or data.get('val', {})

    def _safe(text, default, maxlen=30):
        return escape_latex(str(text or default))[:maxlen]

    train_main = _safe(training.get('main_block') or training.get('main') or training.get('title'), 'System Combination')
    train_asr = [_safe(a, f'$ASR_{i+1}$', 15) for i, a in enumerate(
        training.get('asr_inputs') or training.get('inputs') or training.get('models', ['$ASR_1$', '$ASR_2$', '$ASR_N$'])
    )]
    train_asr = (train_asr + ['$ASR_1$', '$ASR_2$', '$ASR_N$'])[:3]
    train_output = _safe(
        training.get('output') or training.get('result'),
        '$\\theta_0,\\theta_1,...,\\theta_M$\\\\Estimated Parameters', 40
    )
    train_label = _safe(training.get('label') or training.get('title'), 'System Combination - Training', 35)

    val_main = _safe(
        validation.get('main_block') or validation.get('main') or validation.get('title'),
        '\\textbf{System Combination \\\\Algorithm}\\\\Estimated Parameters\\\\from training', 60
    )
    val_asr = [_safe(a, f'$ASR_{i+1}$', 15) for i, a in enumerate(
        validation.get('asr_inputs') or validation.get('inputs') or validation.get('models', ['$ASR_1$', '$ASR_2$', '$ASR_N$'])
    )]
    val_asr = (val_asr + ['$ASR_1$', '$ASR_2$', '$ASR_N$'])[:3]
    val_word_labels = validation.get('word_labels') or validation.get('labels', ['@', 'b', 'z', 'c', 'a', 'b', 'c'])
    val_word_labels = [_safe(w, str(i), 5) for i, w in enumerate(val_word_labels)]
    while len(val_word_labels) < 7:
        val_word_labels.append(str(len(val_word_labels)))
    val_best_word = _safe(
        validation.get('best_word') or validation.get('output'),
        'Best Word Sequence\\\\$\\arg\\max$', 30
    )
    val_connection = _safe(
        validation.get('connection_label') or validation.get('connection'),
        'Used in validation', 25
    )
    val_label = _safe(validation.get('label') or validation.get('title'), 'System Combination - Validation', 35)

    content = [
        '\\begin{center}',
        '\\providecommand{\\mx}[1]{\\mathbf{\\bm{#1}}}',
        '\\providecommand{\\vc}[1]{\\mathbf{\\bm{#1}}}',
        '\\begin{adjustbox}{max width=0.95\\textwidth, max height=0.88\\textheight, keepaspectratio}',
        '\\begin{tikzpicture}[node distance=2.3cm, auto, font=\\sffamily]',
        '  \\tikzset{',
        '    sensor/.style={draw, fill=blue!20, text width=5em, text centered, minimum height=2.5em, drop shadow},',
        '    ann/.style={above, text width=5em, text centered},',
        '    wa/.style={sensor, text width=10em, fill=red!20, minimum height=6em, rounded corners, drop shadow},',
        '    sc/.style={sensor, text width=13em, fill=red!20, minimum height=10em, rounded corners, drop shadow}',
        '  }',
        f'    \\node (wa) [wa]  {{{train_main}}};',
        f'    \\path (wa.west)+(-3.2,1.5) node (asr1) [sensor] {{{train_asr[0]}}};',
        f'    \\path (wa.west)+(-3.2,0.5) node (asr2)[sensor] {{{train_asr[1]}}};',
        '    \\path (wa.west)+(-3.2,-1.0) node (dots)[ann] {$\\vdots$}; ',
        f'    \\path (wa.west)+(-3.2,-2.0) node (asr3)[sensor] {{{train_asr[2]}}};',
        f'    \\path (wa.east)+(2.3,0) node (vote) [sensor] {{{train_output}}};',
        '    \\path [draw, ->] (asr1.east) -- (wa.160);',
        '    \\path [draw, ->] (asr2.east) -- (wa.180);',
        '    \\path [draw, ->] (asr3.east) -- (wa.200);',
        '    \\path [draw, ->] (wa.east) -- (vote.west);',
        f'    \\path (wa.south) +(0,-2.3) node (asrs) {{{train_label}}};',
        '    \\begin{pgfonlayer}{background}',
        '        \\path (asr1.west |- asr1.north)+(-0.5,0.3) node (a) {};',
        '        \\path (wa.south -| wa.east)+(+0.5,-0.3) node (b) {};',
        '        \\path (vote.east |- asrs.east)+(+0.5,-0.5) node (c) {};',
        '        \\path[fill=yellow!10, rounded corners, draw=black!40, dashed] (a) rectangle (c);',
        '    \\end{pgfonlayer}',
        f'    \\path (wa.south)+(0,-7.8) node (syscomb) [sc] {{{val_main}}};',
        f'    \\path (syscomb.west)+(-2.2,1.5) node (asrt1) [sensor] {{{val_asr[0]}}};',
        f'    \\path (syscomb.west)+(-2.2,0.5) node (asrt2)[sensor] {{{val_asr[1]}}};',
        '    \\path (syscomb.west)+(-2.2,-1.0) node (dotsv)[ann] {$\\vdots$}; ',
        f'    \\path (syscomb.west)+(-2.2,-2.0) node (asrt3)[sensor] {{{val_asr[2]}}};',
        '    \\path [draw, ->] (asrt1.east) -- (syscomb.160);',
        '    \\path [draw, ->] (asrt2.east) -- (syscomb.180);',
        '    \\path [draw, ->] (asrt3.east) -- (syscomb.200);',
        '    \\path (syscomb.east)+(1.0,0.0) node (bwtn) {};',
    ]

    for x in range(5):
        content.append(f'    \\draw (bwtn.east)+({x},0) node (asr{x}-2) {{}};')
        content.append(f'    \\fill (bwtn.east)+({x},0) circle (0.08cm);')

    content.append('    \\path [draw, ->] (syscomb.east) -- (bwtn.east);')
    content.append(f'    \\path [draw, ->] (asr0-2) -- node [above, font=\\scriptsize] {{{val_word_labels[0]}}} (asr1-2);')
    content.append(f'    \\path [draw, -] (asr1-2) -- node [above, font=\\scriptsize] {{{val_word_labels[1]}}} (asr2-2);')
    content.append(f'    \\path [draw, -] (asr2-2) -- node [above, font=\\scriptsize] {{{val_word_labels[2]}}} (asr3-2);')
    content.append('    \\path [draw, -] (asr3-2) -- (asr4-2);')
    content.append(f'    \\path [draw, ->] (asr0-2) edge[bend right] node [below, font=\\scriptsize] {{{val_word_labels[0]}}} (asr1-2);')
    content.append(f'    \\path [draw, ->] (asr1-2) edge[bend right] node [below, font=\\scriptsize] {{{val_word_labels[1]}}} (asr2-2);')
    content.append(f'    \\path [draw, ->] (asr2-2) edge[bend right] node [below, font=\\scriptsize] {{{val_word_labels[3]}}} (asr3-2);')
    content.append('    \\begin{scope}[looseness=1.6]')
    content.append(f'        \\path [draw, ->] (asr0-2) edge[bend right=90] node [below, font=\\scriptsize] {{{val_word_labels[4]}}} (asr1-2);')
    content.append(f'        \\path [draw, ->] (asr1-2) edge[bend right=90] node [below, font=\\scriptsize] {{{val_word_labels[5]}}} (asr2-2);')
    content.append(f'        \\path [draw, ->] (asr2-2) edge[bend right=90] node [below, font=\\scriptsize] {{{val_word_labels[6]}}} (asr3-2);')
    content.append('    \\end{scope}')
    content.append(f'    \\path (asr3-2.east)+(1.8,0.0) node (bw)[sensor] {{{val_best_word}}};')
    content.append('    \\path [draw, -] (asr3-2.east) -- (bw.west);')
    content.append('    \\begin{pgfonlayer}{background}')
    content.append('        \\path (asrt1.west)+(-0.5,1.0) node (g) {};')
    content.append('        \\path (bw.east |- syscomb.south)+(0.5,-1.5) node (h) {};')
    content.append('        \\path[fill=blue!5, rounded corners, draw=black!40, dashed] (g) rectangle (h);')
    content.append(f'        \\path [draw, ->, thick] (vote.south) edge[bend left=90] node [right, font=\\scriptsize, xshift=5pt] {{{val_connection}}} (syscomb.30);')
    content.append('    \\end{pgfonlayer}')
    content.append(f'    \\path (asr1-2.south) +(0,-2.3) node (lv) {{{val_label}}};')
    content.append('\\end{tikzpicture}')
    content.append('\\end{adjustbox}')
    content.append('\\end{center}')
    return content
