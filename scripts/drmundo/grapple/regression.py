"""Reuse the capture and release fixture against the matched package and ROM."""
from native import *
passed=[]
for test in (h.test_real_search_window_left10_and_source_mesh_default_size_once,
             h.test_actual_native_capture_pull_hold_and_restored_golden_helper,
             h.test_real_wait_input_and_bthrow_entry_world_hand_continuity,
             h.test_real_release_damage_once_both_directions_and_terminal_clocks,
             h.test_actual_takeover_and_native_ko_separation_never_release_new_owner,
             h.test_missing_release_valid_initial_zero_then_finite_no_damage_separation):
    test()
    passed.append(test.__name__)
    print(passed[-1],'passed')
save(d/'release.json',dict(sha256=g['sha256'],passed=passed))
