# MedPocketBench paper pack

- generated_at: `2026-07-09T07:23:11`
- source: `/home/tahiti/MedPocket/results/master/master_results.csv`
- full_plan_jobs: `678`
- workshop_rescue_jobs: `33`

## 1. Minimal factual status

| metric | value |
| --- | --- |
| run_dirs_total | 739 |
| done_total | 738 |
| failed_total | 0 |
| partial_or_empty_total | 1 |
| full_done | 678 |
| workshop_rescue_done | 33 |


## 2. Recommended paper title

`MedPocketBench: Benchmarking Parameter-Efficient Memory Conditioning for 3D Colon Tumor Segmentation`

## 3. Supported and unsupported claims

| Claim | Status |
| --- | --- |
| MedPocket is globally best by single-run Dice | unsupported |
| MedPocket is competitive with residual/Tversky baselines | supported |
| MedPocket improves mean Dice in the Tversky subset | supported |
| MedPocket improves best/mean Dice in matched workshop-rescue subset | supported |
| Loss/backbone choice strongly affects results | supported |
| This is a controlled benchmark/diagnostic study, not a SOTA claim | supported |


## 4. Main benchmark summary

| Setting | n | Best Dice | Mean Dice | Std | Best IoU | Params@Best | Memory overhead@Best | Best run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All baselines | 131 | 0.5167 | 0.4272 | 0.0489 | 0.3885 | 800689 | 0.00% | full_base_48,48,48_res_se0_tversky_s42 |
| All MedPocket | 607 | 0.5060 | 0.4375 | 0.0345 | 0.3787 | 810145 | 1.17% | rescue_many_mp_res_se0_film_add_d16_tversky_s42 |
| Baseline + Tversky | 39 | 0.5167 | 0.4488 | 0.0278 | 0.3885 | 800689 | 0.00% | full_base_48,48,48_res_se0_tversky_s42 |
| MedPocket + Tversky | 50 | 0.5060 | 0.4806 | 0.0141 | 0.3787 | 810145 | 1.17% | rescue_many_mp_res_se0_film_add_d16_tversky_s42 |
| Workshop rescue baseline | 6 | 0.4873 | 0.4756 | 0.0130 | 0.3556 | 800689 | 0.00% | workshop_rescue_base_res_se0_tversky_s42 |
| Workshop rescue MedPocket | 27 | 0.4952 | 0.4778 | 0.0131 | 0.3375 | 814665 | 1.72% | workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 |


## 5. Best runs

| Case | run_name | method | block | se | conditioning | memory_dim | loss | patch | seed | best_val_dice | final_val_iou | params | memory_params | memory_overhead_pct | elapsed_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| global_best | full_base_48,48,48_res_se0_tversky_s42 | baseline | res | 0.0 | none | 0.0 | tversky | 48,48,48 | 42.0 | 0.5167 | 0.3885 | 800689.0 | 0.0 | 0.0000 | 7387.51 |
| baseline_best | full_base_48,48,48_res_se0_tversky_s42 | baseline | res | 0.0 | none | 0.0 | tversky | 48,48,48 | 42.0 | 0.5167 | 0.3885 | 800689.0 | 0.0 | 0.0000 | 7387.51 |
| medpocket_best | rescue_many_mp_res_se0_film_add_d16_tversky_s42 | medpocket | res | 0.0 | film_add | 16.0 | tversky | 48,48,48 | 42.0 | 0.5060 | 0.3787 | 810145.0 | 9456.0 | 1.1672 | 15068.58 |
| workshop_rescue_baseline_best | workshop_rescue_base_res_se0_tversky_s42 | baseline | res | 0.0 | none | 0.0 | tversky | 48,48,48 | 42.0 | 0.4873 | 0.3556 | 800689.0 | 0.0 | 0.0000 | 15120.17 |
| workshop_rescue_medpocket_best | workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | medpocket | res | 0.0 | film_add | 32.0 | tversky | 48,48,48 | 42.0 | 0.4952 | 0.3375 | 814665.0 | 13976.0 | 1.7156 | 15212.54 |


## 6. Best gaps

| Gap | Left Dice | Right Dice | Difference |
| --- | --- | --- | --- |
| best MedPocket - best baseline | 0.5060 | 0.5167 | -0.0107 |
| best rescue MedPocket - best rescue baseline | 0.4952 | 0.4873 | 0.0078 |


## 7. Conditioning summary

| conditioning | n | mean_dice | std_dice | max_dice | mean_overhead |
| --- | --- | --- | --- | --- | --- |
| add | 198 | 0.4394 | 0.0295 | 0.4949 | 0.6248 |
| film_add | 195 | 0.4384 | 0.0318 | 0.5060 | 3.4801 |
| film | 214 | 0.4350 | 0.0406 | 0.5031 | 2.8739 |


## 8. Conditioning by memory dimension

| conditioning | memory_dim | n | mean_dice | std_dice | max_dice | mean_overhead |
| --- | --- | --- | --- | --- | --- | --- |
| add | 32.0 | 41 | 0.4452 | 0.0305 | 0.4937 | 0.3998 |
| film_add | 32.0 | 40 | 0.4421 | 0.0303 | 0.4952 | 1.7233 |
| film | 128.0 | 40 | 0.4421 | 0.0314 | 0.4987 | 8.2149 |
| film_add | 128.0 | 40 | 0.4417 | 0.0290 | 0.4860 | 9.5055 |
| add | 128.0 | 41 | 0.4409 | 0.0306 | 0.4949 | 1.5452 |
| film | 32.0 | 42 | 0.4396 | 0.0354 | 0.4920 | 1.3516 |
| add | 8.0 | 38 | 0.4393 | 0.0257 | 0.4925 | 0.1093 |
| film | 8.0 | 38 | 0.4390 | 0.0306 | 0.5031 | 0.8682 |
| film | 16.0 | 38 | 0.4384 | 0.0333 | 0.5001 | 0.9722 |
| film_add | 8.0 | 37 | 0.4377 | 0.0341 | 0.4982 | 0.9749 |
| film_add | 16.0 | 37 | 0.4368 | 0.0323 | 0.5060 | 1.1729 |
| add | 16.0 | 37 | 0.4357 | 0.0294 | 0.4834 | 0.2064 |
| add | 64.0 | 41 | 0.4356 | 0.0312 | 0.4803 | 0.7845 |
| film_add | 64.0 | 41 | 0.4338 | 0.0339 | 0.4824 | 3.6584 |
| film | 64.0 | 56 | 0.4214 | 0.0558 | 0.5013 | 2.8521 |


## 9. Seed-stable configurations

| method | block | se | conditioning | memory_dim | loss | patch | n | mean_dice | std_dice | max_dice |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| medpocket | res | 0.0 | add | 32.0 | tversky | 48,48,48 | 4 | 0.4899 | 0.0039 | 0.4937 |
| medpocket | res | 0.0 | film | 64.0 | tversky | 48,48,48 | 4 | 0.4884 | 0.0111 | 0.5013 |
| medpocket | res | 0.0 | film_add | 32.0 | tversky | 48,48,48 | 4 | 0.4876 | 0.0074 | 0.4952 |
| medpocket | res | 0.0 | film | 128.0 | dice_bce | 48,48,48 | 3 | 0.4866 | 0.0084 | 0.4935 |
| baseline | res | 0.0 | none | 0.0 | tversky | 48,48,48 | 6 | 0.4855 | 0.0180 | 0.5167 |
| medpocket | res | 0.0 | film | 32.0 | tversky | 48,48,48 | 4 | 0.4833 | 0.0101 | 0.4920 |
| medpocket | res | 0.0 | add | 128.0 | tversky | 48,48,48 | 4 | 0.4815 | 0.0115 | 0.4949 |
| medpocket | res | 0.0 | film | 16.0 | dice_bce | 48,48,48 | 3 | 0.4804 | 0.0120 | 0.4941 |
| medpocket | res | 0.0 | film_add | 32.0 | dice_bce | 48,48,48 | 3 | 0.4800 | 0.0123 | 0.4941 |
| medpocket | res | 0.0 | film_add | 8.0 | dice_bce | 48,48,48 | 3 | 0.4791 | 0.0090 | 0.4893 |
| medpocket | res | 0.0 | film_add | 128.0 | dice_bce | 48,48,48 | 3 | 0.4773 | 0.0101 | 0.4860 |
| medpocket | res | 0.0 | film_add | 64.0 | dice_bce | 48,48,48 | 3 | 0.4769 | 0.0092 | 0.4824 |
| medpocket | res | 1.0 | film | 64.0 | dice_bce | 48,48,48 | 3 | 0.4768 | 0.0085 | 0.4861 |
| medpocket | res | 0.0 | film_add | 16.0 | dice_bce | 48,48,48 | 3 | 0.4759 | 0.0186 | 0.4900 |
| baseline | plain | 1.0 | none | 0.0 | tversky | 48,48,48 | 3 | 0.4754 | 0.0237 | 0.5014 |
| medpocket | res | 0.0 | add | 64.0 | tversky | 48,48,48 | 4 | 0.4751 | 0.0065 | 0.4803 |
| medpocket | res | 0.0 | film | 32.0 | dice_bce | 48,48,48 | 3 | 0.4748 | 0.0036 | 0.4786 |
| medpocket | res | 1.0 | film_add | 128.0 | dice_bce | 48,48,48 | 3 | 0.4746 | 0.0105 | 0.4839 |
| medpocket | res | 0.0 | film | 8.0 | dice_bce | 48,48,48 | 3 | 0.4739 | 0.0040 | 0.4769 |
| medpocket | res | 0.0 | film_add | 128.0 | tversky | 48,48,48 | 4 | 0.4737 | 0.0070 | 0.4831 |
| medpocket | res | 0.0 | add | 8.0 | dice_bce | 48,48,48 | 3 | 0.4736 | 0.0047 | 0.4783 |
| baseline | plain | 1.0 | none | 0.0 | dice_bce | 48,48,48 | 3 | 0.4727 | 0.0118 | 0.4808 |
| baseline | res | 1.0 | none | 0.0 | tversky | 48,48,48 | 3 | 0.4727 | 0.0072 | 0.4793 |
| medpocket | res | 1.0 | add | 32.0 | dice_bce | 48,48,48 | 3 | 0.4726 | 0.0225 | 0.4881 |
| medpocket | res | 0.0 | film | 128.0 | tversky | 48,48,48 | 4 | 0.4725 | 0.0198 | 0.4919 |


## 10. Compact MedPocket top, overhead <= 2%

| run_name | conditioning | memory_dim | loss | seed | best_val_dice | final_val_iou | params | memory_params | memory_overhead_pct | elapsed_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rescue_many_mp_res_se0_film_add_d16_tversky_s42 | film_add | 16.0 | tversky | 42.0 | 0.5060 | 0.3787 | 810145.0 | 9456.0 | 1.1672 | 15068.5785 |
| rescue_many_mp_res_se0_film_d8_tversky_s42 | film | 8.0 | tversky | 42.0 | 0.5031 | 0.3813 | 807669.0 | 6980.0 | 0.8642 | 15074.6284 |
| rescue_many_mp_res_se0_film_d16_tversky_s42 | film | 16.0 | tversky | 42.0 | 0.5001 | 0.3787 | 808513.0 | 7824.0 | 0.9677 | 15280.3208 |
| rescue_many_mp_res_se0_film_add_d8_tversky_s42 | film_add | 8.0 | tversky | 42.0 | 0.4982 | 0.3708 | 808533.0 | 7844.0 | 0.9702 | 15422.2105 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | film_add | 32.0 | tversky | 42.0 | 0.4952 | 0.3375 | 814665.0 | 13976.0 | 1.7156 | 15212.5355 |
| workshop_rescue_mp_res_se0_add_d128_tversky_s43 | add | 128.0 | tversky | 43.0 | 0.4949 | 0.3620 | 813201.0 | 12512.0 | 1.5386 | 14746.3523 |
| full_mp_48,48,48_res_se0_film_d16_s43 | film | 16.0 | dice_bce | 43.0 | 0.4941 | 0.3643 | 808513.0 | 7824.0 | 0.9677 | 7760.1843 |
| full_mp_48,48,48_res_se0_film_add_d32_s42 | film_add | 32.0 | dice_bce | 42.0 | 0.4941 | 0.3692 | 814665.0 | 13976.0 | 1.7156 | 7303.2579 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s42 | add | 32.0 | tversky | 42.0 | 0.4937 | 0.3753 | 803889.0 | 3200.0 | 0.3981 | 15272.5181 |
| rescue_many_mp_res_se1_film_d16_tversky_s42 | film | 16.0 | tversky | 42.0 | 0.4926 | 0.3726 | 812601.0 | 7824.0 | 0.9628 | 15558.5691 |
| rescue_many_mp_res_se0_add_d8_tversky_s42 | add | 8.0 | tversky | 42.0 | 0.4925 | 0.3755 | 801561.0 | 872.0 | 0.1088 | 15074.5298 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s43 | film_add | 32.0 | tversky | 43.0 | 0.4925 | 0.3484 | 814665.0 | 13976.0 | 1.7156 | 9269.2365 |
| rescue_many_mp_res_se0_add_d32_tversky_s42 | add | 32.0 | tversky | 42.0 | 0.4924 | 0.3651 | 803889.0 | 3200.0 | 0.3981 | 15081.6070 |
| rescue_many_mp_res_se0_film_d32_tversky_s42 | film | 32.0 | tversky | 42.0 | 0.4920 | 0.3664 | 811497.0 | 10808.0 | 1.3319 | 15289.0643 |
| workshop_rescue_mp_res_se0_film_d32_tversky_s43 | film | 32.0 | tversky | 43.0 | 0.4918 | 0.3707 | 811497.0 | 10808.0 | 1.3319 | 9265.3765 |


## 11. Contributions

1. We introduce **MedPocketBench**, a controlled benchmark for compact memory-conditioned 3D segmentation on MSD Task10 Colon.
2. We evaluate `738` completed runs covering backbone type, loss function, conditioning mechanism, memory size, patch size, and seed.
3. We show that the strongest single run is `full_base_48,48,48_res_se0_tversky_s42` with Dice `0.5167`, while the best MedPocket variant reaches Dice `0.5060` with `1.17%` memory overhead.
4. We report accuracy, parameter overhead, runtime, and seed-level stability to separate genuine gains from configuration and training variability.

## 12. Abstract draft

We present MedPocketBench, a controlled benchmark of compact memory conditioning for 3D colon tumor segmentation on MSD Task10 Colon. Rather than claiming universal architectural superiority, the benchmark evaluates how residual capacity, loss design, conditioning type, memory dimensionality, and seed variability affect segmentation quality and efficiency. Across 738 completed runs, the strongest single configuration is a residual Tversky baseline with Dice 0.5167. The best MedPocket variant reaches Dice 0.5060 with 1.17% memory overhead. MedPocket improves the average Dice over all baselines (0.4375 vs. 0.4272) and in the Tversky subset (0.4806 vs. 0.4488), while the matched workshop-rescue comparison shows similar mean performance (0.4778 vs. 0.4756). These results suggest that compact memory conditioning is a competitive parameter-efficient mechanism, but its benefit is conditional on loss choice, backbone strength, and stochastic training effects.

## 13. Introduction framing

Medical segmentation papers often emphasize architectural novelty, but controlled benchmarks show that preprocessing, loss design, residual capacity, patch sampling, and training protocol can dominate final performance. This is especially important for small or difficult 3D lesion segmentation tasks, where sparse foreground regions make isolated best-run results unstable. We therefore frame compact memory conditioning as a benchmarking problem rather than only as a new model proposal.

MedPocketBench studies whether small learnable memory modules can provide useful conditioning for 3D colon tumor segmentation without large parameter overhead. The benchmark compares plain and residual backbones, Dice-BCE, focal-Dice, and Tversky losses, multiple conditioning operators, memory dimensions, patch sizes, and seeds. The goal is to identify when memory conditioning is competitive, when it fails, and how much it costs.

## 14. Results wording

The benchmark does not support a simple best-score dominance claim. The strongest single run is the residual Tversky baseline, `full_base_48,48,48_res_se0_tversky_s42`, with Dice 0.5167. The best MedPocket run reaches Dice 0.5060, giving a best-run gap of -0.0107 relative to the best baseline.

At the aggregate level, MedPocket is stronger than the baselines on mean Dice across the full sweep (0.4375 vs. 0.4272) and in the Tversky subset (0.4806 vs. 0.4488). In the matched workshop-rescue subset, MedPocket and baseline performance are close, with mean Dice 0.4778 vs. 0.4756. This supports a benchmark conclusion: compact memory conditioning is competitive and parameter-efficient, but its gains are conditional rather than universal.

## 15. Discussion bullets

- Best single-run Dice remains a residual Tversky baseline.
- MedPocket improves mean Dice in broad and Tversky-filtered sweeps.
- The best compact MedPocket variants stay close to the global best with low memory overhead.
- High-dimensional FiLM/FiLM-add variants can add overhead without guaranteed Dice gains.
- Seed and sampling variability are large enough that mean/std reporting is necessary.
- The paper should be positioned as benchmark/diagnostic evidence, not as a SOTA accuracy claim.

## 16. LaTeX main table

```latex
\begin{tabular}{lrllllrll}
\toprule
Setting & n & Best Dice & Mean Dice & Std & Best IoU & Params@Best & Memory overhead@Best & Best run \\
\midrule
All baselines & 131 & 0.5167 & 0.4272 & 0.0489 & 0.3885 & 800689 & 0.00\% & full\_base\_48,48,48\_res\_se0\_tversky\_s42 \\
All MedPocket & 607 & 0.5060 & 0.4375 & 0.0345 & 0.3787 & 810145 & 1.17\% & rescue\_many\_mp\_res\_se0\_film\_add\_d16\_tversky\_s42 \\
Baseline + Tversky & 39 & 0.5167 & 0.4488 & 0.0278 & 0.3885 & 800689 & 0.00\% & full\_base\_48,48,48\_res\_se0\_tversky\_s42 \\
MedPocket + Tversky & 50 & 0.5060 & 0.4806 & 0.0141 & 0.3787 & 810145 & 1.17\% & rescue\_many\_mp\_res\_se0\_film\_add\_d16\_tversky\_s42 \\
Workshop rescue baseline & 6 & 0.4873 & 0.4756 & 0.0130 & 0.3556 & 800689 & 0.00\% & workshop\_rescue\_base\_res\_se0\_tversky\_s42 \\
Workshop rescue MedPocket & 27 & 0.4952 & 0.4778 & 0.0131 & 0.3375 & 814665 & 1.72\% & workshop\_rescue\_mp\_res\_se0\_film\_add\_d32\_tversky\_s42 \\
\bottomrule
\end{tabular}

```

## 17. Output files

| file | path |
| --- | --- |
| paper_pack_md | /home/tahiti/MedPocket/results/paper_pack/MEDPOCKETBENCH_PAPER_PACK.md |
| main_benchmark_summary_csv | /home/tahiti/MedPocket/results/paper_pack/main_benchmark_summary.csv |
| best_runs_csv | /home/tahiti/MedPocket/results/paper_pack/best_runs.csv |
| best_gaps_csv | /home/tahiti/MedPocket/results/paper_pack/best_gaps.csv |
| conditioning_summary_csv | /home/tahiti/MedPocket/results/paper_pack/conditioning_summary.csv |
| conditioning_memory_summary_csv | /home/tahiti/MedPocket/results/paper_pack/conditioning_memory_summary.csv |
| seed_stability_summary_csv | /home/tahiti/MedPocket/results/paper_pack/seed_stability_summary.csv |
| compact_medpocket_top_csv | /home/tahiti/MedPocket/results/paper_pack/compact_medpocket_top.csv |
