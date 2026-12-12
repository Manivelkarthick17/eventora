
# Eventora - Development Guidelines

## 1. Engineering Principles

- Follow Test-Driven Development.
- Prefer simplicity over unnecessary complexity.
- Follow SOLID, DRY, KISS and YAGNI principles.
- Separate business logic from HTTP and database concerns.
- Write readable, maintainable and testable code.
- Prioritize correctness before optimization.
- Review and understand all AI-generated code.

## 2. Python Coding Standards

- Follow PEP 8 naming conventions.
- Use snake_case for functions and variables.
- Use PascalCase for classes.
- Use UPPER_CASE for constants.
- Use meaningful names.
- Use type hints where appropriate.
- Keep functions focused on a single responsibility.
- Avoid unnecessary global state.
- Use Ruff for linting and formatting.
- Add comments explaining important design decisions.

## 3. React Coding Standards

- Use functional components and React hooks.
- Use PascalCase for component names.
- Use camelCase for functions and variables.
- Separate reusable components from pages.
- Centralize API communication.
- Avoid unnecessary state and duplicated logic.
- Provide loading, empty and error states.
- Use accessible HTML elements.
- Maintain a consistent visual design system.

## 4. Test-Driven Development Workflow

For every backend feature:

### Red

- Identify the relevant acceptance criterion.
- Write a meaningful failing test.
- Execute the test.
- Verify that it fails for the expected reason.
- Commit the failing test.

### Green

- Implement the minimum functionality needed.
- Execute the test.
- Verify that it passes.
- Run the existing regression suite.
- Commit the working implementation.

### Refactor

- Improve readability and maintainability when needed.
- Preserve existing behaviour.
- Execute the regression suite.
- Commit meaningful refactoring changes.

Do not fabricate tests, test results or development history.

## 5. Testing Standards

- Follow the Arrange-Act-Assert pattern.
- Use descriptive test function names.
- Keep tests independent and deterministic.
- Use isolated test databases.
- Test successful and unsuccessful scenarios.
- Test boundary values and invalid input.
- Test authorization and ownership restrictions.
- Verify database state after failed transactions.
- Avoid dependence on external services.
- Use parameterized tests where appropriate.

Proposed backend coverage target: at least 85 percent.

Coverage is a quality indicator, not a substitute for
meaningful business-rule testing.

## 6. Git Commit Standards

Use descriptive conventional-style commit messages.

Commit types:

- feat: New functionality
- fix: Bug correction
- test: Add or modify tests
- refactor: Improve existing code without changing behaviour
- docs: Documentation changes
- chore: Project configuration and maintenance
- style: Formatting changes
- ci: Continuous integration configuration

Examples:

- docs: define requirements and architecture
- test: define user registration behaviour
- feat: implement user registration
- test: reject duplicate event codes
- feat: enforce unique event codes
- refactor: simplify booking transaction handling

Each commit should represent a focused development change.

## 7. AI Usage Policy

AI tools are used as development assistants.

Every AI-assisted commit must include the corresponding
AI co-author trailer.

For ChatGPT:

Co-authored-by: ChatGPT <AI@users.noreply.github.com>

The trailer must follow two empty lines in the commit message.

AI-generated suggestions must be reviewed, understood and
verified before acceptance.

Preserve every AI session used for the assessment in the
root prompts directory using original exports, complete
conversation copies where exports are unavailable, or
public share links.

Do not summarize, edit or convert conversation histories.
Only permitted sensitive information may be redacted.

Document AI tools, their contributions and personal
reflections in the README section titled My AI Usage.

## 8. Security Standards

- Never commit credentials or secrets.
- Hash passwords using Argon2.
- Validate JWT signatures and expiration.
- Enforce authorization on the backend.
- Validate all incoming request data.
- Prevent unauthorized privilege escalation.
- Use parameterized database operations.
- Preserve database integrity using transactions.
- Avoid exposing sensitive information in error responses.

## 9. Feature Completion Checklist

A feature is complete when:

- Acceptance criteria are satisfied.
- Relevant automated tests pass.
- Existing functionality remains operational.
- Code is readable and maintainable.
- Security and validation requirements are satisfied.
- Relevant documentation is updated.
- Git commits accurately represent development progress.
- AI assistance is correctly attributed.
