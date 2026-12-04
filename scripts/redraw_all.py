from pathlib import Path
import subprocess, sys, json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
commands=[
    [str(HERE/'redraw_figures_1_3.py')],
    ['-c','import redraw_figures_4_6_ed as m; m.fig4()'],
    [str(HERE/'redraw_fig5_intervention.py')],
    [str(HERE/'redraw_fig6_results.py')],
    [str(HERE/'redraw_extended_atlas.py')],
    [str(ROOT/'source_audit'/'analyse_mta.py')],
]
for args in commands:
    subprocess.run([sys.executable,*args],cwd=HERE,check=True)
from redraw_figures_4_6_ed import CAPTIONS
from redraw_fig5_intervention import CAPTION as FIG5
from redraw_fig6_results import CAPTION as FIG6
from redraw_extended_atlas import CAPTIONS as ED
CAPTIONS.update({'Fig5':FIG5,'Fig6':FIG6,**ED})
(HERE/'figure_captions_4_6_ed.json').write_text(json.dumps(CAPTIONS,indent=2),encoding='utf-8')
print('Rebuilt all nine current figures.')
