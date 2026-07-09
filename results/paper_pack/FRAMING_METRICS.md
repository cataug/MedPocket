# Countable benchmark-framing metrics

- generated_at: `2026-07-09T07:32:55`
- source: `/home/tahiti/MedPocket/results/master/master_results.csv`

## 1. What is actually counted

| framing | direct_metric | counted_proxy | sections |
| --- | --- | --- | --- |
| nnU-Net-style framing | no | protocol sensitivity: loss/backbone/patch/seed/configuration effects | 4, 5, 6 |
| MSD-style benchmark framing | yes | plan completion, runs, Dice, IoU on MSD Task10 Colon | 2, 3 |
| MONAI / efficiency-style reporting | yes | params, memory_params, memory_overhead_pct, elapsed_sec, peak_cuda_mem_gb | 7, 8, 9 |
| MedSegBench-style positioning | no | benchmark coverage, matched subset, best/mean/std, gap analysis | 10, 11 |


## 2. Dataset / plan completion metrics

| metric | value |
| --- | --- |
| run_dirs_total | 739 |
| done_total | 738 |
| failed_total | 0 |
| partial_or_empty_total | 1 |
| full_done | 678 |
| workshop_rescue_done | 33 |


## 3. Plan progress

| plan | plan_jobs | found_runs | done | failed | partial_or_empty | path |
| --- | --- | --- | --- | --- | --- | --- |
| full | 678 | 678 | 678 | 0 | 0 | /home/tahiti/MedPocket/results/plans/plan_full.csv |
| workshop_rescue_33 | 33 | 33 | 33 | 0 | 0 | /home/tahiti/MedPocket/results/plans/plan_workshop_rescue_33.csv |
| rescue_many | 180 | 24 | 23 | 0 | 1 | /home/tahiti/MedPocket/results/plans/plan_rescue_many_medpocket.csv |
| rescue_big |  | 0 | 0 | 0 | 0 |  |


## 4. Main benchmark numeric summary

| setting | n | best_dice | mean_dice | std_dice | best_iou | params_at_best | overhead_at_best | best_run |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| All baselines | 131 | 0.5167 | 0.4272 | 0.0489 | 0.3885 | 800689 | 0.0000 | full_base_48,48,48_res_se0_tversky_s42 |
| All MedPocket | 607 | 0.5060 | 0.4375 | 0.0345 | 0.3787 | 810145 | 1.1672 | rescue_many_mp_res_se0_film_add_d16_tversky_s42 |
| Baseline + Tversky | 39 | 0.5167 | 0.4488 | 0.0278 | 0.3885 | 800689 | 0.0000 | full_base_48,48,48_res_se0_tversky_s42 |
| MedPocket + Tversky | 50 | 0.5060 | 0.4806 | 0.0141 | 0.3787 | 810145 | 1.1672 | rescue_many_mp_res_se0_film_add_d16_tversky_s42 |
| Workshop rescue baseline | 6 | 0.4873 | 0.4756 | 0.0130 | 0.3556 | 800689 | 0.0000 | workshop_rescue_base_res_se0_tversky_s42 |
| Workshop rescue MedPocket | 27 | 0.4952 | 0.4778 | 0.0131 | 0.3375 | 814665 | 1.7156 | workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 |


## 5. nnU-Net-style protocol sensitivity proxies

| factor | levels | best_level | best_mean_dice | worst_level | worst_mean_dice | range_of_means |
| --- | --- | --- | --- | --- | --- | --- |
| patch | 3 | 48,48,48 | 0.4683 | 80,80,80 | 0.4079 | 0.0604 |
| loss | 3 | tversky | 0.4667 | dice_bce | 0.4310 | 0.0357 |
| memory_dim | 6 | 32.0 | 0.4423 | 0.0 | 0.4272 | 0.0151 |
| conditioning | 4 | add | 0.4394 | none | 0.4272 | 0.0122 |
| se | 2 | 0.0 | 0.4413 | 1.0 | 0.4299 | 0.0115 |
| method | 2 | medpocket | 0.4375 | baseline | 0.4272 | 0.0104 |
| block | 2 | res | 0.4368 | plain | 0.4343 | 0.0024 |


## 6. Loss / backbone summaries

### 6.1 By loss

| loss | n | mean_dice | std_dice | min_dice | max_dice | mean_iou | mean_params | mean_overhead | mean_elapsed_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tversky | 89 | 0.4667 | 0.0264 | 0.3981 | 0.5167 | 0.3222 | 812093.8090 | 1.4879 | 11444.8227 |
| focal_dice | 39 | 0.4388 | 0.0275 | 0.3807 | 0.4813 | 0.2972 | 796987.4615 | 0.0000 | 8906.0673 |
| dice_bce | 610 | 0.4310 | 0.0375 | 0.1741 | 0.4987 | 0.2876 | 811895.8689 | 2.1064 | 8507.0997 |


### 6.2 By method / block / loss

| method | block | loss | n | mean_dice | std_dice | min_dice | max_dice | mean_iou | mean_params | mean_overhead | mean_elapsed_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| medpocket | res | tversky | 50 | 0.4806 | 0.0141 | 0.4414 | 0.5060 | 0.3285 | 823876.7600 | 2.6484 | 13436.0338 |
| baseline | res | tversky | 21 | 0.4542 | 0.0293 | 0.3981 | 0.5167 | 0.3197 | 802441.0000 | 0.0000 | 9233.4089 |
| baseline | plain | tversky | 18 | 0.4425 | 0.0253 | 0.4083 | 0.5014 | 0.3075 | 790625.0000 | 0.0000 | 8493.6636 |
| baseline | res | focal_dice | 21 | 0.4401 | 0.0294 | 0.3883 | 0.4813 | 0.2976 | 802441.0000 | 0.0000 | 9235.9894 |
| baseline | plain | focal_dice | 18 | 0.4373 | 0.0259 | 0.3807 | 0.4805 | 0.2967 | 790625.0000 | 0.0000 | 8521.1582 |
| medpocket | plain | dice_bce | 271 | 0.4338 | 0.0299 | 0.3326 | 0.4869 | 0.2943 | 808266.1218 | 2.3006 | 8543.1111 |
| medpocket | res | dice_bce | 286 | 0.4336 | 0.0360 | 0.2076 | 0.4987 | 0.2859 | 820829.5804 | 2.3128 | 8520.9795 |
| baseline | plain | dice_bce | 19 | 0.4315 | 0.0371 | 0.3288 | 0.4808 | 0.2886 | 767476.7895 | 0.0000 | 8082.6355 |
| baseline | res | dice_bce | 34 | 0.3866 | 0.0671 | 0.1741 | 0.4804 | 0.2482 | 790501.2353 | 0.0000 | 8340.5152 |


## 7. Seed variability

### 7.1 Best mean over seed-stable configs

| method | block | se | conditioning | memory_dim | loss | patch | n | mean_dice | std_dice | min_dice | max_dice |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| medpocket | res | 0 | add | 32 | tversky | 48,48,48 | 4 | 0.4899 | 0.0039 | 0.4852 | 0.4937 |
| medpocket | res | 0 | film | 64 | tversky | 48,48,48 | 4 | 0.4884 | 0.0111 | 0.4775 | 0.5013 |
| medpocket | res | 0 | film_add | 32 | tversky | 48,48,48 | 4 | 0.4876 | 0.0074 | 0.4794 | 0.4952 |
| medpocket | res | 0 | film | 128 | dice_bce | 48,48,48 | 3 | 0.4866 | 0.0084 | 0.4773 | 0.4935 |
| baseline | res | 0 | none | 0 | tversky | 48,48,48 | 6 | 0.4855 | 0.0180 | 0.4620 | 0.5167 |
| medpocket | res | 0 | film | 32 | tversky | 48,48,48 | 4 | 0.4833 | 0.0101 | 0.4730 | 0.4920 |
| medpocket | res | 0 | add | 128 | tversky | 48,48,48 | 4 | 0.4815 | 0.0115 | 0.4718 | 0.4949 |
| medpocket | res | 0 | film | 16 | dice_bce | 48,48,48 | 3 | 0.4804 | 0.0120 | 0.4715 | 0.4941 |
| medpocket | res | 0 | film_add | 32 | dice_bce | 48,48,48 | 3 | 0.4800 | 0.0123 | 0.4709 | 0.4941 |
| medpocket | res | 0 | film_add | 8 | dice_bce | 48,48,48 | 3 | 0.4791 | 0.0090 | 0.4723 | 0.4893 |
| medpocket | res | 0 | film_add | 128 | dice_bce | 48,48,48 | 3 | 0.4773 | 0.0101 | 0.4662 | 0.4860 |
| medpocket | res | 0 | film_add | 64 | dice_bce | 48,48,48 | 3 | 0.4769 | 0.0092 | 0.4663 | 0.4824 |
| medpocket | res | 1 | film | 64 | dice_bce | 48,48,48 | 3 | 0.4768 | 0.0085 | 0.4697 | 0.4861 |
| medpocket | res | 0 | film_add | 16 | dice_bce | 48,48,48 | 3 | 0.4759 | 0.0186 | 0.4548 | 0.4900 |
| baseline | plain | 1 | none | 0 | tversky | 48,48,48 | 3 | 0.4754 | 0.0237 | 0.4549 | 0.5014 |
| medpocket | res | 0 | add | 64 | tversky | 48,48,48 | 4 | 0.4751 | 0.0065 | 0.4665 | 0.4803 |
| medpocket | res | 0 | film | 32 | dice_bce | 48,48,48 | 3 | 0.4748 | 0.0036 | 0.4713 | 0.4786 |
| medpocket | res | 1 | film_add | 128 | dice_bce | 48,48,48 | 3 | 0.4746 | 0.0105 | 0.4633 | 0.4839 |
| medpocket | res | 0 | film | 8 | dice_bce | 48,48,48 | 3 | 0.4739 | 0.0040 | 0.4693 | 0.4769 |
| medpocket | res | 0 | film_add | 128 | tversky | 48,48,48 | 4 | 0.4737 | 0.0070 | 0.4662 | 0.4831 |
| medpocket | res | 0 | add | 8 | dice_bce | 48,48,48 | 3 | 0.4736 | 0.0047 | 0.4689 | 0.4783 |
| baseline | plain | 1 | none | 0 | dice_bce | 48,48,48 | 3 | 0.4727 | 0.0118 | 0.4591 | 0.4808 |
| baseline | res | 1 | none | 0 | tversky | 48,48,48 | 3 | 0.4727 | 0.0072 | 0.4649 | 0.4793 |
| medpocket | res | 1 | add | 32 | dice_bce | 48,48,48 | 3 | 0.4726 | 0.0225 | 0.4468 | 0.4881 |
| medpocket | res | 0 | film | 128 | tversky | 48,48,48 | 4 | 0.4725 | 0.0198 | 0.4483 | 0.4919 |
| baseline | res | 0 | none | 0 | focal_dice | 48,48,48 | 6 | 0.4725 | 0.0115 | 0.4502 | 0.4813 |
| medpocket | res | 0 | add | 64 | dice_bce | 48,48,48 | 3 | 0.4724 | 0.0044 | 0.4692 | 0.4775 |
| medpocket | plain | 0 | film_add | 8 | dice_bce | 48,48,48 | 3 | 0.4720 | 0.0045 | 0.4670 | 0.4758 |
| medpocket | plain | 1 | film_add | 16 | dice_bce | 48,48,48 | 3 | 0.4713 | 0.0145 | 0.4569 | 0.4859 |
| medpocket | plain | 0 | film_add | 128 | dice_bce | 48,48,48 | 3 | 0.4711 | 0.0090 | 0.4609 | 0.4779 |


### 7.2 Highest seed variability

| method | block | se | conditioning | memory_dim | loss | patch | n | mean_dice | std_dice | min_dice | max_dice |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| baseline | res | 0 | none | 0 | dice_bce | 48,48,48 | 4 | 0.4288 | 0.0840 | 0.3035 | 0.4804 |
| medpocket | res | 1 | film_add | 64 | dice_bce | 48,48,48 | 4 | 0.4341 | 0.0752 | 0.3224 | 0.4808 |
| baseline | res | 1 | none | 0 | dice_bce | 64,64,64 | 18 | 0.3589 | 0.0716 | 0.1741 | 0.4307 |
| baseline | plain | 0 | none | 0 | dice_bce | 48,48,48 | 4 | 0.4344 | 0.0705 | 0.3288 | 0.4720 |
| medpocket | res | 1 | film | 64 | dice_bce | 64,64,64 | 18 | 0.3786 | 0.0676 | 0.2076 | 0.4484 |
| medpocket | plain | 0 | film | 32 | dice_bce | 48,48,48 | 4 | 0.4321 | 0.0668 | 0.3326 | 0.4744 |
| medpocket | plain | 0 | film_add | 8 | dice_bce | 80,80,80 | 3 | 0.3925 | 0.0356 | 0.3585 | 0.4294 |
| medpocket | res | 0 | film | 32 | dice_bce | 80,80,80 | 3 | 0.4143 | 0.0346 | 0.3797 | 0.4489 |
| medpocket | res | 0 | add | 16 | dice_bce | 80,80,80 | 3 | 0.4177 | 0.0332 | 0.3822 | 0.4481 |
| medpocket | res | 0 | add | 64 | dice_bce | 80,80,80 | 3 | 0.4177 | 0.0331 | 0.3889 | 0.4538 |
| medpocket | res | 1 | add | 128 | dice_bce | 80,80,80 | 3 | 0.4234 | 0.0330 | 0.3884 | 0.4538 |
| medpocket | plain | 0 | film | 128 | dice_bce | 80,80,80 | 3 | 0.4237 | 0.0305 | 0.3928 | 0.4538 |
| medpocket | plain | 1 | film_add | 16 | dice_bce | 64,64,64 | 3 | 0.4433 | 0.0301 | 0.4111 | 0.4706 |
| medpocket | plain | 1 | film_add | 32 | dice_bce | 80,80,80 | 3 | 0.4037 | 0.0297 | 0.3772 | 0.4358 |
| medpocket | plain | 0 | film_add | 64 | dice_bce | 64,64,64 | 3 | 0.4213 | 0.0291 | 0.3901 | 0.4476 |
| baseline | plain | 0 | none | 0 | dice_bce | 64,64,64 | 3 | 0.4230 | 0.0284 | 0.4032 | 0.4556 |
| medpocket | plain | 1 | film_add | 8 | dice_bce | 80,80,80 | 3 | 0.4014 | 0.0283 | 0.3824 | 0.4340 |
| baseline | res | 1 | none | 0 | dice_bce | 80,80,80 | 3 | 0.3994 | 0.0270 | 0.3810 | 0.4304 |
| medpocket | plain | 0 | film_add | 128 | dice_bce | 80,80,80 | 3 | 0.4045 | 0.0267 | 0.3800 | 0.4329 |
| medpocket | res | 1 | add | 128 | dice_bce | 64,64,64 | 3 | 0.4319 | 0.0259 | 0.4023 | 0.4500 |
| medpocket | plain | 0 | film_add | 16 | dice_bce | 64,64,64 | 3 | 0.4244 | 0.0258 | 0.3952 | 0.4443 |
| medpocket | plain | 0 | film | 32 | dice_bce | 80,80,80 | 3 | 0.4075 | 0.0257 | 0.3884 | 0.4367 |
| medpocket | plain | 1 | film | 16 | dice_bce | 64,64,64 | 3 | 0.4347 | 0.0251 | 0.4185 | 0.4636 |
| medpocket | plain | 0 | add | 64 | dice_bce | 80,80,80 | 3 | 0.4078 | 0.0248 | 0.3831 | 0.4326 |
| baseline | res | 1 | none | 0 | tversky | 80,80,80 | 3 | 0.4261 | 0.0247 | 0.3981 | 0.4451 |
| baseline | plain | 0 | none | 0 | focal_dice | 80,80,80 | 3 | 0.4070 | 0.0246 | 0.3807 | 0.4295 |
| medpocket | res | 1 | film | 128 | dice_bce | 48,48,48 | 3 | 0.4706 | 0.0244 | 0.4562 | 0.4987 |
| medpocket | res | 0 | add | 8 | dice_bce | 64,64,64 | 3 | 0.4321 | 0.0244 | 0.4179 | 0.4603 |
| medpocket | plain | 1 | add | 32 | dice_bce | 80,80,80 | 3 | 0.4399 | 0.0243 | 0.4118 | 0.4543 |
| medpocket | plain | 1 | film | 64 | dice_bce | 80,80,80 | 3 | 0.3985 | 0.0240 | 0.3835 | 0.4262 |


## 8. MONAI-style efficiency reporting by method

| method | n | mean_dice | std_dice | min_dice | max_dice | mean_iou | mean_params | mean_overhead | mean_elapsed_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| medpocket | 607 | 0.4375 | 0.0345 | 0.2076 | 0.5060 | 0.2932 | 815471.5272 | 2.3350 | 8935.7248 |
| baseline | 131 | 0.4272 | 0.0489 | 0.1741 | 0.5167 | 0.2883 | 791023.8397 | 0.0000 | 8635.6622 |


## 9. Efficiency top: Dice with overhead <= 2%

| run_name | method | conditioning | memory_dim | loss | seed | best_val_dice | final_val_iou | params | memory_params | memory_overhead_pct | elapsed_sec | peak_cuda_mem_gb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full_base_48,48,48_res_se0_tversky_s42 | baseline | none | 0 | tversky | 42 | 0.5167 | 0.3885 | 800689 | 0 | 0.0000 | 7387.5148 | 0.3408 |
| rescue_many_mp_res_se0_film_add_d16_tversky_s42 | medpocket | film_add | 16 | tversky | 42 | 0.5060 | 0.3787 | 810145 | 9456 | 1.1672 | 15068.5785 | 0.3573 |
| rescue_many_mp_res_se0_film_d8_tversky_s42 | medpocket | film | 8 | tversky | 42 | 0.5031 | 0.3813 | 807669 | 6980 | 0.8642 | 15074.6284 | 0.3573 |
| full_base_48,48,48_plain_se1_tversky_s42 | baseline | none | 0 | tversky | 42 | 0.5014 | 0.3733 | 792669 | 0 | 0.0000 | 7294.9561 | 0.3408 |
| rescue_many_mp_res_se0_film_d16_tversky_s42 | medpocket | film | 16 | tversky | 42 | 0.5001 | 0.3787 | 808513 | 7824 | 0.9677 | 15280.3208 | 0.3573 |
| rescue_many_mp_res_se0_film_add_d8_tversky_s42 | medpocket | film_add | 8 | tversky | 42 | 0.4982 | 0.3708 | 808533 | 7844 | 0.9702 | 15422.2105 | 0.3573 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | medpocket | film_add | 32 | tversky | 42 | 0.4952 | 0.3375 | 814665 | 13976 | 1.7156 | 15212.5355 | 0.3574 |
| workshop_rescue_mp_res_se0_add_d128_tversky_s43 | medpocket | add | 128 | tversky | 43 | 0.4949 | 0.3620 | 813201 | 12512 | 1.5386 | 14746.3523 | 0.3569 |
| full_mp_48,48,48_res_se0_film_d16_s43 | medpocket | film | 16 | dice_bce | 43 | 0.4941 | 0.3643 | 808513 | 7824 | 0.9677 | 7760.1843 | 0.3573 |
| full_mp_48,48,48_res_se0_film_add_d32_s42 | medpocket | film_add | 32 | dice_bce | 42 | 0.4941 | 0.3692 | 814665 | 13976 | 1.7156 | 7303.2579 | 0.3574 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s42 | medpocket | add | 32 | tversky | 42 | 0.4937 | 0.3753 | 803889 | 3200 | 0.3981 | 15272.5181 | 0.3568 |
| rescue_many_mp_res_se1_film_d16_tversky_s42 | medpocket | film | 16 | tversky | 42 | 0.4926 | 0.3726 | 812601 | 7824 | 0.9628 | 15558.5691 | 0.3569 |
| rescue_many_mp_res_se0_add_d8_tversky_s42 | medpocket | add | 8 | tversky | 42 | 0.4925 | 0.3755 | 801561 | 872 | 0.1088 | 15074.5298 | 0.3567 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s43 | medpocket | film_add | 32 | tversky | 43 | 0.4925 | 0.3484 | 814665 | 13976 | 1.7156 | 9269.2365 | 0.3574 |
| rescue_many_mp_res_se0_add_d32_tversky_s42 | medpocket | add | 32 | tversky | 42 | 0.4924 | 0.3651 | 803889 | 3200 | 0.3981 | 15081.6070 | 0.3568 |
| rescue_many_mp_res_se0_film_d32_tversky_s42 | medpocket | film | 32 | tversky | 42 | 0.4920 | 0.3664 | 811497 | 10808 | 1.3319 | 15289.0643 | 0.3574 |
| workshop_rescue_mp_res_se0_film_d32_tversky_s43 | medpocket | film | 32 | tversky | 43 | 0.4918 | 0.3707 | 811497 | 10808 | 1.3319 | 9265.3765 | 0.3574 |
| full_mp_48,48,48_res_se0_film_add_d16_s44 | medpocket | film_add | 16 | dice_bce | 44 | 0.4900 | 0.3332 | 810145 | 9456 | 1.1672 | 8067.4372 | 0.3573 |
| full_mp_48,48,48_res_se0_film_add_d8_s42 | medpocket | film_add | 8 | dice_bce | 42 | 0.4893 | 0.3635 | 808533 | 7844 | 0.9702 | 7608.2227 | 0.3573 |
| full_base_48,48,48_res_se0_tversky_s44 | baseline | none | 0 | tversky | 44 | 0.4893 | 0.3556 | 800689 | 0 | 0.0000 | 8149.1923 | 0.3408 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s43 | medpocket | add | 32 | tversky | 43 | 0.4882 | 0.3586 | 803889 | 3200 | 0.3981 | 14893.3512 | 0.3568 |
| full_mp_48,48,48_res_se1_add_d32_s42 | medpocket | add | 32 | dice_bce | 42 | 0.4881 | 0.3574 | 807977 | 3200 | 0.3961 | 7480.4837 | 0.3569 |
| workshop_rescue_base_res_se0_tversky_s42 | baseline | none | 0 | tversky | 42 | 0.4873 | 0.3556 | 800689 | 0 | 0.0000 | 15120.1738 | 0.3408 |
| rescue_many_mp_res_se0_add_d128_tversky_s42 | medpocket | add | 128 | tversky | 42 | 0.4873 | 0.3650 | 813201 | 12512 | 1.5386 | 15112.2205 | 0.3569 |
| full_mp_48,48,48_plain_se0_add_d8_s42 | medpocket | add | 8 | dice_bce | 42 | 0.4869 | 0.3733 | 789453 | 872 | 0.1105 | 3809.8963 | 0.3570 |
| full_mp_48,48,48_plain_se1_film_add_d16_s43 | medpocket | film_add | 16 | dice_bce | 43 | 0.4859 | 0.3476 | 802125 | 9456 | 1.1789 | 7882.9381 | 0.3568 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s44 | medpocket | add | 32 | tversky | 44 | 0.4852 | 0.3373 | 803889 | 3200 | 0.3981 | 9238.0929 | 0.3568 |
| full_base_48,48,48_plain_se0_tversky_s43 | baseline | none | 0 | tversky | 43 | 0.4838 | 0.3496 | 788581 | 0 | 0.0000 | 7835.1635 | 0.3407 |
| rescue_many_mp_res_se0_film_add_d32_tversky_s42 | medpocket | film_add | 32 | tversky | 42 | 0.4835 | 0.3631 | 814665 | 13976 | 1.7156 | 15283.7741 | 0.3574 |
| rescue_many_mp_res_se0_add_d16_tversky_s42 | medpocket | add | 16 | tversky | 42 | 0.4834 | 0.3588 | 802337 | 1648 | 0.2054 | 15193.0261 | 0.3567 |
| full_mp_48,48,48_res_se1_add_d32_s43 | medpocket | add | 32 | dice_bce | 43 | 0.4830 | 0.3381 | 807977 | 3200 | 0.3961 | 7783.2606 | 0.3569 |
| full_mp_48,48,48_res_se0_film_add_d16_s42 | medpocket | film_add | 16 | dice_bce | 42 | 0.4828 | 0.3499 | 810145 | 9456 | 1.1672 | 7629.2833 | 0.3573 |
| full_mp_48,48,48_res_se1_film_add_d8_s42 | medpocket | film_add | 8 | dice_bce | 42 | 0.4827 | 0.3616 | 812621 | 7844 | 0.9653 | 7620.5012 | 0.3569 |
| full_mp_48,48,48_plain_se1_add_d32_s43 | medpocket | add | 32 | dice_bce | 43 | 0.4826 | 0.3527 | 795869 | 3200 | 0.4021 | 7842.5575 | 0.3567 |
| full_mp_48,48,48_plain_se1_add_d16_s43 | medpocket | add | 16 | dice_bce | 43 | 0.4820 | 0.3635 | 794317 | 1648 | 0.2075 | 7876.1786 | 0.3566 |
| full_mp_48,48,48_plain_se1_add_d128_s43 | medpocket | add | 128 | dice_bce | 43 | 0.4817 | 0.3488 | 805181 | 12512 | 1.5539 | 7819.8785 | 0.3568 |
| workshop_rescue_base_res_se0_focal_dice_s43 | baseline | none | 0 | focal_dice | 43 | 0.4813 | 0.3500 | 800689 | 0 | 0.0000 | 14998.4738 | 0.3408 |
| full_base_48,48,48_plain_se1_dice_bce_s42 | baseline | none | 0 | dice_bce | 42 | 0.4808 | 0.3437 | 792669 | 0 | 0.0000 | 7289.6185 | 0.3408 |
| full_base_48,48,48_plain_se0_focal_dice_s42 | baseline | none | 0 | focal_dice | 42 | 0.4805 | 0.3412 | 788581 | 0 | 0.0000 | 4005.6085 | 0.3407 |
| full_base_48,48,48_res_se0_dice_bce_s42 | baseline | none | 0 | dice_bce | 42 | 0.4804 | 0.3364 | 800689 | 0 | 0.0000 | 7356.2781 | 0.3408 |


## 10. Accuracy / overhead Pareto proxy

| run_name | method | conditioning | memory_dim | loss | best_val_dice | final_val_iou | params | memory_params | memory_overhead_pct | elapsed_sec | peak_cuda_mem_gb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full_base_48,48,48_res_se0_tversky_s42 | baseline | none | 0 | tversky | 0.5167 | 0.3885 | 800689 | 0 | 0.0000 | 7387.5148 | 0.3408 |


## 11. Benchmark coverage metrics

| axis | unique_values | values |
| --- | --- | --- |
| method | 2 | baseline, medpocket |
| block | 2 | plain, res |
| loss | 3 | dice_bce, focal_dice, tversky |
| conditioning | 4 | add, film, film_add, none |
| memory_dim | 6 | 0.0, 128.0, 16.0, 32.0, 64.0, 8.0 |
| patch | 3 | 48,48,48, 64,64,64, 80,80,80 |
| seed | 3 | 42.0, 43.0, 44.0 |
| se | 2 | 0.0, 1.0 |
| completed_runs | 738 |  |
| failed_runs | 0 |  |


## 12. Matched / gap metrics

| comparison | left | right | left_dice | right_dice | difference |
| --- | --- | --- | --- | --- | --- |
| best MedPocket - best baseline | rescue_many_mp_res_se0_film_add_d16_tversky_s42 | full_base_48,48,48_res_se0_tversky_s42 | 0.5060 | 0.5167 | -0.0107 |
| best rescue MedPocket - best rescue baseline | workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | workshop_rescue_base_res_se0_tversky_s42 | 0.4952 | 0.4873 | 0.0078 |
| mean rescue MedPocket - mean rescue baseline | workshop_rescue_medpocket_mean | workshop_rescue_baseline_mean | 0.4778 | 0.4756 | 0.0022 |
| mean MedPocket+Tversky - mean baseline+Tversky | medpocket_tversky_mean | baseline_tversky_mean | 0.4806 | 0.4488 | 0.0318 |


## 13. Directly usable conclusions from counted metrics

| statement | metric_basis | supported |
| --- | --- | --- |
| Global best single run is baseline, not MedPocket | best MedPocket - best baseline gap | yes |
| MedPocket is competitive with residual/Tversky baselines | best/mean Dice and Tversky subset summaries | yes |
| Protocol choices matter | loss/block/patch/seed factor effects | yes |
| Efficiency reporting is available | params, overhead, elapsed time, peak CUDA memory | yes |
| This can be framed as benchmark/diagnostic paper | coverage axes, completed runs, matched gaps, mean/std | yes |

