# D28.2 · Open review inventory at `1f43562d3`

## Method

One row per strict expected-failure decorator, regardless of parametrization. The Python syntax tree gives
the function, its marker and the module or function `NEEDS_KIRI` guard. The counts describe marked tests.
No current run establishes whether a marked defect still reproduces. Recount the source at the base with

```sh
git grep -n -A3 '^@pytest.mark.xfail' 1f43562d3 -- 'tests/test_findings_*.py'
git grep -c '^@pytest.mark.xfail' 1f43562d3 -- 'tests/test_findings_*.py'
```

[Review sections E and H](../../docs/plans/prodotto-minimo/fonti/rapporto-deep-review-daodan.md) supply the
finding and intervention families. An asterisk marks a proposed primary assignment based on the behaviour
in the C/R reference when the marker gives no F number. Counts for those rows are triage decisions.
They do not change the original test or its reason.

## Counts

| Finding | Explicit | Proposed | Total | Real Kiri |
| --- | ---: | ---: | ---: | ---: |
| F1 | 0 | 0 | 0 | 0 |
| F2 | 8 | 8 | 16 | 6 |
| F3 | 9 | 19 | 28 | 0 |
| F4 | 3 | 9 | 12 | 3 |
| F5 | 5 | 3 | 8 | 5 |
| F6 | 6 | 4 | 10 | 4 |
| F7 | 2 | 0 | 2 | 0 |
| F8 | 1 | 2 | 3 | 0 |
| F9 | 0 | 0 | 0 | 0 |
| F10 | 1 | 2 | 3 | 0 |
| F11 | 3 | 1 | 4 | 3 |
| F12 | 0 | 3 | 3 | 0 |
| F13 | 0 | 0 | 0 | 0 |
| F14 | 0 | 0 | 0 | 0 |
| F15 | 0 | 2 | 2 | 0 |
| F16 | 1 | 0 | 1 | 0 |
| F17 | 0 | 0 | 0 | 0 |
| F18 | 0 | 0 | 0 | 0 |
| Total | 39 | 53 | 92 | 21 |

## Tests

| File and function line | Function | Finding | Work | Area | Wave | Kiri |
| --- | --- | --- | --- | --- | --- | --- |
| [test_findings_ci.py:87](../../tests/test_findings_ci.py#L87) | `test_a_gitlab_cd_binds_each_suite_to_its_own_job` | F3 | I6 | CI reader | W2 | no |
| [test_findings_ci.py:100](../../tests/test_findings_ci.py#L100) | `test_a_github_cd_binds_each_suite_to_its_own_job` | F3 | I6 | CI reader | W2 | no |
| [test_findings_ci.py:132](../../tests/test_findings_ci.py#L132) | `test_an_android_assemble_is_not_the_gradle_test_command` | F3 | I6 | CI reader | W2 | no |
| [test_findings_ci.py:144](../../tests/test_findings_ci.py#L144) | `test_a_maven_package_that_skips_the_tests_is_not_the_test_command` | F3 | I6 | CI reader | W2 | no |
| [test_findings_ci.py:244](../../tests/test_findings_ci.py#L244) | `test_real_kiri_an_install_after_a_repository_step_keeps_its_place_in_the_job` | F2 | I1 | System packages | W3 | yes |
| [test_findings_ci.py:258](../../tests/test_findings_ci.py#L258) | `test_real_kiri_a_job_on_another_ubuntu_release_is_not_installed_on_the_image_s_release` | F2 | I1 | System packages | W3 | yes |
| [test_findings_ci.py:269](../../tests/test_findings_ci.py#L269) | `test_real_kiri_a_job_of_another_ubuntu_release_ends_with_a_cause_naming_its_release` | F2 | I1 | System packages | W3 | yes |
| [test_findings_ci.py:318](../../tests/test_findings_ci.py#L318) | `test_real_kiri_one_module_s_ci_package_does_not_stop_another_module` | F2 | I1 | System packages | W3 | yes |
| [test_findings_ci.py:391](../../tests/test_findings_ci.py#L391) | `test_real_kiri_a_ci_package_absent_from_the_image_s_release_is_not_reported_installed` | F2 | I1 | System packages | W3 | yes |
| [test_findings_ci.py:460](../../tests/test_findings_ci.py#L460) | `test_the_installs_of_a_second_job_running_the_same_suite_are_offered_or_told` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:500](../../tests/test_findings_ci.py#L500) | `test_a_guarded_job_rerunning_a_bound_suite_gives_no_false_gap` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:516](../../tests/test_findings_ci.py#L516) | `test_an_offered_install_after_a_cd_runs_in_that_folder` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:530](../../tests/test_findings_ci.py#L530) | `test_an_install_of_the_runner_is_not_the_test_step` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:567](../../tests/test_findings_ci.py#L567) | `test_a_runner_started_through_another_program_declares_its_suite` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:577](../../tests/test_findings_ci.py#L577) | `test_a_local_setup_action_is_told` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:589](../../tests/test_findings_ci.py#L589) | `test_an_evaluator_failure_is_told_as_such` | F3* | I2 | CI reader | W2 | no |
| [test_findings_ci.py:606](../../tests/test_findings_ci.py#L606) | `test_the_setup_of_a_second_gitlab_suite_does_not_run_the_first_suite` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:619](../../tests/test_findings_ci.py#L619) | `test_the_second_suite_of_a_gitlab_job_keeps_its_setup` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:649](../../tests/test_findings_ci.py#L649) | `test_a_ci_daodan_does_not_read_is_told` | F3* | I2 | CI reader | W2 | no |
| [test_findings_ci.py:658](../../tests/test_findings_ci.py#L658) | `test_a_missing_shell_grammar_is_told` | F3* | I2 | CI reader | W2 | no |
| [test_findings_ci.py:672](../../tests/test_findings_ci.py#L672) | `test_a_step_the_evaluator_did_not_mark_does_not_apply` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:691](../../tests/test_findings_ci.py#L691) | `test_a_test_command_with_a_ci_expression_is_not_declared_as_written` | F3* | I2 | CI reader | W2 | no |
| [test_findings_ci.py:704](../../tests/test_findings_ci.py#L704) | `test_an_install_after_the_test_step_is_offered_or_told` | F3* | I2 | CI reader | W2 | no |
| [test_findings_ci.py:722](../../tests/test_findings_ci.py#L722) | `test_a_secret_variable_does_not_stop_a_step_that_does_not_use_it` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:736](../../tests/test_findings_ci.py#L736) | `test_a_root_step_that_runs_one_folder_s_tests_binds_that_suite_only` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:764](../../tests/test_findings_ci.py#L764) | `test_the_ci_steps_of_a_joined_suite_reach_it` | F3 | I6 | CI reader | W2 | no |
| [test_findings_ci.py:781](../../tests/test_findings_ci.py#L781) | `test_a_step_whose_suite_is_in_a_folder_is_preselected_for_that_suite_only` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:799](../../tests/test_findings_ci.py#L799) | `test_a_joined_suite_is_the_ci_s_only_with_the_ci_s_command` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci.py:830](../../tests/test_findings_ci.py#L830) | `test_a_python_version_given_to_setup_python_is_a_toolchain` | F3* | I6 | CI reader | W2 | no |
| [test_findings_ci_conditions.py:98](../../tests/test_findings_ci_conditions.py#L98) | `test_a_job_whose_matrix_or_runner_list_names_ubuntu_latest_is_resolved` | F3 | I6 | CI reader | W2 | no |
| [test_findings_ci_conditions.py:129](../../tests/test_findings_ci_conditions.py#L129) | `test_a_condition_true_in_every_replayed_run_resolves_like_no_condition` | F3 | I6 | CI reader | W2 | no |
| [test_findings_ci_conditions.py:141](../../tests/test_findings_ci_conditions.py#L141) | `test_a_step_guarded_on_a_matrix_the_job_does_not_have_is_false` | F3 | I6 | CI reader | W2 | no |
| [test_findings_ci_conditions.py:206](../../tests/test_findings_ci_conditions.py#L206) | `test_a_test_step_under_always_keeps_the_setup_of_its_job` | F3 | I6 | CI reader | W2 | no |
| [test_findings_environment.py:47](../../tests/test_findings_environment.py#L47) | `test_a_suite_whose_range_excludes_the_image_python_runs_on_an_installed_one` | F4* | I4 | Environment | W3 | no |
| [test_findings_environment.py:60](../../tests/test_findings_environment.py#L60) | `test_a_named_version_inside_a_range_is_the_one_installed` | F4* | I4 | Environment | W3 | no |
| [test_findings_environment.py:71](../../tests/test_findings_environment.py#L71) | `test_a_ci_step_bound_to_an_environment_runs_its_tools` | F4* | I4 | Environment | W3 | no |
| [test_findings_environment.py:104](../../tests/test_findings_environment.py#L104) | `test_a_python_project_declared_another_way_gets_an_environment` | F4* | I4 | Environment | W3 | no |
| [test_findings_environment.py:120](../../tests/test_findings_environment.py#L120) | `test_the_gate_before_a_start_installs_the_suite_s_dependency_group` | F4* | I4 | Environment | W3 | no |
| [test_findings_environment.py:179](../../tests/test_findings_environment.py#L179) | `test_a_variable_exported_by_a_gitlab_before_script_reaches_the_tests_or_is_told` | F4* | I4 | Environment | W3 | no |
| [test_findings_environment.py:193](../../tests/test_findings_environment.py#L193) | `test_an_install_guarded_on_the_runner_os_is_read_or_runs` | F4* | I4 | Environment | W3 | no |
| [test_findings_execution.py:161](../../tests/test_findings_execution.py#L161) | `test_real_kiri_the_backend_picked_beside_a_frontend_answers_while_the_frontend_is_explored` | F5 | I5 | Readiness | W3 | yes |
| [test_findings_execution.py:176](../../tests/test_findings_execution.py#L176) | `test_real_kiri_a_test_dependency_declared_as_an_extra_is_installed_and_the_start_runs` | F4 | I4 | Environment | W3 | yes |
| [test_findings_execution.py:197](../../tests/test_findings_execution.py#L197) | `test_real_kiri_a_cli_that_ends_with_code_0_is_a_completed_run_not_a_failed_start` | F5 | I5 | Readiness | W3 | yes |
| [test_findings_execution.py:208](../../tests/test_findings_execution.py#L208) | `test_real_kiri_a_worker_alive_without_a_port_is_running_not_a_missing_address` | F5 | I5 | Readiness | W3 | yes |
| [test_findings_execution.py:219](../../tests/test_findings_execution.py#L219) | `test_real_kiri_a_window_that_is_only_an_error_dialog_is_not_a_total_observation` | F5 | I5 | Readiness | W3 | yes |
| [test_findings_execution.py:251](../../tests/test_findings_execution.py#L251) | `test_real_kiri_make_test_with_a_red_test_keeps_its_observed_sites` | F5 | I5 | Readiness | W3 | yes |
| [test_findings_execution.py:288](../../tests/test_findings_execution.py#L288) | `test_real_kiri_a_uv_run_start_uses_the_prepared_environment` | F4 | I4 | Environment | W3 | yes |
| [test_findings_model_tasks.py:168](../../tests/test_findings_model_tasks.py#L168) | `test_a_partial_host_review_does_not_rerun_find_modules_forever` | F8 | I8 | Reuse | W4 | no |
| [test_findings_model_tasks.py:189](../../tests/test_findings_model_tasks.py#L189) | `test_the_fast_scan_asks_no_model_for_the_host_review` | F10 | I9 | Model tasks | W7 | no |
| [test_findings_model_tasks.py:295](../../tests/test_findings_model_tasks.py#L295) | `test_a_cited_install_is_told_apart_from_an_invented_one` | F10* | I9 | Model tasks | W7 | no |
| [test_findings_model_tasks.py:317](../../tests/test_findings_model_tasks.py#L317) | `test_v9_a_cited_packages_item_is_told_apart_from_a_resting_one` | F10* | I9 | Model tasks | W7 | no |
| [test_findings_model_tasks.py:488](../../tests/test_findings_model_tasks.py#L488) | `test_the_same_proposed_start_keeps_its_identity_in_another_answer` | F6* | I4 | Selection | W3 | no |
| [test_findings_outcomes.py:60](../../tests/test_findings_outcomes.py#L60) | `test_the_driver_finds_the_port_of_a_silent_server` | F5* | I5 | Readiness | W3 | no |
| [test_findings_outcomes.py:95](../../tests/test_findings_outcomes.py#L95) | `test_an_error_page_is_not_an_ordinary_screen` | F5* | I5 | Readiness | W3 | no |
| [test_findings_outcomes.py:109](../../tests/test_findings_outcomes.py#L109) | `test_a_start_with_no_declared_surface_says_so` | F5* | I5 | Readiness | W3 | no |
| [test_findings_outcomes.py:122](../../tests/test_findings_outcomes.py#L122) | `test_a_preparation_commits_each_image_under_its_own_name` | F15* | I12 | Isolation | W3 | no |
| [test_findings_pipeline.py:51](../../tests/test_findings_pipeline.py#L51) | `test_check_dependencies_runs_when_link_calls_fails` | F16 | I12 | Pipeline | W5 | no |
| [test_findings_premap.py:96](../../tests/test_findings_premap.py#L96) | `test_a_pnpm_workspace_member_is_not_an_external_package` | F7 | I7 | Workspace | W2 | no |
| [test_findings_premap.py:107](../../tests/test_findings_premap.py#L107) | `test_yarn_workspace_members_are_linked_units` | F7 | I7 | Workspace | W2 | no |
| [test_findings_premap.py:183](../../tests/test_findings_premap.py#L183) | `test_an_apt_package_of_a_folder_inside_a_module_belongs_to_that_module` | F12* | I10 | Module facts | W2 | no |
| [test_findings_premap.py:207](../../tests/test_findings_premap.py#L207) | `test_an_optional_ci_install_is_not_shown_as_declared` | F11* | I9 | Prerequisites | W3 | no |
| [test_findings_premap.py:219](../../tests/test_findings_premap.py#L219) | `test_a_setup_py_that_needs_running_has_one_gap` | F12* | I10 | Module facts | W2 | no |
| [test_findings_premap.py:236](../../tests/test_findings_premap.py#L236) | `test_an_apt_package_is_not_a_use_of_a_module_with_its_name` | F12* | I10 | Module facts | W2 | no |
| [test_findings_requirements.py:216](../../tests/test_findings_requirements.py#L216) | `test_real_kiri_an_apt_install_declared_only_in_the_dockerfile_reaches_the_plan` | F2 | I1 | System packages | W3 | yes |
| [test_findings_requirements.py:239](../../tests/test_findings_requirements.py#L239) | `test_real_kiri_a_data_package_in_a_script_cited_by_the_readme_is_offered` | F11 | I9 | Prerequisites | W3 | yes |
| [test_findings_requirements.py:251](../../tests/test_findings_requirements.py#L251) | `test_real_kiri_a_data_download_in_ci_before_pytest_is_replayed_and_the_suite_passes` | F4 | I4 | Environment | W3 | yes |
| [test_findings_requirements.py:266](../../tests/test_findings_requirements.py#L266) | `test_real_kiri_a_model_proposal_for_a_data_package_survives_validation` | F11 | I9 | Prerequisites | W3 | yes |
| [test_findings_requirements.py:290](../../tests/test_findings_requirements.py#L290) | `test_real_kiri_the_library_scan_installs_a_library_loaded_with_ctypes_for_a_desktop_start` | F11 | I9 | Prerequisites | W3 | yes |
| [test_findings_reuse.py:34](../../tests/test_findings_reuse.py#L34) | `test_a_run_the_machine_or_the_network_stopped_is_run_again` | F8* | I8 | Reuse | W4 | no |
| [test_findings_reuse.py:60](../../tests/test_findings_reuse.py#L60) | `test_a_change_of_a_toolchain_file_makes_the_pre_map_stale` | F8* | I8 | Reuse | W4 | no |
| [test_findings_reuse.py:100](../../tests/test_findings_reuse.py#L100) | `test_a_canonical_host_the_proxy_refused_is_asked_or_told` | F15* | I12 | Isolation | W3 | no |
| [test_findings_selection.py:47](../../tests/test_findings_selection.py#L47) | `test_a_slot_shown_ticked_runs_on_a_replay` | F6 | I4 | Selection | W3 | no |
| [test_findings_selection.py:131](../../tests/test_findings_selection.py#L131) | `test_a_nested_pytest_suite_of_the_same_source_is_offered_or_told` | F6 | I4 | Selection | W3 | no |
| [test_findings_selection.py:274](../../tests/test_findings_selection.py#L274) | `test_real_kiri_a_command_said_not_to_run_is_neither_chosen_nor_run` | F6 | I4 | Selection | W3 | yes |
| [test_findings_selection.py:291](../../tests/test_findings_selection.py#L291) | `test_real_kiri_the_start_the_person_chose_starts` | F6 | I4 | Selection | W3 | yes |
| [test_findings_selection.py:308](../../tests/test_findings_selection.py#L308) | `test_real_kiri_a_start_does_not_receive_the_ci_variables_of_another_module` | F6 | I4 | Selection | W3 | yes |
| [test_findings_selection.py:322](../../tests/test_findings_selection.py#L322) | `test_real_kiri_tests_that_were_never_offered_do_not_run` | F6 | I4 | Selection | W3 | yes |
| [test_findings_selection.py:375](../../tests/test_findings_selection.py#L375) | `test_the_steps_shown_chosen_are_the_steps_that_run` | F6* | I4 | Selection | W3 | no |
| [test_findings_selection.py:390](../../tests/test_findings_selection.py#L390) | `test_an_unlinked_install_of_the_root_is_offered_to_a_module_below_it` | F6* | I4 | Selection | W3 | no |
| [test_findings_selection.py:423](../../tests/test_findings_selection.py#L423) | `test_a_start_does_not_take_the_variables_of_the_ci_test_step_by_default` | F4* | I4 | Environment | W3 | no |
| [test_findings_selection.py:435](../../tests/test_findings_selection.py#L435) | `test_the_variables_of_a_job_without_a_suite_are_not_preselected_for_another_folder` | F4* | I4 | Environment | W3 | no |
| [test_findings_selection.py:494](../../tests/test_findings_selection.py#L494) | `test_a_confirmation_keeps_who_wrote_the_command` | F6* | I4 | Selection | W3 | no |
| [test_findings_system_packages.py:54](../../tests/test_findings_system_packages.py#L54) | `test_an_install_after_a_repository_command_is_not_lifted_ahead_of_it` | F2 | I1 | System packages | W3 | no |
| [test_findings_system_packages.py:64](../../tests/test_findings_system_packages.py#L64) | `test_an_install_that_names_g_plus_plus_is_read` | F2* | I1 | System packages | W3 | no |
| [test_findings_system_packages.py:75](../../tests/test_findings_system_packages.py#L75) | `test_a_name_apt_would_read_as_a_pattern_is_refused_or_patterns_are_off` | F2* | I1 | System packages | W3 | no |
| [test_findings_system_packages.py:95](../../tests/test_findings_system_packages.py#L95) | `test_a_common_spelling_of_an_apt_install_is_read_or_told` | F2* | I2 | System packages | W3 | no |
| [test_findings_system_packages.py:104](../../tests/test_findings_system_packages.py#L104) | `test_an_expression_on_another_line_keeps_the_literal_install` | F2* | I2 | System packages | W3 | no |
| [test_findings_system_packages.py:116](../../tests/test_findings_system_packages.py#L116) | `test_the_apt_command_installs_what_the_ci_installs` | F2* | I1 | System packages | W3 | no |
| [test_findings_system_packages.py:125](../../tests/test_findings_system_packages.py#L125) | `test_an_offered_install_keeps_its_glob_expandable` | F2* | I1 | System packages | W3 | no |
| [test_findings_system_packages.py:144](../../tests/test_findings_system_packages.py#L144) | `test_a_computed_install_is_told` | F2* | I2 | System packages | W3 | no |
| [test_findings_system_packages.py:159](../../tests/test_findings_system_packages.py#L159) | `test_an_install_in_the_test_step_reaches_the_suite` | F2* | I2 | System packages | W3 | no |
| [test_findings_system_packages.py:197](../../tests/test_findings_system_packages.py#L197) | `test_a_failed_ci_package_does_not_cancel_the_tests` | F2 | I1 | System packages | W3 | no |

## Interpreting the gaps

Twelve files contain markers. [The thirteenth](../../tests/test_findings_perimeter.py) has ordinary perimeter
tests after `51e391fff` and `cf7bbf53c`. F9 also has an [ordinary provenance test](../../tests/test_findings_pipeline.py#L27).
The absence of a marker establishes no passing result. Keep the specific missing regression cases for F12
(module declarations), F13 (entry sources) and F15 (Kiri isolation) in W2, W2 and W3 respectively. The related
premap and fake-engine cases above do not establish that coverage. F14 and F17 need design review in W5,
F18 needs current measurements in W1 and W3. I0 is the evidence intake. I11 owns remeasurement across releases.

## Owner decisions

The [register](../../docs/plans/prodotto-minimo/ciclo/registro.json) has five recorded decisions and 18 open decisions.
The [full questions](../../docs/plans/prodotto-minimo/piano.md#2-decisioni-tue) remain with the plan. The table groups
the decisions by the first wave that needs them.

| Wave | Decision | Unresolved scope or recorded answer |
| --- | --- | --- |
| W2 | D7 | **Decided on 21 December.** Query the project's own package manager in Kiri for workspace membership and local links. Report missing evidence explicitly. |
| W2 | D8 | **Decided on 21 December.** Preserve eligible files under `vendor/` and `cache/`, including CSS and JavaScript. Keep the `vendored` label for statistics. Apply the inventory perimeter to the scanner. [D01.2](https://github.com/acaprino/daodan/pull/143) tests this part of F12. D04.4 still covers module attribution and tool selection. |
| W2 | D18 | **Decided on 21 December.** Measure the GitLab interpreter on multiple projects and flag every part lacking evidence. |
| W3 | D1 | APT verification and choice of Ubuntu image |
| W3 | D2 | Readiness versus health and partial receipts |
| W3 | D3 | [Accepted on 18 December](../../docs/adr/2026-12-18-try-a-modules-start-whatever-its-tests-say.md) to try the start after failing tests and keep it unverified. Separate verification versus observer reuse remains open. |
| W3 | D4 | Shared or separate module containers |
| W3 | D5 | Concurrent starts |
| W3 | D6 | CLI completion and worker readiness |
| W3 | D9 | Meaning and scope of preparation |
| W3 | D14 | Saved or displayed choices on retry |
| W3 | D19 | Scope and authorization of a full run with exploration. The five-project pilot alone does not answer this question. |
| W3 | D21 | Shared Python environment and wheel-only indexing |
| W4 | D10 | Feedback from preparation and execution to the model and dependency check |
| W4 | D15 | Visibility of older observations after refusal or failure |
| W4 | D16 | Webview status and consumers of DOM and ZAP records |
| W5 | D12 | **Decided.** [Accepted 14 December](../../docs/adr/2026-12-14-recognize-the-stack-from-the-inventory-with-daodans-internal-package.md). Daodan owns the recognizer. |
| W5 | D17 | Offline OSV comparison |
| W5 | D22 | **Decided.** The [engine resolves stage tags](../../docs/architecture/services/container-and-egress.md#contract-departures) using the same pull and inspect path as service images. |
| W7 | D11 | Reconcile model-created links with [human confirmation](../../docs/adr/2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md). The ADR explicitly records implementation departures. |
| W7 | D13 | Placement and measurement of host and runnable tasks |
| W7 | D20 | **Decided.** [Gateway access verified on 21 December](https://github.com/acaprino/daodan/commit/bc142f78b). The three model checks and token costs remain W7 work. |
| W7 | D23 | Authority to reject a UI target |

## D28.3 · Refreshed simplification inventory at `bd184b6bb` (24 December 2026)

Per the 24 December revision of [D28.3](../../docs/plans/prodotto-minimo/piano.md#58--d283--semplificazione), the
13 December list (`F.1`, `I10`, `S6`) was audited against current `develop` (`bd184b6bb`, after PR #221) before the
first removal. Each confirmed zero-behavior / dead-code item was removed in its own commit:

### Removed in D28.3 (9 commits, `daodan/` `+150 / -608` = `-458` net lines; repo total `+331 / -1,060` = `-729` net lines)

| Commit | Item (`F.1` / `S6`) | `daodan/` diff | Total diff | Notes |
| --- | --- | ---: | ---: | --- |
| `327f166ea` | `daodan/core/sandbox_factory.py` (`ContainerRuntimeFactory`, `SandboxSession`, `SandboxConfig`) | `+83 / -190` (`-107`) | `+99 / -203` (`-104`) | Replaced directly with `container.lease` and `egress.preflight` before engine acquisition in `engine_pass.py`, `indexers/css.py`, `indexers/python.py` |
| `52b710b88` | `daodan/core/boxes/` compatibility package (5 files), `daodan box` CLI verb, `DAODAN_BOX*` env aliases (`S6-boxes`) | `+8 / -63` (`-55`) | `+22 / -85` (`-63`) | Zero production callers; `daodan/box/v1` JSON record schema preserved |
| `19e765d34` | `daodan/core/indexers/runtime.py` host project mirror (`build_mirror`, `mirrored`, `link_directory`, `remove_mirror`, `real`, `REAL`) and host npm package installers (`_npm_cli`, `npm_install`, `npm_package`, `npm_lockfile`) | `+9 / -172` (`-163`) | `+46 / -397` (`-351`) | All indexers run in Kiri; Daodan no longer launches `npm` on the host (`isolation.md` updated) |
| `4eb8d9a5c` | `daodan/core/engine_tools.py` dead host wheel-installation branch of `python_environment`, `_declared_requirements`, and `_inert` | `+19 / -96` (`-77`) | `+90 / -173` (`-83`) | Container indexing uses `indexers/python_prep.py`; `python_environment(python)` builds only the bare interpreter venv for `languages/python_newer.py` |
| `fd8e70192` | `daodan/secrets/__init__.py` unused `find_env_shell` helper | `+3 / -12` (`-9`) | `+9 / -25` (`-16`) | Zero production callers (`secrets.check` stays: used by `daodan secrets check`) |
| `ead561dea` | `daodan/core/entries.py` unused `residual` reader (`RESIDUAL`, `CALLS`, `_first`, `_is_test_ref`, `R3-16`) | `+8 / -40` (`-32`) | `+17 / -79` (`-62`) | Never called in production (`entries.cached_syntax` is the production path) |
| `68a7be8f8` | `daodan/core/analyzer_strategy.py` single-boolean `ContainerPolicy` wrapper | `+8 / -15` (`-7`) | `+9 / -16` (`-7`) | Replaced with `AnalyzerDescriptor.needs_container: bool` |
| `db416266f` | `daodan/core/stack_analyser.py` unused `declarations` parameter (`S6-declarations`) | `+9 / -16` (`-7`) | `+35 / -77` (`-42`) | Step 3 runs before Step 4 and never passes `--declarations` |
| `0eb2d1492` | `daodan/core/preparation/python.py` unused `exists` parameter (`S6-exists`) and dead `step.get("root")` fallback (`S6-root`) | `+3 / -4` (`-1`) | `+4 / -5` (`-1`) | Callers pass `python_locks(files, read)` explicitly; CI steps carry `cwd` |

No entry of [`docs/architecture/algorithms.md`](../../docs/architecture/algorithms.md) («Graph algorithms», «Syntax tree
walks») disappeared in these removals; [`docs/architecture/services/container-and-egress.md`](../../docs/architecture/services/container-and-egress.md)
was updated to drop the deleted `sandbox_factory.py` row.

### Already closed or active in the pipeline on 24 December 2026

| Item | Lines (13 Dec report) | Status on 24 December |
| --- | ---: | --- |
| `docker_build.pinned` HTTP registry duplicate | ~48 | Removed in `D28.4` (`DR-D22`, 22 December 2026) |
| `delegated_tasks/module_commands.py` and `module_graph.py` | 812 | Active in Step 7 pipeline (`ADR 2026-12-23`; kept in `daodan/core/delegated_tasks/` per 24 December plan revision; `out["prepares"]` contract tested by `tests/test_findings_model_tasks.py:343-380`) |
| `commands.declared` `proposed_by == PROPOSED_BY` filter (`S6-proposedby`) | ~2 | Active idempotence contract over merged records (`tests/test_boxes.py:639`: `assert box.declared(merged) == found`) |
| `egress_proxy.py` and `egress.resolve` | ~60 | Rewritten and hardened as the standalone zero-whitelist transparent gateway in PR #221 (24 December 2026); frozen under `DR-D28` |
| `secrets.check()` | ~45 | Active CLI validation entrypoint (`daodan secrets check`, `daodan/secrets/__init__.py:258`) |

### Deferred removals and blocking decisions

| Deferred removal | Estimated lines | Blocking decision or wave |
| --- | ---: | --- |
| Offline OSV comparison vs `daodan/security/` (`9` files) | ~1,277 | **`DR-D17`** (decided: keep verified local catalog and centralized version matching in `daodan/security/`; optional `osv-scanner` export deferred to W8 `D09.4`–`D09.5`) |
| Playwright DOM coverage tuples (`control_coverage.js`, `playwright_controls.cjs`) and ZAP passive reader (`passive.py`, `passive_run.py`) | ~528 | **`DR-D16`** (decided: keep webview support; DOM tuples measure coverage without proving gestures; ZAP retains its own passive report data for W8 `D25.1`–`D25.4`) |
| GitLab CI interpreter in `premap/renovate.py` | ~272 | **`DR-D18`** (decided: measured across projects in `D04.6` PR #158 with unproven parts flagged, not reduced to a single gap) |
| Dict-manifest reference branch of `source_reader.graph_packet` and `_no_links` | ~195 | **`DR-D28`** (candidate freeze: 30+ parity tests in `tests/test_xray_source_reader.py` and `tests/test_codebase_map_storage_queries.py` use the dict branch as the reference oracle against SQLite `SnapshotStore`; defer test-oracle migration until after the candidate release) |
| `docker_build.plan` replacement with `BuildKit --target` | ~300 | Architectural evaluation and Modal equivalence proof required first (`F14` / `R1-15`, post-MVP) |
| `preparation/node._workspaces` replacement with pre-map workspace facts | ~200 | Depends on full workspace unification across package managers (`F7` follow-up, post-MVP) |
| `stack_recognition.perimeter` (`skipDirs` vs `IGNORED_DIVE_PATHS`) | ~60 | Requires Modal benchmark verification on `IGNORED_DIVE_PATHS` (`R3-11`, post-MVP) |
| `delegated_tasks/hosts.py` in `fast_scan` and remaining cache-fingerprint unification | ~120 | **`DR-D13`** / W7 (`D19.2`, `F10`, `I8`/`I9` after candidate release under `DR-D28`) |
