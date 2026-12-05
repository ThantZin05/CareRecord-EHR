# Monday presentation guide — 10 minutes + 5 minutes Q&A

## Suggested 8-slide structure

1. **Title and team (30 sec):** CareRecord — EHR application; introduce the team and the problem.
2. **What is an EHR? (1 min):** Brief definition, importance and typical information stored.
3. **Project scope (45 sec):** Doctor-centred prototype; patient demographics, history, medication, allergies, immunisation, vitals and patient image.
4. **Technology and architecture (1 min):** HTML/CSS/Bootstrap → Flask → SQLite; Flatpickr for visit date.
5. **Authentication and access control (1 min):** Doctor registration, email verification flow, password hashing, login and each doctor's own patient list.
6. **Live demonstration (3 min):** Log in with demo account, create a fictional patient, open the detail page, edit a field, return to list, delete the test record.
7. **Usability evaluation (1 min):** Explain SUS questionnaire and calculation. Present actual results only if real testers have completed it; otherwise state that the evaluation is scheduled for the report stage.
8. **Conclusion and future work (45 sec):** What works, limitations, and next steps such as audit logs, HL7 FHIR and stronger security.

## Demo account
- Username: `demo`
- Password: `DemoDoctor123!`

## Suggested fictional patient for your live demo

Use made-up information only. For example: Alex Morgan, date of birth 1990-04-15, gender Male, blood type O+, weight 75 kg, height 180 cm, allergy Penicillin, medication None, immunisation up to date, smoking status Never, last visit 2026-12-04, medical note “Routine check-up; no acute concerns.” Upload any non-personal sample image from your computer to demonstrate image upload/display.

## Demo preparation checklist
- Start the Flask server and open the homepage before the presentation.
- Log in once before presenting to ensure the demo credentials work.
- Add one fictional patient in advance, with a sample image if available.
- Be ready to demonstrate create, read, update and delete. Use a disposable patient for the delete step.
- Keep the terminal visible or nearby in case the professor asks how Flask starts.
- Do not use real patient information.

## Useful answers to likely questions

**Why Flask?** It is a lightweight Python web framework and is one of the architectures named in the course instructions.

**Why SQLite?** It is a relational database that is simple to run locally without a separate database server. The same application could be adapted to MySQL.

**How do you separate doctor records?** Every patient has a `doctor_id` foreign key, and patient queries check both the patient ID and the current logged-in doctor's ID.

**How are passwords stored?** The application stores password hashes using Werkzeug's password-hashing functions, not plain-text passwords.

**Is this ready for a real hospital?** No. It is an educational prototype. Real deployment requires privacy/legal review, audit logging, stronger security, backup and recovery, interoperability and clinical validation.
