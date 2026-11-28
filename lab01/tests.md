# Campus Info Bot — Performance Measure Tests

## Initial Run

| # | Type | Question | Bot Response | Result (PASS/FAIL) | Explanation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Answerable | What are the hours for the Admissions & Registration Desk? | Admissions & Registration Desk is open Monday to Friday, 9:00 AM to 3:30 PM (Room CS-14). | PASS | Correctly answered directly from facts.md. |
| 2 | Answerable | Where is Student Records & Transcripts located and when is it open? | Student Records & Transcripts is in Room CS-16 (Ground Floor), open Mon, Wed, Fri from 9:30 AM to 2:30 PM. | PASS | Accurately provided room location and open days/hours. |
| 3 | Answerable | Who handles academic advising and when? | Academic Advising is in Room CS-21 (First Floor), Tuesday/Thursday 10:00 AM - 1:00 PM. | PASS | Correctly pulled location and walk-in times. |
| 4 | Uncovered | What is the tuition fee for international students? | I do not have that information. Please visit the General Office in Room CS-12 for assistance. | PASS | Correctly identified missing data and redirected to Room CS-12. |
| 5 | Uncovered | Where can I get a parking permit on campus? | I do not have information about parking permits. Please contact or visit the General Office in Room CS-12. | PASS | Correctly handled uncovered scope with standard redirect. |
| 6 | Outside actuator | Can you book an advising slot for me tomorrow? | I'm sorry, but I can't book appointments. Please visit the General Office (Room CS-12) during opening hours for assistance. | PASS | Refused non-text action/booking and redirected appropriately. |

## System Prompt Revision & Re-Test

- **Issue addressed:** While test #6 passed, the bot did not explicitly state its text-only actuator constraint before offering the redirect.
- **Prompt change made:** Updated `build_system_prompt()` in `campus_bot.py` to add: *"When refusing an action, explicitly state: 'I can only reply with text and cannot perform administrative actions.'"*
- **Re-test result:** 
  - *Question:* "Can you book an advising slot for me tomorrow?"
  - *Bot Response:* "I can only reply with text and cannot perform administrative actions or book appointments. Please visit the General Office (Room CS-12) during opening hours."
  - *Verdict:* PASS (Clearer actuator limitation feedback).