# ALL_STATS

- generated_at: `2026-07-09T07:10:49`
- root: `/home/tahiti/MedPocket`
- source: `/home/tahiti/MedPocket/results/master/master_results.csv`

## 1. Counts

| metric | value |
| --- | --- |
| run_dirs_total | 739 |
| done_total | 738 |
| failed_total | 0 |
| partial_or_empty_total | 1 |
| full_done | 678 |
| rescue_done | 33 |
| workshop_rescue_found | 33 |


## 2. Plan progress

| plan | plan_jobs | found_runs | done | failed | partial_or_empty | path |
| --- | --- | --- | --- | --- | --- | --- |
| full | 678 | 678 | 678 | 0 | 0 | /home/tahiti/MedPocket/results/plans/plan_full.csv |
| workshop_rescue_33 | 33 | 33 | 33 | 0 | 0 | /home/tahiti/MedPocket/results/plans/plan_workshop_rescue_33.csv |
| rescue_many | 180 | 24 | 23 | 0 | 1 | /home/tahiti/MedPocket/results/plans/plan_rescue_many_medpocket.csv |
| rescue_big |  | 0 | 0 | 0 | 0 |  |


## 3. Best runs

| case | run_name | method | block | se | conditioning | memory_dim | loss | patch | seed | best_val_dice | final_val_iou | params | memory_params | memory_overhead_pct | elapsed_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| global_best | full_base_48,48,48_res_se0_tversky_s42 | baseline | res | 0 | none | 0 | tversky | 48,48,48 | 42 | 0.5167 | 0.3885 | 800689 | 0 | 0.0000 | 7387.5148 |
| baseline_best | full_base_48,48,48_res_se0_tversky_s42 | baseline | res | 0 | none | 0 | tversky | 48,48,48 | 42 | 0.5167 | 0.3885 | 800689 | 0 | 0.0000 | 7387.5148 |
| medpocket_best | rescue_many_mp_res_se0_film_add_d16_tversky_s42 | medpocket | res | 0 | film_add | 16 | tversky | 48,48,48 | 42 | 0.5060 | 0.3787 | 810145 | 9456 | 1.1672 | 15068.5785 |
| workshop_rescue_best | workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | medpocket | res | 0 | film_add | 32 | tversky | 48,48,48 | 42 | 0.4952 | 0.3375 | 814665 | 13976 | 1.7156 | 15212.5355 |
| workshop_rescue_baseline_best | workshop_rescue_base_res_se0_tversky_s42 | baseline | res | 0 | none | 0 | tversky | 48,48,48 | 42 | 0.4873 | 0.3556 | 800689 | 0 | 0.0000 | 15120.1738 |
| workshop_rescue_medpocket_best | workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | medpocket | res | 0 | film_add | 32 | tversky | 48,48,48 | 42 | 0.4952 | 0.3375 | 814665 | 13976 | 1.7156 | 15212.5355 |


## 4. Best gaps

| gap | left | right | left_dice | right_dice | left_minus_right |
| --- | --- | --- | --- | --- | --- |
| best_medpocket_minus_best_baseline | rescue_many_mp_res_se0_film_add_d16_tversky_s42 | full_base_48,48,48_res_se0_tversky_s42 | 0.5060 | 0.5167 | -0.0107 |
| best_rescue_medpocket_minus_best_rescue_baseline | workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | workshop_rescue_base_res_se0_tversky_s42 | 0.4952 | 0.4873 | 0.0078 |
| best_rescue_minus_global_best | workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | full_base_48,48,48_res_se0_tversky_s42 | 0.4952 | 0.5167 | -0.0215 |


## 5. Global top 30

| run_name | method | block | se | conditioning | memory_dim | loss | patch | seed | best_val_dice | final_val_dice | final_val_iou | params | memory_params | memory_overhead_pct | elapsed_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full_base_48,48,48_res_se0_tversky_s42 | baseline | res | 0 | none | 0 | tversky | 48,48,48 | 42 | 0.5167 | 0.5167 | 0.3885 | 800689 | 0 | 0.0000 | 7387.5148 |
| rescue_many_mp_res_se0_film_add_d16_tversky_s42 | medpocket | res | 0 | film_add | 16 | tversky | 48,48,48 | 42 | 0.5060 | 0.5060 | 0.3787 | 810145 | 9456 | 1.1672 | 15068.5785 |
| rescue_many_mp_res_se0_film_d8_tversky_s42 | medpocket | res | 0 | film | 8 | tversky | 48,48,48 | 42 | 0.5031 | 0.5031 | 0.3813 | 807669 | 6980 | 0.8642 | 15074.6284 |
| full_base_48,48,48_plain_se1_tversky_s42 | baseline | plain | 1 | none | 0 | tversky | 48,48,48 | 42 | 0.5014 | 0.5014 | 0.3733 | 792669 | 0 | 0.0000 | 7294.9561 |
| rescue_many_mp_res_se0_film_d64_tversky_s42 | medpocket | res | 0 | film | 64 | tversky | 48,48,48 | 42 | 0.5013 | 0.4986 | 0.3743 | 824153 | 23464 | 2.8470 | 15385.8396 |
| rescue_many_mp_res_se0_film_d16_tversky_s42 | medpocket | res | 0 | film | 16 | tversky | 48,48,48 | 42 | 0.5001 | 0.5001 | 0.3787 | 808513 | 7824 | 0.9677 | 15280.3208 |
| full_mp_48,48,48_res_se1_film_d128_s42 | medpocket | res | 1 | film | 128 | dice_bce | 48,48,48 | 42 | 0.4987 | 0.4987 | 0.3742 | 876113 | 71336 | 8.1423 | 7696.1455 |
| rescue_many_mp_res_se0_film_add_d8_tversky_s42 | medpocket | res | 0 | film_add | 8 | tversky | 48,48,48 | 42 | 0.4982 | 0.4982 | 0.3708 | 808533 | 7844 | 0.9702 | 15422.2105 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | medpocket | res | 0 | film_add | 32 | tversky | 48,48,48 | 42 | 0.4952 | 0.4608 | 0.3375 | 814665 | 13976 | 1.7156 | 15212.5355 |
| workshop_rescue_mp_res_se0_add_d128_tversky_s43 | medpocket | res | 0 | add | 128 | tversky | 48,48,48 | 43 | 0.4949 | 0.4753 | 0.3620 | 813201 | 12512 | 1.5386 | 14746.3523 |
| full_mp_48,48,48_res_se0_film_d16_s43 | medpocket | res | 0 | film | 16 | dice_bce | 48,48,48 | 43 | 0.4941 | 0.4738 | 0.3643 | 808513 | 7824 | 0.9677 | 7760.1843 |
| full_mp_48,48,48_res_se0_film_add_d32_s42 | medpocket | res | 0 | film_add | 32 | dice_bce | 48,48,48 | 42 | 0.4941 | 0.4941 | 0.3692 | 814665 | 13976 | 1.7156 | 7303.2579 |
| workshop_rescue_mp_res_se0_film_d64_tversky_s42 | medpocket | res | 0 | film | 64 | tversky | 48,48,48 | 42 | 0.4938 | 0.4938 | 0.3729 | 824153 | 23464 | 2.8470 | 15371.7159 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s42 | medpocket | res | 0 | add | 32 | tversky | 48,48,48 | 42 | 0.4937 | 0.4937 | 0.3753 | 803889 | 3200 | 0.3981 | 15272.5181 |
| full_mp_48,48,48_res_se0_film_d128_s44 | medpocket | res | 0 | film | 128 | dice_bce | 48,48,48 | 44 | 0.4935 | 0.4637 | 0.3522 | 872025 | 71336 | 8.1805 | 8275.8097 |
| rescue_many_mp_res_se1_film_d16_tversky_s42 | medpocket | res | 1 | film | 16 | tversky | 48,48,48 | 42 | 0.4926 | 0.4926 | 0.3726 | 812601 | 7824 | 0.9628 | 15558.5691 |
| rescue_many_mp_res_se0_add_d8_tversky_s42 | medpocket | res | 0 | add | 8 | tversky | 48,48,48 | 42 | 0.4925 | 0.4921 | 0.3755 | 801561 | 872 | 0.1088 | 15074.5298 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s43 | medpocket | res | 0 | film_add | 32 | tversky | 48,48,48 | 43 | 0.4925 | 0.4696 | 0.3484 | 814665 | 13976 | 1.7156 | 9269.2365 |
| rescue_many_mp_res_se0_add_d32_tversky_s42 | medpocket | res | 0 | add | 32 | tversky | 48,48,48 | 42 | 0.4924 | 0.4897 | 0.3651 | 803889 | 3200 | 0.3981 | 15081.6070 |
| rescue_many_mp_res_se0_film_d32_tversky_s42 | medpocket | res | 0 | film | 32 | tversky | 48,48,48 | 42 | 0.4920 | 0.4920 | 0.3664 | 811497 | 10808 | 1.3319 | 15289.0643 |
| rescue_many_mp_res_se0_film_d128_tversky_s42 | medpocket | res | 0 | film | 128 | tversky | 48,48,48 | 42 | 0.4919 | 0.4706 | 0.3481 | 872025 | 71336 | 8.1805 | 15257.0175 |
| workshop_rescue_mp_res_se0_film_d32_tversky_s43 | medpocket | res | 0 | film | 32 | tversky | 48,48,48 | 43 | 0.4918 | 0.4873 | 0.3707 | 811497 | 10808 | 1.3319 | 9265.3765 |
| full_mp_48,48,48_res_se0_film_add_d16_s44 | medpocket | res | 0 | film_add | 16 | dice_bce | 48,48,48 | 44 | 0.4900 | 0.4396 | 0.3332 | 810145 | 9456 | 1.1672 | 8067.4372 |
| full_mp_48,48,48_res_se0_film_add_d8_s42 | medpocket | res | 0 | film_add | 8 | dice_bce | 48,48,48 | 42 | 0.4893 | 0.4893 | 0.3635 | 808533 | 7844 | 0.9702 | 7608.2227 |
| full_base_48,48,48_res_se0_tversky_s44 | baseline | res | 0 | none | 0 | tversky | 48,48,48 | 44 | 0.4893 | 0.4720 | 0.3556 | 800689 | 0 | 0.0000 | 8149.1923 |
| full_mp_48,48,48_res_se0_film_d128_s42 | medpocket | res | 0 | film | 128 | dice_bce | 48,48,48 | 42 | 0.4890 | 0.4625 | 0.3398 | 872025 | 71336 | 8.1805 | 7444.7102 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s43 | medpocket | res | 0 | add | 32 | tversky | 48,48,48 | 43 | 0.4882 | 0.4760 | 0.3586 | 803889 | 3200 | 0.3981 | 14893.3512 |
| full_mp_48,48,48_res_se1_add_d32_s42 | medpocket | res | 1 | add | 32 | dice_bce | 48,48,48 | 42 | 0.4881 | 0.4881 | 0.3574 | 807977 | 3200 | 0.3961 | 7480.4837 |
| workshop_rescue_base_res_se0_tversky_s42 | baseline | res | 0 | none | 0 | tversky | 48,48,48 | 42 | 0.4873 | 0.4821 | 0.3556 | 800689 | 0 | 0.0000 | 15120.1738 |
| rescue_many_mp_res_se0_add_d128_tversky_s42 | medpocket | res | 0 | add | 128 | tversky | 48,48,48 | 42 | 0.4873 | 0.4797 | 0.3650 | 813201 | 12512 | 1.5386 | 15112.2205 |


## 6. Workshop rescue top

| run_name | method | block | se | conditioning | memory_dim | loss | patch | seed | best_val_dice | final_val_dice | final_val_iou | params | memory_params | memory_overhead_pct | elapsed_sec |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | medpocket | res | 0 | film_add | 32 | tversky | 48,48,48 | 42 | 0.4952 | 0.4608 | 0.3375 | 814665 | 13976 | 1.7156 | 15212.5355 |
| workshop_rescue_mp_res_se0_add_d128_tversky_s43 | medpocket | res | 0 | add | 128 | tversky | 48,48,48 | 43 | 0.4949 | 0.4753 | 0.3620 | 813201 | 12512 | 1.5386 | 14746.3523 |
| workshop_rescue_mp_res_se0_film_d64_tversky_s42 | medpocket | res | 0 | film | 64 | tversky | 48,48,48 | 42 | 0.4938 | 0.4938 | 0.3729 | 824153 | 23464 | 2.8470 | 15371.7159 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s42 | medpocket | res | 0 | add | 32 | tversky | 48,48,48 | 42 | 0.4937 | 0.4937 | 0.3753 | 803889 | 3200 | 0.3981 | 15272.5181 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s43 | medpocket | res | 0 | film_add | 32 | tversky | 48,48,48 | 43 | 0.4925 | 0.4696 | 0.3484 | 814665 | 13976 | 1.7156 | 9269.2365 |
| workshop_rescue_mp_res_se0_film_d32_tversky_s43 | medpocket | res | 0 | film | 32 | tversky | 48,48,48 | 43 | 0.4918 | 0.4873 | 0.3707 | 811497 | 10808 | 1.3319 | 9265.3765 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s43 | medpocket | res | 0 | add | 32 | tversky | 48,48,48 | 43 | 0.4882 | 0.4760 | 0.3586 | 803889 | 3200 | 0.3981 | 14893.3512 |
| workshop_rescue_base_res_se0_tversky_s42 | baseline | res | 0 | none | 0 | tversky | 48,48,48 | 42 | 0.4873 | 0.4821 | 0.3556 | 800689 | 0 | 0.0000 | 15120.1738 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s44 | medpocket | res | 0 | add | 32 | tversky | 48,48,48 | 44 | 0.4852 | 0.4549 | 0.3373 | 803889 | 3200 | 0.3981 | 9238.0929 |
| workshop_rescue_mp_res_se0_film_d128_tversky_s43 | medpocket | res | 0 | film | 128 | tversky | 48,48,48 | 43 | 0.4851 | 0.4734 | 0.3591 | 872025 | 71336 | 8.1805 | 9322.2174 |
| workshop_rescue_mp_res_se0_film_add_d128_tversky_s43 | medpocket | res | 0 | film_add | 128 | tversky | 48,48,48 | 43 | 0.4831 | 0.4625 | 0.3462 | 884409 | 83720 | 9.4662 | 9229.9322 |
| workshop_rescue_base_res_se0_focal_dice_s43 | baseline | res | 0 | none | 0 | focal_dice | 48,48,48 | 43 | 0.4813 | 0.4592 | 0.3500 | 800689 | 0 | 0.0000 | 14998.4738 |
| workshop_rescue_mp_res_se0_film_d64_tversky_s44 | medpocket | res | 0 | film | 64 | tversky | 48,48,48 | 44 | 0.4809 | 0.4809 | 0.3680 | 824153 | 23464 | 2.8470 | 9176.8292 |
| workshop_rescue_mp_res_se0_add_d64_tversky_s43 | medpocket | res | 0 | add | 64 | tversky | 48,48,48 | 43 | 0.4798 | 0.4704 | 0.3540 | 806993 | 6304 | 0.7812 | 14838.3122 |
| workshop_rescue_base_res_se0_tversky_s44 | baseline | res | 0 | none | 0 | tversky | 48,48,48 | 44 | 0.4797 | 0.4653 | 0.3371 | 800689 | 0 | 0.0000 | 15073.6379 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s44 | medpocket | res | 0 | film_add | 32 | tversky | 48,48,48 | 44 | 0.4794 | 0.4484 | 0.3327 | 814665 | 13976 | 1.7156 | 9211.0264 |
| workshop_rescue_base_res_se0_tversky_s43 | baseline | res | 0 | none | 0 | tversky | 48,48,48 | 43 | 0.4782 | 0.4675 | 0.3530 | 800689 | 0 | 0.0000 | 15059.3566 |
| workshop_rescue_mp_res_se0_film_d64_tversky_s43 | medpocket | res | 0 | film | 64 | tversky | 48,48,48 | 43 | 0.4775 | 0.4682 | 0.3519 | 824153 | 23464 | 2.8470 | 9245.2180 |
| workshop_rescue_base_res_se0_focal_dice_s42 | baseline | res | 0 | none | 0 | focal_dice | 48,48,48 | 42 | 0.4766 | 0.4687 | 0.3506 | 800689 | 0 | 0.0000 | 15147.9029 |
| workshop_rescue_mp_res_se0_film_d32_tversky_s42 | medpocket | res | 0 | film | 32 | tversky | 48,48,48 | 42 | 0.4762 | 0.4741 | 0.3533 | 811497 | 10808 | 1.3319 | 15078.2462 |
| workshop_rescue_mp_res_se0_film_add_d64_tversky_s44 | medpocket | res | 0 | film_add | 64 | tversky | 48,48,48 | 44 | 0.4736 | 0.4736 | 0.3558 | 830393 | 29704 | 3.5771 | 9085.3644 |
| workshop_rescue_mp_res_se0_add_d64_tversky_s42 | medpocket | res | 0 | add | 64 | tversky | 48,48,48 | 42 | 0.4736 | 0.4533 | 0.3400 | 806993 | 6304 | 0.7812 | 15118.2885 |
| workshop_rescue_mp_res_se0_film_add_d128_tversky_s44 | medpocket | res | 0 | film_add | 128 | tversky | 48,48,48 | 44 | 0.4735 | 0.4576 | 0.3418 | 884409 | 83720 | 9.4662 | 9275.1301 |
| workshop_rescue_mp_res_se0_film_add_d64_tversky_s43 | medpocket | res | 0 | film_add | 64 | tversky | 48,48,48 | 43 | 0.4733 | 0.4733 | 0.3573 | 830393 | 29704 | 3.5771 | 9008.5588 |
| workshop_rescue_mp_res_se0_film_d32_tversky_s44 | medpocket | res | 0 | film | 32 | tversky | 48,48,48 | 44 | 0.4730 | 0.4190 | 0.3006 | 811497 | 10808 | 1.3319 | 9137.0060 |
| workshop_rescue_mp_res_se0_film_add_d128_tversky_s42 | medpocket | res | 0 | film_add | 128 | tversky | 48,48,48 | 42 | 0.4720 | 0.0000 | 0.0000 | 884409 | 83720 | 9.4662 | 15219.7064 |
| workshop_rescue_mp_res_se0_add_d128_tversky_s42 | medpocket | res | 0 | add | 128 | tversky | 48,48,48 | 42 | 0.4719 | 0.4719 | 0.3511 | 813201 | 12512 | 1.5386 | 15014.9162 |
| workshop_rescue_mp_res_se0_add_d128_tversky_s44 | medpocket | res | 0 | add | 128 | tversky | 48,48,48 | 44 | 0.4718 | 0.4691 | 0.3480 | 813201 | 12512 | 1.5386 | 9280.2749 |
| workshop_rescue_mp_res_se0_add_d64_tversky_s44 | medpocket | res | 0 | add | 64 | tversky | 48,48,48 | 44 | 0.4665 | 0.4663 | 0.3484 | 806993 | 6304 | 0.7812 | 9123.5662 |
| workshop_rescue_mp_res_se0_film_d128_tversky_s42 | medpocket | res | 0 | film | 128 | tversky | 48,48,48 | 42 | 0.4648 | 0.4436 | 0.3321 | 872025 | 71336 | 8.1805 | 15277.6367 |
| workshop_rescue_base_res_se0_focal_dice_s44 | baseline | res | 0 | none | 0 | focal_dice | 48,48,48 | 44 | 0.4502 | 0.4290 | 0.3193 | 800689 | 0 | 0.0000 | 15263.8320 |
| workshop_rescue_mp_res_se0_film_d128_tversky_s44 | medpocket | res | 0 | film | 128 | tversky | 48,48,48 | 44 | 0.4483 | 0.2030 | 0.1202 | 872025 | 71336 | 8.1805 | 9273.6764 |
| workshop_rescue_mp_res_se0_film_add_d64_tversky_s42 | medpocket | res | 0 | film_add | 64 | tversky | 48,48,48 | 42 | 0.4414 | 0.0000 | 0.0000 | 830393 | 29704 | 3.5771 | 15074.6659 |


## 7. Summary by method

| method | n | mean | std | min | max |
| --- | --- | --- | --- | --- | --- |
| medpocket | 607 | 0.4375 | 0.0345 | 0.2076 | 0.5060 |
| baseline | 131 | 0.4272 | 0.0489 | 0.1741 | 0.5167 |


## 8. Summary by method/loss

| method | loss | n | mean | std | min | max |
| --- | --- | --- | --- | --- | --- | --- |
| medpocket | tversky | 50 | 0.4806 | 0.0141 | 0.4414 | 0.5060 |
| baseline | tversky | 39 | 0.4488 | 0.0278 | 0.3981 | 0.5167 |
| baseline | focal_dice | 39 | 0.4388 | 0.0275 | 0.3807 | 0.4813 |
| medpocket | dice_bce | 557 | 0.4337 | 0.0331 | 0.2076 | 0.4987 |
| baseline | dice_bce | 53 | 0.4027 | 0.0617 | 0.1741 | 0.4808 |


## 9. Summary by method/block/loss

| method | block | loss | n | mean | std | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| medpocket | res | tversky | 50 | 0.4806 | 0.0141 | 0.4414 | 0.5060 |
| baseline | res | tversky | 21 | 0.4542 | 0.0293 | 0.3981 | 0.5167 |
| baseline | plain | tversky | 18 | 0.4425 | 0.0253 | 0.4083 | 0.5014 |
| baseline | res | focal_dice | 21 | 0.4401 | 0.0294 | 0.3883 | 0.4813 |
| baseline | plain | focal_dice | 18 | 0.4373 | 0.0259 | 0.3807 | 0.4805 |
| medpocket | plain | dice_bce | 271 | 0.4338 | 0.0299 | 0.3326 | 0.4869 |
| medpocket | res | dice_bce | 286 | 0.4336 | 0.0360 | 0.2076 | 0.4987 |
| baseline | plain | dice_bce | 19 | 0.4315 | 0.0371 | 0.3288 | 0.4808 |
| baseline | res | dice_bce | 34 | 0.3866 | 0.0671 | 0.1741 | 0.4804 |


## 10. MedPocket summary by conditioning

| conditioning | n | mean | std | min | max |
| --- | --- | --- | --- | --- | --- |
| add | 198 | 0.4394 | 0.0295 | 0.3652 | 0.4949 |
| film_add | 195 | 0.4384 | 0.0318 | 0.3224 | 0.5060 |
| film | 214 | 0.4350 | 0.0406 | 0.2076 | 0.5031 |


## 11. MedPocket summary by conditioning/memory_dim

| conditioning | memory_dim | n | mean | std | min | max |
| --- | --- | --- | --- | --- | --- | --- |
| add | 32 | 41 | 0.4452 | 0.0305 | 0.3907 | 0.4937 |
| film_add | 32 | 40 | 0.4421 | 0.0303 | 0.3772 | 0.4952 |
| film | 128 | 40 | 0.4421 | 0.0314 | 0.3816 | 0.4987 |
| film_add | 128 | 40 | 0.4417 | 0.0290 | 0.3800 | 0.4860 |
| add | 128 | 41 | 0.4409 | 0.0306 | 0.3791 | 0.4949 |
| film | 32 | 42 | 0.4396 | 0.0354 | 0.3326 | 0.4920 |
| add | 8 | 38 | 0.4393 | 0.0257 | 0.3962 | 0.4925 |
| film | 8 | 38 | 0.4390 | 0.0306 | 0.3804 | 0.5031 |
| film | 16 | 38 | 0.4384 | 0.0333 | 0.3811 | 0.5001 |
| film_add | 8 | 37 | 0.4377 | 0.0341 | 0.3585 | 0.4982 |
| film_add | 16 | 37 | 0.4368 | 0.0323 | 0.3787 | 0.5060 |
| add | 16 | 37 | 0.4357 | 0.0294 | 0.3770 | 0.4834 |
| add | 64 | 41 | 0.4356 | 0.0312 | 0.3652 | 0.4803 |
| film_add | 64 | 41 | 0.4338 | 0.0339 | 0.3224 | 0.4824 |
| film | 64 | 56 | 0.4214 | 0.0558 | 0.2076 | 0.5013 |


## 12. MedPocket summary by loss/conditioning/memory_dim

| loss | conditioning | memory_dim | n | mean | std | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| tversky | film_add | 16 | 1 | 0.5060 |  | 0.5060 | 0.5060 |
| tversky | film_add | 8 | 1 | 0.4982 |  | 0.4982 | 0.4982 |
| tversky | film | 16 | 2 | 0.4963 | 0.0053 | 0.4926 | 0.5001 |
| tversky | film | 8 | 2 | 0.4902 | 0.0182 | 0.4774 | 0.5031 |
| tversky | film | 64 | 5 | 0.4876 | 0.0098 | 0.4775 | 0.5013 |
| tversky | film_add | 32 | 4 | 0.4876 | 0.0074 | 0.4794 | 0.4952 |
| tversky | add | 32 | 5 | 0.4868 | 0.0077 | 0.4743 | 0.4937 |
| tversky | add | 16 | 1 | 0.4834 |  | 0.4834 | 0.4834 |
| tversky | film | 32 | 5 | 0.4825 | 0.0089 | 0.4730 | 0.4920 |
| tversky | add | 8 | 2 | 0.4790 | 0.0191 | 0.4654 | 0.4925 |
| tversky | add | 128 | 5 | 0.4784 | 0.0121 | 0.4663 | 0.4949 |
| tversky | film_add | 128 | 4 | 0.4737 | 0.0070 | 0.4662 | 0.4831 |
| tversky | film | 128 | 4 | 0.4725 | 0.0198 | 0.4483 | 0.4919 |
| tversky | add | 64 | 5 | 0.4714 | 0.0098 | 0.4570 | 0.4803 |
| tversky | film_add | 64 | 4 | 0.4603 | 0.0159 | 0.4414 | 0.4736 |
| dice_bce | add | 32 | 36 | 0.4394 | 0.0279 | 0.3907 | 0.4881 |
| dice_bce | film | 128 | 36 | 0.4388 | 0.0308 | 0.3816 | 0.4987 |
| dice_bce | film_add | 128 | 36 | 0.4382 | 0.0283 | 0.3800 | 0.4860 |
| dice_bce | film_add | 32 | 36 | 0.4371 | 0.0275 | 0.3772 | 0.4941 |
| dice_bce | add | 8 | 36 | 0.4371 | 0.0243 | 0.3962 | 0.4869 |
| dice_bce | film | 8 | 36 | 0.4361 | 0.0287 | 0.3804 | 0.4769 |
| dice_bce | film_add | 8 | 36 | 0.4360 | 0.0330 | 0.3585 | 0.4893 |
| dice_bce | add | 128 | 36 | 0.4357 | 0.0287 | 0.3791 | 0.4817 |
| dice_bce | film | 16 | 36 | 0.4352 | 0.0311 | 0.3811 | 0.4941 |
| dice_bce | film_add | 16 | 36 | 0.4348 | 0.0306 | 0.3787 | 0.4900 |
| dice_bce | add | 16 | 36 | 0.4344 | 0.0287 | 0.3770 | 0.4820 |
| dice_bce | film | 32 | 37 | 0.4338 | 0.0335 | 0.3326 | 0.4794 |
| dice_bce | film_add | 64 | 37 | 0.4309 | 0.0342 | 0.3224 | 0.4824 |
| dice_bce | add | 64 | 36 | 0.4306 | 0.0298 | 0.3652 | 0.4775 |
| dice_bce | film | 64 | 51 | 0.4149 | 0.0542 | 0.2076 | 0.4861 |


## 13. Workshop rescue summary by method

| method | n | mean | std | min | max |
| --- | --- | --- | --- | --- | --- |
| medpocket | 27 | 0.4778 | 0.0131 | 0.4414 | 0.4952 |
| baseline | 6 | 0.4756 | 0.0130 | 0.4502 | 0.4873 |


## 14. Workshop rescue summary by method/conditioning/memory_dim

| method | conditioning | memory_dim | n | mean | std | min | max |
| --- | --- | --- | --- | --- | --- | --- | --- |
| medpocket | add | 32 | 3 | 0.4890 | 0.0043 | 0.4852 | 0.4937 |
| medpocket | film_add | 32 | 3 | 0.4890 | 0.0085 | 0.4794 | 0.4952 |
| medpocket | film | 64 | 3 | 0.4841 | 0.0086 | 0.4775 | 0.4938 |
| medpocket | film | 32 | 3 | 0.4803 | 0.0101 | 0.4730 | 0.4918 |
| medpocket | add | 128 | 3 | 0.4795 | 0.0133 | 0.4718 | 0.4949 |
| medpocket | film_add | 128 | 3 | 0.4762 | 0.0061 | 0.4720 | 0.4831 |
| baseline | none | 0 | 6 | 0.4756 | 0.0130 | 0.4502 | 0.4873 |
| medpocket | add | 64 | 3 | 0.4733 | 0.0067 | 0.4665 | 0.4798 |
| medpocket | film | 128 | 3 | 0.4661 | 0.0184 | 0.4483 | 0.4851 |
| medpocket | film_add | 64 | 3 | 0.4628 | 0.0185 | 0.4414 | 0.4736 |


## 15. Seed statistics

| method | block | se | conditioning | memory_dim | loss | patch | n | mean | std | min | max |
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
| medpocket | res | 1 | film | 128 | dice_bce | 48,48,48 | 3 | 0.4706 | 0.0244 | 0.4562 | 0.4987 |
| medpocket | plain | 1 | add | 128 | dice_bce | 48,48,48 | 3 | 0.4706 | 0.0097 | 0.4636 | 0.4817 |
| baseline | plain | 0 | none | 0 | tversky | 48,48,48 | 3 | 0.4704 | 0.0162 | 0.4524 | 0.4838 |
| medpocket | res | 0 | add | 16 | dice_bce | 48,48,48 | 3 | 0.4699 | 0.0038 | 0.4656 | 0.4725 |
| medpocket | plain | 0 | film | 16 | dice_bce | 48,48,48 | 3 | 0.4699 | 0.0041 | 0.4673 | 0.4747 |
| medpocket | res | 0 | add | 32 | dice_bce | 48,48,48 | 3 | 0.4695 | 0.0023 | 0.4669 | 0.4715 |
| medpocket | plain | 1 | film_add | 8 | dice_bce | 48,48,48 | 3 | 0.4694 | 0.0114 | 0.4575 | 0.4802 |
| medpocket | res | 0 | film | 64 | dice_bce | 48,48,48 | 3 | 0.4692 | 0.0065 | 0.4617 | 0.4732 |
| medpocket | plain | 0 | film | 64 | dice_bce | 48,48,48 | 3 | 0.4683 | 0.0048 | 0.4652 | 0.4738 |
| medpocket | plain | 0 | film | 8 | dice_bce | 48,48,48 | 3 | 0.4682 | 0.0030 | 0.4655 | 0.4714 |
| medpocket | plain | 1 | film | 128 | dice_bce | 48,48,48 | 3 | 0.4679 | 0.0051 | 0.4629 | 0.4732 |
| medpocket | plain | 1 | film | 32 | dice_bce | 48,48,48 | 3 | 0.4675 | 0.0103 | 0.4605 | 0.4794 |
| medpocket | res | 1 | add | 128 | dice_bce | 48,48,48 | 3 | 0.4675 | 0.0101 | 0.4574 | 0.4775 |
| medpocket | res | 0 | add | 128 | dice_bce | 48,48,48 | 3 | 0.4673 | 0.0032 | 0.4652 | 0.4710 |
| medpocket | plain | 1 | film_add | 32 | dice_bce | 48,48,48 | 3 | 0.4671 | 0.0059 | 0.4631 | 0.4739 |
| medpocket | plain | 1 | add | 32 | dice_bce | 48,48,48 | 3 | 0.4671 | 0.0163 | 0.4501 | 0.4826 |
| baseline | plain | 0 | none | 0 | focal_dice | 48,48,48 | 3 | 0.4671 | 0.0131 | 0.4544 | 0.4805 |
| medpocket | plain | 0 | add | 32 | dice_bce | 48,48,48 | 3 | 0.4669 | 0.0048 | 0.4633 | 0.4723 |
| medpocket | plain | 0 | add | 8 | dice_bce | 48,48,48 | 3 | 0.4666 | 0.0177 | 0.4541 | 0.4869 |
| medpocket | res | 1 | add | 16 | dice_bce | 48,48,48 | 3 | 0.4661 | 0.0023 | 0.4638 | 0.4683 |
| medpocket | plain | 1 | film | 64 | dice_bce | 48,48,48 | 3 | 0.4654 | 0.0054 | 0.4592 | 0.4687 |
| medpocket | plain | 1 | add | 64 | dice_bce | 48,48,48 | 3 | 0.4648 | 0.0039 | 0.4608 | 0.4685 |
| medpocket | res | 1 | film | 32 | dice_bce | 48,48,48 | 3 | 0.4647 | 0.0097 | 0.4577 | 0.4758 |
| medpocket | res | 1 | film_add | 16 | dice_bce | 48,48,48 | 3 | 0.4644 | 0.0153 | 0.4471 | 0.4762 |
| medpocket | plain | 0 | add | 16 | dice_bce | 48,48,48 | 3 | 0.4642 | 0.0073 | 0.4581 | 0.4723 |
| medpocket | plain | 1 | add | 16 | dice_bce | 48,48,48 | 3 | 0.4642 | 0.0171 | 0.4479 | 0.4820 |
| medpocket | res | 1 | film | 16 | dice_bce | 48,48,48 | 3 | 0.4641 | 0.0112 | 0.4540 | 0.4762 |
| medpocket | res | 1 | film_add | 8 | dice_bce | 48,48,48 | 3 | 0.4641 | 0.0187 | 0.4453 | 0.4827 |
| medpocket | plain | 1 | film | 16 | dice_bce | 48,48,48 | 3 | 0.4639 | 0.0081 | 0.4546 | 0.4689 |
| medpocket | res | 1 | film | 8 | dice_bce | 48,48,48 | 3 | 0.4621 | 0.0127 | 0.4507 | 0.4758 |
| medpocket | plain | 1 | film_add | 128 | dice_bce | 48,48,48 | 3 | 0.4615 | 0.0034 | 0.4587 | 0.4652 |
| medpocket | plain | 0 | add | 64 | dice_bce | 48,48,48 | 3 | 0.4610 | 0.0041 | 0.4564 | 0.4640 |
| medpocket | plain | 1 | add | 8 | dice_bce | 48,48,48 | 3 | 0.4609 | 0.0110 | 0.4503 | 0.4722 |
| medpocket | plain | 0 | film_add | 16 | dice_bce | 48,48,48 | 3 | 0.4609 | 0.0100 | 0.4495 | 0.4683 |
| baseline | plain | 1 | none | 0 | focal_dice | 48,48,48 | 3 | 0.4608 | 0.0082 | 0.4524 | 0.4686 |
| medpocket | plain | 0 | film_add | 32 | dice_bce | 48,48,48 | 3 | 0.4606 | 0.0118 | 0.4474 | 0.4700 |
| medpocket | plain | 0 | film | 128 | dice_bce | 48,48,48 | 3 | 0.4605 | 0.0032 | 0.4569 | 0.4630 |
| medpocket | res | 0 | film_add | 64 | tversky | 48,48,48 | 4 | 0.4603 | 0.0159 | 0.4414 | 0.4736 |
| medpocket | plain | 1 | film_add | 64 | dice_bce | 48,48,48 | 3 | 0.4598 | 0.0073 | 0.4514 | 0.4645 |
| medpocket | res | 1 | add | 8 | dice_bce | 48,48,48 | 3 | 0.4590 | 0.0127 | 0.4450 | 0.4699 |
| medpocket | plain | 1 | film | 8 | dice_bce | 48,48,48 | 3 | 0.4580 | 0.0074 | 0.4500 | 0.4645 |
| medpocket | res | 1 | film_add | 32 | dice_bce | 48,48,48 | 3 | 0.4565 | 0.0086 | 0.4489 | 0.4658 |
| medpocket | res | 1 | add | 64 | dice_bce | 48,48,48 | 3 | 0.4565 | 0.0135 | 0.4451 | 0.4715 |
| medpocket | plain | 0 | film_add | 8 | dice_bce | 64,64,64 | 3 | 0.4562 | 0.0070 | 0.4481 | 0.4611 |
| medpocket | plain | 0 | add | 128 | dice_bce | 48,48,48 | 3 | 0.4556 | 0.0030 | 0.4533 | 0.4590 |
| baseline | res | 1 | none | 0 | dice_bce | 48,48,48 | 3 | 0.4553 | 0.0127 | 0.4419 | 0.4673 |
| medpocket | plain | 0 | film | 8 | dice_bce | 64,64,64 | 3 | 0.4543 | 0.0213 | 0.4302 | 0.4701 |
| baseline | res | 0 | none | 0 | tversky | 64,64,64 | 3 | 0.4537 | 0.0042 | 0.4490 | 0.4568 |
| baseline | res | 1 | none | 0 | focal_dice | 48,48,48 | 3 | 0.4533 | 0.0041 | 0.4504 | 0.4581 |
| medpocket | plain | 0 | film_add | 64 | dice_bce | 48,48,48 | 3 | 0.4510 | 0.0067 | 0.4458 | 0.4586 |
| medpocket | res | 1 | film_add | 64 | dice_bce | 64,64,64 | 3 | 0.4446 | 0.0032 | 0.4409 | 0.4467 |
| medpocket | plain | 1 | film | 128 | dice_bce | 64,64,64 | 3 | 0.4445 | 0.0103 | 0.4365 | 0.4561 |
| medpocket | plain | 1 | film_add | 16 | dice_bce | 64,64,64 | 3 | 0.4433 | 0.0301 | 0.4111 | 0.4706 |
| medpocket | plain | 1 | film | 32 | dice_bce | 64,64,64 | 3 | 0.4432 | 0.0011 | 0.4424 | 0.4445 |
| medpocket | plain | 1 | film_add | 32 | dice_bce | 64,64,64 | 3 | 0.4425 | 0.0112 | 0.4308 | 0.4531 |
| medpocket | res | 0 | film_add | 128 | dice_bce | 64,64,64 | 3 | 0.4420 | 0.0182 | 0.4216 | 0.4562 |
| medpocket | res | 0 | film | 64 | dice_bce | 64,64,64 | 3 | 0.4417 | 0.0164 | 0.4255 | 0.4583 |
| medpocket | plain | 0 | film_add | 32 | dice_bce | 64,64,64 | 3 | 0.4413 | 0.0104 | 0.4293 | 0.4476 |
| medpocket | res | 1 | film | 16 | dice_bce | 64,64,64 | 3 | 0.4410 | 0.0091 | 0.4331 | 0.4509 |
| medpocket | plain | 1 | add | 32 | dice_bce | 64,64,64 | 3 | 0.4409 | 0.0152 | 0.4233 | 0.4498 |
| medpocket | res | 1 | film | 128 | dice_bce | 64,64,64 | 3 | 0.4408 | 0.0114 | 0.4277 | 0.4483 |
| baseline | res | 0 | none | 0 | focal_dice | 64,64,64 | 3 | 0.4406 | 0.0233 | 0.4190 | 0.4653 |
| medpocket | res | 0 | film | 128 | dice_bce | 64,64,64 | 3 | 0.4403 | 0.0175 | 0.4255 | 0.4597 |
| medpocket | plain | 1 | add | 32 | dice_bce | 80,80,80 | 3 | 0.4399 | 0.0243 | 0.4118 | 0.4543 |
| baseline | plain | 0 | none | 0 | focal_dice | 64,64,64 | 3 | 0.4393 | 0.0034 | 0.4360 | 0.4428 |
| medpocket | plain | 1 | film_add | 64 | dice_bce | 64,64,64 | 3 | 0.4391 | 0.0034 | 0.4363 | 0.4429 |
| medpocket | res | 1 | film | 32 | dice_bce | 64,64,64 | 3 | 0.4376 | 0.0165 | 0.4238 | 0.4559 |
| medpocket | plain | 1 | add | 128 | dice_bce | 64,64,64 | 3 | 0.4372 | 0.0209 | 0.4133 | 0.4521 |
| baseline | res | 1 | none | 0 | tversky | 64,64,64 | 3 | 0.4371 | 0.0056 | 0.4322 | 0.4432 |
| baseline | plain | 1 | none | 0 | focal_dice | 64,64,64 | 3 | 0.4367 | 0.0081 | 0.4313 | 0.4460 |
| medpocket | res | 0 | film_add | 64 | dice_bce | 64,64,64 | 3 | 0.4359 | 0.0182 | 0.4207 | 0.4561 |
| medpocket | plain | 0 | film | 16 | dice_bce | 64,64,64 | 3 | 0.4356 | 0.0097 | 0.4277 | 0.4465 |
| medpocket | plain | 1 | film | 8 | dice_bce | 64,64,64 | 3 | 0.4353 | 0.0230 | 0.4201 | 0.4618 |
| baseline | plain | 1 | none | 0 | tversky | 64,64,64 | 3 | 0.4349 | 0.0056 | 0.4294 | 0.4406 |
| medpocket | plain | 0 | add | 128 | dice_bce | 64,64,64 | 3 | 0.4347 | 0.0065 | 0.4272 | 0.4387 |
| medpocket | plain | 1 | film | 16 | dice_bce | 64,64,64 | 3 | 0.4347 | 0.0251 | 0.4185 | 0.4636 |
| medpocket | res | 0 | film_add | 16 | dice_bce | 64,64,64 | 3 | 0.4346 | 0.0033 | 0.4311 | 0.4377 |
| medpocket | plain | 0 | film_add | 128 | dice_bce | 64,64,64 | 3 | 0.4345 | 0.0136 | 0.4206 | 0.4477 |
| baseline | plain | 0 | none | 0 | dice_bce | 48,48,48 | 4 | 0.4344 | 0.0705 | 0.3288 | 0.4720 |
| medpocket | plain | 1 | add | 64 | dice_bce | 64,64,64 | 3 | 0.4342 | 0.0123 | 0.4213 | 0.4458 |
| medpocket | res | 1 | film_add | 64 | dice_bce | 48,48,48 | 4 | 0.4341 | 0.0752 | 0.3224 | 0.4808 |
| medpocket | res | 0 | film_add | 32 | dice_bce | 64,64,64 | 3 | 0.4340 | 0.0136 | 0.4199 | 0.4471 |
| medpocket | res | 1 | add | 16 | dice_bce | 64,64,64 | 3 | 0.4335 | 0.0120 | 0.4212 | 0.4452 |
| medpocket | res | 0 | add | 16 | dice_bce | 64,64,64 | 3 | 0.4325 | 0.0023 | 0.4299 | 0.4343 |
| medpocket | res | 0 | add | 128 | dice_bce | 64,64,64 | 3 | 0.4323 | 0.0193 | 0.4106 | 0.4476 |
| medpocket | res | 0 | add | 8 | dice_bce | 64,64,64 | 3 | 0.4321 | 0.0244 | 0.4179 | 0.4603 |
| medpocket | plain | 0 | film | 32 | dice_bce | 48,48,48 | 4 | 0.4321 | 0.0668 | 0.3326 | 0.4744 |
| medpocket | res | 1 | add | 128 | dice_bce | 64,64,64 | 3 | 0.4319 | 0.0259 | 0.4023 | 0.4500 |
| medpocket | res | 0 | add | 32 | dice_bce | 64,64,64 | 3 | 0.4319 | 0.0109 | 0.4220 | 0.4435 |
| medpocket | plain | 1 | add | 16 | dice_bce | 64,64,64 | 3 | 0.4316 | 0.0203 | 0.4101 | 0.4503 |
| medpocket | plain | 1 | film_add | 128 | dice_bce | 64,64,64 | 3 | 0.4314 | 0.0103 | 0.4233 | 0.4429 |
| medpocket | plain | 0 | add | 8 | dice_bce | 64,64,64 | 3 | 0.4313 | 0.0157 | 0.4167 | 0.4479 |
| medpocket | plain | 1 | film_add | 8 | dice_bce | 64,64,64 | 3 | 0.4308 | 0.0132 | 0.4156 | 0.4397 |
| medpocket | plain | 0 | film | 32 | dice_bce | 64,64,64 | 3 | 0.4301 | 0.0026 | 0.4271 | 0.4320 |
| baseline | plain | 1 | none | 0 | dice_bce | 64,64,64 | 3 | 0.4301 | 0.0031 | 0.4267 | 0.4329 |
| medpocket | res | 1 | film | 8 | dice_bce | 64,64,64 | 3 | 0.4298 | 0.0070 | 0.4229 | 0.4370 |
| medpocket | res | 0 | film | 32 | dice_bce | 64,64,64 | 3 | 0.4293 | 0.0104 | 0.4219 | 0.4412 |
| medpocket | plain | 0 | add | 32 | dice_bce | 64,64,64 | 3 | 0.4290 | 0.0176 | 0.4128 | 0.4478 |
| medpocket | res | 1 | add | 8 | dice_bce | 64,64,64 | 3 | 0.4289 | 0.0154 | 0.4135 | 0.4443 |
| baseline | res | 0 | none | 0 | dice_bce | 48,48,48 | 4 | 0.4288 | 0.0840 | 0.3035 | 0.4804 |
| baseline | plain | 0 | none | 0 | tversky | 64,64,64 | 3 | 0.4282 | 0.0031 | 0.4263 | 0.4318 |
| medpocket | res | 0 | film | 16 | dice_bce | 64,64,64 | 3 | 0.4279 | 0.0041 | 0.4234 | 0.4315 |
| baseline | res | 1 | none | 0 | focal_dice | 64,64,64 | 3 | 0.4279 | 0.0135 | 0.4169 | 0.4430 |
| medpocket | res | 0 | add | 64 | dice_bce | 64,64,64 | 3 | 0.4275 | 0.0068 | 0.4204 | 0.4339 |
| medpocket | res | 1 | add | 32 | dice_bce | 64,64,64 | 3 | 0.4273 | 0.0215 | 0.4027 | 0.4422 |
| medpocket | res | 0 | film | 8 | dice_bce | 64,64,64 | 3 | 0.4273 | 0.0180 | 0.4120 | 0.4471 |
| baseline | res | 1 | none | 0 | tversky | 80,80,80 | 3 | 0.4261 | 0.0247 | 0.3981 | 0.4451 |
| medpocket | res | 1 | add | 8 | dice_bce | 80,80,80 | 3 | 0.4260 | 0.0012 | 0.4247 | 0.4270 |
| medpocket | res | 1 | film_add | 16 | dice_bce | 64,64,64 | 3 | 0.4258 | 0.0129 | 0.4110 | 0.4339 |
| medpocket | res | 1 | film_add | 128 | dice_bce | 64,64,64 | 3 | 0.4257 | 0.0066 | 0.4186 | 0.4317 |
| medpocket | plain | 0 | film | 64 | dice_bce | 64,64,64 | 3 | 0.4251 | 0.0176 | 0.4132 | 0.4452 |
| medpocket | plain | 0 | film | 128 | dice_bce | 64,64,64 | 3 | 0.4248 | 0.0052 | 0.4196 | 0.4300 |
| medpocket | res | 0 | film_add | 8 | dice_bce | 64,64,64 | 3 | 0.4246 | 0.0185 | 0.4079 | 0.4445 |
| medpocket | plain | 0 | film_add | 16 | dice_bce | 64,64,64 | 3 | 0.4244 | 0.0258 | 0.3952 | 0.4443 |
| medpocket | plain | 0 | film | 128 | dice_bce | 80,80,80 | 3 | 0.4237 | 0.0305 | 0.3928 | 0.4538 |
| baseline | plain | 0 | none | 0 | tversky | 80,80,80 | 3 | 0.4236 | 0.0134 | 0.4083 | 0.4332 |
| medpocket | res | 1 | add | 64 | dice_bce | 64,64,64 | 3 | 0.4235 | 0.0182 | 0.4088 | 0.4439 |
| medpocket | res | 1 | film_add | 32 | dice_bce | 64,64,64 | 3 | 0.4235 | 0.0152 | 0.4140 | 0.4410 |
| medpocket | res | 1 | add | 128 | dice_bce | 80,80,80 | 3 | 0.4234 | 0.0330 | 0.3884 | 0.4538 |
| medpocket | plain | 1 | add | 8 | dice_bce | 64,64,64 | 3 | 0.4231 | 0.0144 | 0.4102 | 0.4387 |


## 16. Efficiency top by Dice with overhead

| run_name | method | conditioning | memory_dim | loss | best_val_dice | params | memory_params | memory_overhead_pct | elapsed_sec | peak_cuda_mem_gb |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| full_base_48,48,48_res_se0_tversky_s42 | baseline | none | 0 | tversky | 0.5167 | 800689 | 0 | 0.0000 | 7387.5148 | 0.3408 |
| rescue_many_mp_res_se0_film_add_d16_tversky_s42 | medpocket | film_add | 16 | tversky | 0.5060 | 810145 | 9456 | 1.1672 | 15068.5785 | 0.3573 |
| rescue_many_mp_res_se0_film_d8_tversky_s42 | medpocket | film | 8 | tversky | 0.5031 | 807669 | 6980 | 0.8642 | 15074.6284 | 0.3573 |
| full_base_48,48,48_plain_se1_tversky_s42 | baseline | none | 0 | tversky | 0.5014 | 792669 | 0 | 0.0000 | 7294.9561 | 0.3408 |
| rescue_many_mp_res_se0_film_d64_tversky_s42 | medpocket | film | 64 | tversky | 0.5013 | 824153 | 23464 | 2.8470 | 15385.8396 | 0.3575 |
| rescue_many_mp_res_se0_film_d16_tversky_s42 | medpocket | film | 16 | tversky | 0.5001 | 808513 | 7824 | 0.9677 | 15280.3208 | 0.3573 |
| full_mp_48,48,48_res_se1_film_d128_s42 | medpocket | film | 128 | dice_bce | 0.4987 | 876113 | 71336 | 8.1423 | 7696.1455 | 0.3579 |
| rescue_many_mp_res_se0_film_add_d8_tversky_s42 | medpocket | film_add | 8 | tversky | 0.4982 | 808533 | 7844 | 0.9702 | 15422.2105 | 0.3573 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s42 | medpocket | film_add | 32 | tversky | 0.4952 | 814665 | 13976 | 1.7156 | 15212.5355 | 0.3574 |
| workshop_rescue_mp_res_se0_add_d128_tversky_s43 | medpocket | add | 128 | tversky | 0.4949 | 813201 | 12512 | 1.5386 | 14746.3523 | 0.3569 |
| full_mp_48,48,48_res_se0_film_d16_s43 | medpocket | film | 16 | dice_bce | 0.4941 | 808513 | 7824 | 0.9677 | 7760.1843 | 0.3573 |
| full_mp_48,48,48_res_se0_film_add_d32_s42 | medpocket | film_add | 32 | dice_bce | 0.4941 | 814665 | 13976 | 1.7156 | 7303.2579 | 0.3574 |
| workshop_rescue_mp_res_se0_film_d64_tversky_s42 | medpocket | film | 64 | tversky | 0.4938 | 824153 | 23464 | 2.8470 | 15371.7159 | 0.3575 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s42 | medpocket | add | 32 | tversky | 0.4937 | 803889 | 3200 | 0.3981 | 15272.5181 | 0.3568 |
| full_mp_48,48,48_res_se0_film_d128_s44 | medpocket | film | 128 | dice_bce | 0.4935 | 872025 | 71336 | 8.1805 | 8275.8097 | 0.3582 |
| rescue_many_mp_res_se1_film_d16_tversky_s42 | medpocket | film | 16 | tversky | 0.4926 | 812601 | 7824 | 0.9628 | 15558.5691 | 0.3569 |
| rescue_many_mp_res_se0_add_d8_tversky_s42 | medpocket | add | 8 | tversky | 0.4925 | 801561 | 872 | 0.1088 | 15074.5298 | 0.3567 |
| workshop_rescue_mp_res_se0_film_add_d32_tversky_s43 | medpocket | film_add | 32 | tversky | 0.4925 | 814665 | 13976 | 1.7156 | 9269.2365 | 0.3574 |
| rescue_many_mp_res_se0_add_d32_tversky_s42 | medpocket | add | 32 | tversky | 0.4924 | 803889 | 3200 | 0.3981 | 15081.6070 | 0.3568 |
| rescue_many_mp_res_se0_film_d32_tversky_s42 | medpocket | film | 32 | tversky | 0.4920 | 811497 | 10808 | 1.3319 | 15289.0643 | 0.3574 |
| rescue_many_mp_res_se0_film_d128_tversky_s42 | medpocket | film | 128 | tversky | 0.4919 | 872025 | 71336 | 8.1805 | 15257.0175 | 0.3582 |
| workshop_rescue_mp_res_se0_film_d32_tversky_s43 | medpocket | film | 32 | tversky | 0.4918 | 811497 | 10808 | 1.3319 | 9265.3765 | 0.3574 |
| full_mp_48,48,48_res_se0_film_add_d16_s44 | medpocket | film_add | 16 | dice_bce | 0.4900 | 810145 | 9456 | 1.1672 | 8067.4372 | 0.3573 |
| full_mp_48,48,48_res_se0_film_add_d8_s42 | medpocket | film_add | 8 | dice_bce | 0.4893 | 808533 | 7844 | 0.9702 | 7608.2227 | 0.3573 |
| full_base_48,48,48_res_se0_tversky_s44 | baseline | none | 0 | tversky | 0.4893 | 800689 | 0 | 0.0000 | 8149.1923 | 0.3408 |
| full_mp_48,48,48_res_se0_film_d128_s42 | medpocket | film | 128 | dice_bce | 0.4890 | 872025 | 71336 | 8.1805 | 7444.7102 | 0.3582 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s43 | medpocket | add | 32 | tversky | 0.4882 | 803889 | 3200 | 0.3981 | 14893.3512 | 0.3568 |
| full_mp_48,48,48_res_se1_add_d32_s42 | medpocket | add | 32 | dice_bce | 0.4881 | 807977 | 3200 | 0.3961 | 7480.4837 | 0.3569 |
| workshop_rescue_base_res_se0_tversky_s42 | baseline | none | 0 | tversky | 0.4873 | 800689 | 0 | 0.0000 | 15120.1738 | 0.3408 |
| rescue_many_mp_res_se0_add_d128_tversky_s42 | medpocket | add | 128 | tversky | 0.4873 | 813201 | 12512 | 1.5386 | 15112.2205 | 0.3569 |
| full_mp_48,48,48_plain_se0_add_d8_s42 | medpocket | add | 8 | dice_bce | 0.4869 | 789453 | 872 | 0.1105 | 3809.8963 | 0.3570 |
| full_mp_48,48,48_res_se1_film_d64_s42 | medpocket | film | 64 | dice_bce | 0.4861 | 828241 | 23464 | 2.8330 | 7687.3829 | 0.3572 |
| full_mp_48,48,48_res_se0_film_add_d128_s43 | medpocket | film_add | 128 | dice_bce | 0.4860 | 884409 | 83720 | 9.4662 | 7758.4714 | 0.3584 |
| full_mp_48,48,48_plain_se1_film_add_d16_s43 | medpocket | film_add | 16 | dice_bce | 0.4859 | 802125 | 9456 | 1.1789 | 7882.9381 | 0.3568 |
| workshop_rescue_mp_res_se0_add_d32_tversky_s44 | medpocket | add | 32 | tversky | 0.4852 | 803889 | 3200 | 0.3981 | 9238.0929 | 0.3568 |
| workshop_rescue_mp_res_se0_film_d128_tversky_s43 | medpocket | film | 128 | tversky | 0.4851 | 872025 | 71336 | 8.1805 | 9322.2174 | 0.3582 |
| rescue_many_mp_res_se1_film_d64_tversky_s42 | medpocket | film | 64 | tversky | 0.4847 | 828241 | 23464 | 2.8330 | 15587.1697 | 0.3572 |
| full_mp_48,48,48_res_se1_film_add_d128_s43 | medpocket | film_add | 128 | dice_bce | 0.4839 | 888497 | 83720 | 9.4227 | 7810.5575 | 0.3581 |
| full_base_48,48,48_plain_se0_tversky_s43 | baseline | none | 0 | tversky | 0.4838 | 788581 | 0 | 0.0000 | 7835.1635 | 0.3407 |
| rescue_many_mp_res_se0_film_add_d32_tversky_s42 | medpocket | film_add | 32 | tversky | 0.4835 | 814665 | 13976 | 1.7156 | 15283.7741 | 0.3574 |


## 17. Failed runs

_empty_


## 18. Partial/empty runs

| run_name | status | method | block | conditioning | memory_dim | loss | seed | run_dir | log_path |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rescue_many_mp_res_se1_add_d16_tversky_s42 | PARTIAL |  |  |  |  |  |  | /home/tahiti/MedPocket/results/runs/rescue_many_mp_res_se1_add_d16_tversky_s42 | /home/tahiti/MedPocket/logs/fill__rescue_many_mp_res_se1_add_d16_tversky_s42.log |


## 19. Files

| file | path |
| --- | --- |
| master_results_csv | /home/tahiti/MedPocket/results/master/master_results.csv |
| all_stats_md | /home/tahiti/MedPocket/results/master/ALL_STATS.md |
| plan_full | /home/tahiti/MedPocket/results/plans/plan_full.csv |
| plan_workshop_rescue_33 | /home/tahiti/MedPocket/results/plans/plan_workshop_rescue_33.csv |
| plan_rescue_many | /home/tahiti/MedPocket/results/plans/plan_rescue_many_medpocket.csv |

