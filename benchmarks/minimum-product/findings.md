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

## D28.6 · Candidate execution of D28.2 and 24 December review tests at `fa44b825f`

**Example.** In the sample shop, 89 historical `xfail` tests were un-marked across waves W2–W5, and four 24 December review commits added 115 new tests outside `Verify`. Running them all once on the frozen candidate commit `fa44b825f` distinguishes the 190 passing checks from one `F8` product regression, four 24 December unit regressions, and stale test fixtures left behind by the transparent gateway (`PR #221`), start port validation (`PR #229`) and dead-code removal (`D28.3`), without reopening the frozen `1f43562d3` `D28.2` table above.

### Execution status of the 92 `D28.2` markers on `fa44b825f`

All 13 `tests/test_findings_*.py` files were executed on Modal at `fa44b825fc433c6ef55349ce79f1f63f29440716`:
non-Kiri tests in [`ap-0hdZCQNDFnpf8Dte1FL4Rt`](https://modal.com/apps/alfio-caprino/main/ap-0hdZCQNDFnpf8Dte1FL4Rt)
(`24.72 s` for the 10 W2–W5 files, `271 passed, 2 failed`) and [`ap-01RilqIsf9VYtNX3OhHQCj`](https://modal.com/apps/alfio-caprino/main/ap-01RilqIsf9VYtNX3OhHQCj)
(`test_findings_model_tasks.py`), and real-Kiri tests (`21` markers) in [`ap-d05ErfVZwXOhrXgfM2jqCq`](https://modal.com/apps/alfio-caprino/main/ap-d05ErfVZwXOhrXgfM2jqCq).

- **Still marked `xfail` (`3 / 92`, out of MVP scope in W7):**
  - `tests/test_findings_model_tasks.py:189` · `test_the_fast_scan_asks_no_model_for_the_host_review` (`F10`, W7, `XFAIL`)
  - `tests/test_findings_model_tasks.py:295` · `test_a_cited_install_is_told_apart_from_an_invented_one` (`F10*`, W7, `XFAIL`)
  - `tests/test_findings_model_tasks.py:317` · `test_v9_a_cited_packages_item_is_told_apart_from_a_resting_one` (`F10*`, W7, `XFAIL`)
- **In-scope un-xfailed markers passing (`79 / 89`):**
  - **W2 (`33 / 33` green):** all `28` `F3`/`F3*` markers (`24` in `test_findings_ci.py` and `4` in `test_findings_ci_conditions.py`) and all `5` W2 markers in `test_findings_premap.py` (`2` `F7` + `3` `F12*`), plus all `21` ordinary tests in `test_findings_perimeter.py` (`100%` green).
  - **W3 (`43 / 52` green):** all `5` real-Kiri `F2` markers in `test_findings_ci.py`, `9 / 10` non-Kiri `F2`/`F2*` markers in `test_findings_system_packages.py`, all `7` non-Kiri `F4*` markers in `test_findings_environment.py`, all `11` `F6`/`F6*`/`F4*` markers in `test_findings_selection.py` (`4` real-Kiri + `7` non-Kiri), `1` `F6*` marker in `test_findings_model_tasks.py:488`, all `5` real-Kiri `F2`/`F4`/`F11` markers in `test_findings_requirements.py`, `1` `F11*` marker in `test_findings_premap.py:207`, `3 / 4` markers in `test_findings_outcomes.py`, and `1` `F15*` marker in `test_findings_reuse.py:100` (`0 / 7` in `test_findings_execution.py` due to the transparent-gateway fixture gap below; `5 + 9 + 7 + 11 + 1 + 5 + 1 + 3 + 1 = 43` of `52`).
  - **W4 (`2 / 3` green):** both `F8*` markers in `test_findings_reuse.py:34,60` (and the `F9` provenance test in `test_findings_pipeline.py:27`; `33 + 43 + 2 + 1 = 79` of `89`).
  - **W5 (`1 / 1` green):** `test_findings_pipeline.py:51` (`F16`, all parametrized cases green).
- **In-scope un-xfailed markers failing on `fa44b825f` (`10 / 89`, routed under `DR-D28`):**

| Marker (`D28.2`) | Wave | Finding | Run | Failure and cause on `fa44b825f` | Register |
| --- | --- | --- | --- | --- | --- |
| `test_findings_model_tasks.py:168` (`test_a_partial_host_review_does_not_rerun_find_modules_forever`) | W4 | `F8` | [`ap-01RilqIsf9VYtNX3OhHQCj`](https://modal.com/apps/alfio-caprino/main/ap-01RilqIsf9VYtNX3OhHQCj) | **Product regression:** `calls == 3` (`['step.finished'] * 3`) instead of skipping `find_modules` on repeats after partial host review (`171abe9d9`) | `R-0021` |
| `test_findings_execution.py:161,176,197,208,219,251,288` (`7` `test_real_kiri_*` tests sharing `run` fixture; plus non-marker control `test_findings_selection.py:362`) | W3 | `F4` (2), `F5` (5) | [`ap-d05ErfVZwXOhrXgfM2jqCq`](https://modal.com/apps/alfio-caprino/main/ap-d05ErfVZwXOhrXgfM2jqCq) | **Stale Kiri test fixture after PR #221:** `uv python install` requests `github.com:443`, which PR #221's zero-whitelist transparent gateway blocks as `approval_required` because the fixture gives no host decision | `R-0020` |
| `test_findings_system_packages.py:197` (`test_a_failed_ci_package_does_not_cancel_the_tests`) | W3 | `F2` | [`ap-0hdZCQNDFnpf8Dte1FL4Rt`](https://modal.com/apps/alfio-caprino/main/ap-0hdZCQNDFnpf8Dte1FL4Rt) | **Stale test double:** `lambda names: "false"` lacks the `recommends=True` keyword argument added to `apt_verify` | `R-0020` |
| `test_findings_outcomes.py:122` (`test_a_preparation_commits_each_image_under_its_own_name`) | W3 | `F15*` | [`ap-0hdZCQNDFnpf8Dte1FL4Rt`](https://modal.com/apps/alfio-caprino/main/ap-0hdZCQNDFnpf8Dte1FL4Rt) | **Stale test double after PR #221:** `FakeEngineTest.created` (`test_codebase_map_container.py:312`) filters `call[-1] != "true"`, hiding `generate="true"` and `steps` calls | `R-0020` |

(Outside the 92 markers, `test_findings_model_tasks.py:446` `test_documents_that_the_normcap_reference_expects_no_system_package` also failed in `ap-01RilqIsf9VYtNX3OhHQCj` because PR #199 added `"tesseract"` to `examples/normcap/commands.json`; tracked in `R-0020`.)

### Inventory and status of the 24 December deep-review findings (criterion 5)

Four deep-review remediation commits landed on 24 December (`70e97e0e7`, `b487a90ef`, `e7bbd476e`, `b5f74eb63`),
adding **115 regression test functions across 29 test files**, alongside the 16 plan-review items `R-0001`–`R-0016`
in [`registro.json`](../../docs/plans/prodotto-minimo/ciclo/registro.json). Every one of the 37 touched test files ran on
`fa44b825f` across [`ap-01RilqIsf9VYtNX3OhHQCj`](https://modal.com/apps/alfio-caprino/main/ap-01RilqIsf9VYtNX3OhHQCj),
[`ap-Xt41O43zW7Qg1ieg8SfaCl`](https://modal.com/apps/alfio-caprino/main/ap-Xt41O43zW7Qg1ieg8SfaCl),
[`ap-0hdZCQNDFnpf8Dte1FL4Rt`](https://modal.com/apps/alfio-caprino/main/ap-0hdZCQNDFnpf8Dte1FL4Rt) and
[`ap-fvnTZCiHzAnAM78M9rsp6l`](https://modal.com/apps/alfio-caprino/main/ap-fvnTZCiHzAnAM78M9rsp6l): **`111 / 115` added test functions passed** and **`4` failed**:

| 24 Dec source | Area & scope | Test suite(s) | Added tests | Candidate status on `fa44b825f` |
| --- | --- | --- | ---: | --- |
| `70e97e0e7` (W1/W2 meter & `F12` fixes) | Call false-certainty guard, entry prefixes, case exclusions, corpus bundle/flow parity | `benchmarks/minimum-product/test_entry_measure.py`, `tests/references/test_verify_corpus.py`, `benchmarks/stack-coverage/test_module_comparison.py` | 5 | **`5 / 5` passed** (`ap-01RilqIsf9VYtNX3OhHQCj`, `ap-Xt41O43zW7Qg1ieg8SfaCl`) |
| `b487a90ef` (W0 desktop lifecycle & recovery) | Replacement server rev/pass recovery, opened-copy pruning, `held` cache, single open per read, finalize lock | `tests/test_codebase_map_app.py` (`+5` tests; Rust `life.rs`/`main.rs` checked by `Verify` `windows` clippy) | 5 | **`5 / 5` new tests passed** in `ap-01RilqIsf9VYtNX3OhHQCj` when run in full suite (1 older `App.__new__` test at `test_codebase_map_app.py:620` failed in `ap-fvnTZCiHzAnAM78M9rsp6l` due to missing `_wake` from PR #229, `R-0020`) |
| `e7bbd476e` (W2–W4 graph, provenance, premap & C1–C6 critical fixes) | Step 8 AI consolidation, IPC events, CSS stage confinement, protocol stores, edge-view contract promotion (`7` tests), Next 14 diagnostic, edge resolution (`3` tests), file formats (`2` tests), stack recognition (`4` tests), CI shell/conditions/perimeter (`11` tests), image registries, module readers/evidence/taxonomy (`10` tests), security, versions (`2` tests), W3 critical fixes `C1`–`C6` (`15` tests) | `test_ai_consolidation.py`, `test_codebase_map_backend_hardening.py`, `test_codebase_map_css_stage.py`, `test_codebase_map_dynamic_protocol_stores.py`, `test_codebase_map_edge_view.py`, `test_codebase_map_file_formats.py`, `test_codebase_map_premap_nextjs.py`, `test_codebase_map_resolve_edges.py`, `test_codebase_map_stack_recognition.py`, `test_findings_ci.py`, `test_findings_ci_conditions.py`, `test_findings_perimeter.py`, `test_image_registries.py`, `test_module_discovery_readers.py`, `test_module_evidence.py`, `test_module_taxonomy.py`, `test_security.py`, `test_versions.py`, `test_w3_critical_fixes.py` | 60 | **`60 / 60` passed** (`ap-01RilqIsf9VYtNX3OhHQCj`, `ap-Xt41O43zW7Qg1ieg8SfaCl`, `ap-0hdZCQNDFnpf8Dte1FL4Rt`) |
| `e7bbd476e` (4 suites with 1 failing test each) | Entry npm aliases, incremental git-head changeset, Python nested requirements unit, dynamic control calls import | `test_codebase_map_entry_sources.py` (`4/5`), `test_codebase_map_snapshot_split.py` (`7/8`), `test_w2_modules.py` (`5/6`), `test_codebase_map_dynamic_app.py` (`0/1` new) | 23 | **`19 / 23` passed, `4` failed (`R-0023`):** `test_frameworks_folders_recognizes_npm_aliases_and_ignores_shadowed_names` (uppercase `NpM:` prefix), `test_meta_changeset_records_git_head_from_git_commit` (in-place snapshot overwrite), `test_requirements_unit_survives_nested_python_sources_but_not_nested_project` (`parent/child` omitted), `test_join_control_calls_filters_uncertain_and_unexecuted_externals_and_paths_walks_revealed` (`ImportError: passive_run` moved to `daodan.core.dynamic.passive_run`) |
| `b5f74eb63` (W3 high-priority findings `A1`–`A10`) | Pod signal pause, engine ownership, WSL readiness, Xvfb/Bun/ZAP/WebKit/Tauri teardown, window probe/reader guards, `python_record` reentrancy/fork, JVM/Go/library privilege & digest checks, version rules, `pkg-config`, Callgrind streaming, Playwright timeouts, UI dialogue leak guard | `tests/test_w3_high_fixes.py` (in `Verify` `linux`) | 22 | **`22 / 22` passed** (`ap-01RilqIsf9VYtNX3OhHQCj` and `Verify` [`51672056225`](https://github.com/acaprino/daodan/actions/runs/51672056225)) |
| Plan & W10 review `R-0001`–`R-0016` (`registro.json`) | Regex budget (`R-0001`), W3–W5 decisions `DR-D24`–`DR-D30` (`R-0002`–`R-0008`), W7 `D20.4` (`R-0009`), W10 `D31.1`/`D29.1` (`R-0010`–`R-0011`), single-project pilot gaps (`R-0012`–`R-0016`) | `tests/test_codebase_map_patterns.py` (`R-0001`), `docs/plans/prodotto-minimo/ciclo/registro.py controlla` | — | `R-0002`–`R-0008` decided; `R-0010`–`R-0011` applied; `R-0012`–`R-0016` parked (`casi: 1`), but for the timeouts of `R-0012`, [closed on 26 December](../recording-time/README.md#result); `R-0001` reproduced on `fa44b825f` (`11` core files above historical regex cap in `ap-Xt41O43zW7Qg1ieg8SfaCl`, non-blocking parked item) |
| New `D28.6` candidate findings `R-0017`–`R-0023` | `container_runner.py` / `preparation/jvm.py` JDK 27 pre-map & Gradle wrapper defect (`R-0017`), `lldap` `1,800 s` timeout (`R-0018`), `paperless-ngx` Python `3.15.3` recorder selection (`R-0019`), stale PR #221 / PR #229 / `D28.3` test fixtures (`R-0020`), `F8` host-review loop (`R-0021`), `system_map._reachable` `KeyError` (`R-0022`), 4 unit failures in `e7bbd476e` (`R-0023`) | Recorded in [`registro.json`](../../docs/plans/prodotto-minimo/ciclo/registro.json) at `giro: 119`; closed at `giro: 121` | — | **Closed in `DR-D28` (PR #236 `0be3b798f` + PR #237 `b01b7dc80`):** `503/503` across all 18 non-Kiri suites ([Verify `51753086182`](https://github.com/acaprino/daodan/actions/runs/51753086182)), `6/6` `DOTENV` ([`ap-i7w9buzwWVmXgFi8kFG8sA`](https://modal.com/apps/alfio-caprino/main/ap-i7w9buzwWVmXgFi8kFG8sA)), `46/46` `MODULE_RUNTIME` ([`ap-T0ehSWu9yLjf3bi0Hm0xJO`](https://modal.com/apps/alfio-caprino/main/ap-T0ehSWu9yLjf3bi0Hm0xJO) + [`ap-mHoH9M49f92HP3PCP0odQe`](https://modal.com/apps/alfio-caprino/main/ap-mHoH9M49f92HP3PCP0odQe)), and targeted Modal rechecks green for `actual`, `javapoet`, `klaxon`, `lldap` and `paperless-ngx` |

## Tests known to be red

On **26 December 2026** the suites that ask for a real container ran on a hosted Windows runner
([real proofs](../../docs/development.md#real-proofs)), on the product code of `94e6ab3bb`. The default proof is green
([19 passed](https://github.com/acaprino/daodan/actions/runs/51944588137)). The suites below share one cause: since the zero-whitelist gateway (#221) nobody
answers the hosts their steps ask for, mostly `github.com`. They wait for their
[conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal).

| Tests given to the workflow | Passed | Failed | Causes besides the unanswered hosts |
| --- | ---: | ---: | --- |
| [`tests/test_codebase_map_container_runner.py -k Smoke`](https://github.com/acaprino/daodan/actions/runs/51944590697) | 17 | 2 | |
| [`tests/test_real_jvm_build_tools.py`](https://github.com/acaprino/daodan/actions/runs/51944963888) | 9 | 3 | Maven: 3 of the 923 tests of commons-csv fail, cause not isolated |
| [`tests/test_real_compiled_build_tools.py`](https://github.com/acaprino/daodan/actions/runs/51944985391) | 4 | 10 | four read `preparation.NEEDS["vcpkg"]` and `["conan"]`, which no longer exist |
| [`tests/test_real_package_build_tools.py`](https://github.com/acaprino/daodan/actions/runs/51944978089) | 2 | 19 | two call `container_runner._python`, which no longer exists |
| [`tests/test_real_monorepo_build_tools.py`](https://github.com/acaprino/daodan/actions/runs/51944971109) | 2 | 11 | |
| [`tests/test_codebase_map_dynamic_app.py -k test_real_kiri_`](https://github.com/acaprino/daodan/actions/runs/51943982537) | 2 | 9 | four: ZAP's isolated path needs Kiri on Linux |
| [`tests/test_codebase_map_indexers_clang.py -k smoke`](https://github.com/acaprino/daodan/actions/runs/51944674480) | 0 | 3 | |
| [`tests/test_codebase_map_indexers_ts_py.py -k smoke`](https://github.com/acaprino/daodan/actions/runs/51944676709) | 0 | 1 | |

Outside the containers, each file of `tests/` ran on its own in a cloud session, on the same product code and with the
Stack Analyzer release (`DAODAN_STACK_ANALYSER`): 9,947 tests passed, 591 were skipped, and these 103 of 28 files failed.
No workflow runs them. The third column is what the failure says, not a diagnosis:

| Failing file | Tests | What the failure says |
| --- | ---: | --- |
| `test_corpus_backend_rules.py`, `test_corpus_service_rules.py`, `test_corpus_web_rules.py`, `test_corpus_docker_images.py` | 51 | `recognized()` does not take `packages`; Graylog and Azure Application Insights are not found. Green since `70484295` |
| `test_corpus_system_rules.py`, `test_premap_renovate_constraints.py` | 13 | the stand-in has no `root`, which `premap/renovate.py` reads. That file and the second test left with `c13de38e`, and the first is green |
| `test_codebase_map_app.py` | 13 | the stand-ins do not take `task_environment`; the stream reads the run once more than expected |
| `test_codebase_map_dynamic_clang.py`, `test_codebase_map_dynamic_go.py` | 5 | more containers are created than the tests unpack; `callgrind_sites.py` is not carried. Only the one of Go is left since `fef57eac` |
| `test_codebase_map_premap_npm.py`, `test_codebase_map_premap_npm_start.py`, `test_codebase_map_premap_sveltekit.py`, `test_codebase_map_local_deps.py` | 4 | no command files; no start with `deno`; rows of `manifesto` beside those of `sveltekit`; no answer for `pnpm` |
| `test_xray_engine_parsers.py`, `test_xray_engine_imports.py` | 3 | the stand-in of `_ts_parse` returns `None`, and the function returns a pair |
| `test_codebase_map_patterns.py`, `test_codebase_map_link_types.py`, `test_codebase_map_preparation.py` | 3 | more regular expressions than allowed; `kind` in `flows.link_facts`; `dotnet` named in `dynamic/module_runtime.py` |
| `test_codebase_map_entries.py`, `test_codebase_map_flows.py`, `test_xray_engine.py` | 3 | a file parsed 0 times and not once; a missing link; 0 importers and not 1 |
| `test_codebase_map_premap_angular.py`, `test_codebase_map_premap_astro.py` | 2 | the script changed after its answers were recorded |
| `test_codebase_map_reactive_server.py` | 2 | the pass is `none` and not `not-run`; `StopIteration` in a stand-in |
| `test_codebase_map_service_registry.py` | 1 | `test_a_unit_holds_the_technologies_its_files_show` looks for the technologies of `api/` in the unit `root`, and `api` is now a unit of its own. Green since `72389476` |
| `test_codebase_map_css_graph.py` | 1 | without a container Tailwind's run raises, where the test expects its cause in the answer |
| `test_codebase_map_run_controls.py` | 1 | the link is made with `Path.is_symlink`, which `confinement.py` does not ask |
| `test_ui_module.py` | 1 | `daodan.ui` has no `MAX_PATHS_PER_CASE` |

Eight more are red because of that machine: three of `test_codebase_map_dynamic_app.py` (it has no `Xlib` and no `tkinter`:
they wait for the [conversion](../../docs/backlog.md#8-prove-che-aspettano-la-conversione-da-modal)), three of
`test_preparation_libraries.py` (as root, the script reads the libraries as user 65532, who cannot enter pytest's folder)
and two of `test_ui_agent.py` (a line of `dbus-daemon` in the driver's output).
`test_codebase_map_modules_core.py::test_cli_and_service` fails in some runs only.

On **2 January 2027** the whole suite ran on a GitHub Linux runner, on the candidate with Mercury `1.27.6-daodan.45`
([run 53351951220](https://github.com/acaprino/daodan/actions/runs/53351951220), Daodan `045c93a3`): 12,514 tests passed and
46 failed, none because of Mercury's readers. Among them, 11 of `test_planner_context.py`,
`test_module_commands.py` and `test_module_runtime_report.py` ask for the `modal` package and wait for the same
conversion, and three of `test_codebase_map_dynamic_app.py` ask for a desktop window. Three more depend on the machine:
two of `test_codebase_map_indexers_jvm.py` fail where `ANDROID_HOME` is set, and one of `test_npm_installed.py` follows
the version of npm.

*(All rows in the historical 24 December table below were resolved in PR [#236](https://github.com/acaprino/daodan/pull/236) and PR [#237](https://github.com/acaprino/daodan/pull/237) — `503/503` non-Kiri in [Verify `51753086182`](https://github.com/acaprino/daodan/actions/runs/51753086182), `6/6` `DOTENV`, `46/46` `MODULE_RUNTIME` — and are kept here as baseline history.)*

On **24 December 2026** at `603b86fc`, the level 1 tests that the
[tool playbook](../../docs/reference/tool-playbook.md#reference-tests-from-the-quickest-to-the-longest) names for each tool (excluding
`test_real_*`) ran in a cloud session: **1,679 passed, 17 failed and 168 were skipped** (mostly gated real tests).
Without `mcp` in the environment, two more tests fail. Separate `D28.6` Modal checks also flagged
`tests/test_map_refused_answers.py` (5 failures from `KeyError: 'prodotto'` in `system_map.py:523`, `R-0022`),
`tests/test_findings_execution.py` (7 failures) and `tests/test_findings_selection.py` (1 failure) whose fixtures lacked
a `github.com:443` approval under the zero-whitelist gateway (#221), and `tests/test_kiri_dotenv.py:207` after #229
(`R-0020`). Compare a new run against this list before blaming a change:

| Failing file | Tests | What the failure says |
| --- | ---: | --- |
| `tests/test_codebase_map_docker_build.py` | 11 | stand-in expects two values from `container.PHASE_REPORT`, which now holds more |
| `tests/test_codebase_map_dynamic_app.py`, `tests/test_codebase_map_container.py` | 2 | reference `passive_run` and `engine_pass` where removed |
| `tests/test_codebase_map_dynamic_rust.py`, `tests/test_findings_system_packages.py` | 2 | stand-ins expect former phase count and former `install` arguments (`recommends=True`) |
| `tests/test_codebase_map_preparation.py` | 1 | check on where restore writes its log (and `uv pip install` failure at line 1650 in `D28.6`) |
| `tests/test_codebase_map_dynamic_dotnet.py` | 1 | stand-in engine does not find the `Mono.Cecil` package |
| `tests/test_map_refused_answers.py` (`D28.6`) | 5 | real regression: `KeyError: 'prodotto'` in `system_map.py:523` |
| `tests/test_findings_execution.py`, `tests/test_findings_selection.py` (`D28.6`) | 8 | fixtures missing `github.com:443` approval after #221 |
