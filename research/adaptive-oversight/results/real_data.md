# The allocation model on real UNHEARD outputs

Exploratory: designed after held-out totals were known. Reviewer pairs and prompts are those of the original runs.

## Measured parameters on held-out cases

| Model | Task | n | p (wrong) | q (reviewer errs) | covariance (95% bootstrap) | flags wrong | flags right |
|---|---|---|---|---|---|---|---|
| Llama | eligibility | 72 | 0.69 | 0.01 | -0.010 (-0.031 to +0.000) | 1.00 | 0.05 |
| Llama | scifact | 60 | 0.48 | 0.23 | +0.021 (-0.033 to +0.075) | 0.72 | 0.19 |
| Lightning | eligibility | 72 | 0.06 | 0.11 | -0.006 (-0.015 to -0.001) | 1.00 | 0.12 |
| Lightning | scifact | 60 | 0.20 | 0.20 | +0.127 (+0.066 to +0.182) | 0.17 | 0.04 |
| Super | eligibility | 72 | 0.00 | 0.14 | +0.000 (+0.000 to +0.000) | n/a | 0.14 |
| Super | scifact | 60 | 0.10 | 0.22 | +0.078 (+0.027 to +0.131) | 0.00 | 0.13 |

## Adopt the reviewer's answer: net extra correct answers

Sum over all six model-task pairs, at most the given share of each held-out set reviewed.

| Calibrated on | Review cap | Reviews used | Allocation | Random, same reviews | Most-likely-wrong first | Review all | Ceiling |
|---|---|---|---|---|---|---|---|
| same model, same task (dev) | 25% | 33 of 396 | +15.3 | +14.2 | +15.3 | +36.0 | +19.1 |
| same model, same task (dev) | 50% | 66 of 396 | +30.7 | +28.5 | +30.7 | +36.0 | +35.5 |
| same model, same task (dev) | 100% | 132 of 396 | +57.0 | +57.0 | +57.0 | +36.0 | +60.0 |
| same model, other task (dev) | 25% | 33 of 396 | +14.3 | +14.2 | +14.3 | +36.0 | +19.1 |
| same model, other task (dev) | 50% | 66 of 396 | +26.1 | +28.5 | +26.3 | +36.0 | +35.5 |
| same model, other task (dev) | 100% | 132 of 396 | +57.0 | +57.0 | +57.0 | +36.0 | +60.0 |

## Withhold flagged answers, wrong answer costs 1

Sum over all six model-task pairs, at most the given share of each held-out set reviewed.

| Calibrated on | Review cap | Reviews used | Allocation | Random, same reviews | Most-likely-wrong first | Review all | Ceiling |
|---|---|---|---|---|---|---|---|
| same model, same task (dev) | 25% | 33 of 396 | +17.2 | +16.0 | +17.2 | +43.0 | +20.6 |
| same model, same task (dev) | 50% | 66 of 396 | +34.5 | +32.0 | +34.5 | +43.0 | +39.2 |
| same model, same task (dev) | 100% | 132 of 396 | +64.0 | +64.0 | +64.0 | +43.0 | +67.0 |
| same model, other task (dev) | 25% | 33 of 396 | +16.0 | +16.0 | +16.0 | +43.0 | +20.6 |
| same model, other task (dev) | 50% | 66 of 396 | +29.3 | +32.0 | +29.5 | +43.0 | +39.2 |
| same model, other task (dev) | 100% | 132 of 396 | +64.0 | +64.0 | +64.0 | +43.0 | +67.0 |

## Withhold flagged answers, wrong answer costs 5

Sum over all six model-task pairs, at most the given share of each held-out set reviewed.

| Calibrated on | Review cap | Reviews used | Allocation | Random, same reviews | Most-likely-wrong first | Review all | Ceiling |
|---|---|---|---|---|---|---|---|
| same model, same task (dev) | 25% | 33 of 396 | +98.8 | +87.0 | +89.8 | +351.0 | +115.7 |
| same model, same task (dev) | 50% | 66 of 396 | +199.3 | +174.0 | +176.5 | +351.0 | +222.1 |
| same model, same task (dev) | 100% | 132 of 396 | +348.0 | +348.0 | +348.0 | +351.0 | +370.0 |
| same model, other task (dev) | 25% | 33 of 396 | +104.9 | +87.0 | +93.3 | +351.0 | +115.7 |
| same model, other task (dev) | 50% | 66 of 396 | +204.0 | +174.0 | +171.5 | +351.0 | +222.1 |
| same model, other task (dev) | 100% | 132 of 396 | +348.0 | +348.0 | +348.0 | +351.0 | +370.0 |

## Withhold flagged answers, wrong answer costs 20

Sum over all six model-task pairs, at most the given share of each held-out set reviewed.

| Calibrated on | Review cap | Reviews used | Allocation | Random, same reviews | Most-likely-wrong first | Review all | Ceiling |
|---|---|---|---|---|---|---|---|
| same model, same task (dev) | 25% | 33 of 396 | +404.1 | +353.2 | +362.0 | +1506.0 | +475.3 |
| same model, same task (dev) | 50% | 66 of 396 | +814.4 | +706.5 | +709.2 | +1506.0 | +918.1 |
| same model, same task (dev) | 100% | 132 of 396 | +1413.0 | +1413.0 | +1413.0 | +1506.0 | +1525.0 |
| same model, other task (dev) | 25% | 33 of 396 | +428.2 | +353.2 | +382.9 | +1506.0 | +475.3 |
| same model, other task (dev) | 50% | 66 of 396 | +833.6 | +706.5 | +703.8 | +1506.0 | +918.1 |
| same model, other task (dev) | 100% | 132 of 396 | +1413.0 | +1413.0 | +1413.0 | +1506.0 | +1525.0 |
