# AI-Assisted Job Application Tracker — project instructions

Application scope: Pilot of resource-efficient development on ChatGPT Plus. Read the applicable global guidance and approved requirements. Do not treat pending requirements as approved.

## Stack and architecture

- Python 3.11/3.12 per README; SQLite, Streamlit, OpenAI SDK, Pydantic, pandas and pytest. Use existing requirements.txt; verify the installed interpreter and dependency versions before running.
- Keep the existing design: AI proposes, the system validates, the human decides. Extraction and evidence-based assessment are separate from deterministic scoring, human approval and transactional persistence.
- Repository roots: app.py (UI), extractor.py and assessor.py (LLM), models.py (validation), criteria*.py and scoring.py (rubric/scoring), workflow.py (decision flow), database.py (persistence), prompts/ (prompts), evaluation/ (regression/evaluation), tests/ (verification).
- Preserve rubric/model/prompt version tracking and the human approval/override/revert controls. No unapproved schema migrations, dependencies, or application behavior changes.

## Task boundaries

| Role | Authorized area during an approved task |
|---|---|
| Architect / coordinator | Read project sources, propose scope and update planning docs after approval |
| Coder | Only explicitly assigned files for the approved task; separate worktree when parallel |
| Reviewer / tester | Read relevant changes, run offline tests, add tests on a separate assigned branch only when approved |

One agent normally. Two spawned agents at most concurrently in the pilot (three including the primary agent). Use independent review for major or security-related changes. Do not edit the same file concurrently.

## No-cost testing

- The default command is `python -m pytest -q` from the project root using an isolated test environment with existing dependencies.
- Keep the current pytest.ini exclusions: tests/test_assessor.py and tests/test_extraction.py are legacy live API scripts with module-level calls. Never execute them or enable their collection during the Plus-only pilot.
- Simulate external AI calls with pytest fakes/mocks; use synthetic job descriptions and temporary SQLite databases. Do not access .env, credentials, personal application records, or production data.
- For UI verification, use a test-only database and stubbed AI responses. If these cannot be guaranteed, do not launch or click a live API-backed flow; report the missing verification.
- Begin with relevant offline tests, then run the offline suite for code changes. Report the exact commands and pass/fail/skip status. Adding tools or packages needs owner approval.

## Git and documentation

- Work in a separate branch/worktree. Never merge into main, deploy, publish private data or access live APIs without authorization.
- Read REQUIREMENTS.md, relevant DIARY entries and HANDOFF.md. Record task outcomes and handoff locally. Maintain only approved project-related documentation and never expose personal data in a public pull request.
- Identify requirement changes separately and obtain owner approval before implementation. Development feedback button, additional CI/security controls and scheduled unattended execution require their own approved scope.
