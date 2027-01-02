Pairs: 10  |  95% bootstrap CIs, 5000 resamples (resampling whole pairs)

| Model | Skill | Accuracy (95% CI) | Pair accuracy (95% CI) |
|---|---|---|---|
| gpt-oss-20b | no | 75.0% (60.0%-90.0%) | 50.0% (20.0%-80.0%) |
| gpt-oss-20b | yes | 65.0% (50.0%-80.0%) | 30.0% (0.0%-60.0%) |
| gpt-oss-120b | no | 100.0% (100.0%-100.0%) | 100.0% (100.0%-100.0%) |
| gpt-oss-120b | yes | 80.0% (65.0%-95.0%) | 60.0% (30.0%-90.0%) |

Effect of the skill (skill minus baseline):

| Model | Metric | Change (95% CI) | Verdict |
|---|---|---|---|
| gpt-oss-20b | Accuracy | -10.0% (-25.0% to +0.0%) | no detectable effect |
| gpt-oss-20b | Pair accuracy | -20.0% (-50.0% to +0.0%) | no detectable effect |
| gpt-oss-120b | Accuracy | -20.0% (-35.0% to -5.0%) | worse |
| gpt-oss-120b | Pair accuracy | -40.0% (-70.0% to -10.0%) | worse |
