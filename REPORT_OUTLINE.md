# CareRecord — Project Report Outline (maximum 20 pages)

Use the professor's supplied report template if available. Replace every bracketed instruction, add genuine screenshots, and keep the final report within 20 pages.

## Cover page
- Project title: CareRecord — Electronic Health Record Application
- Course: Application of Health Informatics (Portfolio 2)
- Team members: [names and student IDs]
- Instructor: Prof. Dr. Mouzhi Ge
- Submission date: 18 December 2026, 23:59

## 1. Introduction to Electronic Health Records
Explain what an EHR is, how it differs from paper records, its importance for continuity of care, information availability, documentation and clinical decision support. Discuss typical EHR data such as demographics, medical history, medication, allergies, immunisation, laboratory results, radiology, vital signs and billing. Cite course materials and credible references.

## 2. Project aim and scope
State that CareRecord is a small doctor-oriented EHR prototype. List the implemented features and explicitly state that it is an educational prototype using fictional patient data, not a certified clinical system.

## 3. Website design
Describe navigation and each page. Insert screenshots with captions:
1. Home page and navigation
2. Doctor registration
3. Doctor login
4. Patient dashboard
5. Create/edit patient form
6. Patient detail page including image display
7. About EHR page

## 4. Technical architecture
Describe the browser → Flask application → SQLite database flow. Explain Bootstrap/HTML/CSS, basic JavaScript and Flatpickr, Flask routes, password hashing, session-based login, image upload storage and the doctors/patients tables. Include a small architecture diagram and database relationship diagram if possible.

## 5. System user manual
Write step-by-step instructions for registering a doctor, verifying email, logging in, creating a patient, viewing a patient, editing a record, deleting a record, logging out and resetting a password. Add screenshots and short descriptions.

## 6. Privacy and security considerations
Explain password hashing, session-based authentication, doctor-specific patient ownership checks and the limitations of a student prototype. Mention that real patient data must not be used. Discuss what would be required before real deployment (HTTPS, CSRF protection, audit logs, backups, access review, privacy compliance and clinical validation).

## 7. Usability evaluation (SUS)
- Describe who tested the system and what tasks they completed.
- Include a screenshot/photo of the actual questionnaire or survey results.
- Insert each participant's ten responses or a response summary.
- Show the SUS calculation and average score.
- Compare the result with the 68-point benchmark from the course material.
- Discuss limitations (small sample, student testers, prototype scope).

**Do not invent survey participants or scores.** Ask real testers to use the prototype and complete the questionnaire.

## 8. Team contributions
| Team member | Responsibilities | Evidence / files |
|---|---|---|
| [Name] | [e.g. Flask backend and database] | [routes, schema] |
| [Name] | [e.g. UI and forms] | [templates, CSS] |
| [Name] | [e.g. testing, SUS, report] | [survey, report sections] |

For an individual project, state that all tasks were completed individually.

## 9. Conclusion and future improvements
Summarise what was implemented, what was learned and what should be improved (e.g. audit log, role permissions, HL7 FHIR integration, stronger deployment security and integration with laboratory/radiology systems).

## References
List the professor's lecture material, the SUS study material, and any EHR references actually consulted. Use one consistent citation style.
