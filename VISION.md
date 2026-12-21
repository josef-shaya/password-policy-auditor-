# VISION.md

# Password Policy Auditor – Project Vision

## Vision

The vision of Password Policy Auditor is to provide a simple and reliable tool for identifying weak Windows password policies.

The project aims to make basic security auditing easier for students, IT technicians and system administrators.

## Problem area

Weak password policies can increase the risk of unauthorized access to computer systems.

Organizations need ways to identify security weaknesses and compare existing configurations against security requirements.

Manually checking every setting can be time-consuming and difficult.

## Project goals

- Automate the auditing of local Windows password policies.
- Compare actual settings against a configurable security baseline.
- Identify security weaknesses using PASS and FAIL results.
- Provide clear reports that are easy to understand.
- Handle errors and incorrect configurations safely.
- Keep the application read-only.

## Target audience

The intended users are:

- IT technicians.
- System administrators.
- Cybersecurity students.
- Organizations that want to perform basic security checks.

## Technical direction

The project uses Python because it is suitable for automation and system administration.

Windows `secedit` is used to export local security policy settings.

JSON is used to store configurable security requirements.

Pytest is used for automated testing.

## Future development

Possible future improvements include:

- Support for additional Windows security settings.
- Exporting reports to JSON or CSV.
- Improved graphical reports.
- Support for auditing multiple computers.
- More advanced security baselines.

## Long-term objective

The long-term objective is to develop Password Policy Auditor into a useful and maintainable security auditing tool that helps users identify and understand weaknesses in Windows password policies.