## ADDED Requirements

### Requirement: Pull requests prove the documented solutions

CI SHALL start every challenge that documents an attack and prove its
documented solution on a container the test itself starts. The proof SHALL
have three parts: the documented attack reaches its documented goal on the
shipped code, the documented fix saved through the Fix editor makes the same
attack fail, and normal use still works after the fix. The solution tests
SHALL use only the payloads and fixes the challenge's `solution.md`
documents.

#### Scenario: An update breaks the documented attack

- **WHEN** a pull request changes a challenge or a base image so the
  documented payload no longer reaches its documented goal
- **THEN** the check fails and names the challenge

#### Scenario: The documented fix stops stopping the attack

- **WHEN** the Fix editor no longer applies the documented fix, or the fixed
  code no longer neutralizes the documented payload
- **THEN** the check fails instead of reporting the challenge solved

#### Scenario: Normal use breaks behind the fix

- **WHEN** the documented fix is applied and a normal visitor can no longer
use the challenge
- **THEN** the check fails

### Requirement: A challenge that documents an attack ships a solution test

Every challenge folder that ships a `critical.<ext>` SHALL also ship a
`test_solution.py`, and the run SHALL fail without it. Attacks, flags and
fixes SHALL stay out of `test_pages.py`; they belong in `test_solution.py`,
which SHALL NOT end up in the image.

#### Scenario: A challenge with a documented attack but no solution test

- **WHEN** a pull request adds a challenge that ships a `critical.<ext>` and
  no `test_solution.py`
- **THEN** the run fails instead of leaving the documented solution untested
