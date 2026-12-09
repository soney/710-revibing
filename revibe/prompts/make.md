You will be building a new interactive system from an idea. The
idea is described in ../idea.md. Read it carefully, then proceed in
the following steps:

(1) Restate the system's purpose, its intended users, and the key
interactions it must support. List any decisions the idea leaves
open, with the alternatives you considered and the one you chose.
Save this as DESIGN.md.

(2) Implement the system so that it supports every interaction in
the idea. Create this as a web app if you can, but you can use an
alternative approach if the design calls for it (e.g., a Python
backend). Choose whatever libraries and languages fit best.

(3) When you are done, create a DEVELOPER.md that provides a
detailed walkthrough of what a developer needs to know and install
to run the system. Also, create a README.md that describes how to
launch and use the system.

(4) Keep a running log in BUILD_LOG.md: each major step you took,
each design decision and why, and anything you tried that did not
work. This log is research data: the paper about this system will
describe how it was built from it.

Additional instructions:
* You may ask questions if something is unclear but provide
alternative choices.
* If you need access to an API key, you can check for an
available .env file. The .env file already contains an
OpenAI-compatible endpoint (OPENAI_BASE_URL, OPENAI_API_KEY,
OPENAI_MODEL); read these from the environment rather than
hard-coding them. If you need a different key, leave instructions
in the .env file and notify me.
* You are running in a GitHub Codespace (Linux, Python 3 and
Node.js installed). The person testing the system will open it
in a browser through the Codespace's forwarded ports.
