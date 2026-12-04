# HOST-URM

Reproducible code for **Higher order interactions and equitable recovery in urban resilience models** by Yaoqi Nie and Yongsheng Li.

## Scope

The model studies 36 synthetic city-labelled networks and an illustrative 59-district network. City labels and geographic boundaries do not establish empirical calibration. The dispatch strategy is a budget-normalized heuristic, not a certified control-barrier optimization. Numerical checks are described in science_validation.txt.

## Setup

Use Python 3.12 and install the dependencies:

~~~sh
python -m pip install -r requirements.txt
~~~

## Reproduce the figures

The numerical outputs required by the figure scripts are included. Run from the repository root:

~~~sh
python scripts/redraw_all.py
~~~

The command generates six main figures, two extended-data figures and one supplementary figure in figures/ as PDF, SVG and PNG. It does not require journal fonts or LaTeX. System fonts may produce small typographic differences.

## Recompute the experiments

~~~sh
python source_model/run_experiments.py
python scripts/validate_science.py
~~~

The experiment pipeline overwrites source_model/data/. Validation runs both the archived and corrected implementations, checks three main district strategies at three timesteps, and writes validation_data/ and science_validation.json. These computations are substantially slower than figure reproduction. Keep a clean checkout if you need to compare the bundled reference outputs.

## Contents

- source_model/: model implementation, experiment pipeline and generated scenario tables.
- source_model/archive/: legacy implementation and outputs required by the regression comparisons.
- scripts/: figure reproduction and numerical validation.
- validation_data/: independent numerical reruns and timestep comparisons.
- source_audit/: public geographic and mobility reference data, provenance and retrieval scripts.
- 05_References/: bibliography metadata imported by the experiment pipeline.

Files with legacy names containing empirical identify configured scenario inputs; they are not independently observed city reconstructions. The official boundary files supply geometry, and MTA ridership supplies a separate descriptive benchmark, not model calibration. Public source URLs and retrieval records are retained in source_audit/. Third-party data remain subject to their source terms.

## Authors

Yaoqi Nie: nieyaoqihust@163.com  
Yongsheng Li (corresponding author): yongsheng_li@xtu.edu.cn
