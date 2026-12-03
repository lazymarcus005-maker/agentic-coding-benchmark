# WebAPI-Bench-100 specification

Goal: compare coding agents on reproducible Web API defect repair.

Target distribution: 30 easy, 40 medium, 30 hard.

Pilot: 78 intentionally defective Python domain functions, 78 defect-specific tests, and regression checks.

Evaluation gates:
1. Candidate builds/imports
2. Bug-specific FAIL_TO_PASS test succeeds
3. Existing PASS_TO_PASS regression tests succeed
4. Agent may not modify evaluation tests

Limitations: no isolated workspace, hidden test service, HTTP fixture, or real agent integration yet.
