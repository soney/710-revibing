Based on the contents of the paper and any images determine
(see md and png/jpeg/jpg files in the 'paper' directory) a list of key UX elements.
Describe a list of manual tests that a human can use to
validate the functionality. For example, if a key
interaction is "loading" a file by clicking on an "open"
button, the instructions might direct the user to navigate
to where the button is, click open, and verify that the
content was loaded (with instructions on what verification
looks like). The instructions should provide a detailed
enough rubric on what success, partial success, and failure
look like. A human should be able to use this to "grade"
how well an implementation meets the description of the
system as intended by the authors. Save these instructions
to a interaction_validation.md file. The format of the
document should be:

Test Plan Structure
Tests are organized by application (main windows/screens),
then cross-application integration, then edge cases. Each
test includes:

ID: Unique identifier
Prerequisites: Required setup
Steps: Numbered actions
Expected Result: What should happen
Success Criteria: Three levels (Full Success / Partial
Success / Failure) with descriptions for each
Observed result: A blank space where the user can report on
success and provide any details on incomplete/incorrect
behaviors.
Grade: A line that reads exactly `**Grade:**` with nothing after it,
which the user will fill in with FULL, PARTIAL, or FAIL.

Start each test with a markdown heading of the form `### <ID> - <Test name>`.
Use `**Grade:**` only once per test, inside the test, and nowhere else in the document.
Do not write any code; only write interaction_validation.md.
